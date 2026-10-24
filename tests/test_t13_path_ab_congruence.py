"""Checks T13 on random forks and random common suffixes, at every descendant depth."""
from __future__ import annotations

from core import fork_congruence
from checker import Checker


def test_t13(cfg):
    chk = Checker("T13")
    fork_congruence(chk, cfg, ("A", "B"), "t13")
    chk.note(f"{cfg.trials} random fork/suffix trials, congruence checked at every depth")
    chk.finalize()
