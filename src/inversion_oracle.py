"""Amplitude inversion oracle used by Grover's search."""

from __future__ import annotations

from typing import Iterable, List, Sequence

from qiskit import QuantumCircuit

from .common import as_bitstring


def build_inversion_oracle(
    marked_states: Iterable[Sequence[int | str]], num_qubits: int | None = None
) -> QuantumCircuit:
    """Return a phase-flip oracle that inverts the amplitude of ``marked_states``."""

    normalized_states: List[str] = [as_bitstring(state) for state in marked_states]
    if not normalized_states:
        raise ValueError("At least one marked state is required.")

    lengths = {len(state) for state in normalized_states}
    if len(lengths) != 1:
        raise ValueError("All marked states must share the same register size.")

    register_size = lengths.pop()
    if num_qubits is None:
        num_qubits = register_size
    if num_qubits != register_size:
        raise ValueError("num_qubits does not match the length of marked states.")

    oracle = QuantumCircuit(num_qubits, name="grover_oracle")

    for bitstring in normalized_states:
        for qubit, bit in enumerate(bitstring):
            if bit == "0":
                oracle.x(qubit)

        # Apply a multi-controlled Z (MCZ) gate
        if num_qubits == 1:
            oracle.z(0)  # For n=1, MCZ is just a Z gate
        else:
            oracle.h(num_qubits - 1)
            oracle.mcx(list(range(num_qubits - 1)), num_qubits - 1)
            oracle.h(num_qubits - 1)

        for qubit, bit in enumerate(bitstring):
            if bit == "0":
                oracle.x(qubit)

    return oracle
