"""Checks T24's discriminant-one form and three-value reconstruction data."""
from __future__ import annotations

from checker import Checker
from core import walk_pq

PREFIXES = ("AA", "AB", "AC", "BA", "BB", "BC", "CA", "CB", "CC")


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def eval_form(coeff, x, y):
    A, B, C = coeff
    return A * x * x + B * x * y + C * y * y


def test_t24(cfg):
    chk = Checker("T24")
    rng = cfg.rng("t24")
    for _ in range(cfg.trials):
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 3)))
        # Recover the 2x2 suffix matrix from its action on the standard basis.
        col1 = walk_pq(suffix, (1, 0))
        col2 = walk_pq(suffix, (0, 1))
        a, c = col1
        b, d = col2
        det_w = a * d - b * c
        chk.check(abs(det_w) == 1, f"suffix determinant not ±1 for {suffix}")
        coeff = (a * c, a * d + b * c, b * d)
        A, B, C = coeff
        chk.check(B * B - 4 * A * C == 1, f"quadratic discriminant failed for {suffix}")

        root = (1, 3)
        for prefix in PREFIXES:
            u = walk_pq(prefix)
            target = walk_pq(suffix, u)
            tail = walk_pq(suffix, root)
            N, m = target[0] * target[1], tail[0] * tail[1]
            alpha = abs(det(u, root)) // 2
            S = (target[0] * tail[1] + target[1] * tail[0]) // 2
            chk.check(N * m + alpha * alpha == S * S, f"separation square failed for {prefix}, {suffix}")
            chk.check(eval_form(coeff, *u) == N, f"target form evaluation failed for {prefix}, {suffix}")
            chk.check(eval_form(coeff, *root) == m, f"tail form evaluation failed for {prefix}, {suffix}")
            plus = (u[0] + root[0], u[1] + root[1])
            chk.check(
                eval_form(coeff, *plus) == N + m + 2 * S,
                f"sum-point form evaluation failed for {prefix}, {suffix}",
            )
            chk.check(det(u, root) != 0, f"evaluation points dependent for {prefix}")
    chk.finalize()
