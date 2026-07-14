"""
network.py
----------
Generates a synthetic LDF-style node network with a mycorrhizal-inspired
topology (small-world / hub-biased connectivity) and per-node energy
surplus/deficit values, analogous to the energy-sharing protocol described
in the LDF framework (Fig. 3, mycorrhizal energy-sharing protocol).

Each node represents a compute/ecological unit in the Living Digital Fabric.
Edge weights represent hyphal-link "sharing capacity" between nodes.
Node energy values represent surplus (positive, a "source") or
deficit (negative, a "sink") relative to the network's homeostatic baseline.
"""

import networkx as nx
import numpy as np


def generate_ldf_network(n_nodes: int = 8, seed: int = 42,
                          rewire_prob: float = 0.3,
                          k_neighbors: int = 3) -> nx.Graph:
    """
    Build a small-world graph (Watts-Strogatz) as a stand-in for a
    mycorrhizal hyphal network: mostly local connections with a few
    long-range shortcuts, mirroring real fungal network topology.

    Parameters
    ----------
    n_nodes : number of nodes in the network
    seed : RNG seed for reproducibility
    rewire_prob : probability of rewiring each edge (small-world parameter)
    k_neighbors : each node connected to k nearest neighbors initially

    Returns
    -------
    networkx.Graph with:
        - edge attribute 'weight' : sharing capacity in (0, 1]
        - node attribute 'energy' : surplus (+) / deficit (-) value
    """
    rng = np.random.default_rng(seed)

    if k_neighbors >= n_nodes:
        k_neighbors = max(2, n_nodes - 1)

    G = nx.watts_strogatz_graph(n=n_nodes, k=k_neighbors, p=rewire_prob, seed=seed)

    # Assign edge weights: hyphal link capacity, biased so a few links are
    # strong "trunk" connections (hub trees) and most are weaker feeder links.
    for (u, v) in G.edges():
        capacity = rng.beta(a=2, b=5)  # skewed toward smaller values, few strong links
        G.edges[u, v]['weight'] = round(float(capacity), 3)

    # Assign node energy surplus/deficit, roughly zero-sum to mimic a
    # conserved-resource ecosystem (what one node lacks, another has spare).
    raw = rng.normal(loc=0.0, scale=1.0, size=n_nodes)
    raw -= raw.mean()  # enforce approx zero-sum (conservation)
    for i, node in enumerate(G.nodes()):
        G.nodes[node]['energy'] = round(float(raw[i]), 3)

    return G


def network_summary(G: nx.Graph) -> dict:
    energies = nx.get_node_attributes(G, 'energy')
    weights = [d['weight'] for _, _, d in G.edges(data=True)]
    return {
        'n_nodes': G.number_of_nodes(),
        'n_edges': G.number_of_edges(),
        'total_energy': round(sum(energies.values()), 4),
        'donors': [n for n, e in energies.items() if e > 0],
        'receivers': [n for n, e in energies.items() if e < 0],
        'avg_edge_weight': round(float(np.mean(weights)), 3) if weights else 0.0,
    }


if __name__ == "__main__":
    G = generate_ldf_network()
    print(network_summary(G))
