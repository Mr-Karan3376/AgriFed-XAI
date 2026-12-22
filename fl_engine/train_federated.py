import json
import pickle
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from torch.utils.data import DataLoader, TensorDataset

from fl_engine.client import FarmClient
from fl_engine.model import CropMLP, FEATURES
from fl_engine.server import FederatedServer

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "Crop_recommendation.csv"
PARTITIONS_DIR = ROOT_DIR / "data" / "partitions"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"

# Hyperparameters
SEED = 42
NUM_ROUNDS = 20
LOCAL_EPOCHS = 5
LEARNING_RATE = 0.005
BATCH_SIZE = 32
DIRICHLET_ALPHA = 1.5
DP_NOISE_STD = 0.0  # Increase (e.g. 0.001) to add Gaussian DP noise to client weights

REGIONAL_NODES = [
    ("node_1", "Karimnagar Agri-Hub"),
    ("node_2", "Warangal Agri-Hub"),
    ("node_3", "Nizamabad Agri-Hub"),
    ("node_4", "Khammam Agri-Hub"),
    ("node_5", "Nalgonda Agri-Hub"),
]


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def dirichlet_non_iid_split(
    y: np.ndarray, num_clients: int, alpha: float = 1.5, min_size: int = 50, seed: int = SEED
) -> list[list[int]]:
    rng = np.random.default_rng(seed)
    num_classes = len(np.unique(y))

    while True:
        client_indices = [[] for _ in range(num_clients)]
        for c in range(num_classes):
            idx_c = np.where(y == c)[0]
            rng.shuffle(idx_c)
            proportions = rng.dirichlet(np.repeat(alpha, num_clients))
            splits = (np.cumsum(proportions) * len(idx_c)).astype(int)[:-1]
            for cid, part in enumerate(np.split(idx_c, splits)):
                client_indices[cid].extend(part.tolist())
        if all(len(ci) >= min_size for ci in client_indices):
            break

    for ci in client_indices:
        rng.shuffle(ci)
    return client_indices


def build_crop_profiles(df: pd.DataFrame) -> dict:
    """Saves per-crop agronomic stat ranges (min, p25, mean, p75, max) for Phase 3 XAI explanations."""
    profiles = {}
    for crop, grp in df.groupby("label"):
        profiles[crop] = {}
        for feat in FEATURES:
            profiles[crop][feat] = {
                "min": round(float(grp[feat].min()), 2),
                "p25": round(float(grp[feat].quantile(0.25)), 2),
                "mean": round(float(grp[feat].mean()), 2),
                "p75": round(float(grp[feat].quantile(0.75)), 2),
                "max": round(float(grp[feat].max()), 2),
            }
    return profiles


def train_centralized_baseline(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, y_test: np.ndarray, num_classes: int
) -> dict:
    set_seed(SEED)
    model = CropMLP(input_dim=len(FEATURES), num_classes=num_classes)
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE, weight_decay=1e-4)
    criterion = nn.CrossEntropyLoss()
    loader = DataLoader(
        TensorDataset(torch.tensor(X_train, dtype=torch.float32), torch.tensor(y_train, dtype=torch.long)),
        batch_size=BATCH_SIZE,
        shuffle=True,
    )

    for _ in range(40):
        model.train()
        for bx, by in loader:
            optimizer.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        logits = model(torch.tensor(X_test, dtype=torch.float32))
        loss = criterion(logits, torch.tensor(y_test, dtype=torch.long)).item()
        preds = logits.argmax(dim=1).numpy()

    return {
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "macro_f1": round(float(f1_score(y_test, preds, average="macro")), 4),
        "loss": round(float(loss), 4),
    }


