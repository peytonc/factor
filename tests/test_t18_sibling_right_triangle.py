"""Checks T18: the matrix identities once, and the triangle at every node of the enumerated tree."""
from __future__ import annotations

from core import A, B, C, IDENTITY, enumerate_tree, mat_mul, mat_vec, qform, vec_sub
from checker import Checker

R_A = ((1, 0, 0), (16, 1, -8), (4, 0, -1))
R_B = ((4, 1, -4), (9, 4, -12), (6, 2, -7))


def test_t18(cfg):
    chk = Checker("T18")
    chk.check(mat_mul(R_A, C) == B, "B != R_a C")
    chk.check(mat_mul(R_B, A) == B, "B != R_b A")
    chk.check(mat_mul(mat_mul(R_B, R_A), C) == A, "A != R_b R_a C")
    chk.check(mat_mul(R_A, R_B) == mat_mul(R_B, R_A), "R_a, R_b do not commute")
    chk.check(mat_mul(R_A, R_A) == IDENTITY and mat_mul(R_B, R_B) == IDENTITY, "reflections are not involutions")
    for node in enumerate_tree(cfg.depth):
        v = node.v
        a, b, c = v[2], (v[1] - v[0]) // 2, (v[1] + v[0]) // 2
        va, vb, vc = mat_vec(A, v), mat_vec(B, v), mat_vec(C, v)
        bc, ba, ac = vec_sub(vb, vc), vec_sub(vb, va), vec_sub(va, vc)
        chk.check(qform(bc) == -4 * a * a, f"|vB-vC| != 2a at {v}")
        chk.check(qform(ba) == -4 * b * b, f"|vB-vA| != 2b at {v}")
        chk.check(qform(ac) == -4 * c * c, f"|vA-vC| != 2c at {v}")
        chk.check(bc[0] * ba[1] + bc[1] * ba[0] == 2 * bc[2] * ba[2], f"legs not orthogonal at {v}")
    chk.finalize()
