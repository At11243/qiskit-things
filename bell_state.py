from pathlib import Path

import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator


def main():
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Build the Bell-state Circuit
    qc = QuantumCircuit(2)  # Creates two qubits, both in state |0>
    qc.h(0)  # Maps qubit zero to the state (|0> + |1>)/\sqrt{2}
    # Uses qubit zero as a control, and qubit one as a target to produce the state
    # (|00> + |11>) / \sqrt{2}
    qc.cx(0, 1)
    # Adds one classical measurement bit for each qubit in the quantum circuit. This
    # bit stores the measurements
    qc.measure_all()

    # Draw and save the circuit
    circuit_figure = qc.draw(
        output="mpl"
    )  # Use Matplotlib to render image of quantum circuit
    circuit_figure.savefig(
        figure_folder / "bell_circuit.png",  # Name of file
        dpi=300,  # Resolution
        bbox_inches="tight",  # Border space
    )

    # Run the circuit
    simulator = AerSimulator()  # The local simulator that is installed with Qiskit-aer
    # Passes our circuit through the transpiler which encodes the circuit into
    # readable code for the simulator
    compiled_circuit = transpile(qc, simulator)

    result = simulator.run(
        compiled_circuit,  # Backend compatible circuit
        shots=1024,  # How many samples to take
        seed_simulator=2026,  # Random number seed
    ).result()

    # Gets the number of measurements of a specific state when collapsed under
    # observation
    counts = result.get_counts()
    print(counts)

    # Create and save the histogram
    histogram_figure = plot_histogram(counts, title="Bell-State Measurement Results")

    histogram_figure.savefig(
        figure_folder / "bell_histogram.png", dpi=300, bbox_inches="tight"
    )

    # Display both figures
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
