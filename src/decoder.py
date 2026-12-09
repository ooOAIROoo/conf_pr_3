from isa import (
    BYTE_ORDER,
    INSTRUCTION_SIZE,
    OPCODE_MASK,
    OPCODE_TO_COMMAND,
)


class DecodeError(Exception):
    """Ошибка декодирования машинного кода."""


def decode_word(word):
    opcode = word & OPCODE_MASK
    command = OPCODE_TO_COMMAND.get(opcode)
    if command is None:
        raise DecodeError(
            f"неизвестный код операции {opcode}"
        )
    instruction = {"A": opcode}
    for field in command.fields:
        mask = (1 << field.bits) - 1
        instruction[field.name] = (word >> field.shift) & mask
    return instruction


def decode_instruction(code, position):
    chunk = code[position:position + INSTRUCTION_SIZE]
    if len(chunk) != INSTRUCTION_SIZE:
        raise DecodeError(
            f"позиция {position}: команда обрезана"
        )
    word = int.from_bytes(chunk, BYTE_ORDER)
    opcode = word & OPCODE_MASK
    if opcode not in OPCODE_TO_COMMAND:
        raise DecodeError(
            f"позиция {position}: неизвестный код операции {opcode}"
        )
    return decode_word(word), position + INSTRUCTION_SIZE
