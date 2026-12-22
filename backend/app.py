import csv
import json
import math
import os
import threading
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from flask import Flask, jsonify, render_template, request, send_file
from sklearn.model_selection import train_test_split

from backend.database import LocalNodeContribution, RecommendationHistory, db
from backend.translations import (
    CROP_NAMES,
    FEATURE_LABELS,
    NODE_NAMES,
    SAMPLE_PRESETS,
    UI_STRINGS,
    VOICE_PROMPTS,
    localize_prediction,
    normalize_lang,
)
from fl_engine.client import FarmClient
from fl_engine.model import FEATURES
from fl_engine.server import FederatedServer
from fl_engine.train_federated import DATA_PATH, REGIONAL_NODES, SEED
from fl_engine.xai_explainer import CropXAIExplainer

ROOT_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
PARTITIONS_DIR = ROOT_DIR / "data" / "partitions"

INPUT_BOUNDS = {
    "N": (0.0, 200.0),
    "P": (0.0, 200.0),
    "K": (0.0, 250.0),
    "temperature": (0.0, 55.0),
    "humidity": (0.0, 100.0),
    "ph": (0.0, 14.0),
    "rainfall": (0.0, 500.0),
}

NODE_MAP = dict(REGIONAL_NODES)
model_lock = threading.Lock()

app = Flask(
    __name__,
    template_folder=str(ROOT_DIR / "frontend" / "templates"),
    static_folder=str(ROOT_DIR / "frontend" / "static"),
)

default_db_uri = f"sqlite:///{(ARTIFACTS_DIR / 'crop_app.db').as_posix()}"
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", default_db_uri)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
with app.app_context():
    db.create_all()

explainer = CropXAIExplainer(ARTIFACTS_DIR)


def _validate_inputs(payload: object) -> tuple[dict[str, float] | None, str | None]:
    if not isinstance(payload, dict):
        return None, "Request body must be a JSON object."

    parsed = {}
    for feat in FEATURES:
        if feat not in payload or payload[feat] in (None, ""):
            return None, f"Missing required parameter: {feat}"
        try:
            val = float(payload[feat])
        except (TypeError, ValueError):
            return None, f"Parameter '{feat}' must be a valid number."
        if not math.isfinite(val):
            return None, f"Parameter '{feat}' must be a finite number."
        lo, hi = INPUT_BOUNDS[feat]
        if not (lo <= val <= hi):
            return None, f"Parameter '{feat}' ({val}) must be between {lo} and {hi}."
        parsed[feat] = val
    return parsed, None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/health", methods=["GET"])
def api_health():
    db_uri = app.config["SQLALCHEMY_DATABASE_URI"]
    db_backend = "mysql" if db_uri.startswith("mysql") else "sqlite"
    return jsonify({
        "status": "ok",
        "model_loaded": True,
        "num_crops": len(explainer.classes),
        "database_backend": db_backend,
        "supported_languages": ["en", "te", "hi"],
    })


@app.route("/api/translations/<lang>", methods=["GET"])
def api_translations(lang: str):
    code = normalize_lang(lang)
    presets = [
        {"id": p["id"], "name": p["name"][code], "values": p["values"]}
        for p in SAMPLE_PRESETS
    ]
    return jsonify({
        "language": code,
        "ui": UI_STRINGS[code],
        "voice_prompts": VOICE_PROMPTS[code],
        "features": {k: v[code] for k, v in FEATURE_LABELS.items()},
        "crops": {k: v[code] for k, v in CROP_NAMES.items()},
        "nodes": {k: v[code] for k, v in NODE_NAMES.items()},
        "presets": presets,
        "regional_nodes": [
            {"client_id": cid, "region_name": NODE_NAMES[cid][code], "english_name": name}
            for cid, name in REGIONAL_NODES
        ],
    })


