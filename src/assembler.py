import argparse
import sys

from translator import AsmError, assemble_text

EXIT_OK = 0
EXIT_FAILURE = 1


def build_parser():
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 3)."
    )
    parser.add_argument("source", help="путь к исходному файлу (CSV)")
    parser.add_argument("output", help="путь к файлу-результату")
    parser.add_argument("--test", action="store_true", help="вывести внутреннее представление")
    return parser


def run(args):
    with open(args.source, encoding="utf-8", newline="") as file:
        program = assemble_text(file.read().splitlines())
    if args.test:
        for instruction in program:
            print(", ".join(f"{key}={value}" for key, value in instruction.items()))


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except (OSError, AsmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
