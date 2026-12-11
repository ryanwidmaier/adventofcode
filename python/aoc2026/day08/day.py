import re
import sys
from pathlib import Path
from typing import Any, NamedTuple

from util.io import read_input


parse_re = re.compile(r'')


def main(filename: str):
    p = Path(__file__).parent / filename
    lines = p.read_text().split('\n')
    seed = lines[0].split()[-1]
    pw_start = int(lines[1].split()[-1])
    pw_length = int(lines[2].split()[-1])

    part1(seed, pw_start, pw_length)
    part2(seed, pw_start, pw_length)


def part1(seed: str, pw_start: int, pw_length: int):
    buffer = seed
    n = 1
    while len(buffer) < pw_start + pw_length:
        buffer = buffer + ''.join(reversed(buffer[n-1:n+n-1]))
        n += 1

    answer = buffer[pw_start-1:pw_start+pw_length-1]
    print(f"Part 1: {answer}")


class Round(NamedTuple):
    round: int
    new_length: int

    @property
    def add_start(self):
        return self.new_length - self.round - 1

    @property
    def src_start(self):
        return self.round

    @property
    def src_end(self):
        return self.round + self.round


def part2(seed: str, pw_start: int, pw_length: int):
    pw_start += 100_000_000_000_000
    pw_start -= 1

    # [(round/start, new_len)]
    length = len(seed)
    rounds = []

    # Walk up, tracking the rounds till we get to the target
    for n in range(9999999999):
        length += n
        rounds.append(Round(n, length))
        if length >= pw_start + pw_length:
            break

    # Now walk backwards, till we resolve all the chars from the target
    answer = ''
    for char_idx in range(pw_length):
        n = pw_start + char_idx
        round_ = find_round(rounds, n)
        print(f"Round {round_.round}, n={n:,}")
        while n >= len(seed):
            # Find index within the copied range
            add_idx = n - round_.add_start
            print(f"  {add_idx:,} = {n:,} - {round_.add_start:,}")

            # Map copied range back to source
            n = round_.round * 2 - 1- add_idx
            print(f"  {n:,} = {round_.round:,} * 2 - 1 - {add_idx:,}")

            # Find round this was copied from
            round_ = find_round(rounds, n)
            print(f"Round {round_.round}, n={n:,}")

        print(f"  - adding - {seed[n]}")
        print('-------------------------')
        answer += seed[n]

    print(f"Part 2: {answer}")


def find_round(rounds: list[Round], n: int) -> Round:
    for r in rounds:
        if r.new_length > n:
            return r
    raise ValueError()


if __name__ == '__main__':
    print('********** Example ************')
    main('example.txt')
    print()
    print('********** Input ************')
    main('input.txt')
