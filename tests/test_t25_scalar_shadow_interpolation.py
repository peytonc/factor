"""Checks T25's exact scalar shadow identities over generated suffixes."""
from __future__ import annotations

from math import prod

from checker import Checker
from core import walk_pq

PREFIXES = ("AA", "AB", "AC", "BA", "BB", "BC", "CA", "CB", "CC")
IDENTITIES = {
    "AA": (1001, (("AC", -13), ("BB", 21), ("CA", 33))),
    "AB": (715, (("AA", 15), ("AC", -11), ("CB", 39))),
    "CC": (715, (("AA", 15), ("AC", -11), ("CB", 39))),
    "AC": (105, (("AA", 5), ("AB", 7), ("CC", -3))),
    "BA": (105, (("AA", 5), ("AB", 7), ("CC", -3))),
    "BB": (105, (("AA", 5), ("AB", 7), ("CC", -3))),
    "BC": (105, (("AA", 5), ("AB", 7), ("CC", -3))),
    "CA": (105, (("AA", 5), ("AB", 7), ("CC", -3))),
    "CB": (105, (("AA", 5), ("AB", 7), ("CC", -3))),
}


def test_t25(cfg):
    chk = Checker("T25")
    rng = cfg.rng("t25")
    for _ in range(cfg.trials):
        suffix = "".join(rng.choice("ABC") for _ in range(rng.randint(0, cfg.depth + 8)))
        products = {word: prod(walk_pq(suffix, walk_pq(word))) for word in PREFIXES}
        root_tail = prod(walk_pq(suffix))
        for target, (denominator, terms) in IDENTITIES.items():
            numerator = sum(coef * products[word] for word, coef in terms)
            chk.check(numerator == denominator * root_tail,
                      f"scalar interpolation failed for {target}, suffix {suffix}")
            chk.check(numerator % denominator == 0,
                      f"integrality failed for {target}, suffix {suffix}")
    chk.finalize()
