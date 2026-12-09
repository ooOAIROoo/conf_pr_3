from isa import BYTE_ORDER, INSTRUCTION_SIZE, OPCODE_TO_COMMAND


def encode_instruction(instruction):
    command = OPCODE_TO_COMMAND[instruction["A"]]
    word = instruction["A"]
    for field in command.fields:
        word |= instruction[field.name] << field.shift
    return word.to_bytes(INSTRUCTION_SIZE, BYTE_ORDER)


def encode_program(program):
    return [encode_instruction(instruction) for instruction in program]
