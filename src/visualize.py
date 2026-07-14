"""
visualize.py
-------------
Plotting utilities for the LDF mycorrhizal allocation project:
  - network + role-assignment visualization
  - QAOA convergence curve
  - classical vs quantum comparison bar chart
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np


def plot_network_allocation(G: nx.Graph, roles: dict, title: str, save_path: str):
    fig, ax = plt.subplots(figsize=(7, 6))
    pos = nx.spring_layout(G, seed=7)

    donor_nodes = [n for n, r in roles.items() if "donor" in r]
    sink_nodes = [n for n, r in roles.items() if "receiver" in r]

    weights = [G.edges[e]['weight'] for e in G.edges()]
    nx.draw_networkx_edges(G, pos, ax=ax, width=[3 * w for w in weights],
                            edge_color="#999999", alpha=0.6)

    nx.draw_networkx_nodes(G, pos, nodelist=donor_nodes, node_color="#4CAF50",
                            node_size=800, label="Donor (source)", ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=sink_nodes, node_color="#E67E22",
                            node_size=800, label="Receiver (sink)", ax=ax)

    labels = {n: f"{n}\n({G.nodes[n]['energy']:+.2f})" for n in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=8, ax=ax)

    ax.set_title(title, fontsize=13)
    ax.legend(scatterpoints=1, loc="upper right")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)


def plot_convergence(history: list, title: str, save_path: str):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(history, color="#3F51B5", linewidth=1.5)
    ax.set_xlabel("COBYLA iteration")
    ax.set_ylabel("Expected Hamiltonian energy")
    ax.set_title(title, fontsize=13)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)


def plot_comparison_bar(results: list, save_path: str):
    """results: list of dicts each with 'method', 'best_value', 'runtime_sec'"""
    methods = [r["method"] for r in results]
    values = [r["best_value"] for r in results]
    runtimes = [r["runtime_sec"] for r in results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    bars1 = ax1.bar(methods, values, color=["#607D8B", "#2196F3", "#9C27B0"][:len(methods)])
    ax1.set_ylabel("Objective value H(x)  (lower = better)")
    ax1.set_title("Solution quality")
    ax1.tick_params(axis='x', rotation=20)
    for b, v in zip(bars1, values):
        ax1.text(b.get_x() + b.get_width() / 2, v, f"{v:.3f}",
                  ha="center", va="bottom" if v >= 0 else "top", fontsize=9)

    bars2 = ax2.bar(methods, runtimes, color=["#607D8B", "#2196F3", "#9C27B0"][:len(methods)])
    ax2.set_ylabel("Runtime (seconds)")
    ax2.set_title("Runtime comparison")
    ax2.tick_params(axis='x', rotation=20)
    for b, v in zip(bars2, runtimes):
        ax2.text(b.get_x() + b.get_width() / 2, v, f"{v:.3f}",
                  ha="center", va="bottom", fontsize=9)

    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)


def plot_scaling(sizes: list, brute_evals: list, sa_evals: list, qaoa_qubits: list, save_path: str):
    """Show how problem-space size scales for each approach as N grows."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(sizes, brute_evals, "o-", label="Brute force (2^N evaluations)", color="#607D8B")
    ax.plot(sizes, sa_evals, "s-", label="Simulated annealing (evaluations)", color="#2196F3")
    ax.plot(sizes, qaoa_qubits, "^-", label="QAOA (qubits used)", color="#9C27B0")
    ax.set_yscale("log")
    ax.set_xlabel("Number of LDF nodes (N)")
    ax.set_ylabel("Resource / search-space size (log scale)")
    ax.set_title("How solver cost scales with network size")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