@app.route("/api/predict", methods=["POST"])
def api_predict():
    payload = request.get_json(silent=True)
    parsed, err = _validate_inputs(payload)
    if err:
        return jsonify({"error": err}), 400

    lang = normalize_lang(payload.get("language", "en"))
    region_node = str(payload.get("region_node", "Karimnagar Agri-Hub"))[:64]
    save_history = bool(payload.get("save_history", True))
    privacy_mode = bool(payload.get("privacy_mode", False))

    with model_lock:
        raw_result = explainer.predict_and_explain(parsed)

    localized = localize_prediction(raw_result, lang)

    if save_history and not privacy_mode:
        record = RecommendationHistory(
            region_node=region_node,
            language=lang,
            n_val=parsed["N"],
            p_val=parsed["P"],
            k_val=parsed["K"],
            temperature=parsed["temperature"],
            humidity=parsed["humidity"],
            ph=parsed["ph"],
            rainfall=parsed["rainfall"],
            recommended_crop=raw_result["recommended_crop"],
            confidence=raw_result["confidence"],
            top_predictions_json=json.dumps(localized["top_predictions"]),
        )
        db.session.add(record)
        db.session.commit()
        localized["record_id"] = record.id
        localized["stored_in_history"] = True
    else:
        localized["record_id"] = None
        localized["stored_in_history"] = False

    localized["privacy_mode"] = privacy_mode
    localized["region_node"] = region_node
    return jsonify(localized)


@app.route("/api/history", methods=["GET"])
def api_history():
    raw_limit = request.args.get("limit", "20")
    try:
        limit = int(raw_limit)
    except (TypeError, ValueError):
        limit = 20
    limit = max(1, min(limit, 100))

    rows = (
        RecommendationHistory.query.order_by(RecommendationHistory.id.desc())
        .limit(limit)
        .all()
    )
    return jsonify({"count": len(rows), "limit_applied": limit, "items": [r.to_dict() for r in rows]})


@app.route("/api/fl-metrics", methods=["GET"])
def api_fl_metrics():
    metrics_path = ARTIFACTS_DIR / "fl_metrics.json"
    with model_lock:
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

        for client_info in metrics.get("clients", []):
            node_csv = PARTITIONS_DIR / f"{client_info['client_id']}.csv"
            if node_csv.exists():
                df_node = pd.read_csv(node_csv)
                client_info["num_samples"] = int(len(df_node))
                client_info["unique_crops"] = int(df_node["label"].nunique())

    recent_contribs = (
        LocalNodeContribution.query.order_by(LocalNodeContribution.id.desc())
        .limit(10)
        .all()
    )
    metrics["local_contributions_count"] = LocalNodeContribution.query.count()
    metrics["recent_local_contributions"] = [c.to_dict() for c in recent_contribs]
    metrics["total_predictions_served"] = RecommendationHistory.query.count()
    return jsonify(metrics)


@app.route("/api/fl-plot", methods=["GET"])
def api_fl_plot():
    plot_path = ARTIFACTS_DIR / "fl_training_curves.png"
    if not plot_path.exists():
        return jsonify({"error": "Training curve plot not found."}), 404
    return send_file(plot_path, mimetype="image/png")


@app.route("/api/contribute", methods=["POST"])
def api_contribute():
    payload = request.get_json(silent=True)
    parsed, err = _validate_inputs(payload)
    if err:
        return jsonify({"error": err}), 400

    client_id = str(payload.get("client_id", "node_1"))
    if client_id not in NODE_MAP:
        return jsonify({"error": f"Invalid regional node '{client_id}'."}), 400

    crop_label = str(payload.get("label", "")).strip().lower()
    if crop_label not in explainer.classes:
        return jsonify({"error": f"Unknown crop label '{crop_label}'."}), 400

    node_csv = PARTITIONS_DIR / f"{client_id}.csv"
    with model_lock:
        with open(node_csv, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                parsed["N"],
                parsed["P"],
                parsed["K"],
                parsed["temperature"],
                parsed["humidity"],
                parsed["ph"],
                parsed["rainfall"],
                crop_label,
            ])
        updated_count = len(pd.read_csv(node_csv))

    audit = LocalNodeContribution(
        client_id=client_id,
        region_name=NODE_MAP[client_id],
        crop_label=crop_label,
        stored_locally_only=True,
    )
    db.session.add(audit)
    db.session.commit()

    return jsonify({
        "status": "saved_locally",
        "client_id": client_id,
        "region_name": NODE_MAP[client_id],
        "crop_label": crop_label,
        "updated_local_samples": updated_count,
        "message": f"Sample saved privately inside {NODE_MAP[client_id]} ({node_csv.name}). Raw values were NOT uploaded to the central server.",
    })


