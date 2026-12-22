# AgriFed XAI — Federated Learning for Personalized Crop Recommendation

A privacy-first, multilingual, voice-assisted crop recommendation platform powered by **Federated Learning (FedAvg)** and **Explainable AI (KernelSHAP)**.

## Key Features
- **Privacy-Preserving Federated Learning (FedAvg):** Trains a 22-crop PyTorch MLP across 5 simulated regional Telangana Agri-Hubs (*Karimnagar, Warangal, Nizamabad, Khammam, Nalgonda*) using non-IID Dirichlet partitioning (`alpha = 1.5`). Raw soil records stay strictly on local regional nodes; only model weights are aggregated.
- **Explainable AI (KernelSHAP):** Computes exact 7-feature SHAP attributions (`N, P, K, temperature, humidity, pH, rainfall`) in ~50–65 ms per prediction, paired with ideal agronomic bands (25th–75th percentiles) and actionable field tips.
- **Safety & Privacy Guardrails:**
  - Out-of-Distribution (OOD) warning for extreme/unviable soil and climate inputs.
  - Ambiguous crop boundary notice when top-2 candidates are close.
  - Strict Privacy Mode toggle (skips storing raw soil parameters in central history).
  - Live FedAvg round simulator with Gaussian Differential Privacy (`sigma`) control and a 2% validation accuracy-drop guardrail.
- **Multilingual & Voice-Enabled UI:** Full **English, Telugu (తెలుగు), and Hindi (हिन्दी)** interface with spoken usage guide, 1-by-1 guided voice interview, per-field microphone capture, and spoken advice output via Web Speech API.

## Benchmark Results
| Model | Test Accuracy | Macro-F1 | Test Loss |
| :--- | :---: | :---: | :---: |
| **Federated Global Model (FedAvg, 20 Rounds, 5 Hubs)** | **98.86%** | **98.86%** | **0.0269** |
| Centralized Baseline | 95.45% | 95.03% | 0.2032 |

## Quick Start (Windows 11 / PowerShell)

1. **Create and activate virtual environment:**
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt

   Train the Federated Global Model (optional — artifacts already included):

PowerShell
python -m fl_engine.train_federated
Run the web application:

PowerShell
python -m backend.app
Open Crop Advisor at http://127.0.0.1:5000 and FL Privacy Dashboard at http://127.0.0.1:5000/dashboard.

Run automated edge-case verification:

PowerShell
python test_edge_cases.py


Switching from SQLite to MySQL (Optional)
SQLite (artifacts/crop_app.db) is enabled by default for zero-config local execution. To connect MySQL:

Create a database in MySQL:

SQL
CREATE DATABASE fl_crop_db;
Set DATABASE_URL in PowerShell before starting Flask:

PowerShell
$env:DATABASE_URL="mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/fl_crop_db"
python -m backend.app
Tables (recommendation_history and local_node_contributions) are created automatically on startup.