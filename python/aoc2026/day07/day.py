import re
from collections import deque, defaultdict
from pathlib import Path
from typing import Any, NamedTuple

from util.grid import Coord, print_dict_grid
from util.io import read_input

from PIL import Image, ImageDraw, ImageFont


at_re = re.compile(r'(?P<key>\w+) is at (?P<x>\d+),(?P<y>\d+)')
from_re = re.compile(
    r'(?P<key>\w+) '
    r'is (?P<x>[\-+]\d+),(?P<y>[\-+]\d+) '
    r'from (?P<key_src>\w+)'
)
between_re = re.compile(
    r'(?P<key>\w+) '
    r'is between (?P<key1>\w+) '
    r'and (?P<key2>\w+)'
)


class At(NamedTuple):
    key: str
    c: Coord


class From(NamedTuple):
    key: str
    key_src: str
    delta: Coord


class Between(NamedTuple):
    key: str
    key1: str
    key2: str



def main(filename: str, do_part2: bool):
    p = Path(__file__).parent
    lines = read_input(p / filename, parse_line)

    grid = part1(lines)
    if do_part2:
        part2(lines, grid)


def parse_line(line: str) -> At | From | Between:
    if m := at_re.match(line):
        return At(
            key=m.group('key'),
            c=Coord(int(m.group('x')), int(m.group('y')))
        )
    if m := from_re.match(line):
        return From(
            key=m.group('key'),
            key_src=m.group('key_src'),
            delta=Coord(int(m.group('x')), int(m.group('y')))
        )
    if m := between_re.match(line):
        return Between(
            key=m.group('key'),
            key1=m.group('key1'),
            key2=m.group('key2'),
        )

    raise ValueError()


def part1(lines: list[At | From | Between]) -> dict[str, Coord]:
    grid = {}
    unresolved = lines.copy()

    # Keep looping till nothing further resolves
    size = len(unresolved) + 1
    while len(unresolved) != size:
        size = len(unresolved)
        next_pass = []
        for line in unresolved:
            if isinstance(line, At):
                grid[line.key] = line.c
            elif isinstance(line, From):
                if line.key_src in grid:
                    grid[line.key] = grid[line.key_src] + line.delta
                elif line.key in grid:
                    grid[line.key_src] = grid[line.key] - line.delta
                else:
                    next_pass.append(line)
            elif isinstance(line, Between):
                if line.key1 not in grid or line.key2 not in grid:
                    next_pass.append(line)
                else:
                    grid[line.key] = (grid[line.key1] + grid[line.key2]) // 2
        unresolved = next_pass

    answer = grid['SHOVEL']
    print(f"Part 1: {answer}")
    return grid


def part2(lines: list[At | From | Between], grid: dict[str, Coord]):

    # Build a lookup, for easier pruning
    lookup = defaultdict(list)
    for line in lines:
        if isinstance(line, At):
            lookup[line.key].append(line)
        elif isinstance(line, From):
            lookup[line.key].append(line)
            lookup[line.key_src].append(line)
        elif isinstance(line, Between):
            lookup[line.key].append(line)
            lookup[line.key1].append(line)
            lookup[line.key2].append(line)

    # Get just the lines relavant to X
    needed: set[At | From | Between] = set()
    skip: set[str] = set()
    def add_(key_: str):
        if key_ in skip:
            return

        skip.add(key_)
        if key_ in grid:
            return

        for line in lookup[key_]:
            if isinstance(line, At):
                needed.add(line)
            elif isinstance(line, From):
                needed.add(line)
                add_(line.key_src)
                add_(line.key)
            elif isinstance(line, Between):
                needed.add(line)
                add_(line.key)
                add_(line.key1)
                add_(line.key2)

    add_("X")

    # Now lets resolve what we can

    print(f"Part 2: ")


def draw_part2(lookup: dict[Coord, str]):
    min_c, max_c = Coord.minmax(*lookup.keys())
    shift = Coord(min_c.x * -1 + 500, min_c.y * -1 + 500)
    new_max = max_c - min_c + Coord(1000, 1000)

    img = Image.new("RGB", (new_max.x, new_max.y), "white")
    draw = ImageDraw.Draw(img)

    fnt = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 100)
    for c, key in lookup.items():
        c = c + shift
        draw.multiline_text((c.x, c.y), '*', font=fnt, fill=(255, 0, 0))

    img.save("pillow_output.png")


if __name__ == '__main__':
    print('********** Example ************')
    main('example.txt', False)
    print()
    print('********** Input ************')
    main('input.txt', True)
