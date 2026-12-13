# This program applies the Fourier transform and its inverse to verify that the
# original input state is recovered

from pathlib import Path

import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile

# Imports Qiskit's quantum Fourier transform gate
from qiskit.circuit.library import QFTGate
from qiskit_aer import AerSimulator


def main():
    # Create output folder
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Define the simulation settings
    number_of_qubits = 3  # Sets the number of qubits used in the Fourier transform
    shots = 1024  # Sets the number of simulated measurements
    seed = 2026  # Seeds the simulator seed

    # Construct the QFT and the inverse-QFT gates
    qft_gate = QFTGate(number_of_qubits)  # Creates a three-qubit QFT gate
    inverse_qft_gate = qft_gate.inverse()  # Creates the inverse QFT gate

    # Construct the complete round trip circuit
    # Creates a quantum circuit containing three qubits
    qft_circuit = QuantumCircuit(number_of_qubits)
    qft_circuit.x(
        0
    )  # Changes qubit zero from 0 to one and prepares the displayed state |001>
    # Applies the QFT gate to all three qubits
    qft_circuit.append(qft_gate, range(number_of_qubits))
    # Applies the inverse QFT to all three qubits
    qft_circuit.append(inverse_qft_gate, range(number_of_qubits))
    qft_circuit.measure_all()  # Measures every qubit and creates classical measurement bits

    # Create the simulator
    simulator = AerSimulator()

    # Compile and run the circuit
    compiled_circuit = transpile(qft_circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots, seed_simulator=seed)
    result = job.result()
    counts = result.get_counts()

    # Calculate the round trip success probability
    # Retrieves the number of times the original state was recovered
    recovered_counts = counts.get("001", 0)
    success_probability = recovered_counts / shots

    # Print the results
    print("QFT round trip counts:", counts)
    print(f"Probability of recovering |001>: {success_probability:.4f}")

    # Prepare all eight basis states for plotting
    # Creates the labels 000 through 111
    basis_states = [format(number, "03b") for number in range(8)]
    # Retrieves each count and uses zero for absent states
    state_counts = [counts.get(state, 0) for state in basis_states]
    # Highlights the expected state
    bar_colors = [
        "darkorange" if state == "001" else "lightsteelblue" for state in basis_states
    ]

    # Create the measurement histogram
    histogram_figure, histogram_axis = plt.subplots(figsize=(9, 5))
    bars = histogram_axis.bar(basis_states, state_counts, color=bar_colors)
    histogram_axis.bar_label(bars, padding=3)
    histogram_axis.set_title("QFT Followed by Inverse QFT")
    histogram_axis.set_xlabel("Measured computational-basis state")
    histogram_axis.set_ylabel("Number of measurements")
    histogram_axis.set_ylim(0, shots * 1.08)
    histogram_axis.grid(axis="y", alpha=0.25)
    histogram_figure.tight_layout()

    # Save measurement histogram
    histogram_file = figure_folder / "qft_round_trip_counts.png"
    histogram_figure.savefig(histogram_file, dpi=300, bbox_inches="tight")
    print(f"\nHistogram saved to: {histogram_file}")

    # Draw the high level QFT circuit
    high_level_figure = qft_circuit.draw(output="mpl", fold=-1)
    high_level_figure.suptitle("QFT and Inverse-QFT round trip", fontsize=14)

    # Save the high level circuit
    high_level_file = figure_folder / "qft_round_trip_circuit.png"
    high_level_figure.savefig(high_level_file, dpi=300, bbox_inches="tight")

    # Decompose the QFT circuit
    # Expands the QFT blocks into lower level gates
    decomposed_circuit = qft_circuit.decompose(reps=2)

    # Draw and save the decomposed circuit
    decomposed_figure = decomposed_circuit.draw(output="mpl", fold=-1)
    decomposed_figure.suptitle("Decomposed QFT and Inverse-QFT circuit", fontsize=14)

    decomposed_file = figure_folder / "qft_round_trip_decomposed.png"
    decomposed_figure.savefig(decomposed_file, dpi=300, bbox_inches="tight")

    # Display the results
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
