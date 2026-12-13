"""Exercise all eight standalone examples without replacing any saved plots."""

import ast
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
ENV = dict(os.environ, MPLBACKEND="Agg", PYTHONUTF8="1")


class Examples(unittest.TestCase):
    def run_python(self, folder, *args):
        result = subprocess.run(
            [sys.executable, *args],
            check=False,
            cwd=folder,
            timeout=120,
            capture_output=True,
            env=ENV,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def example(self, name, *plots):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / (name + ".py")
            shutil.copyfile(ROOT / script.name, script)
            out = self.run_python(tmp, script.name)
            files = list(Path(tmp).rglob("*.png"))
            self.assertCountEqual(
                files, [Path(tmp) / "generated" / (p + ".png") for p in plots]
            )
            for file in files:
                with Image.open(file) as image:
                    self.assertEqual(image.format, "PNG")
                    image.verify()
            return out

    def check_sample(self, observed, theory, shots=4096):
        # Five binomial standard errors plus allowance for four-decimal output.
        tolerance = 5 * math.sqrt(theory * (1 - theory) / shots) + 0.00005
        self.assertAlmostEqual(observed, theory, delta=tolerance)

    def test_imports(self):
        with tempfile.TemporaryDirectory() as tmp:
            scripts = sorted(ROOT.glob("*.py"))
            modules = []
            for script in scripts:
                if script.name != Path(__file__).name:
                    shutil.copyfile(script, Path(tmp) / script.name)
                    modules.append(script.stem)
            self.assertEqual(len(modules), 8)
            self.assertEqual(
                self.run_python(tmp, "-B", "-c", "import " + ", ".join(modules)), ""
            )
            self.assertEqual(sorted(p.stem for p in Path(tmp).iterdir()), modules)

    def test_noise(self):
        out = self.example(
            "bell_ghz_project",
            "bell_ghz_noise_comparison",
            "bell_project_circuit",
            "ghz_project_circuit",
        )
        rows = re.findall(
            r"H strength = ([\d.]+), CX strength = ([\d.]+), Bell agreement = ([\d.]+), GHZ agreement = ([\d.]+)",
            out,
        )
        self.assertEqual(len(rows), 6)
        for row, expected in zip(rows, [0, 0.025, 0.05, 0.10, 0.20, 0.40]):
            h, p, bell, ghz = map(float, row)
            self.assertEqual(p, expected)
            self.assertAlmostEqual(h * 5, p)
            # H noise precedes the copying of the control bit, so its value
            # does not affect agreement. Each CX channel scales a nontrivial
            # pair parity by z. Two GHZ parities see both channels, one sees one.
            z = 1 - p
            self.check_sample(bell, (1 + z) / 2)
            self.check_sample(ghz, (1 + z + 2 * z * z) / 4)

    def test_bell(self):
        counts = ast.literal_eval(
            self.example("bell_state", "bell_circuit", "bell_histogram").strip()
        )
        self.assertEqual(set(counts), {"00", "11"})
        self.assertEqual(sum(counts.values()), 1024)
        self.check_sample(counts["00"] / 1024, 0.5, 1024)

    def test_noisy_bell(self):
        out = self.example(
            "noise_bell_state", "ideal_vs_noisy_bell", "noisy_bell_circuit"
        )
        rows = re.findall(r"counts: (\{.*\})", out)
        self.assertEqual(len(rows), 2)
        for row, theory in zip(rows, [1, 0.95]):
            counts = ast.literal_eval(row)
            self.assertEqual(sum(counts.values()), 4096)
            self.check_sample((counts["00"] + counts["11"]) / 4096, theory)

    def test_phase(self):
        out = self.example(
            "parameter_sweep", "parameter_sweep", "parameterized_circuit"
        )
        rows = re.findall(
            r"theta = ([\d.]+) rad, counts = (\{.*\}), P\(0\) = ([\d.]+)", out
        )
        self.assertEqual(len(rows), 25)
        for i, (angle, raw, value) in enumerate(rows):
            theta = math.tau * i / 24
            self.assertAlmostEqual(float(angle), theta, delta=0.0005)
            counts = ast.literal_eval(raw)
            self.assertEqual(sum(counts.values()), 4096)
            self.assertEqual(value, format(counts.get("0", 0) / 4096, ".4f"))
            self.check_sample(float(value), math.cos(theta / 2) ** 2)

    def test_blocks(self):
        out = self.example("reusable_blocks", "reusable_blocks")
        self.assertIn("A_dg", out)
        self.assertIn("q_1", out)

    def test_grover(self):
        out = self.example(
            "grover_search",
            "grover_counts",
            "grover_high_level_circuit",
            "grover_decomposed_circuit",
        )
        self.assertIn("{'11': 1024}", out)

    def test_fourier(self):
        out = self.example(
            "qft_round_trip",
            "qft_round_trip_counts",
            "qft_round_trip_circuit",
            "qft_round_trip_decomposed",
        )
        self.assertIn("{'001': 1024}", out)

    def test_compilation(self):
        out = self.example(
            "transpilation_metrics",
            "transpilation_metrics",
            "transpilation_original_circuit",
            "transpilation_compiled_circuit",
        )
        self.assertEqual(re.findall(r"Optimization level (\d+)", out), list("0123"))
        # Exact gate totals vary across platforms even with the same seed.
        probs = re.findall(r"Marked state probability: ([0-9.]+)", out)
        self.assertEqual(len(probs), 4)
        for probability in probs:
            self.assertAlmostEqual(float(probability), 1.0, places=10)

        def metric(key):
            values = list(map(int, re.findall(key + r": (\d+)", out)))
            self.assertEqual(len(values), 4)
            return values

        totals = metric("Total operations")
        depths = metric("Circuit depth")
        self.assertEqual(metric("CX gates"), [2] * 4)
        for total, depth in zip(totals, depths):
            self.assertTrue(0 < depth <= total)
        self.assertLess(totals[1], totals[0])
        self.assertLess(depths[1], depths[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
