"""
test_correctness.py
---------------------
Sanity/validation test: for several small random LDF networks, verify
that QAOA's sampled solution reaches (or comes very close to) the
brute-force global optimum. This is the kind of validation that
belongs in a paper's methodology section, not just a demo script.

Run with: python tests/test_correctness.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from network import generate_ldf_network
from qubo_formulation import build_qubo, objective_value
from classical_solver import brute_force_solve
from quantum_solver import qaoa_solve


def run_validation(seeds=(1, 2, 3, 4, 5), n_nodes=6, reps=3, maxiter=200):
    print(f"Validating QAOA against brute-force optimum over {len(seeds)} random networks (N={n_nodes})\n")
    n_optimal = 0
    gaps = []

    for seed in seeds:
        G = generate_ldf_network(n_nodes=n_nodes, seed=seed)
        qp = build_qubo(G)

        bf = brute_force_solve(G)
        qa = qaoa_solve(qp, reps=reps, maxiter=maxiter, seed=seed)
        qa_value = objective_value(qa["best_x"], G)

        gap = qa_value - bf["best_value"]
        gaps.append(gap)
        is_optimal = abs(gap) < 1e-6
        n_optimal += is_optimal

        status = "OPTIMAL" if is_optimal else f"gap={gap:.4f}"
        print(f"  seed={seed} | brute_force={bf['best_value']:.4f} | "
              f"QAOA={qa_value:.4f} | {status}")

    print(f"\nQAOA reached exact global optimum in {n_optimal}/{len(seeds)} trials.")
    avg_gap = sum(gaps) / len(gaps)
    print(f"Average optimality gap: {avg_gap:.5f}")
    return n_optimal, len(seeds), avg_gap


if __name__ == "__main__":
    run_validation()
