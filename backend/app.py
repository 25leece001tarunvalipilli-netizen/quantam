"""
FastAPI Server for Quantum Machine Learning Studio & AI Circuit Optimizer
Provides REST API & static web serving for the Quantum Web IDE, Visual Lab, and AI Circuit Optimizer.
"""

import sys
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

# Add workspace directory to python path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from qiskit import QuantumCircuit
from backend.quantum_engine import QuantumExecutionEngine, VisualQMLExperimenter, CircuitAnalyzer
from backend.benchmark_suite import BenchmarkSuite
from backend.circuit_optimizer import MLCircuitOptimizer
from backend.examples import EXAMPLES

app = FastAPI(
    title="Quantum ML Studio & AI Circuit Optimizer API",
    description="Interactive Quantum Computing, Quantum Machine Learning & AI-Driven Circuit Optimization Platform",
    version="2.5.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize quantum execution engine
engine = QuantumExecutionEngine(python_executable=sys.executable)

# Pydantic Request Models
class CodeRunRequest(BaseModel):
    code: str = Field(..., description="Python/Qiskit code to execute")
    timeout: Optional[int] = Field(45, description="Timeout in seconds")

class QMLTrainRequest(BaseModel):
    model_type: str = Field("vqc", description="Model type: 'vqc' or 'qsvc'")
    dataset: str = Field("adhoc", description="Dataset: 'adhoc', 'moons', 'circles', 'blobs', 'iris'")
    feature_map: str = Field("ZZFeatureMap", description="Feature map type")
    feature_map_reps: int = Field(2, description="Feature map repetitions")
    feature_map_entanglement: str = Field("linear", description="Feature map entanglement: 'linear' or 'full'")
    ansatz: str = Field("RealAmplitudes", description="Ansatz circuit type")
    ansatz_reps: int = Field(2, description="Ansatz repetitions")
    ansatz_entanglement: str = Field("linear", description="Ansatz entanglement")
    optimizer: str = Field("COBYLA", description="Optimizer name")
    maxiter: int = Field(40, description="Max training iterations")
    n_samples: int = Field(40, description="Total sample count")

class CircuitAnalyzeRequest(BaseModel):
    circuit_type: str = Field("bell_state", description="Preset name or raw OPENQASM string")
    num_qubits: Optional[int] = Field(2, description="Number of qubits")

class CircuitOptimizeRequest(BaseModel):
    benchmark_id: Optional[str] = Field("synthetic_deep_redundancy", description="Benchmark circuit ID")
    custom_qasm: Optional[str] = Field(None, description="Custom OpenQASM string")
    optimization_level: Optional[int] = Field(3, description="Optimization level (1, 2, or 3)")


# ================= API ROUTES =================

@app.get("/api/health")
def get_health():
    """Returns runtime health, environment info, and quantum library versions."""
    import qiskit
    import qiskit_machine_learning
    import qiskit_algorithms
    try:
        import qiskit_aer
        aer_version = qiskit_aer.__version__
    except ImportError:
        aer_version = "Not installed"

    return {
        "status": "healthy",
        "python_version": sys.version.split()[0],
        "qiskit_version": qiskit.__version__,
        "qiskit_machine_learning_version": qiskit_machine_learning.__version__,
        "qiskit_algorithms_version": qiskit_algorithms.__version__,
        "qiskit_aer_version": aer_version,
        "total_examples": len(EXAMPLES),
        "total_benchmarks": len(BenchmarkSuite.get_benchmarks_catalog())
    }


@app.get("/api/examples")
def list_examples():
    """Returns a list of all curated quantum templates and examples."""
    examples_list = []
    for ex_id, data in EXAMPLES.items():
        examples_list.append({
            "id": data["id"],
            "title": data["title"],
            "category": data["category"],
            "badge": data["badge"],
            "description": data["description"]
        })
    return {"examples": examples_list}


@app.get("/api/examples/{example_id}")
def get_example(example_id: str):
    """Retrieves full source code and metadata for an example."""
    if example_id not in EXAMPLES:
        raise HTTPException(status_code=404, detail="Example not found")
    return EXAMPLES[example_id]


@app.post("/api/run-code")
def run_code_endpoint(req: CodeRunRequest):
    """Executes arbitrary Python/Qiskit code and intercepts output/figures."""
    if not req.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty")
    result = engine.run_code(req.code, timeout=req.timeout)
    return result


@app.post("/api/qml/train")
def train_visual_qml(req: QMLTrainRequest):
    """Trains a visual low-code/no-code QML model (VQC or QSVC)."""
    config = req.model_dump()
    try:
        if req.model_type.lower() == "qsvc":
            result = VisualQMLExperimenter.train_qsvc_model(config)
        else:
            result = VisualQMLExperimenter.train_vqc_model(config)
        return result
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }


@app.post("/api/circuit/analyze")
def analyze_circuit(req: CircuitAnalyzeRequest):
    """Simulates a quantum circuit and returns statevector, probabilities, and Bloch data."""
    result = CircuitAnalyzer.analyze_circuit(req.circuit_type, num_qubits=req.num_qubits)
    return result


# ================= AI CIRCUIT OPTIMIZER ROUTES =================

@app.get("/api/optimizer/benchmarks")
def get_optimizer_benchmarks():
    """Returns catalog of benchmark quantum circuits."""
    return {"benchmarks": BenchmarkSuite.get_benchmarks_catalog()}


@app.get("/api/optimizer/benchmarks/{benchmark_id}")
def get_benchmark_details(benchmark_id: str):
    """Loads a specific benchmark circuit and returns its OpenQASM and telemetry."""
    try:
        qc = BenchmarkSuite.load_benchmark_circuit(benchmark_id)
        qasm_str = qc.qasm() if hasattr(qc, "qasm") else ""
        return {
            "id": benchmark_id,
            "qubits": qc.num_qubits,
            "depth": qc.depth(),
            "total_gates": sum(qc.count_ops().values()),
            "qasm": qasm_str,
            "text_diagram": qc.draw(output="text").single_string()
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Benchmark circuit not found: {str(e)}")


@app.post("/api/optimizer/optimize")
def optimize_circuit_endpoint(req: CircuitOptimizeRequest):
    """Executes AI-powered quantum circuit optimization on benchmark or custom OpenQASM."""
    try:
        if req.custom_qasm and req.custom_qasm.strip():
            qc = QuantumCircuit.from_qasm_str(req.custom_qasm.strip())
        else:
            benchmark_id = req.benchmark_id or "synthetic_deep_redundancy"
            qc = BenchmarkSuite.load_benchmark_circuit(benchmark_id)

        result = MLCircuitOptimizer.optimize_circuit(
            circuit=qc,
            opt_level=req.optimization_level or 3
        )
        return result
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }


# Mount Static Files (Frontend UI)
FRONTEND_DIR = ROOT_DIR / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
def serve_index():
    """Serves the main application SPA."""
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return JSONResponse({"message": "Frontend UI directory found. index.html is being prepared."})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host="127.0.0.1", port=8000, reload=True)
