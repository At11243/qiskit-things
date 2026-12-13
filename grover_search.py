from pathlib import Path

import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile

# Imports Qiskit's Grover-operator constructor.
from qiskit.circuit.library import grover_operator
from qiskit_aer import AerSimulator


def main():
    # Create the output folder
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Define the simulation settings
    shots = 1024
    seed = 2026

    # Construct the phase oracle
    # Creates the two-qubit circuit that will act as the oracle
    oracle = QuantumCircuit(2, name="Oracle")
    # Changes the sign of the |11> amplitude while leaving the other basis states
    # alone
    oracle.cz(0, 1)

    # Construct the Grover operator
    # Combines the phase oracle with Grover's diffusion operation
    grover_iteration = grover_operator(oracle)

    # Construct the complete Grover circuit
    grover_circuit = QuantumCircuit(2)
    # Places both qubits into an equal superposition of 00,01,10 and 11
    grover_circuit.h(range(2))
    # Applies one complete Grover iteration to the superposition
    grover_circuit.compose(grover_iteration, inplace=True)
    grover_circuit.measure_all()  # Measures both qubits and creates classical bits

    # Create the ideal simulator
    simulator = AerSimulator()

    # Compile and run the Grover circuit
    compiled_circuit = transpile(grover_circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots, seed_simulator=seed)
    result = job.result()
    counts = result.get_counts()

    # Calculate the search success probability
    # Retrieves the number of times the marked state 11 was measured
    marked_counts = counts.get("11", 0)
    success_probability = marked_counts / shots

    # Print the results
    print("Grover measurement counts:", counts)
    print(f"Probability of measuring the marked state 11: {success_probability:.4f}")

    # Prepare all four possible outcomes for plotting
    basis_state = ["00", "01", "10", "11"]  # Lists all measurement outcomes
    # Retrieves each count and uses zero for unobserved states
    state_counts = [counts.get(state, 0) for state in basis_state]

    # Create the Grover histogram
    # Creates the histogram figure and plotting axis
    histogram_figure, histogram_axis = plt.subplots(figsize=(8, 5))
    # Draws one bar for each possible state
    bars = histogram_axis.bar(basis_state, state_counts, color="seagreen")
    histogram_axis.bar_label(
        bars, padding=3
    )  # Places the numerical count above each bar
    histogram_axis.set_title("Grover search result for marked state |11>")
    histogram_axis.set_xlabel("Measured computational-basis state")
    histogram_axis.set_ylabel("Number of measurements")
    # Leaves space above the tallest bar for numerical label
    histogram_axis.set_ylim(0, shots * 1.08)
    histogram_axis.grid(axis="y", alpha=0.25)
    histogram_figure.tight_layout()

    # Save the Grover histogram
    histogram_file = figure_folder / "grover_counts.png"
    histogram_figure.savefig(histogram_file, dpi=300, bbox_inches="tight")
    print(f"\nHistogram saved to: {histogram_file}")

    # Draw the high-level Grover circuit
    # Draws the circuit before further decomposition
    high_level_figure = grover_circuit.draw(output="mpl", fold=-1)
    high_level_figure.suptitle("High-level two-qubit Grover circuit", fontsize=14)

    # Save the high-level circuit
    high_level_file = figure_folder / "grover_high_level_circuit.png"
    high_level_figure.savefig(high_level_file, dpi=300, bbox_inches="tight")

    # Decompose the Grover operator
    decomposed_circuit = grover_circuit.decompose(reps=2)

    # Draw and save the decomposed circuit
    decomposed_figure = decomposed_circuit.draw(output="mpl", fold=-1)
    decomposed_figure.suptitle("Decomposed two-qubit Grover circuit", fontsize=14)

    decomposed_file = figure_folder / "grover_decomposed_circuit.png"
    decomposed_figure.savefig(decomposed_file, dpi=300, bbox_inches="tight")
    print(f"Decomposed circuit saved to: {decomposed_file}")

    # Display the results
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
