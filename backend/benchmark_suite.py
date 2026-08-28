"""
Quantum Benchmark Circuits Suite
Provides standard and synthetic benchmark circuits with configurable complexity and redundancy injection.
"""

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit.library import QFT, ZZFeatureMap, RealAmplitudes

class BenchmarkSuite:
    """Provides curated quantum algorithm circuits and synthetic benchmark patterns."""

    @staticmethod
    def get_benchmarks_catalog() -> list:
        """Returns catalog of available benchmark circuits with metadata."""
        return [
            {
                "id": "qft_4qubit",
                "name": "Quantum Fourier Transform (QFT - 4 Qubits)",
                "category": "Standard Quantum Algorithms",
                "qubits": 4,
                "description": "Standard 4-qubit Quantum Fourier Transform with phase rotations and swap operations."
            },
            {
                "id": "grover_search_3qubit",
                "name": "Grover's Search Algorithm (3 Qubits)",
                "category": "Standard Quantum Algorithms",
                "qubits": 3,
                "description": "3-qubit Grover search with multi-qubit oracle and diffusion operators."
            },
            {
                "id": "qaoa_maxcut_4qubit",
                "name": "QAOA Max-Cut Graph Partitioning (4 Qubits)",
                "category": "Variational & Hybrid Algorithms",
                "qubits": 4,
                "description": "Quantum Approximate Optimization Algorithm with problem and mixer layers."
            },
            {
                "id": "vqc_redundant_ansatz",
                "name": "VQC Hybrid Classifier with Redundant Rotations",
                "category": "Machine Learning & Redundant Benchmarks",
                "qubits": 4,
                "description": "Parameterized Variational Quantum Classifier ansatz injected with consecutive single-qubit rotations and entanglers."
            },
            {
                "id": "teleportation_protocol",
                "name": "Quantum Teleportation & Bell Swap Protocol",
                "category": "Quantum Protocols",
                "qubits": 3,
                "description": "Quantum state transfer with Bell basis measurements and conditional Pauli corrections."
            },
            {
                "id": "synthetic_deep_redundancy",
                "name": "Synthetic Deep Circuit (High Redundancy Stress Test)",
                "category": "Optimization Stress Tests",
                "qubits": 4,
                "description": "Intentionally un-optimized circuit with adjacent inverse gates (H-H, X-X, CX-CX) and commutative rotation pairs."
            }
        ]

    @classmethod
    def load_benchmark_circuit(cls, benchmark_id: str) -> QuantumCircuit:
        """Generates and returns the requested benchmark QuantumCircuit."""
        if benchmark_id == "qft_4qubit":
            qc = QuantumCircuit(4, name="QFT_4Q")
            # Build QFT
            for i in range(4):
                qc.h(i)
                for j in range(i + 1, 4):
                    qc.cp(np.pi / (2 ** (j - i)), j, i)
            qc.swap(0, 3)
            qc.swap(1, 2)
            return qc

        elif benchmark_id == "grover_search_3qubit":
            qc = QuantumCircuit(3, name="Grover_3Q")
            # Superposition
            qc.h([0, 1, 2])
            qc.barrier()
            # Oracle for |111>
            qc.h(2)
            qc.ccx(0, 1, 2)
            qc.h(2)
            qc.barrier()
            # Diffuser
            qc.h([0, 1, 2])
            qc.x([0, 1, 2])
            qc.h(2)
            qc.ccx(0, 1, 2)
            qc.h(2)
            qc.x([0, 1, 2])
            qc.h([0, 1, 2])
            return qc

        elif benchmark_id == "qaoa_maxcut_4qubit":
            qc = QuantumCircuit(4, name="QAOA_MaxCut")
            gamma = 0.45
            beta = 0.32
            # Initial state
            qc.h(range(4))
            # Cost Hamiltonian edges: (0,1), (1,2), (2,3), (3,0), (0,2)
            edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
            for u, v in edges:
                qc.rzz(2 * gamma, u, v)
            # Mixer Hamiltonian
            for q in range(4):
                qc.rx(2 * beta, q)
            return qc

        elif benchmark_id == "vqc_redundant_ansatz":
            qc = QuantumCircuit(4, name="VQC_Redundant")
            # Feature encoding
            for i in range(4):
                qc.ry(0.5, i)
                qc.rz(0.3, i)
            # Entangling layers with redundant consecutive rotations
            qc.cx(0, 1)
            qc.cx(1, 2)
            qc.cx(2, 3)
            qc.cx(3, 0)
            
            # Injected redundant rotation pairs
            qc.rz(0.4, 0)
            qc.rz(0.8, 0)  # Mergeable to Rz(1.2)
            qc.rx(0.25, 1)
            qc.rx(-0.25, 1) # Cancels to Identity
            qc.ry(0.6, 2)
            qc.ry(0.3, 2)  # Mergeable to Ry(0.9)
            
            # Redundant CX pairs
            qc.cx(0, 2)
            qc.cx(0, 2)    # Cancels to Identity
            
            qc.cx(1, 3)
            qc.rz(0.2, 3)
            qc.cx(1, 3)
            return qc

        elif benchmark_id == "teleportation_protocol":
            qr = QuantumRegister(3, name="q")
            qc = QuantumCircuit(qr, name="Teleportation")
            # Input state
            qc.ry(1.2, 0)
            qc.rz(0.4, 0)
            # EPR pair
            qc.h(1)
            qc.cx(1, 2)
            # Bell measurement
            qc.cx(0, 1)
            qc.h(0)
            # Bob conditional gates
            qc.cx(1, 2)
            qc.cz(0, 2)
            return qc

        elif benchmark_id == "synthetic_deep_redundancy":
            qc = QuantumCircuit(4, name="Deep_Stress_Test")
            # Step 1: Inverse cancellations
            qc.h(0)
            qc.h(0)        # Cancel H-H
            qc.x(1)
            qc.x(1)        # Cancel X-X
            qc.z(2)
            qc.z(2)        # Cancel Z-Z
            
            # Step 2: CNOT cancellations
            qc.cx(0, 1)
            qc.cx(0, 1)    # Cancel CX-CX
            qc.cx(2, 3)
            qc.cx(2, 3)    # Cancel CX-CX
            
            # Step 3: Consecutive rotational merges
            qc.rz(0.35, 0)
            qc.rz(0.65, 0) # Merge to Rz(1.0)
            qc.ry(0.2, 1)
            qc.ry(0.8, 1)  # Merge to Ry(1.0)
            qc.rx(0.5, 2)
            qc.rx(0.5, 2)  # Merge to Rx(1.0)
            
            # Step 4: Entangling core
            qc.h(range(4))
            qc.cx(0, 1)
            qc.cx(1, 2)
            qc.cx(2, 3)
            qc.cx(3, 0)
            
            # Step 5: More cancellations
            qc.h(3)
            qc.h(3)        # Cancel H-H
            return qc

        else:
            return cls.load_benchmark_circuit("qft_4qubit")
