"""Phase kickback oracle construction."""

from __future__ import annotations

import math

from qiskit import QuantumCircuit


def build_phase_kickback_oracle(theta: float) -> QuantumCircuit:
    """Return a single-qubit phase oracle implementing ``|1> -> exp(2*pi*i*theta)|1>``."""

    oracle = QuantumCircuit(1, name="phase_oracle")
    oracle.p(2 * math.pi * theta, 0)
    return oracle
