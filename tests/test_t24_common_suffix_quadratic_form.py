"""Checks T24's discriminant-one form, reconstruction data, and GCD split."""
from __future__ import annotations

from math import gcd

from checker import Checker
from core import walk_pq

PREFIXES = ("AA", "AB", "AC", "BA", "BB", "BC", "CA", "CB", "CC")


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def eval_form(coeff, x, y):
    A, B, C = coeff
    return A * x * x + B * x * y + C * y * y


def test_t24(cfg):
    chk = Checker("T24")
    rng = cfg.rng("t24")
    for _ in range(cfg.trials):
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 3)))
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
            p, q = target
            pp, qq = tail
            N, m = p * q, pp * qq
            alpha = abs(det(u, root)) // 2
            X, Y = p * qq, q * pp
            S = (X + Y) // 2

            chk.check(N * m + alpha * alpha == S * S, f"separation square failed for {prefix}, {suffix}")
            chk.check(abs(X - Y) == 2 * alpha, f"cross-product separation failed for {prefix}, {suffix}")
            chk.check({X, Y} == {S - alpha, S + alpha}, f"row cross-products failed for {prefix}, {suffix}")
            chk.check(eval_form(coeff, *u) == N, f"target form evaluation failed for {prefix}, {suffix}")
            chk.check(eval_form(coeff, *root) == m, f"tail form evaluation failed for {prefix}, {suffix}")
            plus = (u[0] + root[0], u[1] + root[1])
            chk.check(
                eval_form(coeff, *plus) == N + m + 2 * S,
                f"sum-point form evaluation failed for {prefix}, {suffix}",
            )

            x1, y1 = u
            x2, y2 = root
            eval_matrix = (
                (x1*x1, x1*y1, y1*y1),
                (x2*x2, x2*y2, y2*y2),
                ((x1+x2)**2, (x1+x2)*(y1+y2), (y1+y2)**2),
            )
            chk.check(
                det3(eval_matrix) == -det(u, root) ** 3,
                f"evaluation determinant identity failed for {prefix}",
            )

            # Under the coprimality condition, the two GCDs split N into
            # the original coprime factor pair p,q.
            common = gcd(N, alpha)
            if common == 1:
                recovered = {gcd(N, S - alpha), gcd(N, S + alpha)}
                chk.check(recovered == {p, q}, f"GCD factor recovery failed for {prefix}, {suffix}")
            else:
                chk.check(1 < common < N, f"non-coprime alpha did not itself split N for {prefix}, {suffix}")
    chk.finalize()
