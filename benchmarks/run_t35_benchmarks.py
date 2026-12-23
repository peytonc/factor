"""Reproducible, target-only T35 benchmark runner.

Example:
  python benchmarks/run_t35_benchmarks.py --scenarios 12x12,16x16,12x20 --trials 3 --seed 20261222 --csv benchmarks/t35_results.csv

The benchmark harness retains p and q only to verify output. Search functions
are called with N and a per-algorithm RNG only; factors are never passed in.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import tracemalloc
from math import gcd
from pathlib import Path
from random import Random

from t35_projective import (
    brent_pollard_rho, ceil_fourth_root, factor_berggren_adaptive,
    factor_iid_affine_adaptive,
    factor_berggren_walk, factor_iid_affine, factor_iid_projective,
    factor_iid_projective_adaptive,
    target_only_batch_size,
)


def is_prime_64(n: int) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def next_prime(bits: int, rng: Random) -> int:
    candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
    while not is_prime_64(candidate):
        candidate += 2
        if candidate.bit_length() > bits:
            candidate = (1 << (bits - 1)) | 1
    return candidate


def make_semiprime(bits_p: int, bits_q: int, rng: Random) -> tuple[int, int, int]:
    p = next_prime(bits_p, rng)
    q = next_prime(bits_q, rng)
    while q == p:
        q = next_prime(bits_q, rng)
    return p * q, p, q


def product_tree_operation_estimates(samples: int) -> tuple[int, int, int]:
    """Exact product-tree multiply counts; remainder count is tree-edge count."""
    widths = [2] * samples
    products = coefficient_products = 0
    while len(widths) > 1:
        nxt = []
        for i in range(0, len(widths), 2):
            if i + 1 == len(widths):
                nxt.append(widths[i])
            else:
                products += 1
                coefficient_products += widths[i] * widths[i + 1]
                nxt.append(widths[i] + widths[i + 1] - 1)
        widths = nxt
    return products, coefficient_products, max(0, 2 * samples - 2)


def brent_counted(n: int, rng: Random) -> tuple[int | None, dict[str, int]]:
    """Instrumented Brent rho baseline; all choices and limits depend on N."""
    counts = {"rho_iterations": 0, "rho_modular_multiplications": 0,
              "rho_gcd_calls": 0, "rho_batches": 0}
    if n % 2 == 0:
        return 2, counts
    limit, batch_size = 20 * ceil_fourth_root(n), 128
    for _ in range(12):
        y, c = rng.randrange(1, n), rng.randrange(1, n)
        g, r, steps = 1, 1, 0

        def f(x: int) -> int:
            counts["rho_modular_multiplications"] += 1
            return (x * x + c) % n

        while g == 1 and steps < limit:
            x = y
            for _ in range(r):
                if steps >= limit:
                    break
                y = f(y)
                steps += 1
                counts["rho_iterations"] += 1
            k = 0
            while k < r and g == 1 and steps < limit:
                ys = y
                q = 1
                block = min(batch_size, r - k, limit - steps)
                for _ in range(block):
                    y = f(y)
                    q = q * abs(x - y) % n
                    counts["rho_modular_multiplications"] += 1
                    steps += 1
                    counts["rho_iterations"] += 1
                g = gcd(q, n)
                counts["rho_gcd_calls"] += 1
                counts["rho_batches"] += 1
                k += block
            r *= 2
        if g == n:
            while steps < limit:
                ys = f(ys)
                steps += 1
                counts["rho_iterations"] += 1
                g = gcd(abs(x - ys), n)
                counts["rho_gcd_calls"] += 1
                if g > 1:
                    break
        if 1 < g < n:
            return g, counts
    return None, counts


def measured(call):
    """Measure wall time without tracing, then memory in a separate replay.

    The benchmark callables use deterministic per-method seeds, so replaying
    them gives the same search path. This avoids tracemalloc distorting the
    wall-clock measurement. The reported peak remains Python-traced allocation,
    not total process RSS or FLINT's native allocator usage.
    """
    start = time.perf_counter()
    answer, extra = call()
    seconds = time.perf_counter() - start

    tracemalloc.start()
    try:
        memory_answer, _memory_extra = call()
        _current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    if memory_answer != answer:
        raise RuntimeError("deterministic benchmark replay changed the result")
    return answer, seconds, peak / 1024, extra


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", default="12x12,16x16,12x20")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--backends", default="python",
                        help="comma-separated polynomial backends: python,flint")
    parser.add_argument("--adaptive-sample-multiplier", type=int, default=8,
                        help="maximum adaptive observations as a multiple of N^(1/4)")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    backends = [item.strip() for item in args.backends.split(",") if item.strip()]
    if not backends or any(item not in ("python", "flint") for item in backends):
        parser.error("--backends must contain python and/or flint")
    if args.adaptive_sample_multiplier < 1:
        parser.error("--adaptive-sample-multiplier must be positive")

    rows = []
    for scenario_index, spec in enumerate(args.scenarios.split(",")):
        bp, bq = (int(x) for x in spec.split("x"))
        for trial in range(args.trials):
            seed = args.seed + scenario_index * 10000 + trial
            n, p_hidden, q_hidden = make_semiprime(bp, bq, Random(seed))
            target_count = target_only_batch_size(n)
            algorithms = []

            # Same N and per-method deterministic seed; hidden factors are
            # retained exclusively by this outer harness for verification.
            for backend_index, backend in enumerate(backends):
                iid_affine_seed = seed + 101 + backend_index * 1000
                algorithms.append((
                    f"iid_affine_{backend}",
                    lambda backend=backend, iid_affine_seed=iid_affine_seed: (
                        factor_iid_affine(n, Random(iid_affine_seed),
                                          backend=backend),
                        {"sample_count": target_count},
                    ),
                ))

                iid_projective_seed = seed + 102 + backend_index * 1000
                def iid_projective(backend=backend,
                                   iid_projective_seed=iid_projective_seed):
                    stats: dict[str, int] = {}
                    answer = factor_iid_projective(
                        n, Random(iid_projective_seed), backend=backend,
                        stats=stats,
                    )
                    return answer, {
                        "sample_count": stats.get("iid_samples", 0),
                        "converted_observations": stats.get("projective_samples", 0),
                        **stats,
                    }
                algorithms.append((f"iid_projective_{backend}", iid_projective))

                iid_adaptive_seed = seed + 103 + backend_index * 1000
                for schedule, initial_batch in (
                    ("smallstart", 64),
                    ("n_quarter", max(4, target_count // 4)),
                ):
                    def iid_projective_adaptive(
                        backend=backend,
                        iid_adaptive_seed=iid_adaptive_seed,
                        initial_batch=initial_batch,
                    ):
                        stats: dict[str, int] = {}
                        answer = factor_iid_projective_adaptive(
                            n, Random(iid_adaptive_seed),
                            initial_batch=initial_batch,
                            max_samples=max(
                                target_count,
                                args.adaptive_sample_multiplier * target_count,
                            ),
                            backend=backend, stats=stats,
                        )
                        return answer, {
                            "sample_count": stats.get("iid_samples", 0),
                            "converted_observations":
                                stats.get("projective_samples", 0),
                            "batch_reprocessed_observations":
                                stats.get("batch_reprocessed_observations", 0),
                            "initial_batch": initial_batch,
                            **stats,
                        }
                    algorithms.append((
                        f"iid_projective_adaptive_{schedule}_{backend}",
                        iid_projective_adaptive,
                    ))

                iid_affine_adaptive_seed = seed + 104 + backend_index * 1000
                def iid_affine_adaptive(
                    backend=backend,
                    iid_affine_adaptive_seed=iid_affine_adaptive_seed,
                ):
                    stats: dict[str, int] = {}
                    answer = factor_iid_affine_adaptive(
                        n, Random(iid_affine_adaptive_seed),
                        initial_batch=max(4, target_count // 4),
                        max_samples=max(
                            target_count,
                            args.adaptive_sample_multiplier * target_count,
                        ),
                        backend=backend, stats=stats,
                    )
                    return answer, {
                        "sample_count": stats.get("iid_samples", 0),
                        "converted_observations": stats.get("iid_samples", 0),
                        "batch_reprocessed_observations":
                            stats.get("batch_reprocessed_observations", 0),
                        **stats,
                    }
                algorithms.append((
                    f"iid_affine_adaptive_{backend}",
                    iid_affine_adaptive,
                ))

                for stationary in (False, True):
                    mode = "stationary" if stationary else "root"
                    walk_seed = seed + 202 + backend_index * 1000 + int(stationary)
                    def fixed_walk(backend=backend, stationary=stationary,
                                   walk_seed=walk_seed):
                        stats: dict[str, int] = {}
                        answer = factor_berggren_walk(
                            n, Random(walk_seed), stationary_start=stationary,
                            stats=stats, backend=backend,
                        )
                        return answer, {
                            "sample_count": stats.get("walk_observations", target_count),
                            "converted_observations":
                                stats.get("projective_samples", 0),
                            **stats,
                        }
                    algorithms.append((
                        f"berggren_{mode}_{backend}", fixed_walk
                    ))

                    adaptive_seed = seed + 303 + backend_index * 1000 + int(stationary)
                    def adaptive_walk(backend=backend, stationary=stationary,
                                      adaptive_seed=adaptive_seed):
                        stats: dict[str, int] = {}
                        answer = factor_berggren_adaptive(
                            n, Random(adaptive_seed),
                            initial_batch=max(4, target_count // 4),
                            max_samples=max(
                                target_count,
                                args.adaptive_sample_multiplier * target_count,
                            ),
                            stationary_start=stationary,
                            stats=stats, backend=backend,
                        )
                        # Adaptive checkpoints reprocess the cumulative batch.
                        # walk_steps+1 is the number of unique observations.
                        return answer, {
                            "sample_count": stats.get("walk_observations", 0),
                            "converted_observations":
                                stats.get("projective_samples", 0),
                            "batch_reprocessed_observations":
                                stats.get("batch_reprocessed_observations", 0),
                            **stats,
                        }
                    algorithms.append((
                        f"berggren_adaptive_{mode}_{backend}", adaptive_walk
                    ))

            algorithms.append((
                "brent_pollard_rho",
                lambda: brent_counted(n, Random(seed + 30303)),
            ))

            for name, call in algorithms:
                answer, seconds, peak_kib, extra = measured(call)
                success = answer is not None and answer not in (1, n) and n % answer == 0
                row = {"scenario": spec, "trial": trial, "N": n, "algorithm": name,
                       "success": int(success), "seconds": f"{seconds:.9f}",
                       "peak_kib": f"{peak_kib:.3f}", **extra}
                if name != "brent_pollard_rho":
                    m = int(extra.get("converted_observations",
                                      extra["sample_count"]))
                    pm, coeffs, rems = product_tree_operation_estimates(m)
                    row.update({"product_tree_multiplications": pm,
                                "estimated_coefficient_products": coeffs,
                                "remainder_tree_calls_estimate": rems})
                rows.append(row)

    fields = sorted({key for row in rows for key in row})
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    for name in sorted({row["algorithm"] for row in rows}):
        group = [row for row in rows if row["algorithm"] == name]
        print(json.dumps({
            "algorithm": name,
            "successes": sum(int(row["success"]) for row in group),
            "trials": len(group),
            "median_seconds": sorted(float(row["seconds"]) for row in group)[len(group)//2],
            "median_peak_kib": sorted(float(row["peak_kib"]) for row in group)[len(group)//2],
        }, sort_keys=True))


if __name__ == "__main__":
    main()
