"""Checks exact A/B/C run evaluation and inversion in T27."""
from __future__ import annotations

import math

from checker import Checker
from core import walk_pq


def b_run(p, q, k):
    x0, x1 = p, q
    for _ in range(k):
        x0, x1 = x1, 2 * x1 + x0
    return x0, x1


def test_t27(cfg):
    chk = Checker("T27")
    rng = cfg.rng("t27")
    for _ in range(cfg.trials * 5):
        prefix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 2)))
        p, q = walk_pq(prefix)
        k = rng.randint(0, max(1, cfg.depth * 8))

        a_pair = (p, q + 2 * k * p)
        chk.check(a_pair == walk_pq("A" * k, (p, q)), "A closed form disagrees with direct steps")
        n_a = a_pair[0] * a_pair[1]
        a_numerator = n_a - p * q
        a_denominator = 2 * p * p
        chk.check(
            a_numerator >= 0
            and a_numerator % a_denominator == 0
            and a_numerator // a_denominator == k,
            "A inverse failed to recover the run length",
        )

        d = q - p
        c_pair = (p + k * d, q + k * d)
        chk.check(c_pair == walk_pq("C" * k, (p, q)), "C closed form disagrees with direct steps")
        n_c = c_pair[0] * c_pair[1]
        discriminant = d * d + 4 * n_c
        root = math.isqrt(discriminant)
        chk.check(root * root == discriminant, "C inverse discriminant was not square")
        x = (root - d) // 2
        chk.check(x == p + k * d, "C inverse returned wrong translated coordinate")
        chk.check((x - p) % d == 0 and (x - p) // d == k, "C inverse returned wrong exponent")

        b_pair = b_run(p, q, k)
        chk.check(b_pair == walk_pq("B" * k, (p, q)), "B recurrence disagrees with direct steps")
        n_b = b_pair[0] * b_pair[1]
        for j in range(k):
            earlier = b_run(p, q, j)
            chk.check(earlier[0] * earlier[1] < n_b,
                      "B consecutive products are not strictly increasing")
    chk.finalize()
