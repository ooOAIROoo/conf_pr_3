import unittest

from encoder import encode_program
from isa import OPCODE_SQRT
from vm import Machine, VMError


def build(*program):
    return b"".join(encode_program(program))


def load(reg, const):
    return {"A": 21, "B": reg, "C": const}


def read(offset, base_reg, dest_reg):
    return {"A": 52, "B": offset, "C": base_reg, "D": dest_reg}


def write(src_reg, addr):
    return {"A": 34, "B": src_reg, "C": addr}


def sqrt(offset, base_reg, dest_reg):
    return {"A": 39, "B": offset, "C": base_reg, "D": dest_reg}


class TestCommands(unittest.TestCase):

    def test_load_constant(self):
        m = Machine(build(load(3, 432)))
        m.run()
        self.assertEqual(m.registers[3], 432)

    def test_write_stores_register_to_memory(self):
        m = Machine(build(load(1, 99), write(1, 200)))
        m.run()
        self.assertEqual(m.memory[200], 99)

    def test_read_loads_from_memory(self):
        m = Machine(build(load(0, 100), read(2, 0, 5)))
        m.memory[102] = 77
        m.run()
        self.assertEqual(m.registers[5], 77)

    def test_write_then_read_roundtrip(self):
        m = Machine(
            build(
                load(1, 55),
                write(1, 300),
                load(0, 300),
                read(0, 0, 2),
            )
        )
        m.run()
        self.assertEqual(m.registers[2], 55)

    def test_empty_program(self):
        m = Machine(b"")
        m.run()
        self.assertEqual(m.registers, [0] * 32)


class TestSqrt(unittest.TestCase):

    def test_sqrt_basic(self):
        m = Machine(build(load(0, 100), sqrt(0, 0, 1)))
        m.memory[100] = 49
        m.run()
        self.assertEqual(m.registers[1], 7)

    def test_sqrt_rounds_down(self):
        m = Machine(build(load(0, 100), sqrt(0, 0, 1)))
        m.memory[100] = 10
        m.run()
        self.assertEqual(m.registers[1], 3)

    def test_sqrt_with_offset(self):
        m = Machine(build(load(0, 100), sqrt(2, 0, 3)))
        m.memory[102] = 81
        m.run()
        self.assertEqual(m.registers[3], 9)

    def test_sqrt_result_can_be_written(self):
        m = Machine(
            build(
                load(0, 100),
                sqrt(0, 0, 1),
                write(1, 200),
            )
        )
        m.memory[100] = 144
        m.run()
        self.assertEqual(m.memory[200], 12)

    def test_sqrt_does_not_change_source(self):
        m = Machine(build(load(0, 100), sqrt(0, 0, 1)))
        m.memory[100] = 16
        m.run()
        self.assertEqual(m.memory[100], 16)


class TestUnifiedMemory(unittest.TestCase):

    def test_program_loaded_into_memory(self):
        code = build(load(1, 7))
        m = Machine(code)
        word = int.from_bytes(code, "little")
        self.assertEqual(m.memory[0], word)

    def test_code_and_data_share_memory(self):
        """Writes to data memory must not change the code cell at 0."""
        code = build(load(1, 42), write(1, 50))
        m = Machine(code)
        code_word = m.memory[0]
        m.run()
        self.assertEqual(m.memory[0], code_word)
        self.assertEqual(m.memory[50], 42)


class TestCopyArray(unittest.TestCase):

    def test_copy_array(self):
        program = [
            load(1, 10), write(1, 100),
            load(1, 20), write(1, 101),
            load(1, 30), write(1, 102),
            load(1, 40), write(1, 103),
            load(1, 50), write(1, 104),
            load(0, 100),
            read(0, 0, 1), read(1, 0, 2), read(2, 0, 3),
            read(3, 0, 4), read(4, 0, 5),
            write(1, 200), write(2, 201), write(3, 202),
            write(4, 203), write(5, 204),
        ]
        m = Machine(build(*program))
        m.run()
        src = [m.memory[i] for i in range(100, 105)]
        dst = [m.memory[i] for i in range(200, 205)]
        self.assertEqual(src, [10, 20, 30, 40, 50])
        self.assertEqual(dst, [10, 20, 30, 40, 50])


class TestErrors(unittest.TestCase):

    def run_program(self, *program):
        Machine(build(*program), memory_size=512).run()

    def test_read_address_out_of_memory(self):
        with self.assertRaises(VMError):
            self.run_program(load(0, 511), read(1, 0, 1))

    def test_write_address_out_of_memory(self):
        with self.assertRaises(VMError):
            self.run_program(load(1, 5), write(1, 600))

    def test_sqrt_address_out_of_memory(self):
        with self.assertRaises(VMError):
            self.run_program(load(0, 511), sqrt(1, 0, 1))

    def test_dump_rejects_reversed_range(self):
        m = Machine(b"", memory_size=16)
        with self.assertRaises(VMError):
            m.dump(5, 2)

    def test_dump_rejects_out_of_range(self):
        m = Machine(b"", memory_size=16)
        with self.assertRaises(VMError):
            m.dump(0, 16)


class TestDump(unittest.TestCase):

    def test_dump_range_inclusive(self):
        m = Machine(b"", memory_size=16)
        m.memory[2] = 10
        m.memory[3] = 20
        self.assertEqual(m.dump(2, 4), [(2, 10), (3, 20), (4, 0)])


if __name__ == "__main__":
    unittest.main()
