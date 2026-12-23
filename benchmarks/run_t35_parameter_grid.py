"""Long-running Cartesian parameter benchmark for the T35 factorization API.

Examples:
  python benchmarks/run_t35_parameter_grid.py --trials 5 --max-runtime-hours 12
  python benchmarks/run_t35_parameter_grid.py --scenarios 20x20,16x48,24x32 \
      --initial-batches 16,32,64,128 --growth-factors 1.25,1.5,2,3 \
      --max-sample-multipliers 4,8,16 --trials 10 --max-runtime-hours 24
  python benchmarks/run_t35_parameter_grid.py --resume --max-runtime-hours 12

The API under test receives only N and T35Parameters. Hidden factors are kept
in this parent harness for validation and explanatory metadata only. Brent
Pollard rho is run once per generated input, then its measurements are joined
to all T35 parameter rows without repeating the baseline.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import platform
import time
from pathlib import Path
from random import Random
from statistics import median
from typing import Any, Optional

try:
    from .t35_api import T35Parameters, factorize_t35
    from .t35_projective import brent_pollard_rho, target_only_batch_size
except ImportError:  # direct invocation: python benchmarks/run_t35_parameter_grid.py
    from t35_api import T35Parameters, factorize_t35
    from t35_projective import brent_pollard_rho, target_only_batch_size


SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
)
SAMPLERS = (
    "iid_projective",
    "iid_affine",
    "berggren_root",
    "berggren_stationary",
)


def is_probable_prime(n: int, rng: Random, rounds: int) -> bool:
    """Miller-Rabin probable-prime test with deterministic per-case bases."""
    if n < 2:
        return False
    for prime in SMALL_PRIMES:
        if n % prime == 0:
            return n == prime
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        base = rng.randrange(2, n - 1)
        value = pow(base, d, n)
        if value in (1, n - 1):
            continue
        for _ in range(s - 1):
            value = value * value % n
            if value == n - 1:
                break
        else:
            return False
    return True


def next_probable_prime(bits: int, rng: Random, rounds: int) -> int:
    if bits < 4:
        raise ValueError("prime factor sizes must be at least 4 bits")
    while True:
        candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        while candidate.bit_length() == bits:
            if is_probable_prime(candidate, rng, rounds):
                return candidate
            candidate += 2


def make_semiprime(
    bits_p: int, bits_q: int, seed: int, prime_rounds: int,
) -> tuple[int, int, int]:
    rng = Random(seed)
    p = next_probable_prime(bits_p, rng, prime_rounds)
    q = next_probable_prime(bits_q, rng, prime_rounds)
    while q == p:
        q = next_probable_prime(bits_q, rng, prime_rounds)
    return p * q, p, q


def parse_int_list(value: str, name: str) -> list[int]:
    try:
        values = [int(item.strip()) for item in value.split(",") if item.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{name} must be comma-separated integers") from exc
    if not values:
        raise argparse.ArgumentTypeError(f"{name} cannot be empty")
    return values


def parse_float_list(value: str, name: str) -> list[float]:
    try:
        values = [float(item.strip()) for item in value.split(",") if item.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{name} must be comma-separated numbers") from exc
    if not values:
        raise argparse.ArgumentTypeError(f"{name} cannot be empty")
    return values


def parse_string_list(value: str, name: str) -> list[str]:
    values = [item.strip() for item in value.split(",") if item.strip()]
    if not values:
        raise argparse.ArgumentTypeError(f"{name} cannot be empty")
    return values


def parse_scenarios(value: str) -> list[tuple[str, int, int]]:
    parsed: list[tuple[str, int, int]] = []
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            left, right = item.lower().split("x", 1)
            bits_p, bits_q = int(left), int(right)
        except (ValueError, TypeError) as exc:
            raise argparse.ArgumentTypeError(
                f"invalid scenario {item!r}; expected e.g. 20x28"
            ) from exc
        if bits_p < 4 or bits_q < 4:
            raise argparse.ArgumentTypeError("factor sizes must be at least 4 bits")
        parsed.append((f"{bits_p}x{bits_q}", bits_p, bits_q))
    if not parsed:
        raise argparse.ArgumentTypeError("at least one scenario is required")
    return parsed


def factor_is_valid(answer: Optional[int], n: int, p: int, q: int) -> bool:
    return (
        answer is not None
        and 1 < answer < n
        and n % answer == 0
        and answer in (p, q)
        and n // answer in (p, q)
    )


def same_factorization(
    first: Optional[int], second: Optional[int], n: int,
) -> bool:
    if first is None or second is None:
        return first is second
    return first == second or first == n // second


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


BASELINE_FIELDS = [
    "case_id", "scenario", "trial", "case_seed", "N", "N_bits",
    "p_bits", "q_bits", "small_factor_bits", "large_factor_bits",
    "factor_bit_gap", "factor_log2_ratio", "rho_success",
    "rho_seconds", "rho_factor_bits", "rho_restarts",
    "rho_iterations", "rho_function_evaluations",
    "rho_modular_multiplications", "rho_gcd_calls", "rho_batches",
    "rho_batch_gcds", "rho_fallback_steps", "rho_fallback_gcds",
    "python_version", "platform",
]

RESULT_FIELDS = [
    "case_id", "scenario", "trial", "case_seed", "N", "N_bits",
    "p_bits", "q_bits", "small_factor_bits", "large_factor_bits",
    "factor_bit_gap", "factor_log2_ratio", "config_id", "sampler",
    "initial_batch", "batch_growth", "max_sample_multiplier",
    "max_samples_override", "max_samples", "backend", "algorithm_seed", "success",
    "returned_factor_bits", "seconds", "diagnostic_replay_seconds",
    "rho_success", "rho_seconds", "seconds_over_rho",
    "sample_count", "batch_checks", "batch_size_count",
    "batch_size_min", "batch_size_mean", "batch_size_max",
    "unique_observations", "duplicate_observations",
    "batch_reprocessed_observations", "incremental_discriminant_batches",
    "incremental_cross_resultants", "incremental_polynomial_merges",
    "incremental_polynomial_merge_skips", "incremental_factor_hits",
    "walk_steps", "berggren_A_steps", "berggren_B_steps",
    "berggren_C_steps", "berggren_generator_runs",
    "berggren_longest_generator_run", "berggren_path_digest",
    "python_version", "platform", "diagnostics_json",
]

SUMMARY_FIELDS = [
    "scenario", "sampler", "initial_batch", "batch_growth",
    "max_sample_multiplier", "max_samples_override", "backend", "trials", "successes",
    "success_rate", "median_seconds", "p90_seconds",
    "median_seconds_over_rho", "median_rho_seconds",
    "median_samples", "median_batch_checks",
    "median_unique_observations", "median_duplicate_observations",
    "median_batch_size_mean", "median_incremental_cross_resultants",
    "median_incremental_polynomial_merges",
    "median_walk_steps", "median_berggren_A_steps",
    "median_berggren_B_steps", "median_berggren_C_steps",
    "median_berggren_longest_generator_run",
]


def quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return float("nan")
    index = max(0, min(len(ordered) - 1, math.ceil(q * len(ordered)) - 1))
    return ordered[index]


def config_identifier(config: dict[str, Any]) -> str:
    return "|".join((
        str(config["sampler"]),
        f"start={config['initial_batch']}",
        f"growth={config['batch_growth']:.8g}",
        f"capx={config['max_sample_multiplier']}",
        f"absolute-cap={config['max_samples']}",
        str(config["backend"]),
    ))


def summarize_results(results_path: Path, summary_path: Path) -> None:
    rows = read_csv_rows(results_path)
    groups: dict[tuple[Any, ...], list[dict[str, str]]] = {}
    for row in rows:
        key = (
            row["scenario"], row["sampler"], row["initial_batch"],
            row["batch_growth"], row["max_sample_multiplier"],
            row.get("max_samples_override", ""), row["backend"],
        )
        groups.setdefault(key, []).append(row)
        all_key = (
            "ALL", row["sampler"], row["initial_batch"], row["batch_growth"],
            row["max_sample_multiplier"], row.get("max_samples_override", ""),
            row["backend"],
        )
        groups.setdefault(all_key, []).append(row)

    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        for key in sorted(groups, key=lambda x: tuple(str(v) for v in x)):
            scenario, sampler, initial, growth, multiplier, max_samples_override, backend = key
            group = groups[key]

            def nums(field: str) -> list[float]:
                return [
                    float(row[field]) for row in group
                    if row.get(field, "") not in ("", "None", "nan")
                ]

            seconds = nums("seconds")
            rho_ratios = nums("seconds_over_rho")
            row_out: dict[str, Any] = {
                "scenario": scenario,
                "sampler": sampler,
                "initial_batch": initial,
                "batch_growth": growth,
                "max_sample_multiplier": multiplier,
                "max_samples_override": max_samples_override,
                "backend": backend,
                "trials": len(group),
                "successes": sum(int(row["success"]) for row in group),
                "success_rate": sum(int(row["success"]) for row in group) / len(group),
                "median_seconds": median(seconds) if seconds else "",
                "p90_seconds": quantile(seconds, 0.90) if seconds else "",
                "median_seconds_over_rho": median(rho_ratios) if rho_ratios else "",
                "median_rho_seconds": median(nums("rho_seconds")) if nums("rho_seconds") else "",
                "median_samples": median(nums("sample_count")) if nums("sample_count") else "",
                "median_batch_checks": median(nums("batch_checks")) if nums("batch_checks") else "",
                "median_unique_observations": median(nums("unique_observations")) if nums("unique_observations") else "",
                "median_duplicate_observations": median(nums("duplicate_observations")) if nums("duplicate_observations") else "",
                "median_batch_size_mean": median(nums("batch_size_mean")) if nums("batch_size_mean") else "",
                "median_incremental_cross_resultants": median(nums("incremental_cross_resultants")) if nums("incremental_cross_resultants") else "",
                "median_incremental_polynomial_merges": median(nums("incremental_polynomial_merges")) if nums("incremental_polynomial_merges") else "",
                "median_walk_steps": median(nums("walk_steps")) if nums("walk_steps") else "",
                "median_berggren_A_steps": median(nums("berggren_A_steps")) if nums("berggren_A_steps") else "",
                "median_berggren_B_steps": median(nums("berggren_B_steps")) if nums("berggren_B_steps") else "",
                "median_berggren_C_steps": median(nums("berggren_C_steps")) if nums("berggren_C_steps") else "",
                "median_berggren_longest_generator_run": median(nums("berggren_longest_generator_run")) if nums("berggren_longest_generator_run") else "",
            }
            writer.writerow(row_out)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Long-running T35 Cartesian parameter-grid benchmark"
    )
    parser.add_argument(
        "--scenarios",
        default="16x16,16x24,16x32,16x48,20x20,20x28,20x40,24x24,24x32",
        help="comma-separated prime-factor bit sizes, e.g. 16x16,16x48,24x32",
    )
    parser.add_argument("--trials", type=int, default=3,
                        help="number of independently generated N values per scenario")
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--prime-rounds", type=int, default=32,
                        help="Miller-Rabin rounds for generated factors")
    parser.add_argument("--samplers", default=",".join(SAMPLERS))
    parser.add_argument("--initial-batches", default="16,32,64,128")
    parser.add_argument("--growth-factors", default="1.5,2,3")
    parser.add_argument("--max-sample-multipliers", default="4,8,16")
    parser.add_argument("--backends", default="flint",
                        help="comma-separated python,flint")
    parser.add_argument("--max-samples", type=int, default=None,
                        help="optional absolute sample cap overriding the N-scaled multiplier")
    parser.add_argument("--csv", type=Path,
                        default=Path("benchmarks/t35_parameter_grid.csv"))
    parser.add_argument("--baseline-csv", type=Path,
                        default=Path("benchmarks/t35_rho_baselines.csv"))
    parser.add_argument("--summary-csv", type=Path,
                        default=Path("benchmarks/t35_parameter_summary.csv"))
    parser.add_argument("--diagnostic-replay", action="store_true", default=True,
                        help="replay T35 deterministically to collect operation and path counters")
    parser.add_argument("--no-diagnostic-replay", action="store_false",
                        dest="diagnostic_replay",
                        help="skip the diagnostic replay to maximize throughput")
    parser.add_argument("--shuffle-configs", action="store_true",
                        help="deterministically shuffle parameter order for each input")
    parser.add_argument("--max-runtime-hours", type=float, default=None,
                        help="stop cleanly after this many hours; combine with --resume")
    parser.add_argument("--resume", action="store_true",
                        help="skip completed case/config rows and reuse prior rho baselines")
    parser.add_argument("--max-configurations", type=int, default=None,
                        help="limit the grid size; useful for smoke tests")
    parser.add_argument("--progress-every", type=int, default=25)
    args = parser.parse_args()

    try:
        scenarios = parse_scenarios(args.scenarios)
        samplers = parse_string_list(args.samplers, "samplers")
        initial_batches = parse_int_list(args.initial_batches, "initial-batches")
        growth_factors = parse_float_list(args.growth_factors, "growth-factors")
        sample_multipliers = parse_int_list(
            args.max_sample_multipliers, "max-sample-multipliers"
        )
        backends = parse_string_list(args.backends, "backends")
    except argparse.ArgumentTypeError as exc:
        parser.error(str(exc))

    if args.trials < 1 or args.prime_rounds < 1 or args.progress_every < 1:
        parser.error("trials, prime-rounds, and progress-every must be positive")
    if args.max_samples is not None and args.max_samples < 1:
        parser.error("--max-samples must be positive")
    if args.max_runtime_hours is not None and args.max_runtime_hours <= 0:
        parser.error("--max-runtime-hours must be positive")
    if args.max_configurations is not None and args.max_configurations < 1:
        parser.error("--max-configurations must be positive")
    if any(item not in SAMPLERS for item in samplers):
        parser.error(f"--samplers must be selected from {','.join(SAMPLERS)}")
    if any(item not in ("python", "flint") for item in backends):
        parser.error("--backends must contain python and/or flint")
    if any(item < 2 for item in initial_batches):
        parser.error("all initial batches must be at least 2")
    if any(not math.isfinite(item) or item <= 1 for item in growth_factors):
        parser.error("all growth factors must be finite and greater than 1")
    if any(item < 1 for item in sample_multipliers):
        parser.error("all sample multipliers must be positive")

    configs: list[dict[str, Any]] = []
    for sampler, initial, growth, multiplier, backend in itertools.product(
        samplers, initial_batches, growth_factors, sample_multipliers, backends
    ):
        params = T35Parameters(
            sampler=sampler,
            initial_batch=initial,
            batch_growth=growth,
            max_sample_multiplier=multiplier,
            max_samples=args.max_samples,
            backend=backend,
            seed=0,
        )
        config = {
            "sampler": params.sampler,
            "initial_batch": params.initial_batch,
            "batch_growth": float(params.batch_growth),
            "max_sample_multiplier": params.max_sample_multiplier,
            "max_samples": args.max_samples,
            "backend": params.backend,
        }
        config["config_id"] = config_identifier(config)
        configs.append(config)
    if args.max_configurations is not None:
        configs = configs[:args.max_configurations]
    if not configs:
        parser.error("parameter grid is empty")

    args.csv.parent.mkdir(parents=True, exist_ok=True)
    args.baseline_csv.parent.mkdir(parents=True, exist_ok=True)
    args.summary_csv.parent.mkdir(parents=True, exist_ok=True)

    prior_results = read_csv_rows(args.csv) if args.resume else []
    prior_baselines = read_csv_rows(args.baseline_csv) if args.resume else []
    completed = {
        (row["case_id"], row["config_id"])
        for row in prior_results
        if row.get("case_id") and row.get("config_id")
    }
    baseline_by_case = {
        row["case_id"]: row for row in prior_baselines if row.get("case_id")
    }

    result_mode = "a" if args.resume and args.csv.exists() else "w"
    baseline_mode = "a" if args.resume and args.baseline_csv.exists() else "w"
    started_all = time.perf_counter()
    deadline = (
        None if args.max_runtime_hours is None
        else started_all + args.max_runtime_hours * 3600
    )
    expected_cases = len(scenarios) * args.trials
    expected_runs = expected_cases * len(configs)
    completed_this_run = 0
    stopped_by_time = False

    with args.baseline_csv.open(baseline_mode, newline="", encoding="utf-8") as baseline_handle, \
         args.csv.open(result_mode, newline="", encoding="utf-8") as result_handle:
        baseline_writer = csv.DictWriter(baseline_handle, fieldnames=BASELINE_FIELDS)
        result_writer = csv.DictWriter(result_handle, fieldnames=RESULT_FIELDS)
        if baseline_mode == "w":
            baseline_writer.writeheader()
            baseline_handle.flush()
        if result_mode == "w":
            result_writer.writeheader()
            result_handle.flush()

        for scenario_index, (scenario, bits_p, bits_q) in enumerate(scenarios):
            for trial in range(args.trials):
                if deadline is not None and time.perf_counter() >= deadline:
                    stopped_by_time = True
                    break

                case_seed = args.seed + scenario_index * 1_000_003 + trial
                case_id = f"{scenario_index:03d}:{scenario}:{trial:05d}:{case_seed}"
                n, hidden_p, hidden_q = make_semiprime(
                    bits_p, bits_q, case_seed, args.prime_rounds
                )
                p_bits, q_bits = hidden_p.bit_length(), hidden_q.bit_length()
                small_bits, large_bits = sorted((p_bits, q_bits))
                factor_gap = large_bits - small_bits
                factor_log2_ratio = math.log2(max(hidden_p, hidden_q) / min(hidden_p, hidden_q))
                n_bits = n.bit_length()

                # One and only one rho run per generated N/trial. Its row is
                # saved separately, then its metrics are joined to each T35 row.
                if case_id not in baseline_by_case:
                    rho_stats: dict[str, int] = {}
                    rho_seed = case_seed + 0x9E3779B97F4A7C15
                    rho_started = time.perf_counter_ns()
                    rho_answer = brent_pollard_rho(
                        n, Random(rho_seed), stats=rho_stats
                    )
                    rho_seconds = (time.perf_counter_ns() - rho_started) / 1e9
                    rho_success = factor_is_valid(rho_answer, n, hidden_p, hidden_q)
                    baseline_row: dict[str, Any] = {
                        "case_id": case_id,
                        "scenario": scenario,
                        "trial": trial,
                        "case_seed": case_seed,
                        "N": n,
                        "N_bits": n_bits,
                        "p_bits": p_bits,
                        "q_bits": q_bits,
                        "small_factor_bits": small_bits,
                        "large_factor_bits": large_bits,
                        "factor_bit_gap": factor_gap,
                        "factor_log2_ratio": f"{factor_log2_ratio:.8f}",
                        "rho_success": int(rho_success),
                        "rho_seconds": f"{rho_seconds:.9f}",
                        "rho_factor_bits": (
                            rho_answer.bit_length() if rho_success else ""
                        ),
                        "python_version": platform.python_version(),
                        "platform": platform.platform(),
                    }
                    for key in (
                        "rho_restarts", "rho_iterations",
                        "rho_function_evaluations", "rho_modular_multiplications",
                        "rho_gcd_calls", "rho_batches", "rho_batch_gcds",
                        "rho_fallback_steps", "rho_fallback_gcds",
                    ):
                        baseline_row[key] = rho_stats.get(key, 0)
                    baseline_writer.writerow(baseline_row)
                    baseline_handle.flush()
                    baseline_by_case[case_id] = {
                        key: str(value) for key, value in baseline_row.items()
                    }

                baseline = baseline_by_case[case_id]
                case_configs = list(configs)
                if args.shuffle_configs:
                    Random(case_seed + 0xD1B54A32D192ED03).shuffle(case_configs)

                for config in case_configs:
                    if deadline is not None and time.perf_counter() >= deadline:
                        stopped_by_time = True
                        break
                    key = (case_id, config["config_id"])
                    if key in completed:
                        continue

                    algorithm_seed = case_seed + 0xA0761D6478BD642F
                    params = T35Parameters(
                        sampler=config["sampler"],
                        initial_batch=config["initial_batch"],
                        batch_growth=config["batch_growth"],
                        max_sample_multiplier=config["max_sample_multiplier"],
                        max_samples=args.max_samples,
                        backend=config["backend"],
                        seed=algorithm_seed,
                    )
                    effective_cap = params.resolved_max_samples(n)

                    # The primary wall-clock measurement has no diagnostic
                    # counters. A second deterministic replay gathers counters
                    # without contaminating the reported algorithm time.
                    t35_started = time.perf_counter_ns()
                    answer = factorize_t35(n, params)
                    t35_seconds = (time.perf_counter_ns() - t35_started) / 1e9

                    stats: dict[str, int] = {}
                    diagnostic_seconds: Optional[float] = None
                    if args.diagnostic_replay:
                        diagnostic_started = time.perf_counter_ns()
                        diagnostic_answer = factorize_t35(n, params, stats)
                        diagnostic_seconds = (
                            time.perf_counter_ns() - diagnostic_started
                        ) / 1e9
                        if not same_factorization(answer, diagnostic_answer, n):
                            raise RuntimeError(
                                "timed and diagnostic replays disagreed "
                                f"for case={case_id}, config={config['config_id']}"
                            )

                    success = factor_is_valid(answer, n, hidden_p, hidden_q)
                    sample_count = stats.get(
                        "iid_samples", stats.get("walk_observations", 0)
                    )
                    batch_count = stats.get("batch_size_count", 0)
                    batch_mean = (
                        stats.get("batch_size_total", 0) / batch_count
                        if batch_count else ""
                    )
                    rho_seconds = float(baseline["rho_seconds"])
                    row: dict[str, Any] = {
                        "case_id": case_id,
                        "scenario": scenario,
                        "trial": trial,
                        "case_seed": case_seed,
                        "N": n,
                        "N_bits": n_bits,
                        "p_bits": p_bits,
                        "q_bits": q_bits,
                        "small_factor_bits": small_bits,
                        "large_factor_bits": large_bits,
                        "factor_bit_gap": factor_gap,
                        "factor_log2_ratio": f"{factor_log2_ratio:.8f}",
                        "config_id": config["config_id"],
                        "sampler": config["sampler"],
                        "initial_batch": config["initial_batch"],
                        "batch_growth": config["batch_growth"],
                        "max_sample_multiplier": config["max_sample_multiplier"],
                        "max_samples_override": (
                            args.max_samples if args.max_samples is not None else ""
                        ),
                        "max_samples": effective_cap,
                        "backend": config["backend"],
                        "algorithm_seed": algorithm_seed,
                        "success": int(success),
                        "returned_factor_bits": (
                            answer.bit_length() if success and answer is not None else ""
                        ),
                        "seconds": f"{t35_seconds:.9f}",
                        "diagnostic_replay_seconds": (
                            f"{diagnostic_seconds:.9f}"
                            if diagnostic_seconds is not None else ""
                        ),
                        "rho_success": baseline["rho_success"],
                        "rho_seconds": baseline["rho_seconds"],
                        "seconds_over_rho": (
                            f"{t35_seconds / rho_seconds:.8f}"
                            if rho_seconds else ""
                        ),
                        "sample_count": sample_count,
                        "batch_checks": stats.get("batch_checks", 0),
                        "batch_size_count": batch_count,
                        "batch_size_min": stats.get("batch_size_min", ""),
                        "batch_size_mean": f"{batch_mean:.6f}" if batch_mean != "" else "",
                        "batch_size_max": stats.get("batch_size_max", ""),
                        "unique_observations": stats.get("unique_observations", 0),
                        "duplicate_observations": stats.get("duplicate_observations", 0),
                        "batch_reprocessed_observations": stats.get("batch_reprocessed_observations", 0),
                        "incremental_discriminant_batches": stats.get("incremental_discriminant_batches", 0),
                        "incremental_cross_resultants": stats.get("incremental_cross_resultants", 0),
                        "incremental_polynomial_merges": stats.get("incremental_polynomial_merges", 0),
                        "incremental_polynomial_merge_skips": stats.get("incremental_polynomial_merge_skips", 0),
                        "incremental_factor_hits": stats.get("incremental_factor_hits", 0),
                        "walk_steps": stats.get("walk_steps", 0),
                        "berggren_A_steps": stats.get("berggren_A_steps", 0),
                        "berggren_B_steps": stats.get("berggren_B_steps", 0),
                        "berggren_C_steps": stats.get("berggren_C_steps", 0),
                        "berggren_generator_runs": stats.get("berggren_generator_runs", 0),
                        "berggren_longest_generator_run": stats.get("berggren_longest_generator_run", 0),
                        "berggren_path_digest": stats.get("berggren_path_digest", ""),
                        "python_version": platform.python_version(),
                        "platform": platform.platform(),
                        "diagnostics_json": json.dumps(stats, sort_keys=True, separators=(",", ":")),
                    }
                    result_writer.writerow(row)
                    result_handle.flush()
                    completed.add(key)
                    completed_this_run += 1

                    total_complete = len(completed)
                    if completed_this_run % args.progress_every == 0:
                        elapsed = time.perf_counter() - started_all
                        rate = completed_this_run / elapsed if elapsed else 0.0
                        remaining = max(0, expected_runs - total_complete)
                        eta = remaining / rate if rate else float("inf")
                        print(json.dumps({
                            "event": "progress",
                            "completed_grid_runs": total_complete,
                            "expected_grid_runs": expected_runs,
                            "completed_this_run": completed_this_run,
                            "runs_per_second": round(rate, 6),
                            "estimated_remaining_seconds": (
                                round(eta, 1) if math.isfinite(eta) else None
                            ),
                            "case": case_id,
                            "config": config["config_id"],
                        }), flush=True)
                if stopped_by_time:
                    break
            if stopped_by_time:
                break

    summarize_results(args.csv, args.summary_csv)
    print(json.dumps({
        "event": "finished",
        "stopped_by_time_limit": stopped_by_time,
        "completed_grid_runs": len(completed),
        "expected_grid_runs": expected_runs,
        "cases": expected_cases,
        "parameter_configurations": len(configs),
        "rho_baselines_cached": len(baseline_by_case),
        "results_csv": str(args.csv),
        "baseline_csv": str(args.baseline_csv),
        "summary_csv": str(args.summary_csv),
        "resume_hint": (
            "Rerun the same command with --resume to continue."
            if stopped_by_time else "All requested grid runs completed."
        ),
    }), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
