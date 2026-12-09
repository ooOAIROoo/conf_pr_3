import csv
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from assembler import main as assemble
from interpreter import EXIT_FAILURE, EXIT_OK, main as interpret
from isa import OPCODE_SQRT
from translator import assemble_text

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(TESTS_DIR, "..", "examples")
COPY_PATH = os.path.join(EXAMPLES_DIR, "copy_array.csv")
HEADER = ["address", "value"]


def run_pipeline(program, folder, first, last):
    binary = os.path.join(folder, "program.bin")
    dump = os.path.join(folder, "dump.csv")
    with redirect_stdout(io.StringIO()):
        assemble([program, binary])
        status = interpret(
            [binary, dump, "--range", str(first), str(last)]
        )
    return status, dump


def read_dump(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.reader(file))


class TestCopyArray(unittest.TestCase):

    def test_array_is_copied(self):
        with tempfile.TemporaryDirectory() as folder:
            status, dump = run_pipeline(COPY_PATH, folder, 100, 204)
            self.assertEqual(status, EXIT_OK)
            rows = read_dump(dump)
            self.assertEqual(rows[0], HEADER)
            values = {int(r[0]): int(r[1]) for r in rows[1:]}
            self.assertEqual(
                [values[i] for i in range(100, 105)],
                [10, 20, 30, 40, 50],
            )
            self.assertEqual(
                [values[i] for i in range(200, 205)],
                [10, 20, 30, 40, 50],
            )

    def test_dump_is_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            status, dump = run_pipeline(COPY_PATH, folder, 200, 204)
            self.assertEqual(status, EXIT_OK)
            rows = read_dump(dump)
            self.assertEqual(rows[0], HEADER)
            self.assertEqual(len(rows), 6)
            self.assertEqual([int(r[1]) for r in rows[1:]],
                             [10, 20, 30, 40, 50])


class TestSqrtDemo(unittest.TestCase):

    def test_sqrt_results_saved_to_memory(self):
        sqrt_path = os.path.join(EXAMPLES_DIR, "sqrt_demo.csv")
        with tempfile.TemporaryDirectory() as folder:
            status, dump = run_pipeline(sqrt_path, folder, 200, 206)
            self.assertEqual(status, EXIT_OK)
            rows = read_dump(dump)
            self.assertEqual(rows[0], HEADER)
            values = [int(r[1]) for r in rows[1:]]
            self.assertEqual(values, [0, 1, 2, 7, 12, 3, 22])


class TestFailures(unittest.TestCase):

    def test_missing_binary(self):
        with redirect_stderr(io.StringIO()):
            status = interpret(["no_such.bin", "dump.csv", "--range", "0", "1"])
        self.assertEqual(status, EXIT_FAILURE)

    def test_reversed_range(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = os.path.join(folder, "empty.bin")
            with open(binary, "wb"):
                pass
            dump = os.path.join(folder, "dump.csv")
            with redirect_stderr(io.StringIO()):
                status = interpret([binary, dump, "--range", "5", "1"])
        self.assertEqual(status, EXIT_FAILURE)


if __name__ == "__main__":
    unittest.main()
