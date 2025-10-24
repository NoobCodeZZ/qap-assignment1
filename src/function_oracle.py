"""Function oracle construction for boolean functions."""

from __future__ import annotations

from typing import Dict, Sequence

from qiskit import QuantumCircuit

from .common import as_bitstring


def build_function_oracle(truth_table: Dict[Sequence[int | str], int]) -> QuantumCircuit:
    """Return a circuit that encodes the boolean function described by ``truth_table``."""

    if not truth_table:
        raise ValueError("Truth table must contain at least one entry.")

    normalized_mapping = {as_bitstring(key): value % 2 for key, value in truth_table.items()}

    key_lengths = {len(bits) for bits in normalized_mapping}
    if len(key_lengths) != 1:
        raise ValueError("All inputs in the truth table must have the same length.")

    num_inputs = key_lengths.pop()
    oracle = QuantumCircuit(num_inputs + 1, name="f_oracle")

    for bitstring, output in normalized_mapping.items():
        if output == 0:
            continue

        for qubit, bit in enumerate(bitstring):
            if bit == "0":
                oracle.x(qubit)

        oracle.mcx(list(range(num_inputs)), num_inputs)

        for qubit, bit in enumerate(bitstring):
            if bit == "0":
                oracle.x(qubit)

    return oracle
