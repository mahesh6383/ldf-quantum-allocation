"""
qubo_formulation.py
--------------------
Formulates mycorrhizal-inspired energy allocation as a QUBO
(Quadratic Unconstrained Binary Optimization) problem.

MODEL
-----
Each node i is assigned a binary role variable x_i in {0, 1}:
    x_i = 0  ->  node acts as a SOURCE / donor this round
    x_i = 1  ->  node acts as a SINK   / receiver this round

We want a role assignment that:
  (a) routes sharing along the network's strongest hyphal links -- i.e.
      donor/receiver pairs should preferentially sit across
      high-capacity edges (a weighted Max-Cut style term), and
  (b) respects each node's actual energy state -- donors (surplus
      energy) should be biased toward x_i = 0, receivers (deficit)
      toward x_i = 1 (a linear bias term).

Objective (to MINIMIZE):

    H(x) = -gamma * sum_{(i,j) in E} w_ij * (x_i + x_j - 2*x_i*x_j)
           + alpha * sum_i energy_i * x_i

The first term is the negative of a weighted cut: minimizing it is
equivalent to MAXIMIZING the total edge weight crossing the
source/sink partition, i.e. concentrating sharing flow onto the
network's strongest links (the trunk hyphae, analogous to hub-tree
behaviour in real mycorrhizal networks).

The second term is a linear energy-alignment bias: it costs `alpha *
energy_i` to set x_i = 1. For a donor (energy_i > 0) this makes x_i=1
(sink) expensive, correctly pushing it toward the donor role. For a
receiver (energy_i < 0) the term is negative, making x_i=1 (sink)
*cheaper*, correctly pushing it toward the receiver role.

gamma and alpha trade off "use the strongest links" against "respect
actual surplus/deficit" -- gamma/alpha ratio is a tunable parameter,
directly analogous to LDF's ecological-boundedness weighting.
"""

import networkx as nx
import numpy as np
from qiskit_optimization import QuadraticProgram


def build_qubo(G: nx.Graph, gamma: float = 1.0, alpha: float = 0.6) -> QuadraticProgram:
    """
    Build a Qiskit QuadraticProgram encoding the mycorrhizal allocation QUBO.

    Parameters
    ----------
    G : LDF network graph (from network.generate_ldf_network)
    gamma : weight on the "route along strong links" (cut) term
    alpha : weight on the "respect surplus/deficit" (bias) term

    Returns
    -------
    QuadraticProgram ready to be solved by any qiskit-optimization
    MinimumEigenOptimizer (QAOA, VQE, NumPyMinimumEigensolver, etc.)
    """
    qp = QuadraticProgram(name="ldf_mycorrhizal_allocation")

    for node in G.nodes():
        qp.binary_var(name=f"x{node}")

    linear = {f"x{n}": 0.0 for n in G.nodes()}
    quadratic = {}

    # --- Cut term: -gamma * w_ij * (x_i + x_j - 2 x_i x_j) ---
    for (i, j, data) in G.edges(data=True):
        w = data.get('weight', 1.0)
        linear[f"x{i}"] += -gamma * w
        linear[f"x{j}"] += -gamma * w
        key = (f"x{i}", f"x{j}")
        quadratic[key] = quadratic.get(key, 0.0) + 2 * gamma * w

    # --- Energy-alignment bias term: alpha * energy_i * x_i ---
    energies = nx.get_node_attributes(G, 'energy')
    for n, e in energies.items():
        linear[f"x{n}"] += alpha * e

    qp.minimize(linear=linear, quadratic=quadratic)
    return qp


def decode_solution(x: np.ndarray, G: nx.Graph) -> dict:
    """Map a bitstring solution back to donor/receiver role assignments."""
    nodes = list(G.nodes())
    roles = {nodes[i]: ("sink/receiver" if int(round(x[i])) == 1 else "source/donor")
             for i in range(len(nodes))}
    return roles


def objective_value(x: np.ndarray, G: nx.Graph, gamma: float = 1.0, alpha: float = 0.6) -> float:
    """Directly evaluate H(x) for a candidate bitstring (used by classical solvers)."""
    nodes = list(G.nodes())
    idx = {n: i for i, n in enumerate(nodes)}
    energies = nx.get_node_attributes(G, 'energy')

    cut_term = 0.0
    for (i, j, data) in G.edges(data=True):
        w = data.get('weight', 1.0)
        xi, xj = x[idx[i]], x[idx[j]]
        cut_term += w * (xi + xj - 2 * xi * xj)

    bias_term = sum(energies[n] * x[idx[n]] for n in nodes)
    return -gamma * cut_term + alpha * bias_term


if __name__ == "__main__":
    from network import generate_ldf_network
    G = generate_ldf_network()
    qp = build_qubo(G)
    print(qp.prettyprint())
