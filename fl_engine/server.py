import copy
import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, f1_score

from fl_engine.model import CropMLP


class FederatedServer:
    """Central coordinator that aggregates client model weights using FedAvg without seeing raw data."""

    def __init__(self, input_dim: int = 7, num_classes: int = 22):
        self.global_model = CropMLP(input_dim=input_dim, num_classes=num_classes)
        self.criterion = nn.CrossEntropyLoss()

    def get_global_weights(self) -> dict:
        return copy.deepcopy(self.global_model.state_dict())

    def aggregate_fedavg(self, client_updates: list[dict]) -> None:
        total_samples = sum(u["num_samples"] for u in client_updates)
        avg_state = copy.deepcopy(client_updates[0]["state_dict"])

        for key in avg_state.keys():
            avg_state[key] = sum(
                u["state_dict"][key].float() * (u["num_samples"] / total_samples)
                for u in client_updates
            )

        self.global_model.load_state_dict(avg_state)

    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> dict:
        self.global_model.eval()
        with torch.no_grad():
            x_tensor = torch.tensor(X_test, dtype=torch.float32)
            y_tensor = torch.tensor(y_test, dtype=torch.long)
            logits = self.global_model(x_tensor)
            loss = self.criterion(logits, y_tensor).item()
            preds = logits.argmax(dim=1).numpy()

        acc = accuracy_score(y_test, preds)
        f1 = f1_score(y_test, preds, average="macro")
        return {
            "accuracy": round(float(acc), 4),
            "macro_f1": round(float(f1), 4),
            "loss": round(float(loss), 4),
        }