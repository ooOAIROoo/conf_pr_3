import unittest

from decoder import DecodeError, decode_instruction, decode_word
from encoder import encode_instruction


class TestDecodeSpec(unittest.TestCase):

    def test_load(self):
        code = bytes([0xD5, 0x80, 0x0D, 0x00])
        instr, pos = decode_instruction(code, 0)
        self.assertEqual(instr, {"A": 21, "B": 3, "C": 432})
        self.assertEqual(pos, 4)

    def test_read(self):
        code = bytes([0x34, 0x50, 0xC0, 0x37])
        instr, pos = decode_instruction(code, 0)
        self.assertEqual(instr, {"A": 52, "B": 320, "C": 30, "D": 13})
        self.assertEqual(pos, 4)

    def test_write(self):
        code = bytes([0xE2, 0xBC, 0x0E, 0x00])
        instr, pos = decode_instruction(code, 0)
        self.assertEqual(instr, {"A": 34, "B": 19, "C": 471})
        self.assertEqual(pos, 4)

    def test_sqrt(self):
        code = bytes([0x67, 0x4C, 0xA0, 0x3E])
        instr, pos = decode_instruction(code, 0)
        self.assertEqual(instr, {"A": 39, "B": 305, "C": 21, "D": 15})
        self.assertEqual(pos, 4)


class TestDecodeRoundTrip(unittest.TestCase):

    def test_round_trip(self):
        program = [
            {"A": 21, "B": 3, "C": 432},
            {"A": 52, "B": 320, "C": 30, "D": 13},
            {"A": 34, "B": 19, "C": 471},
            {"A": 39, "B": 305, "C": 21, "D": 15},
        ]
        code = b"".join(encode_instruction(i) for i in program)
        pos = 0
        decoded = []
        while pos < len(code):
            instr, pos = decode_instruction(code, pos)
            decoded.append(instr)
        self.assertEqual(decoded, program)

    def test_decode_word(self):
        word = int.from_bytes(bytes([0xD5, 0x80, 0x0D, 0x00]), "little")
        self.assertEqual(decode_word(word), {"A": 21, "B": 3, "C": 432})


class TestDecodeErrors(unittest.TestCase):

    def test_unknown_opcode(self):
        code = bytes([0x00, 0x00, 0x00, 0x00])
        with self.assertRaises(DecodeError):
            decode_instruction(code, 0)

    def test_truncated(self):
        code = bytes([0xD5, 0x80, 0x0D])
        with self.assertRaises(DecodeError):
            decode_instruction(code, 0)


if __name__ == "__main__":
    unittest.main()
