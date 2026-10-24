"""Checks T16 at every node of the enumerated tree, using exact integer and rational
comparisons: (a) the one-move classification; (b) lambda lies in the cylinder of its last
k moves for every k, the 3^k cylinders abut end to end across (1, inf), and the word is
unique for k <= 3; (c) the bracket on p holds at every node with p > 1, holds for no other
word with k <= 3, and the closed brackets cover every integer below sqrt(a)."""
from __future__ import annotations

import itertools
import math
from fractions import Fraction

from core import enumerate_tree, factors_from_v
from checker import Checker

_RATIO_MATRIX = {"A": (1, 2, 0, 1), "B": (2, 1, 1, 0), "C": (2, -1, 1, 0)}


def _cylinder(word):
    """Z_W = (z_lo, z_hi) for W latest-first; z_hi is None for +inf."""
    r, s, t, u = 1, 0, 0, 1
    for x in word:
        e, f, g, h = _RATIO_MATRIX[x]
        r, s, t, u = r * e + s * g, r * f + s * h, t * e + u * g, t * f + u * h
    at_one = Fraction(r + s, t + u)
    if t == 0:
        return at_one, None
    at_inf = Fraction(r, t)
    return min(at_one, at_inf), max(at_one, at_inf)


def _inside(x, cyl):
    lo, hi = cyl
    return x > lo and (hi is None or x < hi)


def _p_in_bracket(p, a, cyl):
    """sqrt(a / z_hi) < p < sqrt(a / z_lo), as exact rational comparisons."""
    lo, hi = cyl
    return p * p * lo < a and (hi is None or p * p * hi > a)


def _closed_bracket(a, cyl):
    """Integers in [sqrt(a / z_hi), sqrt(a / z_lo)]."""
    lo, hi = cyl
    top = Fraction(a) / lo
    upper = math.isqrt(top.numerator // top.denominator)
    if hi is None:
        return 0, upper
    bot = Fraction(a) / hi
    lower = math.isqrt(bot.numerator // bot.denominator)
    if lower * lower != bot:
        lower += 1
    return lower, upper


def test_t16(cfg):
    chk = Checker("T16")
    nodes = list(enumerate_tree(cfg.depth))
    for node in nodes:
        p, q = factors_from_v(node.v)
        if node.parent is None:
            chk.check(q == 3 * p, "root does not satisfy lambda = 3")
            continue
        # Exact integer interval test for lambda = q/p (no floats).
        chk.check(q != 2 * p and q != 3 * p,
                  f"lambda hit an interval boundary at {''.join(node.path)}")
        if q > 3 * p:
            classified = "A"
        elif q > 2 * p:
            classified = "B"
        else:
            classified = "C"
        chk.check(p < q, f"p < q broken at {''.join(node.path)}")
        chk.check(classified == node.gen,
                  f"lambda classified {classified} but generator was {node.gen} "
                  f"at {''.join(node.path)}")

    # (b) the k = 1 cylinders, and the end-to-end tiling of (1, inf) for every k
    chk.check([_cylinder(x) for x in "CBA"] ==
              [(Fraction(1), Fraction(2)), (Fraction(2), Fraction(3)), (Fraction(3), None)],
              "k = 1 cylinders are not (1,2), (2,3), (3,inf)")
    for k in range(1, cfg.depth + 1):
        cyls = sorted((_cylinder(w) for w in itertools.product("ABC", repeat=k)),
                      key=lambda z: z[0])
        chk.check(cyls[0][0] == 1 and cyls[-1][1] is None,
                  f"length-{k} cylinders do not span (1, inf)")
        chk.check(all(z[1] == z2[0] for z, z2 in zip(cyls, cyls[1:])),
                  f"length-{k} cylinders overlap or leave a gap")

    small_words = {k: list(itertools.product("ABC", repeat=k)) for k in (1, 2, 3)}
    for node in nodes[1:]:
        p, q = factors_from_v(node.v)
        lam, a, latest_first = Fraction(q, p), p * q, node.path[::-1]
        tag = "".join(node.path)
        for k in range(1, node.depth + 1):
            cyl = _cylinder(latest_first[:k])
            # (b) containment
            chk.check(_inside(lam, cyl), f"lambda not in Z_W for k={k} at {tag}")
            # (c) bracket on p, for nodes that can be a target (p > 1)
            if p > 1:
                chk.check(_p_in_bracket(p, a, cyl), f"p outside its bracket for k={k} at {tag}")
            if k <= 3:
                hits = [w for w in small_words[k] if _inside(lam, _cylinder(w))]
                chk.check(hits == [latest_first[:k]], f"suffix word not unique for k={k} at {tag}")
                if p > 1:
                    hits = [w for w in small_words[k] if _p_in_bracket(p, a, _cylinder(w))]
                    chk.check(hits == [latest_first[:k]],
                              f"p in the bracket of a wrong word for k={k} at {tag}")

    # (c) the closed brackets cover every integer 1 <= p < sqrt(a)
    targets = [n for n in nodes if n.depth == cfg.depth and factors_from_v(n.v)[0] > 1]
    for node in targets[::max(1, len(targets) // 20)]:
        a = node.v[2]
        for k in range(1, min(4, cfg.depth) + 1):
            covered = set()
            for w in itertools.product("ABC", repeat=k):
                lower, upper = _closed_bracket(a, _cylinder(w))
                covered.update(range(max(1, lower), upper + 1))
            chk.check(covered == set(range(1, math.isqrt(a) + 1)),
                      f"closed brackets miss an integer for k={k}, a={a}")
    chk.note(f"cylinders, brackets and coverage checked to depth {cfg.depth}")
    chk.finalize()
