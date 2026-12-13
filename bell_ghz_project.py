# Bell and GHZ states under depolarizing noise

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# Imports tools for constructing noise models
from qiskit_aer.noise import NoiseModel, depolarizing_error


def make_entangled_state(number_of_qubits):
    """Prepare a Bell pair or a larger GHZ state and measure every qubit."""
    circuit = QuantumCircuit(number_of_qubits)
    circuit.h(0)  # Put qubit zero into an equal superposition of zero and one.
    for target_qubit in range(1, number_of_qubits):
        # Correlate each remaining qubit with the same control.
        circuit.cx(0, target_qubit)
    circuit.measure_all()  # Add one classical bit for each measurement.
    return circuit


def cx_depolarizing_strength(h_strength):
    # Make CX gates noisier than H gates, up to a strength of 0.40.
    return min(5 * h_strength, 0.40)


def make_noise_model(h_strength):
    """Apply separate one- and two-qubit depolarizing channels."""
    noise_model = NoiseModel()
    if h_strength == 0.0:
        return noise_model  # An empty model gives the ideal simulation.

    # The second argument is the number of qubits the channel acts on.
    one_qubit_error = depolarizing_error(h_strength, 1)
    two_qubit_error = depolarizing_error(cx_depolarizing_strength(h_strength), 2)
    # Attach each channel to every occurrence of its gate, on any qubits.
    noise_model.add_all_qubit_quantum_error(one_qubit_error, ["h"])
    noise_model.add_all_qubit_quantum_error(two_qubit_error, ["cx"])
    return noise_model


def run_circuit(circuit, noise_model, shots, simulator_seed):
    # Creates an Aer simulator using the selected noise model
    simulator = AerSimulator(noise_model=noise_model)

    # Begins compiling the circuit into the selected basis gates
    compiled_circuit = transpile(
        circuit,  # Supplies the quantum circuit that should be compiled
        # Preserves H and CX so the noise model can identify them
        basis_gates=["h", "cx"],
        # Avoids optimizations that might remove or replace the noisy gates
        optimization_level=0,
    )

    job = simulator.run(  # Submits the compiled circuit to the simulator
        compiled_circuit,  # Supplies the circuit that will be simulated
        shots=shots,  # Sets the number of simulated measurements
        seed_simulator=simulator_seed,  # Makes the random sampling reproducible
    )

    result = job.result()  # Retrieves the completed simulation results
    # Retrieves the measurement counts for every observed bit string
    counts = result.get_counts()

    return counts  # Returns the measurement counts


def calculate_success_probability(counts, number_of_qubits, shots):
    """Count all-equal outcomes, regardless of which bit value appeared."""
    all_zeros = "0" * number_of_qubits  # 00 or 000
    all_ones = "1" * number_of_qubits  # 11 or 111
    return (counts.get(all_zeros, 0) + counts.get(all_ones, 0)) / shots


