"""
Example: Variational Quantum Classifier (VQC) using Qiskit Machine Learning
"""
import sys
import codecs
import numpy as np

# Ensure UTF-8 stdout on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from qiskit.circuit.library import ZZFeatureMap, RealAmplitudes
from qiskit_algorithms.optimizers import COBYLA
from qiskit_algorithms.utils import algorithm_globals
from qiskit_machine_learning.algorithms import VQC
from qiskit_machine_learning.datasets import ad_hoc_data

def main():
    print("=" * 60)
    print("Setting up Quantum Machine Learning model (VQC)...")
    print("=" * 60)
    
    seed = 1376
    algorithm_globals.random_seed = seed
    np.random.seed(seed)

    # Use ad-hoc dataset for training and test data
    feature_dim = 2  # dimension of each data point
    training_size = 20
    test_size = 10

    # Generate ad-hoc dataset
    print(f"Generating quantum dataset (dim={feature_dim}, train={training_size}, test={test_size})...")
    training_features, training_labels, test_features, test_labels = ad_hoc_data(
        training_size=training_size, test_size=test_size, n=feature_dim, gap=0.3
    )

    # Construct quantum feature map and variational ansatz
    feature_map = ZZFeatureMap(feature_dimension=feature_dim, reps=2, entanglement="linear")
    ansatz = RealAmplitudes(num_qubits=feature_dim, reps=3, entanglement="linear")

    print("\nFeature Map Circuit:")
    print(feature_map.draw(output="text"))

    print("\nAnsatz Circuit:")
    print(ansatz.draw(output="text"))

    # Track optimization iterations
    iteration_count = [0]
    def callback(weights, loss):
        iteration_count[0] += 1
        if iteration_count[0] % 10 == 0 or iteration_count[0] == 1:
            print(f"  [Iter {iteration_count[0]:3d}] Objective Loss: {loss:.6f}")

    # Initialize Variational Quantum Classifier
    vqc = VQC(
        feature_map=feature_map,
        ansatz=ansatz,
        optimizer=COBYLA(maxiter=80),
        callback=callback
    )

    print("\n" + "=" * 60)
    print("Training VQC on Quantum Simulator...")
    print("=" * 60)
    vqc.fit(training_features, training_labels)

    print("\n" + "=" * 60)
    print("Evaluating Model Accuracy...")
    print("=" * 60)
    train_score = vqc.score(training_features, training_labels)
    test_score = vqc.score(test_features, test_labels)
    
    print(f"Training Accuracy: {train_score * 100:.2f}%")
    print(f"Testing Accuracy:  {test_score * 100:.2f}%")
    print("=" * 60)

if __name__ == "__main__":
    main()
