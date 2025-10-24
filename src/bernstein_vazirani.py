"""Bernstein-Vazirani algorithm implementation."""

from __future__ import annotations

from typing import Iterable

from qiskit import QuantumCircuit

from .common import AlgorithmResult, as_bitstring, simulate
from .function_oracle import build_function_oracle


def secret_to_truth_table(secret: Iterable[int | str]) -> dict[str, int]:
    """Build the truth table for the inner-product oracle defined by ``secret``."""

    bitstring = as_bitstring(secret)
    num_bits = len(bitstring)
    truth_table = {}
    for index in range(2**num_bits):
        input_bits = format(index, f"0{num_bits}b")
        inner_product = sum(int(a) * int(b) for a, b in zip(input_bits, bitstring)) % 2
        truth_table[input_bits] = inner_product
    return truth_table


def run_bernstein_vazirani(secret: Iterable[int | str], shots: int = 1024) -> AlgorithmResult:
    """Recover ``secret`` using the Bernstein-Vazirani algorithm."""

    bitstring = as_bitstring(secret)
    num_bits = len(bitstring)
    truth_table = secret_to_truth_table(bitstring)

    qc = QuantumCircuit(num_bits + 1, num_bits)
    qc.x(num_bits)
    qc.h(range(num_bits + 1))

    oracle_gate = build_function_oracle(truth_table).to_gate(label="U_s")
    qc.append(oracle_gate, range(num_bits + 1))

    qc.h(range(num_bits))
    qc.measure(range(num_bits), range(num_bits))

    counts = simulate(qc, shots=shots)
    best_outcome = max(counts, key=counts.get)

    return AlgorithmResult(
        algorithm="Bernstein-Vazirani",
        counts=counts,
        expectation=bitstring,
        observed=best_outcome[::-1],
        shots=shots,
        circuit=qc,
    )
