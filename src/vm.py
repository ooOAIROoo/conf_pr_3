"""Модель УВМ для варианта 3.

Включает единую память, регистры и цикл выполнения.
"""

import alu
from decoder import decode_word
from isa import (
    BYTE_ORDER,
    INSTRUCTION_SIZE,
    MEMORY_SIZE,
    OPCODE_LOAD,
    OPCODE_READ,
    OPCODE_SQRT,
    OPCODE_WRITE,
    REGISTER_COUNT,
)


class VMError(Exception):
    """Ошибка выполнения программы на УВМ."""


class Machine:

    def __init__(self, code, memory_size=MEMORY_SIZE):
        code = bytes(code)
        if len(code) % INSTRUCTION_SIZE != 0:
            raise VMError("размер программы не кратен размеру команды")
        self.memory = [0] * memory_size
        self.registers = [0] * REGISTER_COUNT
        self.code_limit = len(code) // INSTRUCTION_SIZE
        for index in range(self.code_limit):
            start = index * INSTRUCTION_SIZE
            end = start + INSTRUCTION_SIZE
            chunk = code[start:end]
            self.memory[index] = int.from_bytes(chunk, BYTE_ORDER)

    def check_address(self, address):
        if address not in range(len(self.memory)):
            raise VMError(
                f"адрес {address} вне памяти (0..{len(self.memory) - 1})"
            )

    def check_register(self, index):
        if index not in range(len(self.registers)):
            raise VMError(
                f"регистр {index} вне диапазона "
                f"(0..{len(self.registers) - 1})"
            )

    def op_load(self, instruction):
        reg = instruction["B"]
        self.check_register(reg)
        self.registers[reg] = instruction["C"]

    def op_read(self, instruction):
        reg_c = instruction["C"]
        reg_d = instruction["D"]
        self.check_register(reg_c)
        self.check_register(reg_d)
        address = self.registers[reg_c] + instruction["B"]
        self.check_address(address)
        self.registers[reg_d] = self.memory[address]

    def op_write(self, instruction):
        reg_b = instruction["B"]
        self.check_register(reg_b)
        address = instruction["C"]
        self.check_address(address)
        self.memory[address] = self.registers[reg_b]

    def op_sqrt(self, instruction):
        reg_c = instruction["C"]
        reg_d = instruction["D"]
        self.check_register(reg_c)
        self.check_register(reg_d)
        address = self.registers[reg_c] + instruction["B"]
        self.check_address(address)
        self.registers[reg_d] = alu.sqrt(self.memory[address])

    def step(self, pc):
        word = self.memory[pc]
        instruction = decode_word(word)
        opcode = instruction["A"]
        if opcode == OPCODE_LOAD:
            self.op_load(instruction)
        elif opcode == OPCODE_READ:
            self.op_read(instruction)
        elif opcode == OPCODE_WRITE:
            self.op_write(instruction)
        elif opcode == OPCODE_SQRT:
            self.op_sqrt(instruction)
        else:
            raise VMError(
                f"позиция {pc}: команда с кодом {opcode} не реализована"
            )
        return pc + 1

    def run(self):
        pc = 0
        while pc < self.code_limit:
            pc = self.step(pc)

    def dump(self, first, last):
        self.check_address(first)
        self.check_address(last)
        if first > last:
            raise VMError(f"начало диапазона {first} больше конца {last}")
        return [(address, self.memory[address])
                for address in range(first, last + 1)]
