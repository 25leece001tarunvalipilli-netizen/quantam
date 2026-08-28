"""
Quantum Machine Learning & Quantum Execution Engine
Handles code running, plot capturing, visual QML pipeline, and circuit analysis.
"""

import sys
import os
import io
import time
import base64
import traceback
import tempfile
import subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for server
import matplotlib.pyplot as plt

# Core QML imports
from qiskit import QuantumCircuit
from qiskit.circuit.library import ZZFeatureMap, ZFeatureMap, PauliFeatureMap, RealAmplitudes, TwoLocal, EfficientSU2
from qiskit.quantum_info import Statevector
from sklearn.datasets import make_moons, make_circles, make_blobs, load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import SVC

class QuantumExecutionEngine:
    """Executes arbitrary Python/Qiskit code with plot & output interception."""

    def __init__(self, python_executable: str = sys.executable):
        self.python_executable = python_executable

    def run_code(self, code: str, timeout: int = 45) -> dict:
        """
        Runs Python code in a standalone subprocess using the Python environment,
        captures stdout/stderr, execution time, and any generated matplotlib figures.
        """
        start_time = time.time()
        
        # Injection wrapper to intercept and save figures automatically
        wrapper_code = f"""
import sys
import io
import os
import base64

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

__captured_figures__ = []

_orig_show = plt.show
def _custom_show(*args, **kwargs):
    for fignum in plt.get_fignums():
        fig = plt.figure(fignum)
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=120, facecolor='#131722', edgecolor='none')
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        __captured_figures__.append(img_b64)
    plt.close('all')

plt.show = _custom_show

# User Code Execution
try:
{self._indent_code(code, 4)}
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)

# If user forgot plt.show() but created figures
if plt.get_fignums():
    _custom_show()

# Output captured figures in a delimiter
print("\\n---QUANTUM_STUDIO_FIGURES_START---")
for fig_b64 in __captured_figures__:
    print(fig_b64)
print("---QUANTUM_STUDIO_FIGURES_END---")
"""

        # Write to temporary file
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as temp_file:
            temp_file.write(wrapper_code)
            temp_file_path = temp_file.name

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        try:
            process = subprocess.run(
                [self.python_executable, temp_file_path],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                cwd=os.getcwd(),
                env=env
            )
            elapsed_time = round((time.time() - start_time) * 1000, 2)
            stdout = process.stdout
            stderr = process.stderr
            returncode = process.returncode

            # Extract base64 figures
            figures = []
            cleaned_stdout = stdout
            if "---QUANTUM_STUDIO_FIGURES_START---" in stdout:
                parts = stdout.split("---QUANTUM_STUDIO_FIGURES_START---")
                cleaned_stdout = parts[0]
                if "---QUANTUM_STUDIO_FIGURES_END---" in parts[1]:
                    figs_raw = parts[1].split("---QUANTUM_STUDIO_FIGURES_END---")[0].strip()
                    if figs_raw:
                        figures = [f.strip() for f in figs_raw.splitlines() if f.strip()]

            return {
                "success": (returncode == 0),
                "stdout": cleaned_stdout.strip(),
                "stderr": stderr.strip(),
                "figures": figures,
                "execution_time_ms": elapsed_time,
                "exit_code": returncode
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Execution timed out after {timeout} seconds. Consider decreasing circuit depth or iterations.",
                "figures": [],
                "execution_time_ms": timeout * 1000,
                "exit_code": -1
            }
        except Exception as ex:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"System error executing code: {str(ex)}\\n{traceback.format_exc()}",
                "figures": [],
                "execution_time_ms": round((time.time() - start_time) * 1000, 2),
                "exit_code": -1
            }
        finally:
            if os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except Exception:
                    pass

    @staticmethod
    def _indent_code(code: str, spaces: int = 4) -> str:
        indent = " " * spaces
        return "\n".join(indent + line if line.strip() else line for line in code.splitlines())


