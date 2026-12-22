"""Checks T22's common-suffix determinant and lattice identities."""
from __future__ import annotations

from functools import reduce
from itertools import combinations
from math import gcd

from checker import Checker
from core import walk_pq

PREFIXES = ("AA", "AB", "AC", "BA", "BB", "BC", "CA", "CB", "CC")


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def plucker_holds(vectors):
    D = {(i, j): det(vectors[i], vectors[j]) for i, j in combinations(range(len(vectors)), 2)}
    for i, j, k, l in combinations(range(len(vectors)), 4):
        if D[i, j] * D[k, l] - D[i, k] * D[j, l] + D[i, l] * D[j, k] != 0:
            return False
    return True


def test_t22(cfg):
    chk = Checker("T22")
    base = [walk_pq(word) for word in PREFIXES]
    base_dets = [det(x, y) for x, y in combinations(base, 2)]
    chk.check(reduce(gcd, (abs(d) for d in base_dets)) == 2, "base determinant gcd is not 2")
    chk.check(all((p - q) % 2 == 0 for p, q in base), "prefix is outside same-parity lattice")
    chk.check(plucker_holds(base), "base Plucker identity failed")

    rng = cfg.rng("t22")
    for _ in range(cfg.trials):
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 3)))
        transformed = [walk_pq(suffix, pair) for pair in base]
        sign = -1 if suffix.count("B") % 2 else 1
        chk.check(
            [det(x, y) for x, y in combinations(transformed, 2)]
            == [sign * d for d in base_dets],
            f"global determinant sign failed for suffix {suffix}",
        )
        chk.check(
            reduce(gcd, (abs(det(x, y)) for x, y in combinations(transformed, 2))) == 2,
            f"transformed determinant gcd failed for suffix {suffix}",
        )
        chk.check(all((p - q) % 2 == 0 for p, q in transformed), "transformed vector outside L")
        chk.check(plucker_holds(transformed), f"transformed Plucker identity failed for {suffix}")
    chk.finalize()
