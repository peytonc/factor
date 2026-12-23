"""Profile T35 FLINT stages with isolated-process timing and native RSS.

The search workers receive only N and a deterministic PRNG seed. Hidden
semiprime factors remain in the parent harness solely for result validation.
Wall time and RSS are measured in fresh processes; tracemalloc is a separate
replay. The reference profile is a separate instrumented replay so its
instrumentation overhead can be reported instead of silently mixed into time.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import resource
import subprocess
import sys
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path
from random import Random
from typing import Any

import t35_projective as engine
from run_t35_benchmarks import make_semiprime
from t35_projective import target_only_batch_size

try:
    import flint
    FLINT_VERSION = getattr(flint, "__version__", "unknown")
except ImportError:
    FLINT_VERSION = "not-installed"


def _install_reference_timers(counters: dict[str, int]) -> dict[str, Any]:
    """Wrap hot FLINT helpers and split inclusive calls into non-overlapping stages."""
    original_names = (
        "_flint_product_tree",
        "_flint_multipoint_eval",
        "_flint_discriminant_data_from_tree",
        "_flint_prepare_discriminant_append",
        "_flint_finish_discriminant_append",
        "_flint_scan_local_factors",
        "factor_from_batch",
        "gcd",
    )
    originals = {name: getattr(engine, name) for name in original_names}
    state = {"inside_derivative_eval": False}

    def product_tree(roots, n):
        # Reproduce the reference balanced tree while timing native polynomial
        # products separately from Python-level tree construction.
        started = time.perf_counter_ns()
        ctx = engine._flint_context(n)
        level = [ctx([(-int(root)) % n, 1]) for root in roots]
        levels = [level]
        multiply_ns = 0
        multiplications = 0
        while len(level) > 1:
            next_level = []
            for i in range(0, len(level), 2):
                if i + 1 == len(level):
                    next_level.append(level[i])
                else:
                    multiply_started = time.perf_counter_ns()
                    product = level[i] * level[i + 1]
                    multiply_ns += time.perf_counter_ns() - multiply_started
                    multiplications += 1
                    next_level.append(product)
            levels.append(next_level)
            level = next_level
        elapsed = time.perf_counter_ns() - started
        counters["product_tree_build_ns"] += elapsed
        counters["product_tree_multiplication_ns"] += multiply_ns
        counters["product_tree_python_and_allocation_ns"] += max(
            0, elapsed - multiply_ns
        )
        counters["product_tree_builds"] += 1
        counters["product_tree_polynomial_multiplications"] += multiplications
        return levels

    def multipoint_eval(poly, levels, n):
        started = time.perf_counter_ns()
        result = originals["_flint_multipoint_eval"](poly, levels, n)
        elapsed = time.perf_counter_ns() - started
        if state["inside_derivative_eval"]:
            counters["derivative_remainder_tree_ns"] += elapsed
            counters["derivative_evaluations"] += 1
        else:
            counters["cross_resultant_evaluation_ns"] += elapsed
            counters["cross_resultant_evaluations"] += 1
        points = len(levels[0])
        counters["remainder_tree_edges_estimate"] += max(0, 2 * points - 2)
        return result

    def discriminant_data(levels, n):
        before = counters["derivative_remainder_tree_ns"]
        started = time.perf_counter_ns()
        state["inside_derivative_eval"] = True
        try:
            result = originals["_flint_discriminant_data_from_tree"](levels, n)
        finally:
            state["inside_derivative_eval"] = False
        elapsed = time.perf_counter_ns() - started
        nested_eval = counters["derivative_remainder_tree_ns"] - before
        counters["discriminant_products_and_derivative_ns"] += max(0, elapsed - nested_eval)
        counters["discriminant_evaluations"] += 1
        return result

    def prepare_append(polynomial, roots, n):
        tracked = (
            "product_tree_build_ns",
            "derivative_remainder_tree_ns",
            "cross_resultant_evaluation_ns",
            "discriminant_products_and_derivative_ns",
        )
        before = {key: counters[key] for key in tracked}
        started = time.perf_counter_ns()
        result = originals["_flint_prepare_discriminant_append"](
            polynomial, roots, n
        )
        elapsed = time.perf_counter_ns() - started
        nested = sum(counters[key] - before[key] for key in tracked)
        counters["append_prepare_python_and_product_ns"] += max(0, elapsed - nested)
        counters["append_prepare_calls"] += 1
        return result

    def finish_append(
        polynomial, discriminant, batch_polynomial, batch_discriminant,
        cross_resultant, n, stats=None,
    ):
        started = time.perf_counter_ns()
        updated = (
            discriminant * batch_discriminant
            * cross_resultant * cross_resultant
        ) % n
        counters["incremental_discriminant_update_ns"] += (
            time.perf_counter_ns() - started
        )
        counters["incremental_discriminant_updates"] += 1
        if batch_polynomial is None:
            return polynomial, discriminant
        if polynomial is None:
            return batch_polynomial, updated
        started = time.perf_counter_ns()
        merged = polynomial * batch_polynomial
        counters["cumulative_polynomial_merge_ns"] += time.perf_counter_ns() - started
        counters["cumulative_polynomial_merges"] += 1
        engine._bump(stats, "incremental_polynomial_merges")
        return merged, updated

    def scan_local_factors(*args, **kwargs):
        started = time.perf_counter_ns()
        try:
            return originals["_flint_scan_local_factors"](*args, **kwargs)
        finally:
            counters["gcd_n_local_recovery_scan_ns"] += time.perf_counter_ns() - started
            counters["gcd_n_local_recovery_scans"] += 1

    def fallback_factor_from_batch(*args, **kwargs):
        started = time.perf_counter_ns()
        try:
            return originals["factor_from_batch"](*args, **kwargs)
        finally:
            counters["gcd_n_full_batch_recovery_ns"] += time.perf_counter_ns() - started
            counters["gcd_n_full_batch_recoveries"] += 1

    def timed_gcd(*args):
        started = time.perf_counter_ns()
        try:
            return originals["gcd"](*args)
        finally:
            counters["gcd_total_ns"] += time.perf_counter_ns() - started
            counters["gcd_calls"] += 1

    engine._flint_product_tree = product_tree
    engine._flint_multipoint_eval = multipoint_eval
    engine._flint_discriminant_data_from_tree = discriminant_data
    engine._flint_prepare_discriminant_append = prepare_append
    engine._flint_finish_discriminant_append = finish_append
    engine._flint_scan_local_factors = scan_local_factors
    engine.factor_from_batch = fallback_factor_from_batch
    engine.gcd = timed_gcd
    return originals


def _restore_reference_timers(originals: dict[str, Any]) -> None:
    for name, value in originals.items():
        setattr(engine, name, value)


def worker(
    n: int, seed: int, initial_batch: int, max_samples: int,
    implementation: str, instrument: bool, trace_python: bool,
) -> dict[str, Any]:
    """One isolated trial. Peak RSS includes native FLINT allocations."""
    if trace_python:
        tracemalloc.start()

    counters: dict[str, int] = defaultdict(int)
    originals = None
    started = time.perf_counter_ns()
    try:
        if implementation == "reference":
            if instrument:
                originals = _install_reference_timers(counters)
            answer = engine.factor_iid_affine_adaptive(
                n, Random(seed), initial_batch=initial_batch,
                max_samples=max_samples, backend="flint",
                stats=counters if instrument else None,
            )
        elif implementation == "persistent":
            from t35_persistent import factor_iid_affine_adaptive_persistent
            answer = factor_iid_affine_adaptive_persistent(
                n, Random(seed), initial_batch=initial_batch,
                max_samples=max_samples, stats=counters,
            )
        else:
            raise ValueError(f"unknown implementation: {implementation}")
    finally:
        if originals is not None:
            _restore_reference_timers(originals)

    elapsed_ns = time.perf_counter_ns() - started
    traced_peak_kib = None
    if trace_python:
        _current, peak = tracemalloc.get_traced_memory()
        traced_peak_kib = peak / 1024
        tracemalloc.stop()

    # Linux ru_maxrss is KiB and is maintained by the kernel. Unlike
    # tracemalloc, it includes native FLINT/GMP allocations.
    rss_peak_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "answer": answer,
        "seconds": elapsed_ns / 1e9,
        "process_peak_rss_kib": rss_peak_kib,
        "python_tracemalloc_peak_kib": traced_peak_kib,
        "instrumented": int(instrument),
        "stats": dict(counters),
    }


def _compare_native_multipoint(
    n: int, seed: int, point_count: int, repetitions: int = 3,
) -> dict[str, Any]:
    """Compare FLINT's native multi-evaluator with the reusable Python tree.

    Both algorithms evaluate the same derivative at the same points over
    Z/NZ. The exact value vectors must agree, including nonunit points.
    """
    rng = Random(seed)
    points = [rng.randrange(n) for _ in range(point_count)]
    ctx = engine._flint_context(n)
    levels = engine._flint_product_tree(points, n)
    derivative = levels[-1][0].derivative()

    reference_times: list[int] = []
    native_times: list[int] = []
    reference_values = native_values = None
    for _ in range(repetitions):
        started = time.perf_counter_ns()
        reference_values = engine._flint_multipoint_eval(
            derivative, levels, n
        )
        reference_times.append(time.perf_counter_ns() - started)

        started = time.perf_counter_ns()
        native_values = [
            int(value) % n
            for value in derivative.multipoint_evaluate(points)
        ]
        native_times.append(time.perf_counter_ns() - started)

        if reference_values != native_values:
            raise ArithmeticError(
                "native FLINT multipoint evaluation disagrees with the "
                "monic remainder-tree reference over composite modulus"
            )

    return {
        "point_count": point_count,
        "reference_remainder_tree_median_ns": sorted(reference_times)[
            len(reference_times) // 2
        ],
        "native_multipoint_median_ns": sorted(native_times)[
            len(native_times) // 2
        ],
        "native_multipoint_speedup": (
            sorted(reference_times)[len(reference_times) // 2]
            / max(1, sorted(native_times)[len(native_times) // 2])
        ),
        "native_multipoint_exact_match": 1,
    }


def _run_worker(
    implementation: str, n: int, seed: int, initial_batch: int,
    max_samples: int, instrument: bool = False,
    trace_python: bool = False,
) -> dict[str, Any]:
    command = [
        sys.executable, str(Path(__file__).resolve()), "--worker",
        "--implementation", implementation, "--n", str(n),
        "--worker-seed", str(seed), "--initial-batch", str(initial_batch),
        "--max-samples", str(max_samples),
    ]
    if instrument:
        command.append("--instrument")
    if trace_python:
        command.append("--trace-python")
    completed = subprocess.run(
        command, check=False, capture_output=True, text=True
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "profiling worker failed "
            f"(exit={completed.returncode})\n"
            f"command={command!r}\n"
            f"stdout={completed.stdout}\nstderr={completed.stderr}"
        )
    return json.loads(completed.stdout.strip().splitlines()[-1])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", default="20x20,20x28,24x24,24x32")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261224)
    parser.add_argument("--adaptive-sample-multiplier", type=int, default=8)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--implementation", choices=("reference", "persistent"))
    parser.add_argument("--n", type=int)
    parser.add_argument("--worker-seed", type=int)
    parser.add_argument("--initial-batch", type=int)
    parser.add_argument("--max-samples", type=int)
    parser.add_argument("--instrument", action="store_true")
    parser.add_argument("--trace-python", action="store_true")
    args = parser.parse_args()

    if args.worker:
        result = worker(
            args.n, args.worker_seed, args.initial_batch, args.max_samples,
            args.implementation, args.instrument, args.trace_python,
        )
        print(json.dumps(result, sort_keys=True))
        return

    if args.csv is None:
        parser.error("--csv is required outside worker mode")
    if args.trials < 1 or args.adaptive_sample_multiplier < 1:
        parser.error("--trials and --adaptive-sample-multiplier must be positive")

    rows: list[dict[str, Any]] = []
    for scenario_index, spec in enumerate(args.scenarios.split(",")):
        bits_p, bits_q = (int(part) for part in spec.split("x"))
        for trial in range(args.trials):
            case_seed = args.seed + scenario_index * 10000 + trial
            n, hidden_p, hidden_q = make_semiprime(
                bits_p, bits_q, Random(case_seed)
            )
            target_count = target_only_batch_size(n)
            initial_batch = max(4, target_count // 4)
            max_samples = max(
                target_count,
                args.adaptive_sample_multiplier * target_count,
            )
            search_seed = case_seed + 104
            multipoint_points = min(4096, max(256, target_count // 8))
            native_multipoint = _compare_native_multipoint(
                n, case_seed + 105, multipoint_points
            )

            plain = _run_worker(
                "reference", n, search_seed, initial_batch, max_samples
            )
            profiled = _run_worker(
                "reference", n, search_seed, initial_batch, max_samples,
                instrument=True,
            )
            traced = _run_worker(
                "reference", n, search_seed, initial_batch, max_samples,
                trace_python=True,
            )
            persistent = _run_worker(
                "persistent", n, search_seed, initial_batch, max_samples
            )
            persistent_traced = _run_worker(
                "persistent", n, search_seed, initial_batch, max_samples,
                trace_python=True,
            )

            answers = (
                plain["answer"], profiled["answer"], traced["answer"],
                persistent["answer"], persistent_traced["answer"],
            )
            reference_answers = answers[:3]
            if len(set(reference_answers)) != 1:
                raise RuntimeError(
                    f"instrumented reference replays disagreed: {reference_answers}"
                )
            answer = plain["answer"]
            persistent_answer = persistent["answer"]
            if (answer is None) != (persistent_answer is None):
                raise RuntimeError(
                    "persistent and reference implementations disagreed on success"
                )
            if answer is not None and persistent_answer not in (
                answer, n // answer
            ):
                raise RuntimeError(
                    "persistent and reference implementations found "
                    "different factors: "
                    f"{answer}, {persistent_answer}"
                )
            success = (
                answer is not None and answer not in (1, n)
                and n % answer == 0
                and answer in (hidden_p, hidden_q)
                and n // answer in (hidden_p, hidden_q)
            )
            common = {
                "scenario": spec,
                "trial": trial,
                "seed": case_seed,
                "N": n,
                "algorithm_seed": search_seed,
                "native_multipoint_point_count": native_multipoint["point_count"],
                "reference_remainder_tree_median_ns":
                    native_multipoint["reference_remainder_tree_median_ns"],
                "native_multipoint_median_ns":
                    native_multipoint["native_multipoint_median_ns"],
                "native_multipoint_speedup":
                    native_multipoint["native_multipoint_speedup"],
                "native_multipoint_exact_match":
                    native_multipoint["native_multipoint_exact_match"],
                "success": int(success),
                "python_version": platform.python_version(),
                "python_flint_version": FLINT_VERSION,
                "platform": platform.platform(),
                "reference_wall_seconds": plain["seconds"],
                "reference_instrumented_seconds": profiled["seconds"],
                "reference_instrumentation_overhead_fraction": (
                    profiled["seconds"] / plain["seconds"] - 1
                    if plain["seconds"] else 0
                ),
                "reference_process_peak_rss_kib": plain["process_peak_rss_kib"],
                "reference_python_tracemalloc_peak_kib":
                    traced["python_tracemalloc_peak_kib"],
                "persistent_wall_seconds": persistent["seconds"],
                "persistent_process_peak_rss_kib":
                    persistent["process_peak_rss_kib"],
                "persistent_python_tracemalloc_peak_kib":
                    persistent_traced["python_tracemalloc_peak_kib"],
            }
            for key, value in profiled["stats"].items():
                common[f"reference_{key}"] = value
            for key, value in persistent["stats"].items():
                common[f"persistent_{key}"] = value
            accounted = sum(
                int(profiled["stats"].get(key, 0))
                for key in (
                    "product_tree_build_ns",
                    "derivative_remainder_tree_ns",
                    "cross_resultant_evaluation_ns",
                    "discriminant_products_and_derivative_ns",
                    "append_prepare_python_and_product_ns",
                    "incremental_discriminant_update_ns",
                    "cumulative_polynomial_merge_ns",
                    "gcd_total_ns",
                )
            )
            common["reference_unattributed_python_control_ns"] = max(
                0, int(profiled["seconds"] * 1e9) - accounted
            )
            for implementation in ("reference", "persistent"):
                rows.append({
                    **common,
                    "algorithm": implementation,
                    "implementation_wall_seconds": common[
                        "reference_wall_seconds" if implementation == "reference"
                        else "persistent_wall_seconds"
                    ],
                    "process_peak_rss_kib": common[
                        "reference_process_peak_rss_kib" if implementation == "reference"
                        else "persistent_process_peak_rss_kib"
                    ],
                })

    args.csv.parent.mkdir(parents=True, exist_ok=True)
    fields = sorted({key for row in rows for key in row})
    with args.csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    for algorithm in ("reference", "persistent"):
        group = [row for row in rows if row["algorithm"] == algorithm]
        print(json.dumps({
            "algorithm": algorithm,
            "successes": sum(int(row["success"]) for row in group),
            "trials": len(group),
            "median_seconds": sorted(
                float(row["implementation_wall_seconds"]) for row in group
            )[len(group) // 2],
            "median_process_peak_rss_kib": sorted(
                float(row["process_peak_rss_kib"]) for row in group
            )[len(group) // 2],
        }, sort_keys=True))


if __name__ == "__main__":
    main()
