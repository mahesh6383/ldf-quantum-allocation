"""
run_experiment.py
-------------------
Main entry point. Runs the full comparison:
  brute force (exact) vs simulated annealing vs QAOA
on an LDF mycorrhizal-inspired network, saves plots + a JSON results
summary to ../results/.

Usage:
    python run_experiment.py
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from network import generate_ldf_network, network_summary
from qubo_formulation import build_qubo, decode_solution, objective_value
from classical_solver import brute_force_solve, simulated_annealing_solve
from quantum_solver import qaoa_solve
from visualize import (plot_network_allocation, plot_convergence,
                        plot_comparison_bar, plot_scaling)

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def run_main_comparison(n_nodes: int = 8, seed: int = 42):
    print(f"\n=== LDF Mycorrhizal Allocation: N={n_nodes} nodes ===\n")

    G = generate_ldf_network(n_nodes=n_nodes, seed=seed)
    summary = network_summary(G)
    print("Network summary:", summary)

    qp = build_qubo(G)

    bf = brute_force_solve(G)
    sa = simulated_annealing_solve(G)
    qa = qaoa_solve(qp, reps=2, maxiter=150)
    qa["best_value"] = round(float(objective_value(qa["best_x"], G)), 5)

    for r in (bf, sa, qa):
        print(f"{r['method']:>22s} | value = {r['best_value']:.5f} | "
              f"runtime = {r['runtime_sec']:.4f}s")

    # Decode + visualize role assignments
    plot_network_allocation(G, decode_solution(bf["best_x"], G),
                             f"Exact optimum allocation (N={n_nodes})",
                             os.path.join(RESULTS_DIR, "network_exact.png"))
    plot_network_allocation(G, decode_solution(qa["best_x"], G),
                             f"QAOA allocation (N={n_nodes})",
                             os.path.join(RESULTS_DIR, "network_qaoa.png"))

    plot_convergence(qa["convergence_history"], "QAOA optimizer convergence",
                      os.path.join(RESULTS_DIR, "qaoa_convergence.png"))

    plot_comparison_bar([bf, sa, qa], os.path.join(RESULTS_DIR, "comparison.png"))

    gap = qa["best_value"] - bf["best_value"]
    optimal = abs(gap) < 1e-6

    result_summary = {
        "network": summary,
        "results": [
            {"method": bf["method"], "value": bf["best_value"], "runtime_sec": bf["runtime_sec"]},
            {"method": sa["method"], "value": sa["best_value"], "runtime_sec": sa["runtime_sec"]},
            {"method": qa["method"], "value": qa["best_value"], "runtime_sec": qa["runtime_sec"],
             "qubits_used": int(qa["n_qubits"]), "optimizer_iterations": int(qa["optimizer_iterations"])},
        ],
        "qaoa_reached_global_optimum": optimal,
        "optimality_gap": round(float(gap), 6),
    }

    with open(os.path.join(RESULTS_DIR, "summary.json"), "w") as f:
        json.dump(result_summary, f, indent=2)

    print(f"\nQAOA reached global optimum: {optimal} (gap = {gap:.6f})")
    print(f"Results saved to {os.path.abspath(RESULTS_DIR)}/")
    return result_summary


def run_scaling_study(sizes=(4, 6, 8, 10, 12)):
    """How does search-space size grow for each method as N increases?
    (QAOA qubit count grows linearly; brute-force space grows exponentially.)
    """
    print("\n=== Scaling study ===\n")
    brute_evals, sa_evals, qaoa_qubits = [], [], []

    for n in sizes:
        G = generate_ldf_network(n_nodes=n, seed=42)
        brute_evals.append(2 ** n)
        sa_evals.append(10 * 2000)  # fixed SA budget regardless of N (heuristic, doesn't scale exactly)
        qaoa_qubits.append(n)       # QAOA uses exactly one qubit per node
        print(f"N={n:2d} | brute-force evals={2**n:>8d} | QAOA qubits={n}")

    plot_scaling(list(sizes), brute_evals, sa_evals, qaoa_qubits,
                 os.path.join(RESULTS_DIR, "scaling.png"))
    print(f"\nScaling plot saved to {RESULTS_DIR}/scaling.png")


if __name__ == "__main__":
    run_main_comparison(n_nodes=8, seed=42)
    run_scaling_study()
