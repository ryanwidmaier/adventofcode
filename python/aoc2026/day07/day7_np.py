
import numpy as np


def parse_input(filename):
    """Parse the input file into locations and relative constraints."""
    instructions = {}
    locations = {}

    with open(filename) as file:
        for line in file:
            parts = line.split()
            if not parts:
                continue

            name = parts[0]

            if parts[2] == "at":
                locations[name] = tuple(map(int, parts[3].split(",")))

            elif parts[2] == "between":
                first, second = parts[3], parts[5]
                instructions.setdefault(name, []).append(
                    ("between", first, second)
                )

            elif parts[3] == "from":
                dx, dy = map(int, parts[2].split(","))
                reference = parts[4]

                instructions.setdefault(name, []).append(
                    ("offset", reference, dx, dy)
                )

    return instructions, locations


def find_relevant_variables(instructions, required):
    """Find all variables connected to the required ones."""
    needed = set(required)

    old_len = None
    while len(needed) != old_len:
        old_len = len(needed)

        for name, constraints in instructions.items():
            connected = {name}

            for constraint in constraints:
                connected.update(constraint[1:3])

            if not connected.isdisjoint(needed):
                needed.update(connected)

    return needed


def build_system(instructions, locations, variables):
    """Build the matrices representing the system of linear equations."""
    index = {name: i for i, name in enumerate(variables)}

    equation_count = (
        len(locations.keys() & variables)
        + sum(
            len(constraints)
            for name, constraints in instructions.items()
            if name in variables
        )
    )

    matrix = np.zeros((equation_count, len(variables)))
    values = np.zeros((equation_count, 2))

    row = 0

    for name in variables:
        if name in locations:
            matrix[row, index[name]] = 1
            values[row] = locations[name]
            row += 1

        for constraint in instructions.get(name, []):
            if constraint[0] == "between":
                _, first, second = constraint

                # 2A - B - C = 0
                matrix[row, index[name]] = 2
                matrix[row, index[first]] = -1
                matrix[row, index[second]] = -1

            else:
                _, reference, dx, dy = constraint

                # A - B = (dx, dy)
                matrix[row, index[name]] = 1
                matrix[row, index[reference]] = -1
                values[row] = dx, dy

            row += 1

    return matrix, values, index


def main():
    instructions, locations = parse_input("input.txt")

    required = {"SHOVEL", "X"}
    relevant = find_relevant_variables(instructions, required)

    matrix, values, index = build_system(
        instructions, locations, relevant
    )

    result, residuals, rank, singular_values = np.linalg.lstsq(
        matrix, values, rcond=None
    )
    print(residuals, rank, singular_values)

    for name in ("SHOVEL", "X"):
        coordinates = result[index[name]]
        print(",".join(str(int(x)) for x in coordinates))


if __name__ == "__main__":
    main()
