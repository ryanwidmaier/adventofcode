import itertools
from pathlib import Path


from util.io import read_input


def main(filename: str):
    p = Path(__file__).parent
    lines = read_input(p / filename)

    part1(lines)
    part2(lines)


def part1(lines: list[str]):
    answer = 0

    # o ? ? v ? ? ? y

    # o o o ! . . . .
    # o v o v o v o !
    # o . . ! . . . .
    # o . . v o . . !
    # o . y v . o . y

    for line in lines:
        pattern = solve_line(line)
        answer += len(pattern)
        print(f"{line} -> {pattern}")

    print(f"Part 1: {answer}")


def solve_line(line: str) -> str:
    all_chars = set(line)
    if all_chars == {'?'}:
        return 'x'

    for length in range(1, len(line)):
        pattern = []
        for pos in range(length):
            found = set(line[pos::length])
            found.discard('?')

            # Modulo Conflict
            if len(found) > 1:
                break

            pattern.append(found.pop() if found else '?')

        if len(pattern) == length:
            return ''.join(pattern)

    return line


def part2(grid: list):
    answer = solve_line(''.join(grid))

    print(f"Part 2: {len(answer)}")


if __name__ == '__main__':
    print('********** Example ************')
    main('example.txt')
    print()
    print('********** Input ************')
    main('input.txt')
