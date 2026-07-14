# Portfolio post — Quantum-Inspired Optimization for Mycorrhizal Energy Allocation

## Option A — LinkedIn (professional, research-aligned)

Extending my Living Digital Fabric (LDF) research with quantum optimization.

LDF models decentralized computing as an ecosystem — nodes sharing resources the way trees trade nutrients through mycorrhizal fungal networks, no central coordinator, just local capacity and need. But deciding which nodes act as sources and which as sinks in any given round is a hard combinatorial problem, one that gets exponentially harder as the network scales.

So I asked: can quantum optimization solve LDF's own allocation logic better than classical search?

I reformulated the mycorrhizal energy-sharing decision as a QUBO (Quadratic Unconstrained Binary Optimization) problem — balancing two forces: route sharing along the network's strongest connections, and respect each node's actual energy surplus or deficit. Then I solved it three ways: brute-force exact search, simulated annealing, and QAOA (Quantum Approximate Optimization Algorithm) on Qiskit.

Results: QAOA matched the exact global optimum on the primary test network, and reached it in 4 of 5 additional randomized trials — a realistic, non-cherry-picked outcome for a shallow quantum circuit. More importantly, the scaling comparison makes the real case: brute-force search space doubles with every added node, while QAOA's resource requirement grows linearly, one qubit per node. That gap is exactly why quantum-native optimization becomes relevant as decentralized networks like LDF scale past what exhaustive classical search can handle.

Full writeup, code, and validation tests: [GitHub link]
Live results page: [GitHub Pages link]

This sits alongside LDF's ongoing review at SN Computer Science and builds toward a broader question I'm chasing: where do biological network principles and quantum computation actually converge, beyond the metaphor?

#QuantumComputing #Qiskit #DecentralizedSystems #Research

---

## Option B — Shorter / more casual version

Been extending my LDF (Living Digital Fabric) research into quantum computing territory.

The core LDF idea: computing networks that share resources like trees share nutrients through fungal networks — decentralized, no central coordinator. The question I tackled: is deciding who shares with whom actually a quantum optimization problem?

Turned it into a QUBO, ran it through QAOA on Qiskit, benchmarked against brute-force and simulated annealing. QAOA hit the exact optimal solution — and the bigger finding is how the *resource cost* scales: classical exact search doubles in cost with every node added, QAOA scales linearly. That's the argument for why this matters as networks grow.

Code + results: [GitHub link]

---

## Notes on both drafts

- Replace `[GitHub link]` and `[GitHub Pages link]` with your actual repo and pages URLs once pushed.
- Both versions lead with the *research question*, not the tech stack — recruiters and academic reviewers respond better to "here's a real problem I solved" than "I used Qiskit."
- The 4/5 optimal result is deliberately included rather than rounded up to "100% success" — an honest partial result reads as more credible to anyone technical who checks your repo, and it's the kind of nuance that belongs in a paper's results section.
- If posting alongside the LDF paper's Springer Nature review, consider explicitly noting this is a *parallel extension*, not a change to the submitted manuscript's core results — keeps the two efforts cleanly separated for anyone tracking the review.
