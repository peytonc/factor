"""Checks T20 on random paths and random cut points."""
from __future__ import annotations

import math

from checker import Checker
from core import cross, qform, state_from_pq, vec_sub, walk_pq


def test_t20(cfg):
    chk = Checker("T20")
    rng = cfg.rng("t20")
    for _ in range(cfg.trials):
        word = "".join(rng.choice("ABC") for _ in range(rng.randint(1, cfg.depth + 6)))
        x = walk_pq(word)
        p, q = x
        a = p * q
        j = rng.randint(1, len(word))
        u, y = walk_pq(word[:j]), walk_pq(word[j:])
        D = cross(x, y)
        chk.check(D == abs(3 * u[0] - u[1]), f"(a) tail separation fails for {word} at j={j}")
        chk.check(qform(vec_sub(state_from_pq(*x), state_from_pq(*y))) == -D * D, f"(a) length form fails for {word} at j={j}")
        alpha = D // 2
        n = a * y[0] * y[1] + alpha * alpha
        s = math.isqrt(n)
        chk.check(s * s == n and s == (p * y[1] + q * y[0]) // 2, f"(c) not a square for {word} at j={j}")
        y1 = walk_pq(word[1:])
        D1 = cross(x, y1)
        chk.check(D1 == (4 if word[0] == "C" else 2), f"(b) alpha_1 wrong for {word}")
        if j < len(word):
            chk.check(cross(y, walk_pq(word[j + 1:])) == (4 if word[j] == "C" else 2), f"(b) tail step wrong for {word}")
        if p > 1:
            al1, S = D1 // 2, (p * y1[1] + q * y1[0]) // 2
            g = math.gcd(S - al1, a)
            chk.check(g in (p, q) and (S * S - al1 * al1) % a == 0 and S % a not in (al1 % a, (-al1) % a),
                      f"(d) no factor from one-move tail for {word}")
    chk.finalize()
