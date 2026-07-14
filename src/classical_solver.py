"""
classical_solver.py
--------------------
Classical baselines for the mycorrhizal allocation QUBO:

1. Brute-force exact solver (feasible for small N, gives ground truth
   to validate the quantum solver against).
2. Simulated annealing (the classic "quantum-inspired" classical
   heuristic -- included so the comparison in the writeup is fair:
   QAOA should be benchmarked against both exact optimum AND a strong
   classical heuristic, not just against itself).
"""

import time
import itertools
import numpy as np
import networkx as nx

from qubo_formulation import objective_value


def brute_force_solve(G: nx.Graph, gamma: float = 1.0, alpha: float = 0.6) -> dict:
    """Exhaustively evaluate all 2^N assignments. Only use for N <~ 20."""
    n = G.number_of_nodes()
    best_x, best_val = None, float("inf")
    t0 = time.perf_counter()

    for bits in itertools.product([0, 1], repeat=n):
        x = np.array(bits, dtype=float)
        val = objective_value(x, G, gamma, alpha)
        if val < best_val:
            best_val, best_x = val, x

    elapsed = time.perf_counter() - t0
    return {
        "method": "brute_force",
        "best_x": best_x,
        "best_value": round(float(best_val), 5),
        "runtime_sec": round(elapsed, 5),
        "evaluations": 2 ** n,
    }


def simulated_annealing_solve(G: nx.Graph, gamma: float = 1.0, alpha: float = 0.6,
                               n_iter: int = 2000, n_restarts: int = 10,
                               t0: float = 2.0, t_min: float = 0.01,
                               seed: int = 7) -> dict:
    """
    Simple simulated annealing over bitstrings with single-bit flip moves.
    Multiple random restarts to reduce sensitivity to initial condition.
    """
    rng = np.random.default_rng(seed)
    n = G.number_of_nodes()
    global_best_x, global_best_val = None, float("inf")
    t_start = time.perf_counter()

    cooling = (t_min / t0) ** (1.0 / n_iter)

    for _ in range(n_restarts):
        x = rng.integers(0, 2, size=n).astype(float)
        val = objective_value(x, G, gamma, alpha)
        best_x, best_val = x.copy(), val
        T = t0

        for _ in range(n_iter):
            flip = rng.integers(0, n)
            x_new = x.copy()
            x_new[flip] = 1.0 - x_new[flip]
            val_new = objective_value(x_new, G, gamma, alpha)
            delta = val_new - val

            if delta < 0 or rng.random() < np.exp(-delta / max(T, 1e-9)):
                x, val = x_new, val_new
                if val < best_val:
                    best_x, best_val = x.copy(), val

            T *= cooling

        if best_val < global_best_val:
            global_best_val, global_best_x = best_val, best_x

    elapsed = time.perf_counter() - t_start
    return {
        "method": "simulated_annealing",
        "best_x": global_best_x,
        "best_value": round(float(global_best_val), 5),
        "runtime_sec": round(elapsed, 5),
        "evaluations": n_restarts * n_iter,
    }


if __name__ == "__main__":
    from network import generate_ldf_network
    G = generate_ldf_network(n_nodes=8)
    print("Brute force:", brute_force_solve(G))
    print("Simulated annealing:", simulated_annealing_solve(G))
