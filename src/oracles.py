"""Entry point for orchestrating the oracle demonstrations."""

from __future__ import annotations

import os

import matplotlib.pyplot as plt
from qiskit.visualization import plot_histogram

from .common import display_result
from .bernstein_vazirani import run_bernstein_vazirani
from .deutsch_jozsa import run_deutsch_jozsa
from .grover import run_grover

__all__ = [
    "run_deutsch_jozsa",
    "run_grover",
    "run_bernstein_vazirani",
]


def main() -> None:
    """Run all oracle demonstrations when executed as a script."""

    output_dir = "plots"
    os.makedirs(output_dir, exist_ok=True)

    dj_truth_table = {"00": 0, "01": 1, "10": 1, "11": 0}
    dj_result = run_deutsch_jozsa(dj_truth_table)
    display_result(dj_result)
    figure = plot_histogram(dj_result.counts, title="Deutsch-Jozsa")
    figure.savefig(os.path.join(output_dir, "deutsch_jozsa.png"))
    plt.show()
    plt.close(figure)

    grover_states = ["101"]
    grover_result = run_grover(grover_states, iterations=1, shots=2048)
    display_result(grover_result)
    figure = plot_histogram(grover_result.counts, title="Grover Search")
    figure.savefig(os.path.join(output_dir, "grover_search.png"))
    plt.show()
    plt.close(figure)

    secret = "1101"
    bv_result = run_bernstein_vazirani(secret, shots=2048)
    display_result(bv_result)
    figure = plot_histogram(bv_result.counts, title="Bernstein-Vazirani")
    figure.savefig(os.path.join(output_dir, "bernstein_vazirani.png"))
    plt.show()
    plt.close(figure)


if __name__ == "__main__":
    main()
