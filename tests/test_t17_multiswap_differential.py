"""Checks T17 exhaustively for length-5 keys with 2 swaps, plus random deep trials with
2 to 4 swaps."""
from __future__ import annotations

from itertools import combinations, product as iproduct

from core import (
    DELTA, GEN_NAMES, apply_path, make_shadow, mat_vec, path_matrix, random_path,
    swap_data, vec_add, vec_scale, vec_sub,
)
from checker import Checker


def _t17_predictions(key, shadow, idxs):
    """Return (exact leaf diff, predicted superposition, lattice_ok)."""
    diff = vec_sub(apply_path(shadow), apply_path(key))
    predicted = (0, 0, 0)
    lattice_ok = True
    for i, kind, sgn, alpha, m_m in swap_data(key, shadow, idxs):
        r_m = path_matrix(shadow[i + 1:])
        term = vec_scale(sgn * alpha, mat_vec(r_m, DELTA[kind]))
        if any(x % m_m != 0 for x in term):
            lattice_ok = False
        predicted = vec_add(predicted, term)
    return diff, predicted, lattice_ok


def test_t17(cfg):
    chk = Checker("T17")
    rng = cfg.rng("t17")
    total_cases = 0

    # Exhaustive small sweep: every length-5 key path, every 2-swap index pair,
    # every adjacent shadow combination.
    for key in iproduct(GEN_NAMES, repeat=5):
        for idxs in combinations(range(5), 2):
            options = [("A", "C") if key[i] == "B" else ("B",) for i in idxs]
            for choice in iproduct(*options):
                shadow = list(key)
                for i, g in zip(idxs, choice):
                    shadow[i] = g
                shadow = tuple(shadow)
                diff, predicted, lattice_ok = _t17_predictions(key, shadow, idxs)
                total_cases += 1
                chk.check(diff == predicted,
                          f"superposition broken: key={''.join(key)} swaps={idxs}")
                chk.check(lattice_ok, f"lattice term not divisible by M_m: key={''.join(key)}")
    exhaustive_cases = total_cases

    # Random deep trials with 2-4 swaps.
    for _ in range(cfg.trials):
        n = rng.randint(6, 12)
        key = random_path(rng, n)
        k = rng.randint(2, 4)
        idxs = sorted(rng.sample(range(n), k))
        shadow = make_shadow(key, idxs, rng)
        diff, predicted, lattice_ok = _t17_predictions(key, shadow, idxs)
        total_cases += 1
        chk.check(diff == predicted, f"superposition broken on random trial (n={n}, swaps={idxs})")
        chk.check(lattice_ok, "lattice term not divisible by M_m on random trial")

    chk.note(f"{total_cases} cases ({exhaustive_cases} exhaustive + {cfg.trials} random)")
    chk.finalize()
