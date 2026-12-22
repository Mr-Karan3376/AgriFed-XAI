import torch
import torch.nn as nn

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


class CropMLP(nn.Module):
    """Tabular neural network designed for Federated Learning (LayerNorm avoids BatchNorm client drift)."""

    def __init__(self, input_dim: int = 7, num_classes: int = 22):
        super().__init__()
        self.input_dim = input_dim
        self.num_classes = num_classes
        self.net = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.LayerNorm(128),
            nn.ReLU(),
            nn.Dropout(0.15),
            nn.Linear(128, 64),
            nn.LayerNorm(64),
            nn.ReLU(),
            nn.Dropout(0.10),
            nn.Linear(64, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)