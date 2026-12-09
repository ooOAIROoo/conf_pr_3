import unittest

from encoder import encode_instruction, encode_program
from isa import INSTRUCTION_SIZE

LOAD_BYTES = bytes([0xD5, 0x80, 0x0D, 0x00])
READ_BYTES = bytes([0x34, 0x50, 0xC0, 0x37])
WRITE_BYTES = bytes([0xE2, 0xBC, 0x0E, 0x00])
SQRT_BYTES = bytes([0x67, 0x4C, 0xA0, 0x3E])


class TestSpecBytes(unittest.TestCase):

    def test_load_constant(self):
        result = encode_instruction({"A": 21, "B": 3, "C": 432})
        self.assertEqual(result, LOAD_BYTES)

    def test_read_memory(self):
        result = encode_instruction({"A": 52, "B": 320, "C": 30, "D": 13})
        self.assertEqual(result, READ_BYTES)

    def test_write_memory(self):
        result = encode_instruction({"A": 34, "B": 19, "C": 471})
        self.assertEqual(result, WRITE_BYTES)

    def test_sqrt(self):
        result = encode_instruction({"A": 39, "B": 305, "C": 21, "D": 15})
        self.assertEqual(result, SQRT_BYTES)


class TestProgram(unittest.TestCase):

    def test_encode_program(self):
        program = [
            {"A": 34, "B": 19, "C": 471},
            {"A": 39, "B": 305, "C": 21, "D": 15},
        ]
        self.assertEqual(encode_program(program), [WRITE_BYTES, SQRT_BYTES])

    def test_empty_program(self):
        self.assertEqual(encode_program([]), [])

    def test_instruction_size(self):
        for instr in [
            {"A": 21, "B": 0, "C": 0},
            {"A": 52, "B": 0, "C": 0, "D": 0},
            {"A": 34, "B": 0, "C": 0},
            {"A": 39, "B": 0, "C": 0, "D": 0},
        ]:
            self.assertEqual(len(encode_instruction(instr)), INSTRUCTION_SIZE)

    def test_maximum_operands_fit(self):
        load_max = encode_instruction({"A": 21, "B": 31, "C": 511})
        read_max = encode_instruction(
            {"A": 52, "B": 32767, "C": 31, "D": 31}
        )
        self.assertEqual(len(load_max), INSTRUCTION_SIZE)
        self.assertEqual(len(read_max), INSTRUCTION_SIZE)


if __name__ == "__main__":
    unittest.main()
