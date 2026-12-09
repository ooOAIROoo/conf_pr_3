import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from assembler import EXIT_FAILURE, EXIT_OK, main

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
EXAMPLE_PATH = os.path.join(TESTS_DIR, "..", "examples", "spec_tests.csv")
EXPECTED_CODE = bytes(
    [0xD5, 0x80, 0x0D, 0x00,
     0x34, 0x50, 0xC0, 0x37,
     0xE2, 0xBC, 0x0E, 0x00,
     0x67, 0x4C, 0xA0, 0x3E]
)
SIZE_LINE = (
    f"Размер двоичного файла: {len(EXPECTED_CODE)} байт\n"
)
BYTES_TEXT = (
    "0xD5, 0x80, 0x0D, 0x00\n"
    "0x34, 0x50, 0xC0, 0x37\n"
    "0xE2, 0xBC, 0x0E, 0x00\n"
    "0x67, 0x4C, 0xA0, 0x3E\n"
)


class TestCli(unittest.TestCase):

    def run_cli(self, *extra):
        with tempfile.TemporaryDirectory() as folder:
            target = os.path.join(folder, "out.bin")
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                status = main([EXAMPLE_PATH, target, *extra])
            with open(target, "rb") as file:
                return status, buffer.getvalue(), file.read()

    def test_binary_file_matches_spec(self):
        status, _, data = self.run_cli()
        self.assertEqual(status, EXIT_OK)
        self.assertEqual(data, EXPECTED_CODE)

    def test_size_is_printed(self):
        _, output, _ = self.run_cli()
        self.assertEqual(output, SIZE_LINE)

    def test_test_mode_prints_bytes(self):
        _, output, _ = self.run_cli("--test")
        self.assertEqual(output, BYTES_TEXT + SIZE_LINE)

    def test_missing_source_fails(self):
        errors = io.StringIO()
        with redirect_stderr(errors):
            status = main(["no_such_file.csv", "unused.bin"])
        self.assertEqual(status, EXIT_FAILURE)


if __name__ == "__main__":
    unittest.main()
