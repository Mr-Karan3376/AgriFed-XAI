import json
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class RecommendationHistory(db.Model):
    """Stores crop recommendation history for farmer review and analytics."""

    __tablename__ = "recommendation_history"

    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    region_node = db.Column(db.String(64), default="Karimnagar Agri-Hub", nullable=False)
    language = db.Column(db.String(8), default="en", nullable=False)

    n_val = db.Column(db.Float, nullable=False)
    p_val = db.Column(db.Float, nullable=False)
    k_val = db.Column(db.Float, nullable=False)
    temperature = db.Column(db.Float, nullable=False)
    humidity = db.Column(db.Float, nullable=False)
    ph = db.Column(db.Float, nullable=False)
    rainfall = db.Column(db.Float, nullable=False)

    recommended_crop = db.Column(db.String(64), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    top_predictions_json = db.Column(db.Text, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "region_node": self.region_node,
            "language": self.language,
            "inputs": {
                "N": self.n_val,
                "P": self.p_val,
                "K": self.k_val,
                "temperature": self.temperature,
                "humidity": self.humidity,
                "ph": self.ph,
                "rainfall": self.rainfall,
            },
            "recommended_crop": self.recommended_crop,
            "confidence": self.confidence,
            "top_predictions": json.loads(self.top_predictions_json),
        }


class LocalNodeContribution(db.Model):
    """Audit log showing local farm records were kept on regional nodes (zero raw features stored centrally)."""

    __tablename__ = "local_node_contributions"

    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    client_id = db.Column(db.String(32), nullable=False)
    region_name = db.Column(db.String(64), nullable=False)
    crop_label = db.Column(db.String(64), nullable=False)
    stored_locally_only = db.Column(db.Boolean, default=True, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "client_id": self.client_id,
            "region_name": self.region_name,
            "crop_label": self.crop_label,
            "stored_locally_only": self.stored_locally_only,
        }