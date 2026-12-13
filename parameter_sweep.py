from pathlib import Path  # Tools for constructing files and file paths

import matplotlib.pyplot as plt  # Tools for creating and displaying graphs
import numpy as np  # Mathematical arrays and functions

# Imports the circuit class and circuit compiler
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import (
    Parameter,  # Imports Qiskit's symbolic circuit parameter class
)
from qiskit_aer import AerSimulator  # Imports the local Aer simulator

# Make the folder for the figures


def main():
    # Defines a generated folder beside the Python file.
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)  # Creates the folder if it doesn't exist

    theta = Parameter("theta")  # Defines a symbolic parameter named Theta

    # Create the parameterized circuit

    # Creates a circuit containing one qubit and one classical bit
    template = QuantumCircuit(1, 1)
    template.h(0)  # Places qubit 0 into an equal superposition
    template.rz(theta, 0)  # Applies a symbolic rotation of theta around the z axis
    # Converts the accumulated relative phase into a population difference. This
    # circuit effectively acts as a Ramsey interferometer
    template.h(0)
    template.measure(
        0, 0
    )  # Measures qubit zero and stores the result in classical bit zero.

    # Define the simulation settings
    angles = np.linspace(
        0, 2 * np.pi, 25
    )  # Creates 25 equally spaced angles from 0 to 2pi
    shots = 4096  # Sets the number of simulated measurements at each angle
    simulator = AerSimulator()  # Chooses the local Aer simulator
    p0_values = []  # Creates an empty list that will store the measured probabilities of zero

    # Run the parameter sweep
    # Repeats the calculation for every angle in the sweep
    for index, angle in enumerate(angles):
        # Replaces theta with the current numerical angle
        bound_circuit = template.assign_parameters({theta: float(angle)})
        # Converts the circuit into instructions supported by Aer
        compiled_circuit = transpile(bound_circuit, simulator)
        # Executes the circuit with a reproducible seed
        job = simulator.run(compiled_circuit, shots=shots, seed_simulator=2026 + index)
        result = job.result()  # Retrieves the simulation result
        counts = result.get_counts()  # Retrieves the measurements for each state
        # Retrieves the number of zero outcomes or returns zero if none occurred
        zero_counts = counts.get("0", 0)
        # Converts the number of zero outcomes into an estimated probability
        p0 = zero_counts / shots
        p0_values.append(p0)  # Adds the estimated probability to the results list
        # Prints the result for this angle.
        print(f"theta = {angle:.3f} rad, counts = {counts}, P(0) = {p0:.4f}")

    # Calculate theoretical result
    # Calculates theoretical prediction P(0) = cos^2 (theta/2)
    theory_values = np.cos(angles / 2) ** 2

    # Create the parameter sweep graph
    figure, axis = plt.subplots(
        figsize=(8, 5)
    )  # Creates a figure and a set of plotting axes.
    # Draws the continuous theoretical curve
    axis.plot(angles, theory_values, color="navy", linewidth=2, label="Ideal Theory")
    axis.plot(angles, p0_values, color="darkorange", label="Aer Simulation")
    axis.set_title("Parameterized H-Rz(theta)-H Circuit")  # Adds the title
    axis.set_xlabel("Rotation angle theta (radians)")  # Adds the x-axis label
    axis.set_ylabel("Probability of measuring zero")  # Adds the y-axis label
    # Places ticks at multiples of pi
    axis.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi])
    # Gives the selected tick locations labels
    axis.set_xticklabels(["0", "pi/2", "pi", "3pi/2", "2pi"])
    axis.set_ylim(-0.03, 1.03)  # Sets the vertical range slightly beyond zero and one
    axis.grid(alpha=0.25)  # Adds a faint grid to make values easier to read
    axis.legend()  # Displays labels identifying theoretical curve and simulation points
    figure.tight_layout()  # Adjusts spacing so the labels are not clipped

    # Save the parameter sweep graph
    # Defines the filename for the parameter sweep graph
    graph_file = figure_folder / "parameter_sweep.png"
    figure.savefig(graph_file, dpi=300, bbox_inches="tight")
    print(f"\nGraph saved to: {graph_file}")

    # Draw and save circuit diagram
    # Draws the circuit while preserving theta
    circuit_figure = template.draw(output="mpl", fold=-1)
    circuit_figure.suptitle(
        "Parameterized H-Rz(theta)-H Circuit", fontsize=14
    )  # Adds title
    # Defines filename for circuit diagram
    circuit_file = figure_folder / "parameterized_circuit.png"
    circuit_figure.savefig(circuit_file, dpi=300, bbox_inches="tight")
    print(f"Circuit diagram saved to: {circuit_file}")

    # Show results
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
