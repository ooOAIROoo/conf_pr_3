"""Описание системы команд УВМ (вариант 3)."""

from collections import namedtuple

OPCODE_BITS = 6
OPCODE_MASK = (1 << OPCODE_BITS) - 1

OPCODE_LOAD = 21
OPCODE_READ = 52
OPCODE_WRITE = 34
OPCODE_SQRT = 39

INSTRUCTION_SIZE = 4
BYTE_ORDER = "little"

MEMORY_SIZE = 65536
REGISTER_COUNT = 32

Field = namedtuple("Field", ["name", "shift", "bits"])

FIELDS_LOAD = (Field("B", 6, 5), Field("C", 11, 9))
FIELDS_READ = (Field("B", 6, 15), Field("C", 21, 5), Field("D", 26, 5))
FIELDS_WRITE = (Field("B", 6, 5), Field("C", 11, 14))
FIELDS_SQRT = (Field("B", 6, 15), Field("C", 21, 5), Field("D", 26, 5))

Command = namedtuple("Command", ["opcode", "fields", "size"])

COMMANDS = {
    "load": Command(OPCODE_LOAD, FIELDS_LOAD, INSTRUCTION_SIZE),
    "read": Command(OPCODE_READ, FIELDS_READ, INSTRUCTION_SIZE),
    "write": Command(OPCODE_WRITE, FIELDS_WRITE, INSTRUCTION_SIZE),
    "sqrt": Command(OPCODE_SQRT, FIELDS_SQRT, INSTRUCTION_SIZE),
}

OPCODE_TO_COMMAND = {command.opcode: command for command in COMMANDS.values()}
MNEMONIC_BY_OPCODE = {
    command.opcode: name for name, command in COMMANDS.items()
}
