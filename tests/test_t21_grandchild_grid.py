"""Checks T21 at every node of the enumerated tree."""
from __future__ import annotations

import math
from itertools import combinations

from checker import Checker
from core import E_HALF, PQ_STEP, cross, enumerate_tree, geo_from_pq

_SIGN = {"B": (1, 1), "C": (-1, 1), "A": (1, -1)}
_H = (1, 5, 2)
_TABLE = {
    ("AB", "AB"): lambda a, b, c: 4 * (a + c), ("AB", "AC"): lambda a, b, c: 2 * (3 * a + 2 * c), ("AB", "BC"): lambda a, b, c: 2 * (2 * a + c),
    ("AC", "AB"): lambda a, b, c: 2 * (a + 2 * b), ("AC", "AC"): lambda a, b, c: 4 * (a + b), ("AC", "BC"): lambda a, b, c: 2 * (2 * a + b),
    ("BC", "AB"): lambda a, b, c: 2 * (2 * b + c), ("BC", "AC"): lambda a, b, c: 2 * (3 * b + 2 * c), ("BC", "BC"): lambda a, b, c: 4 * (b + c),
}


def _pick(t, pair):
    a, b, c = t
    return {"BC": a, "AB": b, "AC": c}["".join(sorted(pair))]


def test_t21(cfg):
    chk = Checker("T21")
    ea, eb = E_HALF["a"], E_HALF["b"]
    for node in enumerate_tree(cfg.depth):
        v = (math.isqrt(node.v[0]), math.isqrt(node.v[1]))
        a, b, c = geo_from_pq(*v)
        kid = {g: PQ_STEP[g](*v) for g in "ABC"}
        X = {(g1, g2): PQ_STEP[g2](*kid[g1]) for g1 in "ABC" for g2 in "ABC"}
        for (g1, g2), x in X.items():                                   # (a) two-level rule
            a1, b1, c1 = geo_from_pq(*kid[g1])
            s, t = _SIGN[g2]
            want = tuple(c1 * _H[i] + s * a1 * ea[i] + t * b1 * eb[i] for i in range(3))
            chk.check(want == (x[0] ** 2, x[1] ** 2, x[0] * x[1]), f"(a) frame form fails at {v}, {g1}{g2}")
        for x, y in combinations(X, 2):                                  # (a) distance formula
            (a1, b1, c1), (a2, b2, c2) = geo_from_pq(*kid[x[0]]), geo_from_pq(*kid[y[0]])
            (s, t), (s2, t2) = _SIGN[x[1]], _SIGN[y[1]]
            chk.check(cross(X[x], X[y]) ** 2 == 2 * (c1 * c2 - s * s2 * a1 * a2 - t * t2 * b1 * b2), f"(a) formula fails at {v}")
        for g1 in "ABC":                                                 # (b) rows
            for pair in ("BC", "AB", "AC"):
                chk.check(cross(X[g1, pair[0]], X[g1, pair[1]]) == 2 * _pick(geo_from_pq(*kid[g1]), pair), f"(b) row fails at {v}")
        for g2 in "ABC":                                                 # (c) columns
            for pair in ("BC", "AB", "AC"):
                chk.check(cross(X[pair[0], g2], X[pair[1], g2]) == 2 * _pick((a, b, c), pair), f"(c) column fails at {v}")
        for r in ("AB", "AC", "BC"):                                     # (d), (e)
            for s in ("AB", "AC", "BC"):
                d1, d2 = cross(X[r[0], s[0]], X[r[1], s[1]]), cross(X[r[0], s[1]], X[r[1], s[0]])
                chk.check(d1 == d2 == _TABLE[r, s](a, b, c), f"(d) diagonals fail at {v}, {r}x{s}")
                k = 2 * _pick((a, b, c), r)
                rr = 4 * _pick(geo_from_pq(*kid[r[0]]), s) * _pick(geo_from_pq(*kid[r[1]]), s)
                chk.check(d1 * d1 == rr + (-1 if s == "AC" else 1) * k * k, f"(e) trapezoid law fails at {v}, {r}x{s}")
    chk.finalize()
