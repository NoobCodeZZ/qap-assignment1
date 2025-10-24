"""Shared utilities for the quantum oracle demonstrations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Sequence

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


SIMULATOR = AerSimulator()


@dataclass
class AlgorithmResult:
    """Container for simulation outcomes returned by helper functions."""

    algorithm: str
    counts: Dict[str, int]
    expectation: str
    observed: str
    shots: int
    circuit: QuantumCircuit


def simulate(circuit: QuantumCircuit, shots: int = 1024) -> Dict[str, int]:
    """Run ``circuit`` on the Aer simulator and return raw counts."""

    compiled = transpile(circuit, SIMULATOR)
    result = SIMULATOR.run(compiled, shots=shots).result()
    return result.get_counts()


def as_bitstring(bits: Sequence[int | str]) -> str:
    """Normalize an iterable of bits into a string of ``0`` and ``1``."""

    normalized = []
    for bit in bits:
        if isinstance(bit, str):
            if bit not in {"0", "1"}:
                raise ValueError(f"Invalid bit value {bit!r}; expected '0' or '1'.")
            normalized.append(bit)
        else:
            normalized.append("1" if int(bit) % 2 else "0")
    return "".join(normalized)


def _matches_expectation(expectation: str, observed: str, tolerance: float = 1e-3) -> bool:
    """Return ``True`` when ``observed`` agrees with ``expectation`` within tolerance."""

    exp = expectation.strip()
    obs = observed.strip()

    if exp == obs:
        return True

    try:
        exp_val = float(exp)
        obs_val = float(obs)
    except ValueError:
        if "," in exp:
            allowed = {value.strip() for value in exp.split(",")}
            return obs in allowed
        return False

    return abs(exp_val - obs_val) <= tolerance


def display_result(result: AlgorithmResult) -> None:
    """Pretty-print simulation results to stdout."""

    ordered_counts = dict(sorted(result.counts.items(), key=lambda item: item[0]))
    print(f"\n=== {result.algorithm} ===")
    print(f"Shots: {result.shots}")
    print(f"Expected: {result.expectation}")
    print(f"Observed: {result.observed}")
    print(f"Status: {'PASS' if _matches_expectation(result.expectation, result.observed) else 'FAIL'}")
    print(f"Counts: {ordered_counts}")
