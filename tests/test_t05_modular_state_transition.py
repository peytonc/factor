"""Checks T05: reducing at every step equals reducing at the end, for random paths and
two randomly chosen configured odd moduli per path. The mod-4 corollary is checked on the
two-state orbit, at every node of the enumerated tree, and on the AC/CA example mod 8."""
from __future__ import annotations

from core import (
    GENS, V_ROOT, apply_path, enumerate_tree, mat_mod, mat_vec, orbit, random_path,
    vec_mod,
)
from checker import Checker


def test_t05(cfg):
    chk = Checker("T05")
    rng = cfg.rng("t05")
    moduli = cfg.primes + cfg.prime_powers + cfg.squarefree + cfg.mixed_odd
    for _ in range(cfg.trials // 4):
        path = random_path(rng, rng.randint(1, 30))
        v_int = apply_path(path)                      # exact over Z, then reduce
        for m in (rng.choice(moduli), rng.choice(moduli)):
            v_mod = vec_mod(V_ROOT, m)                # reduce at every step
            for g in path:
                v_mod = vec_mod(mat_vec(mat_mod(GENS[g], m), v_mod), m)
            chk.check(v_mod == vec_mod(v_int, m),
                      f"homomorphism broken: M={m}, path={''.join(path)}")
    chk.note(f"stepwise reduction == reduce-at-end for random paths over {len(moduli)} odd moduli")

    # Corollary (mod-4 parity)
    lo, hi = (1, 1, 1), (1, 1, 3)
    chk.check(orbit(4) == frozenset({lo, hi}), "Orbit(4) is not {[1,1,1], [1,1,3]}")
    for name, swaps in (("A", True), ("B", True), ("C", False)):
        g4 = mat_mod(GENS[name], 4)
        image = (vec_mod(mat_vec(g4, lo), 4), vec_mod(mat_vec(g4, hi), 4))
        chk.check(image == ((hi, lo) if swaps else (lo, hi)),
                  f"{name} does not {'exchange' if swaps else 'fix'} the mod-4 states")
    for node in enumerate_tree(cfg.depth):
        n_ab = sum(1 for g in node.path if g != "C")
        chk.check((node.v[2] % 4 == 3) == (n_ab % 2 == 0),
                  f"mod-4 parity broken at {''.join(node.path)}")
    chk.check(apply_path("AC")[2] % 8 == 5 and apply_path("CA")[2] % 8 == 1,
              "AC / CA example mod 8 does not hold")
    chk.finalize()
