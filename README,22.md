# ⚛️ Quantum ML Studio & AI Circuit Optimizer

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Qiskit 1.x](https://img.shields.io/badge/Qiskit-1.x-6929C4?logo=qiskit&logoColor=white)](https://qiskit.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An advanced, interactive web application and complete runtime environment for **Quantum Computing**, **Quantum Machine Learning (QML)**, and **AI-Driven Quantum Circuit Optimization**, powered by **Qiskit 1.x**, **Qiskit Machine Learning**, **Qiskit Aer**, and **FastAPI**.

---

## 🌐 Quick Launch

Open your browser at: **[http://127.0.0.1:8000](http://127.0.0.1:8000/)**

---

## 🌟 Key Features & Modules

### 1. ⚡ AI Quantum Circuit Optimizer
- **Multi-Level Transpilation Pipeline:**
  - **Level 1 (Basic):** Direct inverse gate cancellation ($H \cdot H = I$, $X \cdot X = I$, $CX \cdot CX = I$).
  - **Level 2 (Commutative):** Commutative cancellation, single-qubit rotation consolidation, and Clifford simplification.
  - **Level 3 (Deep AI Synthesis):** Consolidate unitary blocks, optimize 1-qubit decompositions, and deep CNOT depth reduction.
- **Circuit Telemetry & KPIs:** Live before/after comparisons of:
  - Total Gate Count reduction
  - Circuit Depth reduction
  - 2-Qubit Entangling Gate (CNOT/CZ) count
  - Quantum State Fidelity ($\mathcal{F} = |\langle\psi_{\text{orig}}|\psi_{\text{opt}}\rangle|^2$) verification
  - Estimated decoherence / noise reduction metric
- **Benchmark Suite & Custom OpenQASM:**
  - Standard benchmarks: 4-Qubit QFT, 3-Qubit Grover's Search, 4-Qubit QAOA Max-Cut, Redundant VQC Ansatz, Teleportation Protocol, and Synthetic Deep Circuit Stress Test.
  - Custom OpenQASM 2.0 / 3.0 input parser and optimizer.
- **Visual Circuit Comparison:** Side-by-side high-resolution circuit diagrams rendered directly via Matplotlib.

---

### 2. 💻 Quantum Web IDE & Sandbox Runner
- **Interactive Code Editor:** Syntax-highlighted CodeMirror editor with line numbers, bracket matching, auto-indent, and `Ctrl+Enter` execution shortcut.
- **10+ Pre-built Quantum & QML Templates:**
  - **Variational Quantum Classifier (VQC):** Hybrid quantum-classical optimization with real-time loss tracking.
  - **Quantum Support Vector Classifier (QSVC):** Quantum Fidelity Kernel mapping with SVM in Hilbert space.
  - **EstimatorQNN & SamplerQNN:** Parameterized quantum neural networks with parameter-shift gradients.
  - **Bell States & GHZ State:** Quantum superposition and entanglement analysis.
  - **Grover's Search Algorithm:** Amplitude amplification achieving quadratic quantum speedup $\mathcal{O}(\sqrt{N})$.
  - **Quantum Teleportation Protocol:** Alice-to-Bob state transmission via Bell measurement and conditional Pauli corrections.
  - **Quantum Autoencoder:** Latent quantum state compression using SWAP test fidelity.
  - **QAOA:** Combinatorial graph Max-Cut optimization.
- **Real-Time Output Console:** Captures standard output, execution timers, and error diagnostics.
- **Visual Plot Gallery:** Automatically intercepts Matplotlib / Seaborn figures and displays high-definition charts.

---

### 3. 🎛️ Visual No-Code QML Studio
- **Configurable Architectures:** Train **VQC** or **QSVC (Quantum Kernel)** models without writing code.
- **Quantum Feature Maps:** `ZZFeatureMap`, `ZFeatureMap`, `PauliFeatureMap` with customizable repetitions and entanglement topologies (`linear`, `full`, `circular`).
- **Parameterized Ansätze:** `RealAmplitudes`, `EfficientSU2`, `TwoLocal`.
- **Quantum Optimizers:** `COBYLA`, `SPSA`, `ADAM`, `Nelder-Mead`.
- **Interactive Datasets:** Ad-Hoc Quantum Dataset, Two Moons, Concentric Circles, Gaussian Blobs, and Iris.
- **Real-time Live Telemetry:** Loss curves, training/testing accuracy, 2D decision boundary visualization, and quantum kernel Gram matrix heatmaps.

---

### 4. ⚛️ Quantum Circuit & 3D Bloch Lab
- **Circuit Visualizer:** High-definition circuit diagrams rendered via Qiskit Matplotlib drawer.
- **State Measurement Probabilities:** Interactive bar charts showing basis state probabilities.
- **3D Bloch Sphere Visualizer:** Real-time 3D Bloch sphere projections $(x, y, z)$ for individual qubits rendered with Plotly.

---

### 5. 📖 Quantum Knowledge Base
- In-depth theoretical summaries and KaTeX math formulas for quantum feature encoding, variational circuits, quantum kernels, optimization techniques, and quantum error mitigation.

---

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.10 or 3.11** installed on your system.

### Option 1: One-Click Launch (Windows)
Double-click:
```bat
start_server.bat
```
*This will automatically verify the environment, launch the backend server, and open `http://127.0.0.1:8000` in your web browser.*

---

### Option 2: PowerShell Launch
```powershell
.\start_server.ps1
```

---

### Option 3: Manual Startup

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Start the FastAPI application:**
   ```powershell
   python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
   ```

4. **Open in browser:**
   Navigate to [http://127.0.0.1:8000](http://127.0.0.1:8000).

---

## 📁 Project Architecture

```
learnathon quantom/
├── backend/
│   ├── app.py                   # FastAPI server & REST API routes
│   ├── circuit_optimizer.py     # AI Circuit Optimizer, DAG analyzer & fidelity engine
│   ├── benchmark_suite.py       # Quantum benchmark catalog & synthetic stress tests
│   ├── quantum_engine.py        # Sandbox code runner, visual QML trainer & circuit analyzer
│   └── examples.py              # Library of 10+ curated quantum & QML templates
├── frontend/
│   ├── index.html               # Modern single-page web UI (Glassmorphic dark theme)
│   ├── css/
│   │   └── style.css            # Cyber-quantum styling & layout
│   └── js/
│       └── app.js               # Frontend logic, CodeMirror, Chart.js & Plotly 3D
├── requirements.txt             # Python dependencies
├── setup_env.bat                # Batch environment installer
├── setup_env.ps1                # PowerShell environment installer
├── start_server.bat             # Batch one-click launcher
├── start_server.ps1             # PowerShell launcher
└── README.md                    # Project documentation
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | System health check & installed Qiskit library versions |
| `GET` | `/api/examples` | List all curated quantum code examples & templates |
| `GET` | `/api/examples/{id}` | Retrieve code and metadata for a specific template |
| `POST` | `/api/run-code` | Execute Python/Qiskit code and capture plots/output |
| `POST` | `/api/qml/train` | Train visual low-code/no-code QML models (VQC/QSVC) |
| `POST` | `/api/circuit/analyze` | Simulate quantum circuit (probabilities, statevector, Bloch) |
| `GET` | `/api/optimizer/benchmarks` | Catalog of quantum benchmark circuits |
| `GET` | `/api/optimizer/benchmarks/{id}` | Retrieve OpenQASM and telemetry for a benchmark |
| `POST` | `/api/optimizer/optimize` | Run multi-pass AI circuit optimization & fidelity check |

---

## 🛠️ Tech Stack

- **Quantum Computing:** Qiskit 1.x LTS, Qiskit Machine Learning, Qiskit Aer, Qiskit Algorithms
- **Backend Framework:** FastAPI, Uvicorn, Pydantic, Python 3.10+
- **Machine Learning & Math:** Scikit-Learn, NumPy, SciPy, Matplotlib, Pandas
- **Frontend & Visualization:** HTML5 / CSS3 Glassmorphism, JavaScript (ES6+), CodeMirror, Chart.js, Plotly.js, Lucide Icons

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
