import json
import pickle
import time
from pathlib import Path
from typing import Any

import numpy as np
import shap
import torch

from fl_engine.model import CropMLP, FEATURES

ROOT_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"

FEATURE_META = {
    "N": {"label": "Nitrogen (N)", "unit": "kg/ha"},
    "P": {"label": "Phosphorus (P)", "unit": "kg/ha"},
    "K": {"label": "Potassium (K)", "unit": "kg/ha"},
    "temperature": {"label": "Temperature", "unit": "°C"},
    "humidity": {"label": "Humidity", "unit": "%"},
    "ph": {"label": "Soil pH", "unit": "pH"},
    "rainfall": {"label": "Rainfall", "unit": "mm"},
}


class CropXAIExplainer:
    """Loads the Federated Global Model and produces SHAP-based farmer-friendly explanations with OOD guards."""

    def __init__(self, artifacts_dir: Path = ARTIFACTS_DIR):
        self.artifacts_dir = Path(artifacts_dir)

        with open(self.artifacts_dir / "scaler_and_labels.pkl", "rb") as f:
            bundle = pickle.load(f)

        self.scaler = bundle["scaler"]
        self.label_encoder = bundle["label_encoder"]
        self.features = bundle["features"]
        self.classes = self.label_encoder.classes_.tolist()

        bg_scaled = np.asarray(bundle["shap_background_scaled"], dtype=np.float32)
        num_classes = len(self.classes)
        if len(bg_scaled) >= num_classes * 5:
            centroids = np.vstack([
                bg_scaled[i * 5 : (i + 1) * 5].mean(axis=0) for i in range(num_classes)
            ])
        else:
            centroids = bg_scaled[: min(25, len(bg_scaled))]
        self.background_scaled = centroids.astype(np.float32)

        ckpt = torch.load(
            self.artifacts_dir / "global_crop_model.pt",
            map_location="cpu",
            weights_only=False,
        )
        self.model = CropMLP(
            input_dim=ckpt["input_dim"],
            num_classes=ckpt["num_classes"],
        )
        self.model.load_state_dict(ckpt["state_dict"])
        self.model.eval()

        with open(self.artifacts_dir / "crop_profiles.json", "r", encoding="utf-8") as f:
            self.crop_profiles = json.load(f)

        # Compute global dataset envelope across all 22 crops for Out-of-Distribution (OOD) detection
        self.global_bounds = {}
        for feat in self.features:
            mins = [self.crop_profiles[c][feat]["min"] for c in self.crop_profiles]
            maxs = [self.crop_profiles[c][feat]["max"] for c in self.crop_profiles]
            self.global_bounds[feat] = {"min": min(mins), "max": max(maxs)}

        self.explainer = shap.KernelExplainer(self._predict_proba_scaled, self.background_scaled)

    def _predict_proba_scaled(self, X_scaled: np.ndarray) -> np.ndarray:
        X_arr = np.asarray(X_scaled, dtype=np.float32)
        if X_arr.ndim == 1:
            X_arr = X_arr.reshape(1, -1)
        with torch.no_grad():
            logits = self.model(torch.tensor(X_arr, dtype=torch.float32))
            probs = torch.softmax(logits, dim=1).numpy()
        return probs

    @staticmethod
    def _extract_class_shap(shap_values: Any, class_idx: int) -> np.ndarray:
        if isinstance(shap_values, list):
            return np.asarray(shap_values[class_idx][0], dtype=float)
        arr = np.asarray(shap_values, dtype=float)
        if arr.ndim == 3:
            return arr[0, :, class_idx]
        if arr.ndim == 2:
            return arr[0]
        return arr.reshape(-1)

    @staticmethod
    def _classify_range(value: float, stats: dict) -> str:
        if stats["p25"] <= value <= stats["p75"]:
            return "optimal"
        if stats["min"] <= value <= stats["max"]:
            return "acceptable"
        return "low" if value < stats["min"] else "high"

    @staticmethod
    def _build_tip(feature: str, status: str, value: float, stats: dict) -> str | None:
        unit = FEATURE_META[feature]["unit"]
        target = f"{stats['p25']}–{stats['p75']} {unit}"
        if status == "low":
            advice_map = {
                "N": f"Nitrogen ({value} {unit}) is below the ideal band ({target}). Consider organic compost, vermicompost, or split urea application.",
                "P": f"Phosphorus ({value} {unit}) is low (ideal {target}). Apply rock phosphate or DAP during land preparation.",
                "K": f"Potassium ({value} {unit}) is low (ideal {target}). Supplement with Muriate of Potash (MOP) or wood ash.",
                "ph": f"Soil pH ({value}) is acidic (ideal {target}). Apply agricultural lime to neutralize soil acidity.",
                "rainfall": f"Rainfall ({value} mm) is below crop needs (ideal {target}). Plan supplemental drip or furrow irrigation.",
                "humidity": f"Humidity ({value}%) is low (ideal {target}). Use mulching to retain soil moisture.",
                "temperature": f"Temperature ({value}°C) is cooler than ideal ({target}). Consider delaying sowing slightly or using mulching.",
            }
            return advice_map.get(feature)
        if status == "high":
            advice_map = {
                "N": f"Nitrogen ({value} {unit}) is high (ideal {target}). Avoid excess nitrogen fertilizer to prevent leafy overgrowth.",
                "P": f"Phosphorus ({value} {unit}) is above ideal ({target}). Skip phosphate fertilizers this cycle.",
                "K": f"Potassium ({value} {unit}) is above ideal ({target}). Balance with organic matter and monitor salinity.",
                "ph": f"Soil pH ({value}) is alkaline (ideal {target}). Apply gypsum or organic compost to lower pH gradually.",
                "rainfall": f"Rainfall ({value} mm) is high (ideal {target}). Ensure good field drainage to prevent waterlogging.",
                "humidity": f"Humidity ({value}%) is high (ideal {target}). Maintain plant spacing and monitor for fungal diseases.",
                "temperature": f"Temperature ({value}°C) is warmer than ideal ({target}). Schedule irrigation during early morning or evening.",
            }
            return advice_map.get(feature)
        return None

    def predict_and_explain(self, raw_inputs: dict[str, float]) -> dict[str, Any]:
        t0 = time.perf_counter()

        raw_vec = np.array([[float(raw_inputs[f]) for f in self.features]], dtype=np.float32)
        scaled_vec = self.scaler.transform(raw_vec).astype(np.float32)

        probs = self._predict_proba_scaled(scaled_vec)[0]
        top_indices = np.argsort(probs)[::-1][:3]

        best_idx = int(top_indices[0])
        best_crop = self.classes[best_idx]
        best_conf = round(float(probs[best_idx]) * 100.0, 2)
        second_conf = round(float(probs[int(top_indices[1])]) * 100.0, 2)

        top_predictions = [
            {
                "crop": self.classes[int(idx)],
                "confidence": round(float(probs[int(idx)]) * 100.0, 2),
            }
            for idx in top_indices
        ]

        shap_raw = self.explainer.shap_values(scaled_vec, nsamples=128, silent=True)
        class_shap = self._extract_class_shap(shap_raw, best_idx)

        abs_sum = float(np.sum(np.abs(class_shap))) or 1.0
        profile = self.crop_profiles[best_crop]

        contributions = []
        actionable_tips = []
        ood_features = []
        crop_mismatch_count = 0

        for i, feat in enumerate(self.features):
            val = round(float(raw_inputs[feat]), 2)
            s_val = float(class_shap[i])
            impact_pct = round((abs(s_val) / abs_sum) * 100.0, 1)
            stats = profile[feat]
            status = self._classify_range(val, stats)

            gb = self.global_bounds[feat]
            if val < gb["min"] or val > gb["max"]:
                ood_features.append(feat)
            if status in ("low", "high"):
                crop_mismatch_count += 1

            contributions.append({
                "feature": feat,
                "label": FEATURE_META[feat]["label"],
                "unit": FEATURE_META[feat]["unit"],
                "value": val,
                "shap_value": round(s_val, 4),
                "impact_pct": impact_pct,
                "direction": "positive" if s_val >= 0 else "negative",
                "range_status": status,
                "ideal_range": {
                    "min": stats["min"],
                    "p25": stats["p25"],
                    "mean": stats["mean"],
                    "p75": stats["p75"],
                    "max": stats["max"],
                },
            })

            tip = self._build_tip(feat, status, val, stats)
            if tip:
                actionable_tips.append({
                    "feature": feat,
                    "status": status,
                    "tip": tip,
                })

        contributions.sort(key=lambda item: abs(item["shap_value"]), reverse=True)

        # Out-of-distribution (OOD) safety check: catches extreme/impossible soil conditions
        extreme_ph = raw_inputs["ph"] < 3.5 or raw_inputs["ph"] > 9.5
        extreme_temp = raw_inputs["temperature"] < 7.0 or raw_inputs["temperature"] > 44.5
        ood_warning = (len(ood_features) >= 2) or extreme_ph or extreme_temp or (crop_mismatch_count >= 4)

        # Ambiguity check: close boundary cases (e.g., Rice vs Jute)
        ambiguity_warning = (not ood_warning) and (best_conf < 85.0 or (best_conf - second_conf) < 35.0)

        positives = [c for c in contributions if c["direction"] == "positive"][:3]
        reasons = []
        for c in positives:
            ir = c["ideal_range"]
            reasons.append(
                f"{c['label']} ({c['value']} {c['unit']}) strongly supports {best_crop.title()} "
                f"(typical ideal: {ir['p25']}–{ir['p75']} {c['unit']}, +{c['impact_pct']}% influence)."
            )

        if not actionable_tips:
            actionable_tips.append({
                "feature": "all",
                "status": "optimal",
                "tip": f"All 7 soil and climate parameters fall comfortably inside the healthy growing window for {best_crop.title()}.",
            })

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        return {
            "recommended_crop": best_crop,
            "confidence": best_conf,
            "top_predictions": top_predictions,
            "inputs": {f: round(float(raw_inputs[f]), 2) for f in self.features},
            "feature_contributions": contributions,
            "key_reasons": reasons,
            "actionable_tips": actionable_tips,
            "ood_warning": ood_warning,
            "ood_features": ood_features,
            "ambiguity_warning": ambiguity_warning,
            "xai_method": "KernelSHAP (exact 7-feature coalition attribution)",
            "inference_ms": latency_ms,
        }