def main():
    # Create the output folder
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Create the Bell and GHZ circuits
    bell_circuit = make_entangled_state(2)  # Creates the two-qubit Bell-state circuit
    ghz_circuit = make_entangled_state(3)  # Creates the three-qubit GHZ-state circuit

    # Define the simulation settings
    # Lists the H-gate depolarizing strengths
    noise_levels = np.array([0.0, 0.005, 0.01, 0.02, 0.04, 0.08])
    shots = 4096  # Sets the number of measurements at each noise level
    base_seed = 2026  # Defines the starting reproducible random seed

    bell_success_probabilities = []  # Creates a list for Bell-state success probabilities
    ghz_success_probabilities = []  # Creates a list for GHZ-state success probabilities

    # Run the noise sweep
    # Prints a heading for numerical results
    print("Bell and GHZ states under depolarizing noise")
    print()

    # Repeats the experiment at every noise level
    for noise_index, h_strength in enumerate(noise_levels):
        cx_strength = cx_depolarizing_strength(h_strength)
        # Creates the noise model for this experiment
        noise_model = make_noise_model(h_strength)

        bell_counts = run_circuit(  # Begins running the Bell-state circuit
            bell_circuit,  # Supplies the two-qubit Bell circuit,
            noise_model,  # Supplies the current depolarizing noise model
            shots,  # Supplies the number of measurements
            base_seed + noise_index,  # Supplies a reproducible seed for this simulation
        )

        ghz_counts = run_circuit(  # Begins running the GHZ-state circuit
            ghz_circuit,  # Supplies the three-qubit GHZ circuit
            noise_model,  # Supplies the current depolarizing noise model
            shots,  # Supplies the number of measurements
            # Uses a separate reproducible seed for the GHZ simulation
            base_seed + 100 + noise_index,
        )

        bell_success = (
            calculate_success_probability(  # Begins calculating Bell-state success
                bell_counts,  # Supplies the Bell-state measurement counts
                2,  # States that the Bell circuit contains two qubits
                shots,  # Supplies the total number of measurements
            )
        )

        ghz_success = (
            calculate_success_probability(  # Begins calculating GHZ-state success
                ghz_counts,  # Supplies the GHZ state measurement counts
                3,  # States the GHZ circuit contains three qubits
                shots,  # Supplies the total number of measurements
            )
        )

        bell_success_probabilities.append(bell_success)  # Stores the Bell-state result
        ghz_success_probabilities.append(ghz_success)  # Stores the GHZ-state result

        print(
            f"H strength = {h_strength:.3f}, "
            f"CX strength = {cx_strength:.3f}, "
            f"Bell agreement = {bell_success:.4f}, "
            f"GHZ agreement = {ghz_success:.4f}"
        )

    # Create the noise comparison graph

    # Creates the graph and plotting axis
    noise_figure, noise_axis = plt.subplots(figsize=(9, 5.5))

    noise_axis.plot(  # Begins plotting the Bell-state results
        noise_levels,  # Supplies the H-gate depolarizing strengths for the horizontal axis
        bell_success_probabilities,  # Supplies the Bell-state success probabilities
        marker="o",  # Places a circular marker at every simulated point
        markersize=7,  # Sets the size of the markers
        linewidth=2,  # Sets the thickness of the connecting line
        color="navy",
        label="Bell state: equal bits 00 or 11",
    )

    noise_axis.plot(  # Begins plotting the GHZ-state results
        noise_levels,
        ghz_success_probabilities,
        marker="s",
        markersize=7,
        linewidth=2,
        color="darkorange",
        label="GHZ state: equal bits 000 or 111",
    )

    noise_axis.set_title("Bell and GHZ Correlations Under Depolarizing Noise")
    noise_axis.set_xlabel("H depolarizing strength (CX strength = 5 × H strength)")
    noise_axis.set_ylabel("Fraction of all-equal measurements")
    noise_axis.set_xticks(noise_levels)
    noise_axis.set_ylim(0.45, 1.03)
    noise_axis.grid(alpha=0.25)
    noise_axis.legend()
    noise_figure.tight_layout()

    # Save the noise-comparison graph
    noise_graph_file = figure_folder / "bell_ghz_noise_comparison.png"

    noise_figure.savefig(
        noise_graph_file,
        dpi=300,
        bbox_inches="tight",
    )
    print(f"\nNoise-comparison graph saved to: {noise_graph_file}")

    # Draw and save the Bell-state circuit
    bell_figure = bell_circuit.draw(output="mpl", fold=-1)
    bell_figure.suptitle("Two-Qubit Bell-State Circuit", fontsize=14)

    bell_circuit_file = figure_folder / "bell_project_circuit.png"

    bell_figure.savefig(bell_circuit_file, dpi=300, bbox_inches="tight")

    print(f"Bell-state circuit saved to: {bell_circuit_file}")

    # Draw and save the GHZ-state circuit
    ghz_figure = ghz_circuit.draw(output="mpl", fold=-1)
    ghz_figure.suptitle("Three-Qubit GHZ-State Circuit")

    ghz_circuit_file = figure_folder / "ghz_project_circuit.png"

    ghz_figure.savefig(ghz_circuit_file, dpi=300, bbox_inches="tight")
    print(f"GHZ-state circuit saved to: {ghz_circuit_file}")

    # Display the results
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
