"""Deutsch-Jozsa algorithm implementation."""

from __future__ import annotations

from typing import Dict, Sequence

from qiskit import QuantumCircuit

from .common import AlgorithmResult, as_bitstring, simulate
from .function_oracle import build_function_oracle


def run_deutsch_jozsa(
    truth_table: Dict[Sequence[int | str], int], shots: int = 1024
) -> AlgorithmResult:
    """Execute the Deutsch-Jozsa algorithm using the provided function oracle."""

    normalized_mapping = {as_bitstring(key): value % 2 for key, value in truth_table.items()}
    num_inputs = len(next(iter(normalized_mapping)))

    qc = QuantumCircuit(num_inputs + 1, num_inputs)
    qc.x(num_inputs)
    qc.h(range(num_inputs + 1))

    oracle_gate = build_function_oracle(normalized_mapping).to_gate(label="U_f")
    qc.append(oracle_gate, range(num_inputs + 1))

    qc.h(range(num_inputs))
    qc.measure(range(num_inputs), range(num_inputs))

    counts = simulate(qc, shots=shots)
    best_outcome = max(counts, key=counts.get)
    observed = "constant" if best_outcome == "0" * num_inputs else "balanced"
    expectation = (
        "constant" if len({value for value in normalized_mapping.values()}) == 1 else "balanced"
    )

    return AlgorithmResult(
        algorithm="Deutsch-Jozsa",
        counts=counts,
        expectation=expectation,
        observed=observed,
        shots=shots,
        circuit=qc,
    )
