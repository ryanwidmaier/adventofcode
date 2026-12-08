import re
import timeit
from pathlib import Path

from util.grid import Coord
from util.io import read_input


parse_re = re.compile(r'')


def main(filename: str, p2_coords: dict[int, Coord], target: int):
    p = Path(__file__).parent
    lines = read_input(p / filename, parse_line)
    lines = transform_input(lines)

    grid = part1(lines)
    part2(grid, p2_coords, target)


def parse_line(line: str) -> list[tuple[int, int]]:
    """ Parse lines to edge pairs."""
    # 1-2,3,4
    start, ends = line.split('-')
    ends = ends.split(',')

    start = int(start)
    ends = [int(end) for end in ends]

    found = []
    for end in ends:
        found.append((start, end))

    return found


def transform_input(pairs: list[list[tuple[int, int]]]) -> dict[int, set[int]]:
    """
    Take in pairs, and generate edge lookup dictionary
    """
    lookup = {}
    for group in pairs:
        for start, end in group:
            lookup[start] = lookup.get(start, set())
            lookup[end] = lookup.get(end, set())

            lookup[start].add(end)
            lookup[end].add(start)

    return lookup


def part1(pairs: dict[int, set[int]]):
    answer = 0

    # Separate corners, edges & interior
    corners = [key for key in pairs.keys() if len(pairs[key]) == 2]
    edges = {key for key, ends in pairs.items() if len(ends) == 3}
    interior = {key for key, ends in pairs.items() if len(ends) == 4}

    # Now start from 1 corner, and expand out the edges. Also seed the x and y direction
    grid = {
        Coord(0, 0): corners[0],
    }
    placed = {k for k in grid.values()}

    # fill first row & column
    fill_edges(grid, pairs, placed, corners, interior, Coord(0, 0), Coord(1, 0))
    fill_edges(grid, pairs, placed, corners, interior, Coord(0, 0), Coord(0, 1))

    # Now fill rest using top and left
    max_x = max(c.x for c in grid.keys())
    max_y = max(c.y for c in grid.keys())

    for x in range(1, max_x+1):
        for y in range(1, max_y+1):
            up = grid.get(Coord(x, y-1))
            left = grid.get(Coord(x-1, y))

            # Find a key that links to both
            up_outs = pairs.get(up)
            left_outs = pairs.get(left)

            overlap = up_outs.intersection(left_outs)
            overlap.difference_update(placed)
            if len(overlap) != 1:
                raise ValueError("??")

            key = overlap.pop()
            grid[Coord(x, y)] = key
            placed.add(key)

    print_grid(grid)

    middle = grid[Coord(max_x // 2, max_y // 2)]
    print(f"Part 1: {middle}")
    print()
    print()
    return grid



def fill_edges(
    grid: dict[Coord, int],
    pairs: dict[int, set[int]],
    placed: set[int],
    corners: list[int],
    interior: set[int],
    coord: Coord,
    delta: Coord
):
    """Walk along one edge, placing all keys until the next corner is hit"""
    next_key = None
    while next_key not in corners:
        key = grid[coord]
        candidate_keys: set[int] = pairs[key].copy()
        candidate_keys.difference_update(placed)
        candidate_keys.difference_update(interior)

        if len(candidate_keys) == 0:
            return

        next_key = next(iter(candidate_keys))

        coord = coord + delta
        grid[coord] = next_key
        placed.add(next_key)



def part2(grid: dict[Coord, int], p2_coords: dict[int, Coord], target: int):
    # We don't need th rest of the grid..
    grid = {c: key for c, key in grid.items() if key in {1, 2, 3, target}}

    # Brute force.. just try all orientations
    grid = find_orientation(grid, p2_coords)

    answer = next(c for c in grid.keys() if grid.get(c) == target)
    print(f"Part 2: {answer}")


def find_orientation(grid: dict[Coord, int], p2_coords: dict[int, Coord]):
    for _ in range(4):
        print(f"Rot {_}")
        print_grid(grid)
        if all(grid.get(c2) == k2 for k2, c2 in p2_coords.items()):
            return grid

        grid = rotate(grid, p2_coords)

    grid = flip(grid)
    for _ in range(4):
        print(f"Rot {_}, flip")
        print_grid(grid)
        if all(grid.get(c2) == k2 for k2, c2 in p2_coords.items()):
            return grid

        grid = rotate(grid, p2_coords)

    raise ValueError()


def rotate(grid: dict[Coord, int], p2_coords: dict[int, Coord]) -> dict[Coord, int]:
    max_x = max(c.x for c in grid.keys())
    max_y = max(c.y for c in grid.keys())

    # (1, 1) -> (1, 1) -> (4 - 1, 1)
    # (3, 1) -> (1, 3)

    # . . . . .
    # . 1 . 2 .  <-- (3, 1)
    # . . . . .
    # . 4 . 3 .  <-- (3, 3)
    # . . . . .

    grid = {Coord(max_x - c.y, c.x): k for c, k in grid.items()}

    # Shift grid so 1 is where p2_coords wants it
    shift_ = p2_coords[1] - next(c for c, key in grid.items() if key == 1)
    return {c + shift_: key for c, key in grid.items()}


def flip(grid: dict[Coord, int]) -> dict[Coord, int]:
    max_y = max(c.y for c in grid.keys())
    return {Coord(c.x, max_y - c.y): k for c, k in grid.items()}


def print_grid(grid: dict[Coord, int]):
    min_x = min(c.x for c in grid.keys())
    min_y = min(c.y for c in grid.keys())
    max_x = max(c.x for c in grid.keys())
    max_y = max(c.y for c in grid.keys())

    for y in range(min_y, max_y+1):
        next_row = ''
        for x in range(min_x, max_x+1):
            print(grid.get(Coord(x, y), ' '), end='')
            next_row += '|'
            if x < max_x:
                print('--', end='')
                next_row += '  '

        print()
        if y < max_y:
            print(next_row)




if __name__ == '__main__':
    print('********** Example ************')
    p2_coords = {
        1: Coord(11, 20),
        2: Coord(10, 22),
        3: Coord(12, 20)
    }
    duration = timeit.timeit(
        lambda: main('example.txt', p2_coords, 7), number=1
    )
    print(f'Part 1 Time: {duration}')
    print()
    print('********** Input ************')
    p2_coords = {
        1: Coord(47, 30),
        2: Coord(29, 59),
        3: Coord(56, 35),
    }
    timeit.timeit(
        lambda: main('input.txt', p2_coords, 2026), number=1
    )
    print(f'Part 2 Time: {duration}')
