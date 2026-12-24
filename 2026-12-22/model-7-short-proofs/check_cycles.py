"""Exact cover times for the graphs in Deng and Wang, eqs. (21) and (22)."""

from fractions import Fraction
from functools import lru_cache


def cover_time(*cycles):
    neighbors = []
    for size in cycles:
        start = len(neighbors)
        for i in range(size):
            neighbors.append((start + (i - 1) % size, start + (i + 1) % size))

    @lru_cache(None)
    def remaining(uncovered):
        if not uncovered:
            return Fraction(0)
        # Multiply the first-step equation by n. Empty draws leave the
        # state unchanged; move their terms to the left before dividing.
        total = Fraction(len(neighbors))
        productive = 0
        for pair in neighbors:
            options = [v for v in pair if uncovered & (1 << v)]
            if options:
                productive += 1
                total += sum(remaining(uncovered ^ (1 << v)) for v in options) / len(options)
        return total / productive

    return remaining((1 << len(neighbors)) - 1)


if __name__ == "__main__":
    # Cross-check with the paper's separate 12-vertex example.
    assert cover_time(4, 4, 4) == Fraction(390968681, 16200000)
    assert cover_time(3, 3, 3, 3) == Fraction(222738867019, 9685021500)
    triangles = cover_time(3, 3, 3)
    rings = cover_time(4, 5)
    for name, value in [("3C3", triangles), ("C4 + C5", rings), ("gap", rings - triangles)]:
        print(f"{name}: {value} = {float(value):.9f}")
    assert rings > triangles
