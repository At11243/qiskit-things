# This program compares the four optimization levels present in Qiskit

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector

# Imports Qiskit's Grover operator constructor
from qiskit.circuit.library import grover_operator


def main():
    # Create output folder
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Construct the Grover oracle
    oracle = QuantumCircuit(
        2, name="Oracle"
    )  # Creates a two-qubit phase-oracle circuit
    oracle.cz(0, 1)  # Marks the state |11> by changing the sign of its amplitude

    # Construct the Grover circuit
    # Combines the oracle and diffusion operation into one Grover iteration
    grover_iteration = grover_operator(oracle)

    grover_circuit = QuantumCircuit(2)  # Creates the main two-qubit circuit
    grover_circuit.h(range(2))  # Places both qubits into an equal superposition
    # Adds one Grover iteration to the circuit
    grover_circuit.compose(grover_iteration, inplace=True)
    # Measures both qubits and creates classical measurement bits for them
    grover_circuit.measure_all()

    # Define the transpilation settings
    # Defines the gate set allowed in every compiled circuit
    basis_gates = ["rz", "sx", "x", "cx"]
    optimization_levels = [0, 1, 2, 3]  # Lists the four available optimization levels
    transpiler_seed = 2026  # Makes any stochastic transpiler choices reproducible

    # Create storage for the results

    compiled_circuits = {}  # Creates a dictionary to store compiled circuits
    circuit_depths = []  # Creates a list that will store each circuit depth
    total_operations = []  # Creates a list that will store each total operation count
    cx_operations = []  # Creates a list that will store each controlled-X count

    # Compile the circuit at each optimization level
    for level in optimization_levels:  # Repeats the report for each optimization level
        compiled = transpile(
            grover_circuit,
            basis_gates=basis_gates,
            optimization_level=level,
            seed_transpiler=transpiler_seed,
        )
        compiled_circuits[level] = compiled
        # Check the actual search result even if the compiler chooses different gates.
        state = Statevector.from_instruction(compiled.remove_final_measurements(inplace=False))
        print(f"Marked state probability: {state.probabilities()[3]:.12f}")

        depth = compiled.depth()  # Calculates the circuit's longest dependency path
        # Calculates the total number of non-directive operations
        operation_total = compiled.size()
        # Calculates the number of controlled-X gates
        cx_total = compiled.count_ops().get("cx", 0)
        circuit_depths.append(depth)  # Adds the total circuit depth to the results list
        # Adds the total operation count to the results list
        total_operations.append(operation_total)
        cx_operations.append(
            cx_total
        )  # Adds the controlled-X count to the results list
        print(f"\nOptimization level {level}")  # Prints the current optimization level
        # Prints a count for each operation type
        print("Operation counts:", compiled.count_ops())
        # Prints the total number of circuit operations
        print("Total operations:", compiled.size())
        # Prints the circuit's longest dependency path
        print("Circuit depth:", compiled.depth())
        # Prints the number of two-qubit controlled-X gates
        print("CX gates:", compiled.count_ops().get("cx", 0))

    # Create the resource-comparison graph
    # Creates one horizontal position for each optimization level
    x_positions = np.arange(len(optimization_levels))
    bar_width = 0.25  # Set the width of each group of bars

    # Creates the comparison figure and plotting axis
    metrics_figure, metrics_axis = plt.subplots(figsize=(9, 5))
    metrics_axis.bar(
        x_positions - bar_width,
        circuit_depths,
        width=bar_width,
        label="Circuit depth",
        color="navy",
    )
    metrics_axis.bar(
        x_positions,
        total_operations,
        width=bar_width,
        label="Total operations",
        color="steelblue",
    )
    metrics_axis.bar(
        x_positions + bar_width,
        cx_operations,
        width=bar_width,
        label="CX operations",
        color="darkorange",
    )
    metrics_axis.set_title("Effect of Transpiler Optimization Level")
    metrics_axis.set_xlabel("Optimization level")
    metrics_axis.set_ylabel("Resource count")
    metrics_axis.set_xticks(x_positions)
    metrics_axis.set_xticklabels(optimization_levels)
    metrics_axis.grid(axis="y", alpha=0.25)
    metrics_axis.legend()
    metrics_figure.tight_layout()

    # Save the resource-comparison graph
    metrics_file = figure_folder / "transpilation_metrics.png"
    metrics_figure.savefig(metrics_file, dpi=300, bbox_inches="tight")
    print(f"\nResource graph saved to: {metrics_file}")

    # Draw and save the original circuit
    original_figure = grover_circuit.draw(output="mpl", fold=-1)
    original_figure.suptitle("Original high-level Grover circuit", fontsize=14)

    original_file = figure_folder / "transpilation_original_circuit.png"
    original_figure.savefig(original_file, dpi=300, bbox_inches="tight")

    # Select a representative compiled circuit
    selected_level = 2  # Selects moderate optimization for the circuit diagram
    # Retrieves the circuit compiled at optimization level two
    selected_circuit = compiled_circuits[selected_level]

    # Draw and save the compiled circuit
    compiled_figure = selected_circuit.draw(output="mpl", fold=-1)
    compiled_figure.suptitle("Grover circuit after level-2 transpilation", fontsize=14)

    compiled_file = figure_folder / "transpilation_compiled_circuit.png"
    compiled_figure.savefig(compiled_file, dpi=300, bbox_inches="tight")
    print(f"Compiled circuit saved to: {compiled_file}")

    # Display the results
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
