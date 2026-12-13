# Quantum circuit experiments with Qiskit
**April Thomas**

How well do Bell and GHZ measurements agree as noise increases? How much does a compiler setting change a Grover circuit? These experiments use small circuits so you can trace each result back to individual gates.

## Bell and GHZ under depolarizing noise

At the strongest setting, **79.20% of Bell shots and 58.40% of GHZ shots** returned identical bits across all qubits. Both started at 100% without noise.

[Run the comparison](bell_ghz_project.py) · [Bell circuit](figures/bell_project_circuit.png) · [GHZ circuit](figures/ghz_project_circuit.png)

Each circuit starts with a Hadamard (H) on qubit zero. A controlled-X (CX) copies that qubit’s computational-basis value to one target in the Bell circuit and to each of two targets in the GHZ circuit. Each row uses 4,096 simulated shots per circuit. The Bell seeds run from 2026 to 2031 and the GHZ seeds from 2126 to 2131.

| H strength | CX strength | Bell, 00 or 11 | GHZ, 000 or 111 |
|---:|---:|---:|---:|
| 0 | 0 | 100% | 100% |
| 0.005 | 0.025 | 98.63% | 96.61% |
| 0.010 | 0.050 | 97.51% | 93.73% |
| 0.020 | 0.100 | 94.58% | 88.35% |
| 0.040 | 0.200 | 89.53% | 77.93% |
| 0.080 | 0.400 | 79.20% | 58.40% |

[![All-equal measurements decline more steeply for GHZ than for Bell across the six settings.](figures/bell_ghz_noise_comparison.png)](figures/bell_ghz_noise_comparison.png)

The horizontal axis indexes the H setting. The CX strength increases five times as fast. Both use [Aer’s depolarizing channel parameter](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.noise.depolarizing_error.html). In these circuits either control value can produce agreement, so noise immediately after H alone leaves this score unchanged. With CX strength 0.4, the Bell model predicts agreement on 0.6 + 0.4 × ½ = 80% of shots. The sampled fraction can differ.

**Limits of the comparison.** Qubit count and CX count change together. Agreement alone cannot certify entanglement. A classical mixture of 00 and 11 also scores 100%. The table reports one seeded simulator run per setting, with no hardware measurements or repeated-run uncertainty estimates.

## Grover compilation at four optimization levels

**Level 1 produced the fewest operations in the recorded Windows run.** Levels 1 through 3 tied on depth and CX count. For this two-qubit search marking 11, raising the level from 1 to 2 added one operation.

[Compare compilation levels](transpilation_metrics.py) · [Original circuit](figures/transpilation_original_circuit.png) · [Level 2 circuit](figures/transpilation_compiled_circuit.png)

| Level | Operations | Depth | CX gates |
|---:|---:|---:|---:|
| 0 | 38 | 26 | 2 |
| 1 | 17 | 12 | 2 |
| 2 | 18 | 12 | 2 |
| 3 | 18 | 12 | 2 |

[![Operations fall from 38 to 17, 18 and 18. Depth falls from 26 to 12 and CX count stays at two.](figures/transpilation_metrics.png)](figures/transpilation_metrics.png)

The transpiler uses the same gate basis (`rz`, `sx`, `x`, `cx`) and seed (2026) at every level. The operation total includes two measurements and excludes the barrier. Depth counts sequential layers. Neither metric measures hardware runtime or fidelity. The same pinned example produced 20 operations at level 2 on a Linux runner, compared with 18 on Windows. The tests check the probability of measuring 11 at every level, along with depth and gate-count checks.

## Run the examples

Tested on Windows with Python 3.13.3, Qiskit 2.6.2 and Aer 0.18.2. No cloud account or hardware access is needed. From the repository root in PowerShell, install the [pinned packages](requirements.txt) and run either experiment or the full check.

```powershell
py -3.13 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
& $python bell_ghz_project.py
& $python transpilation_metrics.py
& $python verify_examples.py
```

Close each plot window to continue, or set `$env:MPLBACKEND = "Agg"` before running for file-only output. Each script writes to `generated/` beside the source, replacing its previous output there. The [original figures](figures/) retain their original labels. New plots clarify the noise axis and correct spelling.

[The test suite](verify_examples.py) runs all eight examples headlessly in temporary folders. It checks imports, numerical results, circuit text and 19 PNG files. For a single example, use its filename in place of `bell_ghz_project.py` above.

## Six more examples

| Question | Script | Output |
|---|---|---|
| Which bit strings appear for a Bell pair? | [bell_state.py](bell_state.py) | [Circuit](figures/bell_circuit.png) · [Counts](figures/bell_histogram.png) |
| How does noise introduce 01 and 10? | [noise_bell_state.py](noise_bell_state.py) | [Circuit](figures/noisy_bell_circuit.png) · [Ideal and noisy counts](figures/ideal_vs_noisy_bell.png) |
| Does the fraction of zeros follow cos²(θ/2)? | [parameter_sweep.py](parameter_sweep.py) | [Circuit](figures/parameterized_circuit.png) · [25 angles](figures/parameter_sweep.png) |
| How can a custom gate be controlled and inverted? | [reusable_blocks.py](reusable_blocks.py) | [Gate diagram](figures/reusable_blocks.png) |
| Can one Grover iteration recover 11? | [grover_search.py](grover_search.py) | [Circuit](figures/grover_high_level_circuit.png) · [Decomposition](figures/grover_decomposed_circuit.png) · [Counts](figures/grover_counts.png) |
| Does the quantum Fourier transform followed by its inverse recover 001? | [qft_round_trip.py](qft_round_trip.py) | [Circuit](figures/qft_round_trip_circuit.png) · [Decomposition](figures/qft_round_trip_decomposed.png) · [Counts](figures/qft_round_trip_counts.png) |
