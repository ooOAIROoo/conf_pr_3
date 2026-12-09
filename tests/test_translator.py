import unittest

from translator import AsmError, assemble_text


class TestSpecExamples(unittest.TestCase):

    def test_load_constant(self):
        self.assertEqual(
            assemble_text(["load,3,432"]),
            [{"A": 21, "B": 3, "C": 432}],
        )

    def test_read_memory(self):
        self.assertEqual(
            assemble_text(["read,320,30,13"]),
            [{"A": 52, "B": 320, "C": 30, "D": 13}],
        )

    def test_write_memory(self):
        self.assertEqual(
            assemble_text(["write,19,471"]),
            [{"A": 34, "B": 19, "C": 471}],
        )

    def test_sqrt(self):
        self.assertEqual(
            assemble_text(["sqrt,305,21,15"]),
            [{"A": 39, "B": 305, "C": 21, "D": 15}],
        )


class TestLanguage(unittest.TestCase):

    def test_blank_and_comment_lines_are_skipped(self):
        lines = ["# комментарий", "", "write,1,2", ",,"]
        self.assertEqual(assemble_text(lines), [{"A": 34, "B": 1, "C": 2}])

    def test_hex_operand_and_case(self):
        self.assertEqual(
            assemble_text(["LOAD,0x03,0x1B0"]),
            [{"A": 21, "B": 3, "C": 432}],
        )

    def test_boundary_operands(self):
        program = assemble_text(
            [
                "load,31,511",
                "read,32767,31,31",
                "write,31,16383",
                "sqrt,32767,31,31",
            ]
        )
        self.assertEqual(program[0], {"A": 21, "B": 31, "C": 511})
        self.assertEqual(program[1], {"A": 52, "B": 32767, "C": 31, "D": 31})
        self.assertEqual(program[2], {"A": 34, "B": 31, "C": 16383})
        self.assertEqual(program[3], {"A": 39, "B": 32767, "C": 31, "D": 31})


class TestErrors(unittest.TestCase):

    def assert_rejected(self, line):
        with self.assertRaises(AsmError):
            assemble_text([line])

    def test_unknown_command(self):
        self.assert_rejected("jump,1")

    def test_missing_operand(self):
        self.assert_rejected("load,1")

    def test_extra_operand(self):
        self.assert_rejected("write,1,2,3")

    def test_not_a_number(self):
        self.assert_rejected("read,abc,1,2")

    def test_negative_operand(self):
        self.assert_rejected("load,-1,0")

    def test_const_overflow(self):
        self.assert_rejected("load,0,512")

    def test_offset_overflow(self):
        self.assert_rejected("sqrt,32768,0,0")

    def test_register_overflow(self):
        self.assert_rejected("load,32,0")


if __name__ == "__main__":
    unittest.main()
