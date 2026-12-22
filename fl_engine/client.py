import copy
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from fl_engine.model import CropMLP


class FarmClient:
    """Represents a regional farming cooperative whose raw soil data never leaves the local node."""

    def __init__(
        self,
        client_id: str,
        region_name: str,
        X_local: np.ndarray,
        y_local: np.ndarray,
        num_classes: int,
    ):
        self.client_id = client_id
        self.region_name = region_name
        self.num_samples = len(y_local)
        self.unique_crops = int(len(np.unique(y_local)))
        self.num_classes = num_classes
        self.input_dim = X_local.shape[1]

        self._dataset = TensorDataset(
            torch.tensor(X_local, dtype=torch.float32),
            torch.tensor(y_local, dtype=torch.long),
        )

    def local_train(
        self,
        global_state_dict: dict,
        epochs: int = 5,
        lr: float = 0.005,
        batch_size: int = 32,
        dp_noise_std: float = 0.0,
    ) -> dict:
        """Trains locally on private data and returns ONLY updated model weights + summary stats."""
        local_model = CropMLP(input_dim=self.input_dim, num_classes=self.num_classes)
        local_model.load_state_dict(copy.deepcopy(global_state_dict))
        local_model.train()

        optimizer = torch.optim.Adam(local_model.parameters(), lr=lr, weight_decay=1e-4)
        criterion = nn.CrossEntropyLoss()
        loader = DataLoader(self._dataset, batch_size=batch_size, shuffle=True)

        final_loss = 0.0
        correct = 0
        total = 0

        for ep in range(epochs):
            epoch_loss = 0.0
            correct = 0
            total = 0
            for bx, by in loader:
                optimizer.zero_grad()
                logits = local_model(bx)
                loss = criterion(logits, by)
                loss.backward()
                optimizer.step()

                epoch_loss += loss.item() * len(by)
                correct += (logits.argmax(dim=1) == by).sum().item()
                total += len(by)
            final_loss = epoch_loss / total

        state = copy.deepcopy(local_model.state_dict())

        # Optional lightweight Gaussian Differential Privacy noise on outgoing weight updates
        if dp_noise_std > 0.0:
            for key in state:
                state[key] = state[key] + torch.normal(
                    mean=0.0, std=dp_noise_std, size=state[key].shape
                )

        return {
            "client_id": self.client_id,
            "region_name": self.region_name,
            "state_dict": state,
            "num_samples": self.num_samples,
            "local_loss": round(final_loss, 4),
            "local_accuracy": round(correct / total, 4),
        }