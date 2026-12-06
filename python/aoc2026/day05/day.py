import itertools
import heapq
from pathlib import Path

from util.io import read_input


def main(filename: str):
    p = Path(__file__).parent
    lines = read_input(p / filename, parse_line)
    lines = transform_input(lines)

    part1(lines)
    part2(lines)


def parse_line(line: str) -> str:
    return line


def transform_input(lines: list) -> list[str]:
    return lines[0].strip().split(' ')


def part1(ops: list[str]):
    answer = 0
    seen = {}

    ops = ops + ['']
    for op_set in itertools.product(ops, repeat=3):
        register = '0'
        for op in op_set:
            register = apply(register, op)

        if register not in seen:
            seen[register] = op_set
            answer += int(register)

    for val, op_set in sorted(seen.items(), key=lambda x: int(x[0])):
        print(f"{val}: {''.join(op_set)}")

    print(f"Part 1: {answer}")


def apply(register: str, op: str) -> str:
    if op == '':
        return register

    op = op[1:-1]
    if op.isnumeric():
        if register == '0':
            return op
        return register + op
    elif op.startswith('*'):
        val = int(op[1:])
        return str(int(register) * val)
    elif op.startswith('/'):
        val = int(op[1:])
        return str(int(register) // val)
    elif '->' in op:
        a, b = op.split('->')
        return register.replace(a, b)
    elif op == 'oct':
        return oct(int(register))[2:]
    elif op == 'bksp':
        return register[:-1] or '0'

    raise Exception(f"Unknown op: {op}")


def part2(ops: list):
    seen = {'0'}
    frontier = [(0, '0')]

    for depth, register in frontier:
        for op in ops:
            new_register = apply(register, op)
            if len(new_register) >= 5:
                continue

            if new_register in seen:
                continue

            seen.add(new_register)
            heapq.heappush(frontier, (depth+1, new_register))

    answer = sum(int(s) for s in seen)
    print(f"Part 2: {answer}")



if __name__ == '__main__':
    print('********** Example ************')
    main('example.txt')
    print()
    print('********** Input ************')
    main('input.txt')
