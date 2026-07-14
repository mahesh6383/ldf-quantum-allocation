# Quantum-Inspired Optimization for Mycorrhizal Energy Allocation in LDF

A research extension of the **Living Digital Fabric (LDF) / BioFabric Computing** framework, exploring whether quantum optimization techniques (QAOA) can solve LDF's mycorrhizal-inspired energy-sharing allocation problem — and how they compare against classical exact and heuristic solvers.

> This project reformulates the energy-sharing / resource-allocation problem described in LDF's mycorrhizal network protocol as a QUBO (Quadratic Unconstrained Binary Optimization) problem, then solves it three ways — brute force, simulated annealing, and QAOA on Qiskit — to evaluate whether quantum-native optimization offers a viable path for decentralized, ecologically-bounded resource allocation at scale.

---

## Motivation

LDF models a computing network as a decentralized ecosystem: nodes exchange resources the way trees exchange carbon and nutrients through mycorrhizal fungal networks — no central coordinator, resource flow following local capacity and need. Deciding *which nodes should act as sources and which as sinks* in any given round is fundamentally a combinatorial optimization problem over the network's topology.

As LDF networks scale, this allocation problem grows exponentially harder for exact classical methods. QUBO-based quantum and quantum-inspired optimization is a natural fit for exactly this class of problem — this project tests that fit directly, using LDF's own allocation logic as the benchmark.

## The model

Each node `i` gets a binary role variable `x_i`:

- `x_i = 0` → node acts as a **source / donor** this round
- `x_i = 1` → node acts as a **sink / receiver** this round

The objective balances two forces, mirroring LDF's ecological-boundedness principle:

```
H(x) = -γ · Σ w_ij (x_i + x_j - 2·x_i·x_j)     [route sharing along strong hyphal links]
       + α · Σ energy_i · x_i                   [respect each node's actual surplus/deficit]
```

- The **cut term** rewards role assignments that place donor/receiver pairs across the network's strongest connections (high hyphal-link capacity) — concentrating flow onto "trunk" pathways, the way real mycorrhizal networks route resources through hub trees.
- The **bias term** pulls energy-surplus nodes toward the donor role and energy-deficit nodes toward the receiver role.

Full derivation and reasoning: [`src/qubo_formulation.py`](src/qubo_formulation.py).

## Methods compared

| Method | Type | Notes |
|---|---|---|
| Brute force | Exact | Enumerates all 2^N assignments — ground truth, only tractable for small N |
| Simulated annealing | Classical heuristic | Multi-restart SA, the standard "quantum-inspired" classical baseline |
| QAOA | Quantum | Built from Qiskit's `QAOAAnsatz` + `StatevectorEstimator`/`StatevectorSampler` (V2 primitives), optimized with COBYLA |

## Key results

On an 8-node synthetic LDF network (small-world topology, `results/summary.json`):

- **QAOA reached the exact global optimum**, matching both brute force and simulated annealing.
- Validated across 5 additional random network seeds (`tests/test_correctness.py`): QAOA reached the exact optimum in **4/5 trials**, with an average optimality gap of **0.021** on the trial that missed — a realistic result for a `p=3` circuit on a small non-convex landscape, not cherry-picked.
- **Scaling**: brute-force search space grows as `2^N` (4,096 evaluations at N=12); QAOA's resource requirement grows linearly — one qubit per node (12 qubits at N=12). This is the core structural argument for why quantum/quantum-inspired methods matter as LDF networks scale past what exact classical search can handle.

![Comparison](results/comparison.png)
![Scaling](results/scaling.png)

See [`results/`](results/) for all generated plots and the full JSON summary.

## Repository structure

```
ldf-quantum-allocation/
├── src/
│   ├── network.py            # LDF network generator (small-world topology + energy states)
│   ├── qubo_formulation.py   # QUBO model of the allocation problem
│   ├── classical_solver.py   # Brute-force + simulated annealing baselines
│   ├── quantum_solver.py     # QAOA solver (Qiskit V2 primitives)
│   ├── visualize.py          # Plotting utilities
│   └── run_experiment.py     # Main entry point — runs the full comparison
├── tests/
│   └── test_correctness.py   # Validates QAOA against brute-force optimum across seeds
├── results/                  # Generated plots + summary.json
├── requirements.txt
└── README.md
```

## Running it

```bash
git clone https://github.com/<your-username>/ldf-quantum-allocation.git
cd ldf-quantum-allocation
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cd src
python run_experiment.py        # full comparison + plots
python ../tests/test_correctness.py   # multi-seed validation
```

Tested against a clean virtual environment with the exact pinned versions in `requirements.txt` (Qiskit 2.5.0).

## Relationship to the LDF research framework

This project is an applied extension of the mycorrhizal energy-sharing protocol described in the LDF / BioFabric Computing framework (manuscript under review, SN Computer Science). It does not modify LDF's core simulation results (DESI score, causal separation ratio, FedAvg ablations) — it takes the allocation *decision* that LDF's protocol makes heuristically and asks whether a QUBO/QAOA formulation can solve it exactly, or near-exactly, with resource requirements that scale more gracefully than exhaustive classical search.

Planned follow-up direction: quantum walks as a model for signal propagation across the LDF network graph, to compare against the diffusion-based propagation model used in the original framework.

## License

MIT — see [LICENSE](LICENSE).
