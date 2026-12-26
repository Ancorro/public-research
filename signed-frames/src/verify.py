"""Verify class counts independently and compare the saved marginal histograms."""
import csv
import json
from collections import Counter
from itertools import combinations, permutations
from math import factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def connected_counts(limit):
    # Burnside: each orbit of unordered pairs can be independently present/absent.
    # Before size n, multisets[n] counts all disconnected n-vertex classes.
    multisets = [1] + [0] * limit
    for n in range(1, limit + 1):
        total = 0
        for perm in permutations(range(n)):
            pairs = set(combinations(range(n), 2))
            orbits = 0
            while pairs:
                i, j = next(iter(pairs))
                orbits += 1
                while (i, j) in pairs:
                    pairs.remove((i, j))
                    i, j = sorted((perm[i], perm[j]))
            total += 1 << orbits
        assert total % factorial(n) == 0
        count = total // factorial(n) - multisets[n]
        yield n, count
        for _ in range(count):
            for k in range(n, limit + 1):
                multisets[k] += multisets[k - n]


def test_product():
    # X on alternating sites exchanges basis strings b and b XOR 21.
    ring = [(i, (i + 1) % 6) for i in range(6)]
    for extra, sign in [([], 1), ([(0, 2), (2, 4), (4, 0)], -1)]:
        amplitudes = [(-1) ** sum((b >> i & 1) * (b >> j & 1)
                                 for i, j in ring + extra) for b in range(64)]
        assert all(amplitudes[b ^ 21] == sign * a for b, a in enumerate(amplitudes))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    test_product()
    with open(ROOT / "build" / "graphs.csv") as f:
        rows = list(csv.DictReader(f))
    with open(ROOT / "data" / "reference.json") as f:
        ref = json.load(f)
    assert len(rows) == len({(r["vertices"], r["edges"]) for r in rows}) == 12111
    for n, count in connected_counts(8):
        if n < 3:
            continue
        subset = [r for r in rows if int(r["vertices"]) == n]
        assert len(subset) == count, n
        for mode in ("axis", "signed"):
            actual = Counter(r[mode] for r in subset)
            assert actual == ref[str(n)][mode], (n, mode)
            for r in subset:
                mask = int(r[mode + "_mask"])
                assert 0 <= mask < 2 ** n and bin(mask).count("1") == int(r[mode])
        print(n, count, "classes and both marginal histograms verified")