class VisualQMLExperimenter:
    """Manages visual low-code/no-code QML training and evaluation."""

    @staticmethod
    def generate_dataset(dataset_type: str, n_samples: int = 60, noise: float = 0.1, random_state: int = 42):
        """Generates 2D synthetic or real datasets scaled to [-pi, pi] or [0, 2*pi]."""
        if dataset_type == "moons":
            X, y = make_moons(n_samples=n_samples, noise=noise, random_state=random_state)
        elif dataset_type == "circles":
            X, y = make_circles(n_samples=n_samples, noise=noise, factor=0.5, random_state=random_state)
        elif dataset_type == "blobs":
            X, y = make_blobs(n_samples=n_samples, centers=2, random_state=random_state, cluster_std=1.2)
        elif dataset_type == "iris":
            iris = load_iris()
            # Select 2 classes (Setosa vs Versicolor) and 2 features
            mask = iris.target < 2
            X = iris.data[mask, :2]
            y = iris.target[mask]
        elif dataset_type == "adhoc":
            from qiskit_machine_learning.datasets import ad_hoc_data
            train_features, train_labels, test_features, test_labels = ad_hoc_data(
                training_size=n_samples // 4,
                test_size=n_samples // 8,
                n=2,
                gap=0.3
            )
            y_train = np.argmax(train_labels, axis=1) if train_labels.ndim > 1 else train_labels
            y_test = np.argmax(test_labels, axis=1) if test_labels.ndim > 1 else test_labels
            return train_features, test_features, y_train, y_test
        else:
            X, y = make_moons(n_samples=n_samples, noise=noise, random_state=random_state)

        # Scale features into [0, 2*pi]
        scaler = MinMaxScaler(feature_range=(0, 2 * np.pi))
        X_scaled = scaler.fit_transform(X)

        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.3, random_state=random_state, stratify=y
        )
        return X_train, X_test, y_train, y_test

    @classmethod
    def train_vqc_model(cls, config: dict) -> dict:
        """Trains a Variational Quantum Classifier (VQC) with specified visual parameters."""
        start_time = time.time()
        
        # Extract params
        dataset_name = config.get("dataset", "adhoc")
        feature_map_type = config.get("feature_map", "ZZFeatureMap")
        fm_reps = int(config.get("feature_map_reps", 2))
        fm_entanglement = config.get("feature_map_entanglement", "linear")
        ansatz_type = config.get("ansatz", "RealAmplitudes")
        ansatz_reps = int(config.get("ansatz_reps", 2))
        ansatz_entanglement = config.get("ansatz_entanglement", "linear")
        optimizer_name = config.get("optimizer", "COBYLA")
        maxiter = int(config.get("maxiter", 40))
        n_samples = int(config.get("n_samples", 40))

        # Dataset
        X_train, X_test, y_train, y_test = cls.generate_dataset(dataset_name, n_samples=n_samples)
        num_qubits = X_train.shape[1]

        # Feature Map
        if feature_map_type == "ZZFeatureMap":
            feature_map = ZZFeatureMap(num_qubits, reps=fm_reps, entanglement=fm_entanglement)
        elif feature_map_type == "ZFeatureMap":
            feature_map = ZFeatureMap(num_qubits, reps=fm_reps)
        elif feature_map_type == "PauliFeatureMap":
            feature_map = PauliFeatureMap(num_qubits, reps=fm_reps, paulis=["Z", "ZZ"])
        else:
            feature_map = ZZFeatureMap(num_qubits, reps=fm_reps)

        # Ansatz
        if ansatz_type == "RealAmplitudes":
            ansatz = RealAmplitudes(num_qubits, reps=ansatz_reps, entanglement=ansatz_entanglement)
        elif ansatz_type == "EfficientSU2":
            ansatz = EfficientSU2(num_qubits, reps=ansatz_reps, entanglement=ansatz_entanglement)
        elif ansatz_type == "TwoLocal":
            ansatz = TwoLocal(num_qubits, ["ry", "rz"], "cx", reps=ansatz_reps, entanglement=ansatz_entanglement)
        else:
            ansatz = RealAmplitudes(num_qubits, reps=ansatz_reps)

        # Optimizer
        if optimizer_name == "COBYLA":
            from qiskit_algorithms.optimizers import COBYLA
            optimizer = COBYLA(maxiter=maxiter)
        elif optimizer_name == "SPSA":
            from qiskit_algorithms.optimizers import SPSA
            optimizer = SPSA(maxiter=maxiter)
        elif optimizer_name == "ADAM":
            from qiskit_algorithms.optimizers import ADAM
            optimizer = ADAM(maxiter=maxiter)
        elif optimizer_name == "Nelder-Mead":
            from qiskit_algorithms.optimizers import NELDER_MEAD
            optimizer = NELDER_MEAD(maxiter=maxiter)
        else:
            from qiskit_algorithms.optimizers import COBYLA
            optimizer = COBYLA(maxiter=maxiter)

        # Callback tracking
        loss_history = []
        def callback(weights, objective_value):
            loss_history.append(float(objective_value))

        from qiskit_machine_learning.algorithms import VQC
        vqc = VQC(
            feature_map=feature_map,
            ansatz=ansatz,
            optimizer=optimizer,
            callback=callback
        )

        vqc.fit(X_train, y_train)

        train_acc = float(vqc.score(X_train, y_train))
        test_acc = float(vqc.score(X_test, y_test))

        # Generate Decision Boundary Plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), facecolor="#131722")
        for ax in (ax1, ax2):
            ax.set_facecolor("#1e222d")
            ax.tick_params(colors="#94a3b8")
            for spine in ax.spines.values():
                spine.set_color("#334155")

        # 1. Loss Curve
        ax1.plot(loss_history, color="#00f2fe", linewidth=2.5, marker="o", markersize=3)
        ax1.set_title(f"Optimization Objective Loss ({optimizer_name})", color="#f8fafc", fontweight="bold", pad=10)
        ax1.set_xlabel("Iteration Step", color="#94a3b8")
        ax1.set_ylabel("Loss / Objective Value", color="#94a3b8")
        ax1.grid(True, linestyle="--", alpha=0.3, color="#475569")

        # 2. Decision Space
        ax2.scatter(X_train[y_train == 0, 0], X_train[y_train == 0, 1],
                    c="#38ef7d", label="Train Class 0", s=50, edgecolors="#131722")
        ax2.scatter(X_train[y_train == 1, 0], X_train[y_train == 1, 1],
                    c="#ff0844", label="Train Class 1", s=50, edgecolors="#131722")
        ax2.scatter(X_test[y_test == 0, 0], X_test[y_test == 0, 1],
                    c="#38ef7d", marker="^", s=80, label="Test Class 0", edgecolors="w")
        ax2.scatter(X_test[y_test == 1, 0], X_test[y_test == 1, 1],
                    c="#ff0844", marker="^", s=80, label="Test Class 1", edgecolors="w")
        ax2.set_title(f"Dataset Distribution (Test Acc: {test_acc*100:.1f}%)", color="#f8fafc", fontweight="bold", pad=10)
        ax2.set_xlabel("Feature $x_1$", color="#94a3b8")
        ax2.set_ylabel("Feature $x_2$", color="#94a3b8")
        ax2.legend(loc="best", facecolor="#1e222d", edgecolor="#334155", labelcolor="#f8fafc")
        ax2.grid(True, linestyle="--", alpha=0.3, color="#475569")

        plt.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", dpi=120, facecolor="#131722")
        buf.seek(0)
        plot_b64 = base64.b64encode(buf.read()).decode("utf-8")
        plt.close("all")

        # Circuit diagrams
        fm_text = feature_map.draw(output="text").single_string()
        ansatz_text = ansatz.draw(output="text").single_string()

        elapsed_time = round((time.time() - start_time) * 1000, 2)

        return {
            "success": True,
            "train_accuracy": train_acc,
            "test_accuracy": test_acc,
            "loss_history": loss_history,
            "plot": plot_b64,
            "feature_map_circuit": fm_text,
            "ansatz_circuit": ansatz_text,
            "num_qubits": num_qubits,
            "num_weights": ansatz.num_parameters,
            "execution_time_ms": elapsed_time
        }

    @classmethod
    def train_qsvc_model(cls, config: dict) -> dict:
        """Trains a Quantum Support Vector Classifier (QSVC) with Quantum Kernel."""
        start_time = time.time()
        from qiskit_machine_learning.kernels import FidelityQuantumKernel

        dataset_name = config.get("dataset", "adhoc")
        feature_map_type = config.get("feature_map", "ZZFeatureMap")
        fm_reps = int(config.get("feature_map_reps", 2))
        fm_entanglement = config.get("feature_map_entanglement", "linear")
        n_samples = int(config.get("n_samples", 30))

        X_train, X_test, y_train, y_test = cls.generate_dataset(dataset_name, n_samples=n_samples)
        num_qubits = X_train.shape[1]

        if feature_map_type == "ZZFeatureMap":
            feature_map = ZZFeatureMap(num_qubits, reps=fm_reps, entanglement=fm_entanglement)
        elif feature_map_type == "ZFeatureMap":
            feature_map = ZFeatureMap(num_qubits, reps=fm_reps)
        else:
            feature_map = ZZFeatureMap(num_qubits, reps=fm_reps)

        quantum_kernel = FidelityQuantumKernel(feature_map=feature_map)

        # Compute kernel Gram matrices
        matrix_train = quantum_kernel.evaluate(x_vec=X_train)
        matrix_test = quantum_kernel.evaluate(x_vec=X_test, y_vec=X_train)

        # Fit classical SVM on quantum kernel
        qsvc = SVC(kernel="precomputed")
        qsvc.fit(matrix_train, y_train)

        train_acc = float(qsvc.score(matrix_train, y_train))
        test_acc = float(qsvc.score(matrix_test, y_test))

        # Plot Kernel Matrix Heatmap & Dataset
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), facecolor="#131722")
        for ax in (ax1, ax2):
            ax.set_facecolor("#1e222d")
            ax.tick_params(colors="#94a3b8")
            for spine in ax.spines.values():
                spine.set_color("#334155")

        im = ax1.imshow(matrix_train, cmap="plasma", interpolation="nearest")
        ax1.set_title("Quantum Kernel Gram Matrix $K(x_i, x_j)$", color="#f8fafc", fontweight="bold", pad=10)
        ax1.set_xlabel("Sample Index $j$", color="#94a3b8")
        ax1.set_ylabel("Sample Index $i$", color="#94a3b8")
        cb = fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)
        cb.ax.tick_params(colors="#94a3b8")

        ax2.scatter(X_train[y_train == 0, 0], X_train[y_train == 0, 1],
                    c="#38ef7d", label="Class 0 (Train)", s=50, edgecolors="#131722")
        ax2.scatter(X_train[y_train == 1, 0], X_train[y_train == 1, 1],
                    c="#ff0844", label="Class 1 (Train)", s=50, edgecolors="#131722")
        ax2.scatter(X_test[y_test == 0, 0], X_test[y_test == 0, 1],
                    c="#38ef7d", marker="^", s=80, label="Class 0 (Test)", edgecolors="w")
        ax2.scatter(X_test[y_test == 1, 0], X_test[y_test == 1, 1],
                    c="#ff0844", marker="^", s=80, label="Class 1 (Test)", edgecolors="w")
        ax2.set_title(f"QSVC Classification (Test Acc: {test_acc*100:.1f}%)", color="#f8fafc", fontweight="bold", pad=10)
        ax2.legend(loc="best", facecolor="#1e222d", edgecolor="#334155", labelcolor="#f8fafc")
        ax2.grid(True, linestyle="--", alpha=0.3, color="#475569")

        plt.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", dpi=120, facecolor="#131722")
        buf.seek(0)
        plot_b64 = base64.b64encode(buf.read()).decode("utf-8")
        plt.close("all")

        elapsed_time = round((time.time() - start_time) * 1000, 2)

        return {
            "success": True,
            "train_accuracy": train_acc,
            "test_accuracy": test_acc,
            "kernel_matrix_shape": list(matrix_train.shape),
            "plot": plot_b64,
            "feature_map_circuit": feature_map.draw(output="text").single_string(),
            "execution_time_ms": elapsed_time
        }


