"""Checks T14 on random key paths with 2 to 4 random adjacent swaps."""
from __future__ import annotations

import math

from core import apply_path, make_shadow, random_path, swap_data, vec_sub
from checker import Checker


def test_t14(cfg):
    chk = Checker("T14")
    rng = cfg.rng("t14")
    for _ in range(cfg.trials):
        n = rng.randint(6, 12)
        key = random_path(rng, n)
        k = rng.randint(2, 4)
        idxs = sorted(rng.sample(range(n), k))
        shadow = make_shadow(key, idxs, rng)
        moduli = [m for (_, _, _, _, m) in swap_data(key, shadow, idxs)]
        g = math.gcd(*moduli)
        diff = vec_sub(apply_path(shadow), apply_path(key))
        chk.check(all(x % g == 0 for x in diff),
                  f"leaf not congruent mod gcd={g} (key={''.join(key)}, swaps={idxs})")
    chk.note(f"{cfg.trials} random trials, 2-4 swaps each, leaf checked mod GCD(M_1..M_k)")
    chk.finalize()
