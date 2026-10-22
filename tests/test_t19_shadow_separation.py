"""T19 — Shadow Separation.

For random forks u and random suffixes R (all three fork types B/C, A/B, A/C):
(a) |p q' - q p'| = 2 alpha;  (b) a a' + alpha^2 is a perfect square S^2;
(c) the key's factors are recovered from (shadow, alpha, a) by p = (S ± alpha)/q'.
"""
from __future__ import annotations

import math

from checker import Checker

_G = {"A": lambda p, q: (p, 2 * p + q), "B": lambda p, q: (q, 2 * q + p), "C": lambda p, q: (q, 2 * q - p)}


def _run(word, pq):
    for g in word:
        pq = _G[g](*pq)
    return pq


def test_t19(cfg):
    chk = Checker("T19", "Shadow Separation")
    rng = cfg.rng("t19")
    for _ in range(cfg.trials):
        u = _run("".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth))), (1, 3))
        pu, qu = u
        alphas = {"BC": pu * qu, "AB": (qu * qu - pu * pu) // 2, "AC": (qu * qu + pu * pu) // 2}
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 2)))
        for kind, (g1, g2) in (("BC", ("B", "C")), ("AB", ("A", "B")), ("AC", ("A", "C"))):
            alpha = alphas[kind]
            (p, q), (pp, qp) = _run(suffix, _G[g1](*u)), _run(suffix, _G[g2](*u))
            chk.check(abs(p * qp - q * pp) == 2 * alpha, f"{kind}: |pq'-qp'| != 2 alpha at fork {u}")
            n = p * q * pp * qp + alpha * alpha
            s = math.isqrt(n)
            chk.check(s * s == n, f"{kind}: a a' + alpha^2 not a square at fork {u}")
            rec = {(s + d) // qp for d in (alpha, -alpha) if (s + d) % qp == 0}
            chk.check(p in rec, f"{kind}: factor recovery failed at fork {u}")
    chk.finalize()
