"""Exact finite-field dependence diagnostics for the T35 Berggren walk."""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
from pathlib import Path


def _label(a: int, b: int, prime: int) -> int:
    a %= prime
    b %= prime
    return (a * pow(b, -1, prime)) % prime if b else prime


def transitions(prime: int) -> list[tuple[int, int, int]]:
    """Out-neighbors for labels 0..p-1=[x:1], p=[1:0]."""
    if prime < 3:
        raise ValueError("prime must be >= 3")
    out = []
    for state in range(prime + 1):
        a, b = (state, 1) if state < prime else (1, 0)
        out.append((
            _label(a, 2 * a + b, prime),       # A
            _label(b, a + 2 * b, prime),       # B
            _label(b, 2 * b - a, prime),       # C
        ))
    return out


def stationary_lag_return(prime: int, lag: int) -> Fraction:
    """Exact Pr[X_0=X_lag] under the uniform stationary distribution."""
    if lag < 0:
        raise ValueError("lag must be nonnegative")
    graph = transitions(prime)
    size = prime + 1
    if lag == 0:
        return Fraction(1, 1)
    total = 0
    for start in range(size):
        distribution = {start: 1}
        for _ in range(lag):
            updated: dict[int, int] = {}
            for state, ways in distribution.items():
                for nxt in graph[state]:
                    updated[nxt] = updated.get(nxt, 0) + ways
            distribution = updated
        total += distribution.get(start, 0)
    return Fraction(total, size * (3 ** lag))


def root_total_variation(prime: int, steps: int) -> Fraction:
    """Exact TV distance from uniform, starting at root projective point [1:3]."""
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    graph = transitions(prime)
    size = prime + 1
    start = _label(1, 3, prime)
    distribution = {start: 1}
    for _ in range(steps):
        updated: dict[int, int] = {}
        for state, ways in distribution.items():
            for nxt in graph[state]:
                updated[nxt] = updated.get(nxt, 0) + ways
        distribution = updated
    total = 3 ** steps
    absolute = sum(abs(distribution.get(s, 0) * size - total) for s in range(size))
    return Fraction(absolute, 2 * size * total)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--primes", default="5,11,31,101")
    parser.add_argument("--max-lag", type=int, default=8)
    parser.add_argument("--max-steps", type=int, default=12)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    rows = []
    for prime in (int(x) for x in args.primes.split(",")):
        for lag in range(args.max_lag + 1):
            value = stationary_lag_return(prime, lag)
            rows.append({"prime": prime, "quantity": "stationary_return",
                         "index": lag, "numerator": value.numerator,
                         "denominator": value.denominator,
                         "iid_reference": f"1/{prime + 1}"})
        for step in range(args.max_steps + 1):
            value = root_total_variation(prime, step)
            rows.append({"prime": prime, "quantity": "root_tv",
                         "index": step, "numerator": value.numerator,
                         "denominator": value.denominator,
                         "iid_reference": ""})
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    for row in rows:
        print(f"p={row['prime']} {row['quantity']}[{row['index']}] = "
              f"{row['numerator']}/{row['denominator']}")


if __name__ == "__main__":
    main()
