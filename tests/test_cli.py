
"""Tests for the command-line application."""

import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    """Check command-line input and output."""

    def run_program(self, source):
        """Run the program using a temporary input file."""
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.cfg"
            input_path.write_text(source, encoding="utf-8")

            return subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.main",
                    "--input",
                    str(input_path),
                ],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )

    def test_input_option_is_required(self):
        result = subprocess.run(
            [sys.executable, "-m", "src.main"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("--input", result.stderr)

    def test_xml_is_printed_to_stdout(self):
        result = self.run_program(
            "table(name => [[Server]], port => 8080)"
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")

        root = ET.fromstring(result.stdout)
        self.assertEqual(root.tag, "config")
        self.assertEqual(
            root.findtext(".//entry[@name='port']/number"),
            "8080",
        )

    def test_invalid_syntax(self):
        result = self.run_program(
            "table(name [[Server]])"
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Syntax error", result.stderr)

    def test_constant_expression(self):
        result = self.run_program(
            "const port = 8080 "
            "table(port => $port + 1$)"
        )

        self.assertEqual(result.returncode, 0)

        root = ET.fromstring(result.stdout)
        self.assertEqual(
            root.findtext(".//entry[@name='port']/number"),
            "8081",
        )


if __name__ == "__main__":
    unittest.main()
