"""
quantum_solver.py
------------------
Solves the mycorrhizal allocation QUBO using QAOA (Quantum Approximate
Optimization Algorithm), built directly from Qiskit's modern building
blocks:

  QuadraticProgram --(to_ising)--> Ising Hamiltonian (SparsePauliOp)
       --> QAOAAnsatz circuit --> StatevectorEstimator (cost eval)
       --> scipy COBYLA (classical parameter optimizer)
       --> StatevectorSampler (final bitstring sampling)

This avoids the older `qiskit-algorithms` QAOA wrapper, which still
expects the deprecated V1 primitive interface removed in Qiskit 2.x.
Building QAOA from primitives directly is also the more transparent,
more current approach -- and it's what you'll see in Qiskit's own
current tutorials.

QAOA itself: a parameterized circuit alternates a "cost" layer
(encoding the problem Hamiltonian) and a "mixer" layer (driving
exploration across bitstrings), for `reps` repetitions. A classical
optimizer tunes the circuit's angles to minimize the expected energy
-- a hybrid quantum-classical optimization loop.
"""

import time
import numpy as np
from scipy.optimize import minimize

from qiskit.circuit.library import QAOAAnsatz
from qiskit.primitives import StatevectorEstimator, StatevectorSampler
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.converters import QuadraticProgramToQubo


def qaoa_solve(qp: QuadraticProgram, reps: int = 2, seed: int = 42,
               maxiter: int = 150) -> dict:
    """
    Solve a QuadraticProgram with QAOA on Qiskit's statevector-based
    V2 primitives (exact simulation, no shot noise -- appropriate for
    the small problem sizes used here).

    Parameters
    ----------
    qp : the QUBO problem (from qubo_formulation.build_qubo)
    reps : number of QAOA layers (p). Higher = more expressive, slower.
    seed : RNG seed for reproducibility
    maxiter : max iterations for the classical COBYLA optimizer

    Returns
    -------
    dict with best bitstring, objective value, runtime, and
    convergence history (for plotting).
    """
    rng = np.random.default_rng(seed)

    # QuadraticProgramToQubo ensures the problem is in pure QUBO form,
    # then to_ising() gives the Hamiltonian + a constant offset.
    conv = QuadraticProgramToQubo()
    qubo = conv.convert(qp)
    hamiltonian, offset = qubo.to_ising()

    ansatz = QAOAAnsatz(cost_operator=hamiltonian, reps=reps)
    ansatz = ansatz.decompose(reps=2)  # flatten for the estimator

    estimator = StatevectorEstimator()
    sampler = StatevectorSampler()

    history = []

    def cost_fn(params):
        job = estimator.run([(ansatz, hamiltonian, params)])
        energy = job.result()[0].data.evs
        history.append(float(energy))
        return float(energy)

    x0 = rng.uniform(0, np.pi, size=ansatz.num_parameters)

    t0 = time.perf_counter()
    opt_result = minimize(cost_fn, x0, method="COBYLA",
                           options={"maxiter": maxiter})
    elapsed = time.perf_counter() - t0

    # Sample the optimized circuit to get the most probable bitstring
    bound = ansatz.assign_parameters(opt_result.x)
    bound.measure_all()
    job = sampler.run([bound], shots=2048)
    counts = job.result()[0].data.meas.get_counts()
    best_bitstring = max(counts, key=counts.get)

    # Qiskit bit ordering is little-endian (rightmost char = qubit 0)
    best_x = np.array([int(b) for b in reversed(best_bitstring)], dtype=float)

    return {
        "method": f"QAOA (p={reps})",
        "best_x": best_x,
        "best_bitstring": best_bitstring,
        "counts": counts,
        "runtime_sec": round(elapsed, 5),
        "convergence_history": history,
        "n_qubits": hamiltonian.num_qubits,
        "optimizer_iterations": opt_result.nfev,
    }


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from network import generate_ldf_network
    from qubo_formulation import build_qubo, objective_value

    G = generate_ldf_network(n_nodes=6)  # smaller for a quick smoke test
    qp = build_qubo(G)
    res = qaoa_solve(qp, reps=2, maxiter=100)
    print("QAOA best bitstring:", res["best_bitstring"])
    print("QAOA best x:", res["best_x"])
    print("True QUBO objective at that x:", objective_value(res["best_x"], G))
    print("Runtime:", res["runtime_sec"], "sec")
    print("Convergence steps recorded:", len(res["convergence_history"]))