class CircuitAnalyzer:
    """Simulates quantum circuits and returns statevectors, probabilities, and Bloch coordinates."""

    @staticmethod
    def analyze_circuit(circuit_qasm_or_preset: str, num_qubits: int = 2) -> dict:
        """Builds and analyzes a quantum circuit."""
        try:
            if circuit_qasm_or_preset == "bell_state":
                qc = QuantumCircuit(2)
                qc.h(0)
                qc.cx(0, 1)
            elif circuit_qasm_or_preset == "ghz_state":
                qc = QuantumCircuit(3)
                qc.h(0)
                qc.cx(0, 1)
                qc.cx(1, 2)
            elif circuit_qasm_or_preset == "w_state":
                qc = QuantumCircuit(3)
                qc.ry(2 * np.arccos(1 / np.sqrt(3)), 0)
                qc.ch(0, 1)
                qc.cx(1, 2)
                qc.cx(0, 1)
                qc.x(0)
            elif circuit_qasm_or_preset.startswith("OPENQASM"):
                qc = QuantumCircuit.from_qasm_str(circuit_qasm_or_preset)
            else:
                qc = QuantumCircuit(2)
                qc.h(0)
                qc.cx(0, 1)

            # Statevector & probabilities
            sv = Statevector.from_instruction(qc)
            probs = sv.probabilities_dict()
            probs_formatted = {k: round(float(v), 4) for k, v in probs.items()}

            # Bloch sphere coordinates for each single qubit (reduced density matrices)
            bloch_vectors = []
            for q in range(qc.num_qubits):
                # Calculate single-qubit Bloch vector components <X>, <Y>, <Z>
                # via expectation values on reduced density matrix
                from qiskit.quantum_info import partial_trace, Pauli
                other_qubits = [i for i in range(qc.num_qubits) if i != q]
                if other_qubits:
                    rho_q = partial_trace(sv, other_qubits)
                else:
                    rho_q = sv

                sx = np.real(rho_q.expectation_value(Pauli("X")))
                sy = np.real(rho_q.expectation_value(Pauli("Y")))
                sz = np.real(rho_q.expectation_value(Pauli("Z")))
                bloch_vectors.append({
                    "qubit": q,
                    "x": round(float(sx), 4),
                    "y": round(float(sy), 4),
                    "z": round(float(sz), 4)
                })

            # Matplotlib circuit plot
            fig = qc.draw(output="mpl", style={"backgroundcolor": "#131722", "textcolor": "#f8fafc", "linecolor": "#475569"})
            buf = io.BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", dpi=130, facecolor="#131722")
            buf.seek(0)
            circuit_img_b64 = base64.b64encode(buf.read()).decode("utf-8")
            plt.close("all")

            text_draw = qc.draw(output="text").single_string()

            return {
                "success": True,
                "num_qubits": qc.num_qubits,
                "circuit_depth": qc.depth(),
                "num_gates": sum(qc.count_ops().values()),
                "ops_count": dict(qc.count_ops()),
                "text_circuit": text_draw,
                "circuit_image": circuit_img_b64,
                "probabilities": probs_formatted,
                "bloch_vectors": bloch_vectors
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "traceback": traceback.format_exc()
            }
