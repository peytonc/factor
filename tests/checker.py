"""
Shared test helper: ``Checker``
===============================

Each theorem test runs *many* sub-checks (often thousands of exact-integer
identities over an enumerated tree or random trials). A bare ``assert`` would
abort at the first mismatch and hide how many cases actually pass. ``Checker``
preserves the original suite's behaviour — count every sub-check, keep going on
failure, then report an aggregate — while still letting each theorem live in its
own ``test_tNN`` function so a regression is isolated to a single failing test.

Usage inside a test::

    def test_t04(cfg):
        chk = Checker("T04")
        for node in enumerate_tree(cfg.depth):
            if node.parent is not None:
                chk.check(node.v[2] > node.parent.v[2], "a did not grow ...")
        chk.finalize()        # raises AssertionError if any sub-check failed or none ran

This mirrors the aggregate-and-report behaviour of the original suite: build a
``Checker``, record sub-checks with ``chk.check(...)``, and end the test with a
trailing ``chk.finalize()``.
"""
from __future__ import annotations

from typing import List


class Checker:
    """Aggregates the outcome of many sub-checks for a single theorem.

    ``finalize`` turns the aggregate into a normal pytest assertion: it passes
    silently when at least one sub-check ran and every sub-check held, and
    otherwise raises a single ``AssertionError``.
    """

    def __init__(self, tid: str, title: str = "", max_recorded: int = 10) -> None:
        self.tid = tid
        self.title = title
        self.checks = 0
        self.failures = 0
        self.messages: List[str] = []
        self.notes: List[str] = []
        self._max = max_recorded

    def check(self, cond: bool, msg: str = "") -> bool:
        """Record one sub-check. Returns the (bool) condition so callers may
        branch on it."""
        self.checks += 1
        if not cond:
            self.failures += 1
            if msg and len(self.messages) < self._max:
                self.messages.append(msg)
        return bool(cond)

    def note(self, msg: str) -> None:
        """Attach an informational note (stored on the Checker; finalize() does not print it)."""
        self.notes.append(msg)

    def finalize(self) -> None:
        """Assert that the theorem held across every recorded sub-check."""
        label = f"{self.tid} ({self.title})" if self.title else self.tid
        assert self.checks > 0, f"{label}: no checks were executed"
        if self.failures:
            detail = "\n  ".join(self.messages) or "(no example messages captured)"
            extra = ""
            if self.failures > len(self.messages):
                extra = f"\n  ... and {self.failures - len(self.messages)} more"
            raise AssertionError(
                f"{label}: "
                f"{self.failures}/{self.checks} sub-checks FAILED\n  {detail}{extra}"
            )
