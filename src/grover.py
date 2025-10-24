"""Grover's algorithm using the inversion oracle."""

from __future__ import annotations

import math
from typing import Iterable, List, Sequence

from qiskit import QuantumCircuit

from .common import AlgorithmResult, as_bitstring, simulate
from .inversion_oracle import build_inversion_oracle


def build_diffusion_operator(num_qubits: int) -> QuantumCircuit:
    """Construct the Grover diffusion operator for ``num_qubits`` qubits."""

    if num_qubits < 1:
        raise ValueError("Diffusion operator requires at least one qubit.")

    diffusion = QuantumCircuit(num_qubits, name="diffusion")
    diffusion.h(range(num_qubits))
    diffusion.x(range(num_qubits))

    if num_qubits == 1:
        diffusion.z(0)
    else:
        diffusion.h(num_qubits - 1)
        diffusion.mcx(list(range(num_qubits - 1)), num_qubits - 1)
        diffusion.h(num_qubits - 1)

    diffusion.x(range(num_qubits))
    diffusion.h(range(num_qubits))

    return diffusion


def run_grover(
    marked_states: Iterable[Sequence[int | str]],
    iterations: int | None = None,
    shots: int = 1024,
) -> AlgorithmResult:
    """Run Grover's search for the provided ``marked_states``."""

    normalized_states: List[str] = [as_bitstring(state) for state in marked_states]
    if not normalized_states:
        raise ValueError("At least one marked state must be supplied.")

    num_qubits = len(normalized_states[0])
    unique_states = set(normalized_states)

    if iterations is None:
        iterations = max(
            1,
            int(
                math.floor((math.pi / 4) * math.sqrt(2**num_qubits / len(unique_states)))
            ),
        )

    oracle_gate = build_inversion_oracle(unique_states, num_qubits).to_gate(label="Oracle")
    diffusion_gate = build_diffusion_operator(num_qubits).to_gate(label="Diffusion")

    qc = QuantumCircuit(num_qubits, num_qubits)
    qc.h(range(num_qubits))

    for _ in range(iterations):
        qc.append(oracle_gate, range(num_qubits))
        qc.append(diffusion_gate, range(num_qubits))

    qc.measure(range(num_qubits), range(num_qubits))

    counts = simulate(qc, shots=shots)
    best_outcome = max(counts, key=counts.get)
    observed_state = best_outcome[::-1]

    return AlgorithmResult(
        algorithm="Grover Search",
        counts=counts,
        expectation=", ".join(sorted(unique_states)),
        observed=observed_state,
        shots=shots,
        circuit=qc,
    )
