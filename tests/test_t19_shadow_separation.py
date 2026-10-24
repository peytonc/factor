"""Checks T19 on random forks and random suffixes, for all three fork types."""
from __future__ import annotations

import math

from checker import Checker
from core import PQ_STEP, cross, geo_from_pq, walk_pq


def test_t19(cfg):
    chk = Checker("T19")
    rng = cfg.rng("t19")
    for _ in range(cfg.trials):
        u = walk_pq("".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth))))
        alphas = dict(zip(("BC", "AB", "AC"), geo_from_pq(*u)))
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 2)))
        for kind in ("BC", "AB", "AC"):
            alpha = alphas[kind]
            (p, q), (pp, qp) = walk_pq(suffix, PQ_STEP[kind[0]](*u)), walk_pq(suffix, PQ_STEP[kind[1]](*u))
            chk.check(cross((p, q), (pp, qp)) == 2 * alpha, f"{kind}: |pq'-qp'| != 2 alpha at fork {u}")
            n = p * q * pp * qp + alpha * alpha
            s = math.isqrt(n)
            chk.check(s * s == n, f"{kind}: a a' + alpha^2 not a square at fork {u}")
            rec = {(s + d) // qp for d in (alpha, -alpha) if (s + d) % qp == 0}
            chk.check(p in rec, f"{kind}: factor recovery failed at fork {u}")
    chk.finalize()
