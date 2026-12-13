from pathlib import Path

import matplotlib.pyplot as plt
from qiskit import (  # Imports circuit class and circuit compiler
    QuantumCircuit,
    transpile,
)
from qiskit.visualization import (
    plot_histogram,  # Imports measurement histogram function
)
from qiskit_aer import AerSimulator  # Imports the local simulator

# Imports tools for constructing a noise model
from qiskit_aer.noise import NoiseModel, depolarizing_error


def main():
    # Create the output folder
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Define the simulation settings
    shots = 4096
    seed = 2026
    p1 = 0.02  # Sets the depolarizing strength for single qubit gate operations
    p2 = 0.10  # Sets the depolarizing strength for two-qubit gate operations

    # Construct Bell state circuit
    bell_circuit = QuantumCircuit(2)
    bell_circuit.h(0)
    bell_circuit.cx(0, 1)
    bell_circuit.measure_all()

    # Run ideal simulation
    ideal_simulator = AerSimulator()
    # Compiles the circuit for ideal simulator
    ideal_compiled = transpile(bell_circuit, ideal_simulator)
    # Runs the ideal circuit
    ideal_job = ideal_simulator.run(ideal_compiled, shots=shots, seed_simulator=seed)
    ideal_result = ideal_job.result()  # Retrieves the completed simulation results
    ideal_counts = ideal_result.get_counts()  # Retrieves the measurement counts

    # Construct the depolarizing errors
    # Creates a depolarizing channel for one-qubit gates
    one_qubit_error = depolarizing_error(p1, 1)
    # Creates a depolarizing channel for two-qubit gates
    two_qubit_error = depolarizing_error(p2, 2)

    # Construct the noise model
    noise_model = NoiseModel()  # Creates an initially empty Aer noise model
    # Adds the one-qubit error to common one-qubit instructions
    noise_model.add_all_qubit_quantum_error(one_qubit_error, ["h", "x", "rz", "sx"])
    # Adds the two-qubit error to every controlled-X instruction
    noise_model.add_all_qubit_quantum_error(two_qubit_error, ["cx"])

    # Run the noisy simulation
    # Creates an Aer simulator containing the noise model
    noisy_simulator = AerSimulator(noise_model=noise_model)
    # Compiles the circuit without gate optimization
    noisy_compiled = transpile(bell_circuit, noisy_simulator, optimization_level=0)
    # Runs the circuit with the simulated noise
    noisy_job = noisy_simulator.run(noisy_compiled, shots=shots, seed_simulator=seed)
    noisy_result = noisy_job.result()  # Retrieves the simulation results
    noisy_counts = noisy_result.get_counts()  # Retrieves the measurement counts

    # Calculate the Bell state success probabilities
    # Counts ideal shots with the expected correlated outcomes
    ideal_successes = ideal_counts.get("00", 0) + ideal_counts.get("11", 0)
    # Converts the successful shots into a probability
    ideal_success_probability = ideal_successes / shots

    # Counts noisy shots with the expected correlated outcomes
    noisy_successes = noisy_counts.get("00", 0) + noisy_counts.get("11", 0)
    # Converts the successful shots into a probability.
    noisy_success_probability = noisy_successes / shots

    # Print the numerical results
    # Prints the count dictionary from the ideal simulation
    print("Ideal counts:", ideal_counts)
    # Prints the count dictionary from the noisy simulation
    print("Noisy counts:", noisy_counts)
    # Prints the ideal success probability
    print(f"Ideal Bell success probability: {ideal_success_probability:.4f}")
    # Prints the noisy success probability
    print(f"Noisy Bell success probability: {noisy_success_probability:.4f}")

    # Create comparison histogram
    # Creates a grouped histogram comparing ideal and noisy counts
    histogram_figure = plot_histogram(
        [ideal_counts, noisy_counts],
        legend=["Ideal", "Depolarizing noise"],
        color=["navy", "darkorange"],
        figsize=(8, 5),
    )
    # Retrieves the plotting axes from histogram figure
    histogram_axis = histogram_figure.axes[0]
    histogram_axis.set_title("Ideal and Noisy Bell-State Measurements")  # Upper title
    histogram_axis.set_ylabel("Number of measurements")  # Label vertical axis
    histogram_axis.grid(axis="y", alpha=0.25)  # Add horizontal grid
    histogram_figure.tight_layout()  # Adjust spacing so labels are not clipped

    # Save the comparison histogram
    histogram_file = figure_folder / "ideal_vs_noisy_bell.png"
    histogram_figure.savefig(histogram_file, dpi=300, bbox_inches="tight")
    print(f"\nHistogram saved to: {histogram_file}")

    # Draw and save Bell-state circuit
    circuit_figure = bell_circuit.draw(output="mpl", fold=-1)
    circuit_figure.suptitle("Bell-State circuit used in both simulations", fontsize=14)

    circuit_file = figure_folder / "noisy_bell_circuit.png"
    circuit_figure.savefig(circuit_file, dpi=300, bbox_inches="tight")

    # Display the results
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
