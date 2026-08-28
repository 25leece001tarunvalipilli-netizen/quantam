# ⚛️ Quantum Algorithm Simulator & AI Circuit Optimizer

An advanced, interactive web platform and full-stack runtime environment for **Quantum Computing**, **Quantum Machine Learning (QML)**, and **AI-Driven Quantum Circuit Optimization**, built with **Qiskit 1.4**, **Qiskit-Machine-Learning**, **FastAPI**, **Plotly.js**, and **CodeMirror**.

---

## 🌐 Localhost Access URL

> 🔗 **Application URL:** [http://127.0.0.1:8000](http://127.0.0.1:8000)  
> *(Alternative alias: [http://localhost:8000](http://localhost:8000))*

---

## 🌟 Key Modules & Features

### 1. 🤖 AI-Powered Quantum Circuit Optimizer
- **Automated Redundancy Detection**:
  - **Self-Inverse Gate Cancellation**: Automatically identifies and removes adjacent $U \cdot U^\dagger = I$ pairs ($H \cdot H$, $X \cdot X$, $Z \cdot Z$, and $CNOT_{ij} \cdot CNOT_{ij}$).
  - **Continuous Rotation Fusion**: Merges consecutive single-axis parameter rotations: $R_z(\theta_1) R_z(\theta_2) = R_z(\theta_1 + \theta_2)$ and cancels net zero-angle pairs.
  - **2-Qubit CX Depth Reduction & Commutative Transpilation**: Reduces multi-qubit entangling operations to minimize decoherence on NISQ processors.
- **Mathematical Equivalence & State Fidelity Verification**:
  - Computes exact statevector fidelity: $\mathcal{F}(\psi_{\text{orig}}, \psi_{\text{opt}}) = |\langle \psi_{\text{orig}} | \psi_{\text{opt}} \rangle|^2 = \mathbf{100.000\%}$.
- **Surrogate ML Noise / Hardware Error Predictor**:
  - Evaluates error mitigation and hardware fidelity gains on realistic superconducting quantum devices.
- **Side-by-Side Visual Comparison**:
  - High-definition schematic comparison of **Original Circuit** vs **AI-Optimized Circuit**.
  - Live KPI Badges: Gate Reduction ($-69.2\%$), Depth Reduction ($-61.5\%$), CX Reduction ($-50.0\%$), and Hardware Speedup ($2.6\text{x}$).
- **Custom OpenQASM 2.0 / 3.0 Support**:
  - Paste any custom OpenQASM circuit or choose from pre-loaded benchmark circuits.

---

### 2. 💻 Quantum IDE & Code Runner
- **Interactive Code Editor**: Syntax-highlighted editor with line numbers, code resetting, copying, and `Ctrl+Enter` shortcut.
- **8 Curated Quantum Templates**:
  - **Variational Quantum Classifier (VQC)**: Hybrid quantum-classical optimization with real-time loss tracking.
  - **Quantum Support Vector Classifier (QSVC)**: High-dimensional Hilbert space mapping via Quantum Fidelity Kernels.
  - **EstimatorQNN & SamplerQNN**: Parameterized quantum neural networks with parameter-shift gradients.
  - **Bell States & GHZ State**: Quantum superposition and multi-qubit entanglement.
  - **Grover's Search Algorithm**: Amplitude amplification achieving quadratic quantum speedup $O(\sqrt{N})$.
  - **Quantum Teleportation Protocol**: Alice-to-Bob state transfer with Bell measurements and conditional Pauli corrections.
  - **Quantum Autoencoder**: Latent state compression using SWAP test fidelity.
  - **QAOA Max-Cut**: Combinatorial graph partitioning.
- **Dynamic Plot Interception**: Automatically renders Matplotlib figures and charts directly in the web UI.

---

### 3. 🎛️ Visual No-Code QML Studio
- **Configurable Architectures**: Train **VQC** or **QSVC (Quantum Kernel)** models without writing code.
- **Quantum Feature Maps**: `ZZFeatureMap`, `ZFeatureMap`, `PauliFeatureMap` with customizable repetitions and entanglement.
- **Parameterized Ansätze**: `RealAmplitudes`, `EfficientSU2`, `TwoLocal`.
- **Quantum Optimizers**: `COBYLA`, `SPSA`, `ADAM`, `Nelder-Mead`.
- **Interactive Datasets**: Ad-Hoc Quantum Dataset, Two Moons, Concentric Circles, Gaussian Blobs, and Iris.
- **Real-Time Visualizations**: Live loss convergence curves, test accuracy telemetry, and 2D decision boundary maps.

---

### 4. ⚛️ Circuit & 3D Bloch Lab
- **Circuit Schematic Visualizer**: Rendered using Qiskit's Matplotlib drawer.
- **Measurement Probability Histograms**: Interactive bar charts powered by Chart.js.
- **3D Bloch Sphere Visualizer**: Real-time 3D Bloch sphere projections $(\langle X \rangle, \langle Y \rangle, \langle Z \rangle)$ for individual qubits powered by Plotly.js.

---

## 🚀 How to Run the Platform

### Method 1: Double-Click Launcher (Windows)
Double-click the launcher script in your project folder:
```bat
start_server.bat
```
*This starts the local FastAPI server and automatically opens [http://127.0.0.1:8000](http://127.0.0.1:8000) in your default web browser.*

### Method 2: PowerShell Launcher
```powershell
.\start_server.ps1
```

### Method 3: Manual Terminal Command
```powershell
# 1. Activate the Python 3.11 virtual environment
.\.venv\Scripts\activate

# 2. Start the Uvicorn server
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
```

---

## 📁 Project Architecture & File Locations

```
learnathon quantom/
├── backend/
│   ├── app.py                # FastAPI server & REST API endpoints
│   ├── circuit_optimizer.py  # AI Quantum Circuit Optimizer engine & ML noise model
│   ├── benchmark_suite.py    # Standard and synthetic benchmark circuits
│   ├── quantum_engine.py     # Execution sandbox, visual QML pipeline & circuit analyzer
│   └── examples.py           # Library of curated quantum and QML templates
├── frontend/
│   ├── index.html            # Main single-page web interface
│   ├── css/
│   │   └── style.css         # Modern cyber-quantum dark styling
│   └── js/
│       └── app.js            # Client controller (CodeMirror, Chart.js, Plotly 3D)
├── requirements.txt          # Pinned dependencies (Qiskit 1.4, Qiskit-ML, FastAPI, etc.)
├── setup_env.bat             # Batch environment installer
├── setup_env.ps1             # PowerShell environment installer
├── start_server.bat          # 1-Click Batch server & browser launcher
├── start_server.ps1          # 1-Click PowerShell launcher
├── run_example.py            # Standalone VQC verification script
└── README.md                 # Complete project documentation
```

---

## 🔬 Benchmark Optimization Verification Results

| Benchmark Circuit | Original Gates | Optimized Gates | Gate Reduction | Depth Reduction | CX Reduction | State Fidelity | Hardware Gain |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Synthetic Deep Stress Test** | 26 | 8 | **-69.2%** | **-61.5%** | **-50.0%** | **100.000%** | **+4.31% (2.6x Speedup)** |
| **VQC Redundant Ansatz** | 23 | 13 | **-43.5%** | **-38.5%** | **-33.3%** | **100.000%** | **+2.90% (1.6x Speedup)** |
| **QFT (4 Qubits)** | 12 | 10 | **-16.7%** | **-14.3%** | **0.0%** | **100.000%** | **+1.10% (1.2x Speedup)** |
| **Custom OpenQASM (Self-Inverse)** | 6 | 0 | **-100.0%** | **-100.0%** | **-100.0%** | **100.000%** | **100% Identity Preserved** |
