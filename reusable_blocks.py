from math import pi
from pathlib import Path

import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit.circuit.library import HGate


def main():
    # Create a folder for saved figures
    figure_folder = Path(__file__).resolve().parent / "generated"
    figure_folder.mkdir(exist_ok=True)

    # Construct a one-qubit subcircuit
    block = QuantumCircuit(1, name="A")  # Creates a single qubit subcircuit named A
    block.append(HGate(), [0])  # Applies a Hadamard gate to qubit 0
    block.rz(pi / 3, 0)  # Applies a pi/3 rotation around the z axis to qubit 0

    # Convert the subcircuit into a reusable gate
    A = block.to_gate(label="A")  # Converts the subcircuit into a reusable gate named A
    controlled_A = A.control(1)  # Creates a version of A with one control qubit
    inverse_A = A.inverse()  # Creates the inverse operation A-dagger

    # Construct a larger circuit using these gates
    qc = QuantumCircuit(2)  # Creates the larger circuit with two qubits
    qc.append(A, [0])  # Applies the original A gate to qubit 0
    qc.append(
        controlled_A, [0, 1]
    )  # Uses qubit zero as the control and qubit one as the target
    qc.append(inverse_A, [1])  # Applies the inverse of A to qubit one

    print(qc.draw())  # Prints a text representation of the circuit in the terminal.

    # Create graphical circuit diagram
    figure = qc.draw(output="mpl", fold=-1)  # Creates the Matplotlib circuit diagram
    # Adds a title above the diagram
    figure.suptitle("Reusable Gate, Controlled Gate, and Inverse Gate", fontsize=14)

    # Save image
    # Defines the filename for the saved diagram
    output_file = figure_folder / "reusable_blocks.png"
    figure.savefig(output_file, dpi=300, bbox_inches="tight")

    print(f"\nFigure saved to: {output_file}")
    if plt.get_backend().lower() != "agg":
        plt.show()
    plt.close("all")


if __name__ == "__main__":
    main()