@app.route("/api/simulate-fl-round", methods=["POST"])
def api_simulate_fl_round():
    payload = request.get_json(silent=True)
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    try:
        dp_noise_std = float(payload.get("dp_noise_std", 0.0))
        if not math.isfinite(dp_noise_std):
            dp_noise_std = 0.0
    except (TypeError, ValueError):
        dp_noise_std = 0.0
    dp_noise_std = max(0.0, min(dp_noise_std, 0.05))

    with model_lock:
        df_all = pd.read_csv(DATA_PATH)
        X_raw_all = df_all[FEATURES].values.astype(np.float32)
        y_all = explainer.label_encoder.transform(df_all["label"].values)
        _, X_test_raw, _, y_test = train_test_split(
            X_raw_all, y_all, test_size=0.2, random_state=SEED, stratify=y_all
        )
        X_test = explainer.scaler.transform(X_test_raw).astype(np.float32)

        metrics_path = ARTIFACTS_DIR / "fl_metrics.json"
        with open(metrics_path, "r", encoding="utf-8") as f:
            report = json.load(f)

        prev_acc = float(report["final_federated"]["test_accuracy"])

        server = FederatedServer(input_dim=len(FEATURES), num_classes=len(explainer.classes))
        server.global_model.load_state_dict(explainer.model.state_dict())

        global_weights = server.get_global_weights()
        client_updates = []

        for cid, region_name in REGIONAL_NODES:
            df_node = pd.read_csv(PARTITIONS_DIR / f"{cid}.csv")
            X_loc = explainer.scaler.transform(df_node[FEATURES].values.astype(np.float32)).astype(np.float32)
            y_loc = explainer.label_encoder.transform(df_node["label"].values)
            client = FarmClient(cid, region_name, X_loc, y_loc, num_classes=len(explainer.classes))
            client_updates.append(
                client.local_train(
                    global_weights,
                    epochs=3,
                    lr=0.002,
                    batch_size=32,
                    dp_noise_std=dp_noise_std,
                )
            )

        server.aggregate_fedavg(client_updates)
        new_metrics = server.evaluate(X_test, y_test)

        # Validation guardrail against poisoned/noisy updates (>2% accuracy drop)
        if new_metrics["accuracy"] < (prev_acc - 0.02):
            return jsonify({
                "status": "rejected_by_guardrail",
                "previous_accuracy": prev_acc,
                "candidate_accuracy": new_metrics["accuracy"],
                "dp_noise_std": dp_noise_std,
                "message": (
                    f"Update rejected by validation guardrail: accuracy dropped from "
                    f"{prev_acc*100:.2f}% to {new_metrics['accuracy']*100:.2f}%. Previous global model preserved."
                ),
            }), 200

        torch.save(
            {
                "state_dict": server.global_model.state_dict(),
                "input_dim": len(FEATURES),
                "num_classes": len(explainer.classes),
                "features": FEATURES,
                "classes": explainer.classes,
            },
            ARTIFACTS_DIR / "global_crop_model.pt",
        )

        next_round = report["rounds_history"][-1]["round"] + 1
        avg_client_loss = round(float(np.mean([u["local_loss"] for u in client_updates])), 4)
        round_entry = {
            "round": next_round,
            "test_accuracy": new_metrics["accuracy"],
            "test_macro_f1": new_metrics["macro_f1"],
            "test_loss": new_metrics["loss"],
            "avg_client_loss": avg_client_loss,
            "dp_noise_std": dp_noise_std,
        }
        report["rounds_history"].append(round_entry)
        report["num_rounds"] = next_round
        report["dp_noise_std"] = dp_noise_std
        report["final_federated"] = round_entry

        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        explainer.model.load_state_dict(server.global_model.state_dict())
        explainer.model.eval()

    return jsonify({
        "status": "round_completed",
        "round": next_round,
        "dp_noise_std": dp_noise_std,
        "metrics": round_entry,
        "clients_participated": len(client_updates),
    })


if __name__ == "__main__":
    print("Starting AgriFed XAI Flask server at http://127.0.0.1:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)