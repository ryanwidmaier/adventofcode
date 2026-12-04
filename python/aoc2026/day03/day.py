from pathlib import Path

from util.grid import grid_walk, Coord
from util.io import read_input


def main(filename: str):
    p = Path(__file__).parent
    lines = read_input(p / filename)

    part1(lines)
    part2(lines)


def part1(grid: list[list[str]]):
    answer = 0

    max_dimm = Coord(len(grid[0]), len(grid))

    for c, v in grid_walk(grid):
        if v == '#':
            answer += count_squares(grid, c, max_dimm)

    print(f"Part 1: {answer}")

def count_squares(grid: list[list[str]], start: Coord, max_dimm: Coord) -> int:
    """Form a start square, count all squares that fit in the grid"""
    total = 0
    delta = max_dimm - start
    for n in range(1, min(delta.x, delta.y)):
        corners = [
            start,
            start + Coord(n, 0),
            start + Coord(0, n),
            start + Coord(n, n),
        ]
        if all(grid[cc.y][cc.x] == '#' for cc in corners):
            total += 1

    return total


def part2(grid: list):
    answer = 0
    max_dimm = Coord(len(grid[0]), len(grid))

    for c, v in grid_walk(grid):
        answer += count_squares2(grid, c, max_dimm)

    print(f"Part 2: {answer}")


def count_squares2(grid: list[list[str]], start: Coord, max_dimm: Coord) -> int:
    """Form a start square, count all squares that fit in the grid"""
    total = 0
    delta = max_dimm - start
    for n in range(1, min(delta.x, delta.y)):
        for rotate in range(n):
            corners = [
                start + Coord(rotate, 0),
                start + Coord(0, rotate) + Coord(n, 0),
                start + Coord(0, -rotate) + Coord(0, n),
                start + Coord(-rotate, 0) + Coord(n, n),
            ]
            if all(grid[cc.y][cc.x] == '#' for cc in corners):
                total += 1

    return total


if __name__ == '__main__':
    print('********** Example ************')
    main('example.txt')
    print()
    print('********** Input ************')
    main('input.txt')
