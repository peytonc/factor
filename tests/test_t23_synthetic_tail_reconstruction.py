"""Checks T23's synthetic root-tail identities and exact separation."""
from __future__ import annotations

from checker import Checker
from core import walk_pq

PREFIXES = ("AA", "AB", "AC", "BA", "BB", "BC", "CA", "CB", "CC")
COMBINATION = {
    "AA": (("AC", 1), ("BB", -1), ("CA", 1)),
    "AB": (("AA", 1), ("AC", 1), ("CB", -1)),
    "CC": (("AA", 1), ("AC", 1), ("CB", -1)),
    "AC": (("AA", 1), ("AB", -1), ("CC", 1)),
    "BA": (("AA", 1), ("AB", -1), ("CC", 1)),
    "BB": (("AA", 1), ("AB", -1), ("CC", 1)),
    "BC": (("AA", 1), ("AB", -1), ("CC", 1)),
    "CA": (("AA", 1), ("AB", -1), ("CC", 1)),
    "CB": (("AA", 1), ("AB", -1), ("CC", 1)),
}
ALPHA = {"AA": 2, "AB": 2, "AC": 3, "BA": 2, "BB": 2, "BC": 5, "CA": 1, "CB": 1, "CC": 4}


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def test_t23(cfg):
    chk = Checker("T23")
    rng = cfg.rng("t23")
    for _ in range(cfg.trials):
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 3)))
        z = {word: walk_pq(suffix, walk_pq(word)) for word in PREFIXES}
        for target in PREFIXES:
            synthetic = tuple(
                sum(coef * z[word][i] for word, coef in COMBINATION[target])
                for i in range(2)
            )
            root_tail = walk_pq(suffix)
            chk.check(synthetic == root_tail, f"synthetic root-tail identity failed for {target}, suffix {suffix}")
            chk.check(
                abs(det(z[target], synthetic)) == 2 * ALPHA[target],
                f"separation failed for {target}, suffix {suffix}",
            )
            p, q = z[target]
            pp, qq = synthetic
            n, m = p * q, pp * qq
            s = (p * qq + q * pp) // 2
            chk.check(n * m + ALPHA[target] ** 2 == s * s, f"square identity failed for {target}")
    chk.finalize()
