"""Checks T22's common-suffix determinant and lattice identities."""
from __future__ import annotations

from functools import reduce
from itertools import combinations
from math import gcd

from checker import Checker
from core import PQ_STEP, walk_pq

PREFIXES = ("AA", "AB", "AC", "BA", "BB", "BC", "CA", "CB", "CC")


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def test_t22(cfg):
    chk = Checker("T22")
    base = [walk_pq(word) for word in PREFIXES]
    base_dets = [det(x, y) for x, y in combinations(base, 2)]
    chk.check(reduce(gcd, (abs(d) for d in base_dets)) == 2, "base determinant gcd is not 2")
    chk.check(all((p - q) % 2 == 0 for p, q in base), "prefix is outside same-parity lattice")

    rng = cfg.rng("t22")
    for _ in range(cfg.trials):
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 3)))
        transformed = [walk_pq(suffix, pair) for pair in base]
        sign = -1 if suffix.count("B") % 2 else 1
        # The determinant sign is det(W), the product of generator determinants.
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
    chk.finalize()
