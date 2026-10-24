"""Checks T06 for every configured modulus and for a set of even moduli; strong
connectivity is tested as "the orbit is contained in the set of states that can reach
the root". The corollary is tested directly: from each tree node of depth <= 2, forward
moves modulo M reach the whole orbit."""
from __future__ import annotations

from core import (
    GEN_NAMES, GENS, IDENTITY, backward_reachable, det3, enumerate_tree, mat_inv_mod,
    mat_mod, mat_mul, mat_vec, orbit, vec_mod,
)
from checker import Checker

_EVEN_MODULI = (2, 4, 6, 8, 10, 12, 16)


def _forward_closure(start, m):
    """States reachable from start (mod m) by forward application of A, B, C."""
    gens = [mat_mod(GENS[g], m) for g in GEN_NAMES]
    seen = {vec_mod(start, m)}
    stack = list(seen)
    while stack:
        v = stack.pop()
        for gm in gens:
            w = vec_mod(mat_vec(gm, v), m)
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return seen


def test_t06(cfg):
    chk = Checker("T06")
    moduli = cfg.primes + cfg.prime_powers + cfg.squarefree + cfg.mixed_odd + _EVEN_MODULI
    prefixes = list(enumerate_tree(min(cfg.depth, 2)))
    for m in moduli:
        for name in GEN_NAMES:
            g = GENS[name]
            chk.check(abs(det3(g)) == 1, f"det({name}) not a unit")
            ginv = mat_inv_mod(g, m)
            chk.check(mat_mod(mat_mul(g, ginv), m) == mat_mod(IDENTITY, m),
                      f"{name}^-1 wrong mod {m}")
        o = orbit(m)
        for name in GEN_NAMES:
            gm = mat_mod(GENS[name], m)
            image = {vec_mod(mat_vec(gm, v), m) for v in o}
            chk.check(image == o, f"{name} does not permute Orbit({m})")
        bk = backward_reachable(m)
        chk.check(o <= bk, f"Orbit({m}) not strongly connected")
        # Corollary: every prefix reaches every orbit state, so nothing can be pruned
        for node in prefixes:
            chk.check(_forward_closure(node.v, m) == o,
                      f"prefix {''.join(node.path)} misses part of Orbit({m})")
    chk.note(f"checked invertibility, permutation action, strong connectivity and the "
             f"no-pruning corollary for M in {list(moduli)}")
    chk.finalize()