def save_training_plot(history: list[dict], centralized: dict, out_path: Path) -> None:
    rounds = [h["round"] for h in history]
    accs = [h["test_accuracy"] * 100 for h in history]
    losses = [h["test_loss"] for h in history]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    axes[0].plot(rounds, accs, marker="o", color="#1b7a43", linewidth=2.2, label="Federated Global Model (FedAvg)")
    axes[0].axhline(
        centralized["accuracy"] * 100,
        color="#d97706",
        linestyle="--",
        linewidth=1.8,
        label=f"Centralized Baseline ({centralized['accuracy']*100:.2f}%)",
    )
    axes[0].set_title("Global Test Accuracy Across FL Rounds")
    axes[0].set_xlabel("Communication Round")
    axes[0].set_ylabel("Accuracy (%)")
    axes[0].set_ylim(70, 101)
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(rounds, losses, marker="s", color="#2563eb", linewidth=2.2, label="Federated Test Loss")
    axes[1].axhline(
        centralized["loss"],
        color="#d97706",
        linestyle="--",
        linewidth=1.8,
        label=f"Centralized Loss ({centralized['loss']:.4f})",
    )
    axes[1].set_title("Global Test Loss Convergence")
    axes[1].set_xlabel("Communication Round")
    axes[1].set_ylabel("Cross-Entropy Loss")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    set_seed(SEED)
    PARTITIONS_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Loading dataset from: {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)

    X_raw = df[FEATURES].values.astype(np.float32)
    label_encoder = LabelEncoder()
    y_all = label_encoder.fit_transform(df["label"].values)
    num_classes = len(label_encoder.classes_)

    # Stratified 80/20 split (test set stays untouched as global evaluation benchmark)
    idx_all = np.arange(len(df))
    train_idx, test_idx = train_test_split(idx_all, test_size=0.2, random_state=SEED, stratify=y_all)

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_raw[train_idx]).astype(np.float32)
    y_train = y_all[train_idx]
    X_test = scaler.transform(X_raw[test_idx]).astype(np.float32)
    y_test = y_all[test_idx]

    # Partition training data across 5 regional farming hubs (Non-IID Dirichlet)
    partitions = dirichlet_non_iid_split(
        y_train, num_clients=len(REGIONAL_NODES), alpha=DIRICHLET_ALPHA, seed=SEED
    )

    clients = []
    client_summary = []
    train_df = df.iloc[train_idx].reset_index(drop=True)

    print("\n--- Regional Farm Nodes (Private Local Datasets) ---")
    for (cid, region_name), local_idxs in zip(REGIONAL_NODES, partitions):
        node_csv = PARTITIONS_DIR / f"{cid}.csv"
        train_df.iloc[local_idxs].to_csv(node_csv, index=False)

        client = FarmClient(
            client_id=cid,
            region_name=region_name,
            X_local=X_train[local_idxs],
            y_local=y_train[local_idxs],
            num_classes=num_classes,
        )
        clients.append(client)
        client_summary.append({
            "client_id": cid,
            "region_name": region_name,
            "num_samples": client.num_samples,
            "unique_crops": client.unique_crops,
            "raw_data_shared": False,
        })
        print(f"  {region_name:22s} | {client.num_samples:3d} samples | {client.unique_crops:2d} crops -> saved {node_csv.name}")

    # Run Federated Learning (FedAvg)
    server = FederatedServer(input_dim=len(FEATURES), num_classes=num_classes)
    history = []

    print(f"\n--- Running Federated Learning ({NUM_ROUNDS} Rounds, {LOCAL_EPOCHS} Local Epochs/Round) ---")
    for r in range(1, NUM_ROUNDS + 1):
        global_weights = server.get_global_weights()
        client_updates = [
            c.local_train(
                global_weights,
                epochs=LOCAL_EPOCHS,
                lr=LEARNING_RATE,
                batch_size=BATCH_SIZE,
                dp_noise_std=DP_NOISE_STD,
            )
            for c in clients
        ]
        server.aggregate_fedavg(client_updates)
        metrics = server.evaluate(X_test, y_test)

        avg_client_loss = round(float(np.mean([u["local_loss"] for u in client_updates])), 4)
        history.append({
            "round": r,
            "test_accuracy": metrics["accuracy"],
            "test_macro_f1": metrics["macro_f1"],
            "test_loss": metrics["loss"],
            "avg_client_loss": avg_client_loss,
        })

        if r in (1, 5, 10, 15, NUM_ROUNDS):
            print(
                f"  Round {r:2d}/{NUM_ROUNDS} | Test Acc: {metrics['accuracy']*100:6.2f}% | "
                f"Macro-F1: {metrics['macro_f1']*100:6.2f}% | Test Loss: {metrics['loss']:.4f}"
            )

    # Centralized Baseline for Comparison
    centralized = train_centralized_baseline(X_train, y_train, X_test, y_test, num_classes)
    final_fl = history[-1]
    print("\n--- Final Benchmark Comparison ---")
    print(f"  Federated (FedAvg)   | Acc: {final_fl['test_accuracy']*100:.2f}% | Macro-F1: {final_fl['test_macro_f1']*100:.2f}% | Loss: {final_fl['test_loss']:.4f}")
    print(f"  Centralized Baseline | Acc: {centralized['accuracy']*100:.2f}% | Macro-F1: {centralized['macro_f1']*100:.2f}% | Loss: {centralized['loss']:.4f}")

    # Save Global Model Artifact
    torch.save(
        {
            "state_dict": server.global_model.state_dict(),
            "input_dim": len(FEATURES),
            "num_classes": num_classes,
            "features": FEATURES,
            "classes": label_encoder.classes_.tolist(),
        },
        ARTIFACTS_DIR / "global_crop_model.pt",
    )

    # Save Scaler, LabelEncoder & Stratified Background Sample (110 rows = 5 per crop) for Phase 3 SHAP
    bg_indices = []
    for c in range(num_classes):
        bg_indices.extend(np.where(y_train == c)[0][:5].tolist())

    with open(ARTIFACTS_DIR / "scaler_and_labels.pkl", "wb") as f:
        pickle.dump(
            {
                "scaler": scaler,
                "label_encoder": label_encoder,
                "features": FEATURES,
                "shap_background_scaled": X_train[bg_indices],
                "shap_background_raw": X_raw[train_idx][bg_indices],
            },
            f,
        )

    # Save Crop Agronomic Profiles for XAI plain-language comparison
    profiles = build_crop_profiles(df)
    with open(ARTIFACTS_DIR / "crop_profiles.json", "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2)

    # Save FL Metrics JSON for the Web Dashboard
    fl_report = {
        "strategy": "Federated Averaging (FedAvg)",
        "num_clients": len(clients),
        "num_rounds": NUM_ROUNDS,
        "local_epochs": LOCAL_EPOCHS,
        "dirichlet_alpha": DIRICHLET_ALPHA,
        "dp_noise_std": DP_NOISE_STD,
        "total_train_samples": int(len(y_train)),
        "total_test_samples": int(len(y_test)),
        "privacy_guarantee": "Raw farmer soil & weather data stays local on regional nodes; only model weights are aggregated.",
        "clients": client_summary,
        "final_federated": final_fl,
        "centralized_baseline": centralized,
        "rounds_history": history,
    }
    with open(ARTIFACTS_DIR / "fl_metrics.json", "w", encoding="utf-8") as f:
        json.dump(fl_report, f, indent=2)

    save_training_plot(history, centralized, ARTIFACTS_DIR / "fl_training_curves.png")
    print(f"\nAll Phase 2 artifacts saved successfully to: {ARTIFACTS_DIR}")


if __name__ == "__main__":
    main()