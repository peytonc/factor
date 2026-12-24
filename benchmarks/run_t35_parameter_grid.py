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
import multiprocessing
import os
import platform
import subprocess
import sys
import time

try:
    import resource
except ImportError:  # pragma: no cover - resource is unavailable on Windows
    resource = None
from concurrent.futures import ProcessPoolExecutor, as_completed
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
    """Sample fresh odd candidates until one passes Miller-Rabin.

    Rejection sampling avoids the prime-gap bias caused by incrementing one
    random odd candidate until the next probable prime is reached.
    """
    if bits < 4:
        raise ValueError("prime factor sizes must be at least 4 bits")
    while True:
        candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_probable_prime(candidate, rng, rounds):
            return candidate


def make_semiprime(
    bits_p: int, bits_q: int, seed: int, prime_rounds: int,
) -> tuple[int, int, int]:
    rng = Random(seed)
    p = next_probable_prime(bits_p, rng, prime_rounds)
    q = next_probable_prime(bits_q, rng, prime_rounds)
    while q == p:
        q = next_probable_prime(bits_q, rng, prime_rounds)
    return p * q, p, q


def parse_bit_range(value: str) -> tuple[int, int]:
    try:
        left, right = value.split(":", 1)
        minimum, maximum = int(left), int(right)
    except (ValueError, TypeError) as exc:
        raise argparse.ArgumentTypeError(
            "random factor bits must use MIN:MAX syntax, for example 32:48"
        ) from exc
    if minimum < 4 or maximum < minimum:
        raise argparse.ArgumentTypeError(
            "random factor bit range must satisfy 4 <= MIN <= MAX"
        )
    return minimum, maximum


def randomized_bit_pair(
    case_index: int, minimum: int, maximum: int, seed: int,
) -> tuple[int, int, int, int]:
    """Return an ordered bit pair from a shuffled, balanced sequence.

    Each ordered pair in [minimum, maximum] x [minimum, maximum] appears
    exactly once per cycle. Each cycle is independently shuffled, so the
    workload order is randomized while coverage of size combinations is
    guaranteed rather than left to random chance.
    """
    pairs = [
        (left, right)
        for left in range(minimum, maximum + 1)
        for right in range(minimum, maximum + 1)
    ]
    cycle, position = divmod(case_index, len(pairs))
    Random(seed + cycle * 0xD1B54A32D192ED03).shuffle(pairs)
    bits_p, bits_q = pairs[position]
    return bits_p, bits_q, cycle, position


def available_cpu_count() -> int:
    """Respect CPU affinity where available, with a portable fallback."""
    try:
        return max(1, len(os.sched_getaffinity(0)))
    except (AttributeError, OSError):
        return max(1, os.cpu_count() or 1)


def available_memory_bytes() -> Optional[int]:
    """Estimate memory available to this process, honoring Linux cgroup limits."""
    system_available: Optional[int] = None
    try:
        with open("/proc/meminfo", "r", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("MemAvailable:"):
                    system_available = int(line.split()[1]) * 1024
                    break
    except (OSError, ValueError, IndexError):
        pass

    cgroup_available: Optional[int] = None
    try:
        with open("/sys/fs/cgroup/memory.max", "r", encoding="ascii") as handle:
            raw_limit = handle.read().strip()
        with open("/sys/fs/cgroup/memory.current", "r", encoding="ascii") as handle:
            raw_current = handle.read().strip()
        if raw_limit != "max":
            limit, current = int(raw_limit), int(raw_current)
            if limit > 0:
                cgroup_available = max(0, limit - current)
    except (OSError, ValueError):
        pass

    if cgroup_available is None:
        try:
            with open(
                "/sys/fs/cgroup/memory/memory.limit_in_bytes",
                "r", encoding="ascii",
            ) as handle:
                limit = int(handle.read().strip())
            with open(
                "/sys/fs/cgroup/memory/memory.usage_in_bytes",
                "r", encoding="ascii",
            ) as handle:
                current = int(handle.read().strip())
            if 0 < limit < (1 << 60):
                cgroup_available = max(0, limit - current)
        except (OSError, ValueError):
            pass

    values = [
        value for value in (system_available, cgroup_available)
        if value is not None
    ]
    return min(values) if values else None


def memory_limited_worker_count(
    requested: int, available_bytes: Optional[int],
    worker_memory_gib: float, reserve_gib: float,
) -> int:
    """Reserve memory per worker and for the operating system."""
    if available_bytes is None:
        return requested
    gib = 1024 ** 3
    reserve = int(reserve_gib * gib)
    per_worker = max(1, int(worker_memory_gib * gib))
    if available_bytes <= reserve:
        return 1
    return max(1, min(requested, (available_bytes - reserve) // per_worker))


def bounded_test_sample_budget(
    n: int, config: dict[str, Any], memory_sample_cap: int,
) -> tuple[int, int, bool]:
    """Return (N-scaled requested budget, effective cap, whether it was clipped)."""
    requested = T35Parameters(
        sampler=config["sampler"],
        initial_batch=config["initial_batch"],
        batch_growth=config["batch_growth"],
        max_sample_multiplier=config["max_sample_multiplier"],
        max_samples=config.get("max_samples"),
        backend=config["backend"],
        seed=0,
    ).resolved_max_samples(n)
    effective = min(requested, memory_sample_cap)
    return requested, effective, effective < requested


def process_peak_rss_kib() -> Optional[int]:
    """Return process lifetime peak RSS in KiB, including native allocations."""
    if resource is None:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform != "darwin" else peak / 1024)


def git_revision() -> str:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True, timeout=2,
        )
        return completed.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return os.environ.get("GIT_COMMIT", "unknown")


def python_flint_version() -> str:
    try:
        import flint
        return str(getattr(flint, "__version__", "unknown"))
    except ImportError:
        return "not-installed"


def _run_t35_worker(
    n: int, config: dict[str, Any], algorithm_seed: int,
) -> dict[str, Any]:
    """Run a target-only T35 trial and count operations during its timed pass."""
    params = T35Parameters(
        sampler=config["sampler"],
        initial_batch=config["initial_batch"],
        batch_growth=config["batch_growth"],
        max_sample_multiplier=config["max_sample_multiplier"],
        max_samples=config["max_samples"],
        backend=config["backend"],
        seed=algorithm_seed,
    )
    stats: dict[str, int] = {}
    started = time.perf_counter_ns()
    answer = factorize_t35(n, params, stats)
    elapsed = (time.perf_counter_ns() - started) / 1e9
    return {
        "answer": answer,
        "seconds": elapsed,
        "stats": stats,
        "worker_peak_rss_kib": process_peak_rss_kib(),
        "worker_pid": os.getpid(),
    }


def _run_rho_worker(n: int, seed: int) -> dict[str, Any]:
    """Run a target-only rho baseline in a separately measured process."""
    stats: dict[str, int] = {}
    started = time.perf_counter_ns()
    answer = brent_pollard_rho(n, Random(seed), stats=stats)
    elapsed = (time.perf_counter_ns() - started) / 1e9
    return {
        "answer": answer,
        "seconds": elapsed,
        "stats": stats,
        "worker_peak_rss_kib": process_peak_rss_kib(),
        "worker_pid": os.getpid(),
    }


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


RUN_FIELDS = [
    "input_mode", "case_index", "factor_bits_min", "factor_bits_max",
    "random_pair_cycle", "random_pair_position", "run_seed",
    "prime_rounds", "prime_generation", "git_revision",
    "python_flint_version", "worker_count", "available_cpus",
    "available_memory_gib", "worker_memory_gib", "memory_reserve_gib",
    "memory_sample_cap", "worker_max_tasks", "execution_mode",
]

BASELINE_FIELDS = RUN_FIELDS + [
    "case_id", "scenario", "trial", "case_seed", "N", "N_bits",
    "p_bits", "q_bits", "small_factor_bits", "large_factor_bits",
    "factor_bit_gap", "factor_log2_ratio", "rho_success",
    "rho_seconds", "rho_factor_bits", "rho_restarts",
    "rho_iterations", "rho_function_evaluations",
    "rho_modular_multiplications", "rho_gcd_calls", "rho_batches",
    "rho_batch_gcds", "rho_fallback_steps", "rho_fallback_gcds",
    "rho_peak_rss_kib", "python_version", "platform", "baseline_pid",
]

RESULT_FIELDS = RUN_FIELDS + [
    "case_id", "scenario", "trial", "case_seed", "N", "N_bits",
    "p_bits", "q_bits", "small_factor_bits", "large_factor_bits",
    "factor_bit_gap", "factor_log2_ratio", "config_id", "sampler",
    "initial_batch", "batch_growth", "max_sample_multiplier",
    "max_samples_override", "sample_budget_target", "max_samples",
    "sample_budget_capped", "backend", "algorithm_seed", "success",
    "returned_factor_bits", "seconds", "worker_peak_rss_kib",
    "rho_success", "rho_seconds", "rho_peak_rss_kib", "seconds_over_rho",
    "sample_count", "batch_checks", "batch_size_count",
    "batch_size_min", "batch_size_mean", "batch_size_max",
    "unique_observations", "duplicate_observations",
    "batch_reprocessed_observations", "incremental_discriminant_batches",
    "incremental_cross_resultants", "incremental_polynomial_merges",
    "incremental_polynomial_merge_skips", "incremental_factor_hits",
    "walk_steps", "berggren_A_steps", "berggren_B_steps",
    "berggren_C_steps", "berggren_generator_runs",
    "berggren_longest_generator_run", "berggren_path_digest",
    "python_version", "platform", "diagnostics_json", "worker_pid",
]

SUMMARY_FIELDS = [
    "scenario", "small_factor_bits", "large_factor_bits", "factor_bit_gap",
    "sampler", "initial_batch", "batch_growth",
    "max_sample_multiplier", "max_samples_override", "memory_sample_cap",
    "backend", "trials", "successes", "capped_trials",
    "median_sample_budget_target",
    "success_rate", "median_seconds", "p90_seconds",
    "median_peak_rss_kib", "median_rho_peak_rss_kib",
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
        f"memory-cap={config['memory_sample_cap']}",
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
            row.get("memory_sample_cap", ""),
        )
        groups.setdefault(key, []).append(row)
        all_key = (
            "ALL", row["sampler"], row["initial_batch"], row["batch_growth"],
            row["max_sample_multiplier"], row.get("max_samples_override", ""),
            row["backend"], row.get("memory_sample_cap", ""),
        )
        groups.setdefault(all_key, []).append(row)
        small_key = (
            f"small-factor-bits={row['small_factor_bits']}",
            row["sampler"], row["initial_batch"], row["batch_growth"],
            row["max_sample_multiplier"], row.get("max_samples_override", ""),
            row["backend"], row.get("memory_sample_cap", ""),
        )
        groups.setdefault(small_key, []).append(row)

    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        for key in sorted(groups, key=lambda x: tuple(str(v) for v in x)):
            (
                scenario, sampler, initial, growth, multiplier,
                max_samples_override, backend, memory_sample_cap,
            ) = key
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
                "small_factor_bits": (
                    group[0].get("small_factor_bits", "")
                    if scenario != "ALL" else ""
                ),
                "large_factor_bits": (
                    group[0].get("large_factor_bits", "")
                    if scenario != "ALL" and not scenario.startswith("small-factor-bits=")
                    else ""
                ),
                "factor_bit_gap": (
                    group[0].get("factor_bit_gap", "")
                    if scenario != "ALL" and not scenario.startswith("small-factor-bits=")
                    else ""
                ),
                "sampler": sampler,
                "initial_batch": initial,
                "batch_growth": growth,
                "max_sample_multiplier": multiplier,
                "max_samples_override": max_samples_override,
                "memory_sample_cap": memory_sample_cap,
                "backend": backend,
                "trials": len(group),
                "successes": sum(int(row["success"]) for row in group),
                "capped_trials": sum(
                    int(row.get("sample_budget_capped", 0) or 0)
                    for row in group
                ),
                "median_sample_budget_target": (
                    median(nums("sample_budget_target"))
                    if nums("sample_budget_target") else ""
                ),
                "success_rate": sum(int(row["success"]) for row in group) / len(group),
                "median_seconds": median(seconds) if seconds else "",
                "p90_seconds": quantile(seconds, 0.90) if seconds else "",
                "median_peak_rss_kib": (
                    median(nums("worker_peak_rss_kib"))
                    if nums("worker_peak_rss_kib") else ""
                ),
                "median_rho_peak_rss_kib": (
                    median(nums("rho_peak_rss_kib"))
                    if nums("rho_peak_rss_kib") else ""
                ),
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
        description="Parallel T35 parameter benchmark with grid or randomized inputs"
    )
    parser.add_argument(
        "--scenarios",
        default="16x16,16x24,16x32,16x48,20x20,20x28,20x40,24x24,24x32",
        help="fixed factor-bit pairs for grid mode, e.g. 32x32,32x40",
    )
    parser.add_argument(
        "--random-factor-bits", default=None,
        help="randomized balanced size-pair workload, inclusive MIN:MAX, e.g. 32:48",
    )
    parser.add_argument(
        "--cases", type=int, default=None,
        help="total random input cases; omit to continue until Ctrl+C",
    )
    parser.add_argument("--trials", type=int, default=3,
                        help="number of inputs per fixed scenario in grid mode")
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--prime-rounds", type=int, default=32,
                        help="Miller-Rabin rounds for generated probable primes")
    parser.add_argument("--samplers", default=",".join(SAMPLERS))
    parser.add_argument("--initial-batches", default="16,32,64,128")
    parser.add_argument("--growth-factors", default="1.5,2,3")
    parser.add_argument("--max-sample-multipliers", default="4,8,16")
    parser.add_argument("--backends", default="flint",
                        help="comma-separated python,flint")
    parser.add_argument("--max-samples", type=int, default=None,
                        help="optional absolute sample cap overriding the N-scaled multiplier")
    parser.add_argument(
        "--workers", type=int, default=None,
        help="requested worker processes; automatically limited by available RAM",
    )
    parser.add_argument(
        "--worker-memory-gib", type=float, default=4.0,
        help="RAM reservation per worker for concurrency planning (default: 4 GiB)",
    )
    parser.add_argument(
        "--memory-reserve-gib", type=float, default=12.0,
        help="RAM reserved for the OS and other applications (default: 12 GiB)",
    )
    parser.add_argument(
        "--memory-sample-cap", type=int, default=500_000,
        help="hard per-test observation ceiling after the N-scaled budget (default: 500000)",
    )
    parser.add_argument(
        "--worker-max-tasks", type=int, default=1,
        help="recycle each worker after this many tests to release retained native memory",
    )
    parser.add_argument("--csv", type=Path,
                        default=Path("benchmarks/t35_parameter_grid.csv"))
    parser.add_argument("--baseline-csv", type=Path,
                        default=Path("benchmarks/t35_rho_baselines.csv"))
    parser.add_argument("--summary-csv", type=Path,
                        default=Path("benchmarks/t35_parameter_summary.csv"))
    parser.add_argument("--shuffle-configs", action="store_true",
                        help="deterministically shuffle parameter order for each input")
    parser.add_argument("--max-runtime-hours", type=float, default=None,
                        help="optional stop limit at an input-case boundary; combine with --resume")
    parser.add_argument("--resume", action="store_true",
                        help="skip completed case/config rows and reuse prior rho baselines")
    parser.add_argument("--max-configurations", type=int, default=None,
                        help="limit the parameter grid; useful for smoke tests")
    parser.add_argument("--progress-every", type=int, default=25,
                        help="print a parent-process progress record every N completed rows")
    args = parser.parse_args()

    try:
        random_range = (
            parse_bit_range(args.random_factor_bits)
            if args.random_factor_bits is not None else None
        )
        scenarios = (
            [] if random_range is not None else parse_scenarios(args.scenarios)
        )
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
    if args.cases is not None and args.cases < 1:
        parser.error("--cases must be positive")
    if args.cases is not None and random_range is None:
        parser.error("--cases is only valid with --random-factor-bits")
    if args.max_samples is not None and args.max_samples < 1:
        parser.error("--max-samples must be positive")
    if args.max_runtime_hours is not None and args.max_runtime_hours <= 0:
        parser.error("--max-runtime-hours must be positive")
    if args.max_configurations is not None and args.max_configurations < 1:
        parser.error("--max-configurations must be positive")
    if args.workers is not None and args.workers < 1:
        parser.error("--workers must be positive")
    if (
        not math.isfinite(args.worker_memory_gib)
        or args.worker_memory_gib <= 0
        or not math.isfinite(args.memory_reserve_gib)
        or args.memory_reserve_gib < 0
    ):
        parser.error("--worker-memory-gib must be positive and --memory-reserve-gib nonnegative")
    if args.memory_sample_cap < 1:
        parser.error("--memory-sample-cap must be positive")
    if args.worker_max_tasks < 1:
        parser.error("--worker-max-tasks must be positive")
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

    available_cpus = available_cpu_count()
    memory_available = available_memory_bytes()
    requested_workers = (
        args.workers if args.workers is not None else min(24, available_cpus)
    )
    cpu_limited_workers = min(requested_workers, available_cpus)
    workers = int(memory_limited_worker_count(
        cpu_limited_workers, memory_available,
        args.worker_memory_gib, args.memory_reserve_gib,
    ))
    available_memory_gib = (
        round(memory_available / (1024 ** 3), 3)
        if memory_available is not None else ""
    )
    if workers < requested_workers:
        print(json.dumps({
            "event": "worker_limit",
            "requested_workers": requested_workers,
            "available_cpus": available_cpus,
            "available_memory_gib": available_memory_gib,
            "worker_memory_gib": args.worker_memory_gib,
            "memory_reserve_gib": args.memory_reserve_gib,
            "using_workers": workers,
            "reason": "CPU affinity and memory reservation",
        }), flush=True)
    print(json.dumps({
        "event": "resource_plan",
        "requested_workers": requested_workers,
        "available_cpus": available_cpus,
        "available_memory_gib": available_memory_gib,
        "worker_count": workers,
        "worker_memory_gib": args.worker_memory_gib,
        "memory_reserve_gib": args.memory_reserve_gib,
        "per_test_memory_sample_cap": args.memory_sample_cap,
        "worker_max_tasks": args.worker_max_tasks,
    }), flush=True)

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
            "memory_sample_cap": args.memory_sample_cap,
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

    def validate_header(path: Path, fields: list[str]) -> None:
        if not path.exists() or path.stat().st_size == 0:
            return
        with path.open("r", newline="", encoding="utf-8") as handle:
            header = next(csv.reader(handle), [])
        if header != fields:
            parser.error(
                f"{path} has an older or incompatible CSV schema; use new output "
                "filenames for this benchmark edition rather than appending mixed columns"
            )

    if args.resume:
        validate_header(args.csv, RESULT_FIELDS)
        validate_header(args.baseline_csv, BASELINE_FIELDS)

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

    input_mode = "random_balanced" if random_range is not None else "grid"
    factor_bits_min = random_range[0] if random_range else ""
    factor_bits_max = random_range[1] if random_range else ""

    if args.resume and random_range is not None:
        for row in prior_results + prior_baselines:
            if not row:
                continue
            if row.get("input_mode") != input_mode:
                parser.error("resume input mode differs from the existing CSV files")
            if row.get("factor_bits_min", "") != str(factor_bits_min):
                parser.error("resume minimum factor bits differ from the existing CSV files")
            if row.get("factor_bits_max", "") != str(factor_bits_max):
                parser.error("resume maximum factor bits differ from the existing CSV files")
            if row.get("case_seed") and int(row.get("prime_rounds", args.prime_rounds)) != args.prime_rounds:
                parser.error("resume prime-round count differs from the existing CSV files")
            if row.get("case_seed") and int(row.get("case_seed")) != (
                args.seed + int(row.get("case_index", 0)) * 1_000_003
            ):
                parser.error("resume seed differs from the existing CSV files")

    result_mode = "a" if args.resume and args.csv.exists() else "w"
    baseline_mode = "a" if args.resume and args.baseline_csv.exists() else "w"
    started_all = time.perf_counter()
    source_revision = git_revision()
    flint_version = python_flint_version()
    deadline = (
        None if args.max_runtime_hours is None
        else started_all + args.max_runtime_hours * 3600
    )
    expected_cases = (
        args.cases if random_range is not None else len(scenarios) * args.trials
    )
    expected_runs = (
        None if random_range is not None and args.cases is None
        else expected_cases * len(configs)
    )
    completed_this_run = 0
    stopped_by_time = False
    interrupted = False

    # For a resumed random stream, return to its first incomplete input case.
    random_start_index = 0
    if random_range is not None and args.resume:
        indices = set()
        result_counts: dict[int, int] = {}
        for row in prior_results:
            if row.get("case_index", "").isdigit():
                index = int(row["case_index"])
                indices.add(index)
                result_counts[index] = result_counts.get(index, 0) + 1
        for row in prior_baselines:
            if row.get("case_index", "").isdigit():
                indices.add(int(row["case_index"]))
        incomplete = [
            index for index in indices
            if result_counts.get(index, 0) < len(configs)
        ]
        random_start_index = (
            min(incomplete) if incomplete else max(indices, default=-1) + 1
        )

    def case_entries():
        if random_range is not None:
            minimum, maximum = random_range
            index = random_start_index
            while args.cases is None or index < args.cases:
                bp, bq, cycle, position = randomized_bit_pair(
                    index, minimum, maximum, args.seed
                )
                yield (
                    index, f"{bp}x{bq}", bp, bq, 0, index,
                    cycle, position, None,
                )
                index += 1
        else:
            for scenario_index, (scenario, bp, bq) in enumerate(scenarios):
                for trial_index in range(args.trials):
                    index = scenario_index * args.trials + trial_index
                    yield (
                        index, scenario, bp, bq, trial_index, index,
                        "", "", scenario_index,
                    )

    with args.baseline_csv.open(
        baseline_mode, newline="", encoding="utf-8"
    ) as baseline_handle, args.csv.open(
        result_mode, newline="", encoding="utf-8"
    ) as result_handle:
        baseline_writer = csv.DictWriter(
            baseline_handle, fieldnames=BASELINE_FIELDS
        )
        result_writer = csv.DictWriter(
            result_handle, fieldnames=RESULT_FIELDS
        )
        if baseline_mode == "w":
            baseline_writer.writeheader()
            baseline_handle.flush()
        if result_mode == "w":
            result_writer.writeheader()
            result_handle.flush()

        def write_future_result(
            future, config, *, run_meta, case_id, scenario, trial, case_seed,
            n, hidden_p, hidden_q, p_bits, q_bits, small_bits, large_bits,
            factor_gap, factor_log2_ratio, n_bits, baseline,
        ) -> None:
            nonlocal completed_this_run
            outcome = future.result()
            answer = outcome["answer"]
            stats = outcome["stats"]
            t35_seconds = outcome["seconds"]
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
            algorithm_seed = case_seed + 0xA0761D6478BD642F
            effective_cap = config["max_samples"]
            sample_budget_target = config["sample_budget_target"]
            row: dict[str, Any] = {
                **run_meta,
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
                "sample_budget_target": sample_budget_target,
                "max_samples": effective_cap,
                "sample_budget_capped": int(effective_cap < sample_budget_target),
                "backend": config["backend"],
                "algorithm_seed": algorithm_seed,
                "success": int(success),
                "returned_factor_bits": (
                    answer.bit_length() if success and answer is not None else ""
                ),
                "seconds": f"{t35_seconds:.9f}",
                "worker_peak_rss_kib": outcome["worker_peak_rss_kib"] or "",
                "rho_success": baseline["rho_success"],
                "rho_seconds": baseline["rho_seconds"],
                "rho_peak_rss_kib": baseline.get("rho_peak_rss_kib", ""),
                "seconds_over_rho": (
                    f"{t35_seconds / rho_seconds:.8f}" if rho_seconds else ""
                ),
                "sample_count": sample_count,
                "batch_checks": stats.get("batch_checks", 0),
                "batch_size_count": batch_count,
                "batch_size_min": stats.get("batch_size_min", ""),
                "batch_size_mean": (
                    f"{batch_mean:.6f}" if batch_mean != "" else ""
                ),
                "batch_size_max": stats.get("batch_size_max", ""),
                "unique_observations": stats.get("unique_observations", 0),
                "duplicate_observations": stats.get("duplicate_observations", 0),
                "batch_reprocessed_observations": stats.get(
                    "batch_reprocessed_observations", 0
                ),
                "incremental_discriminant_batches": stats.get(
                    "incremental_discriminant_batches", 0
                ),
                "incremental_cross_resultants": stats.get(
                    "incremental_cross_resultants", 0
                ),
                "incremental_polynomial_merges": stats.get(
                    "incremental_polynomial_merges", 0
                ),
                "incremental_polynomial_merge_skips": stats.get(
                    "incremental_polynomial_merge_skips", 0
                ),
                "incremental_factor_hits": stats.get("incremental_factor_hits", 0),
                "walk_steps": stats.get("walk_steps", 0),
                "berggren_A_steps": stats.get("berggren_A_steps", 0),
                "berggren_B_steps": stats.get("berggren_B_steps", 0),
                "berggren_C_steps": stats.get("berggren_C_steps", 0),
                "berggren_generator_runs": stats.get("berggren_generator_runs", 0),
                "berggren_longest_generator_run": stats.get(
                    "berggren_longest_generator_run", 0
                ),
                "berggren_path_digest": stats.get("berggren_path_digest", ""),
                "python_version": platform.python_version(),
                "platform": platform.platform(),
                "diagnostics_json": json.dumps(
                    stats, sort_keys=True, separators=(",", ":")
                ),
                "worker_pid": outcome["worker_pid"],
            }
            result_writer.writerow(row)
            result_handle.flush()
            completed.add((case_id, config["config_id"]))
            completed_this_run += 1
            if completed_this_run % args.progress_every == 0:
                print(json.dumps({
                    "event": "progress",
                    "completed_grid_runs": len(completed),
                    "expected_grid_runs": expected_runs,
                    "completed_this_run": completed_this_run,
                    "workers": workers,
                    "case": case_id,
                    "config": config["config_id"],
                }), flush=True)

        # Spawn gives each worker a clean interpreter and avoids inheriting
        # native FLINT state from the parent. The parent alone writes CSVs.
        mp_context = multiprocessing.get_context("spawn")
        executor_options: dict[str, Any] = {
            "max_workers": workers,
            "mp_context": mp_context,
        }
        # max_tasks_per_child was added in Python 3.11. Keep the package's
        # declared Python 3.9+ compatibility while using worker recycling on
        # modern interpreters.
        if sys.version_info >= (3, 11):
            executor_options["max_tasks_per_child"] = args.worker_max_tasks
        with ProcessPoolExecutor(**executor_options) as executor:
            try:
                for (
                    case_index, scenario, bits_p, bits_q, trial, case_trial,
                    pair_cycle, pair_position, scenario_index,
                ) in case_entries():
                    if deadline is not None and time.perf_counter() >= deadline:
                        stopped_by_time = True
                        break

                    if random_range is not None:
                        case_seed = args.seed + case_index * 1_000_003
                        case_id = (
                            f"random:{case_index:010d}:{scenario}:{case_seed}"
                        )
                    else:
                        case_seed = args.seed + scenario_index * 1_000_003 + trial
                        case_id = (
                            f"{scenario_index:03d}:{scenario}:{trial:05d}:{case_seed}"
                        )

                    n, hidden_p, hidden_q = make_semiprime(
                        bits_p, bits_q, case_seed, args.prime_rounds
                    )
                    p_bits, q_bits = hidden_p.bit_length(), hidden_q.bit_length()
                    small_bits, large_bits = sorted((p_bits, q_bits))
                    factor_gap = large_bits - small_bits
                    factor_log2_ratio = math.log2(
                        max(hidden_p, hidden_q) / min(hidden_p, hidden_q)
                    )
                    n_bits = n.bit_length()

                    run_meta = {
                        "input_mode": input_mode,
                        "case_index": case_index,
                        "factor_bits_min": factor_bits_min,
                        "factor_bits_max": factor_bits_max,
                        "random_pair_cycle": pair_cycle,
                        "random_pair_position": pair_position,
                        "run_seed": args.seed,
                        "prime_rounds": args.prime_rounds,
                        "prime_generation": "odd_candidate_rejection_miller_rabin",
                        "git_revision": source_revision,
                        "python_flint_version": flint_version,
                        "worker_count": workers,
                        "available_cpus": available_cpus,
                        "available_memory_gib": available_memory_gib,
                        "worker_memory_gib": args.worker_memory_gib,
                        "memory_reserve_gib": args.memory_reserve_gib,
                        "memory_sample_cap": args.memory_sample_cap,
                        "worker_max_tasks": args.worker_max_tasks,
                        "execution_mode": "process_pool_spawn",
                    }

                    # Brent rho is measured once per N by the parent process.
                    # It is never duplicated across configurations.
                    if case_id not in baseline_by_case:
                        rho_seed = case_seed + 0x9E3779B97F4A7C15
                        rho_outcome = executor.submit(
                            _run_rho_worker, n, rho_seed
                        ).result()
                        rho_answer = rho_outcome["answer"]
                        rho_stats = rho_outcome["stats"]
                        rho_seconds = rho_outcome["seconds"]
                        rho_success = factor_is_valid(
                            rho_answer, n, hidden_p, hidden_q
                        )
                        baseline_row: dict[str, Any] = {
                            **run_meta,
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
                            "rho_peak_rss_kib": (
                                rho_outcome["worker_peak_rss_kib"] or ""
                            ),
                            "rho_factor_bits": (
                                rho_answer.bit_length() if rho_success else ""
                            ),
                            "python_version": platform.python_version(),
                            "platform": platform.platform(),
                            "baseline_pid": rho_outcome["worker_pid"],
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

                    bounded_case_configs = []
                    for config in case_configs:
                        per_case_config = dict(config)
                        requested_budget, effective_budget, was_capped = (
                            bounded_test_sample_budget(
                                n, config, args.memory_sample_cap
                            )
                        )
                        per_case_config["sample_budget_target"] = requested_budget
                        per_case_config["max_samples"] = effective_budget
                        per_case_config["sample_budget_capped"] = was_capped
                        bounded_case_configs.append(per_case_config)
                    case_configs = bounded_case_configs
                    pending = [
                        config for config in case_configs
                        if (case_id, config["config_id"]) not in completed
                    ]
                    if not pending:
                        continue

                    algorithm_seed = case_seed + 0xA0761D6478BD642F
                    futures = {
                        executor.submit(
                            _run_t35_worker, n, config, algorithm_seed,
                        ): config
                        for config in pending
                    }
                    processed_futures = set()

                    def collect(future) -> None:
                        if future in processed_futures:
                            return
                        config = futures[future]
                        write_future_result(
                            future, config,
                            run_meta=run_meta,
                            case_id=case_id,
                            scenario=scenario,
                            trial=trial,
                            case_seed=case_seed,
                            n=n,
                            hidden_p=hidden_p,
                            hidden_q=hidden_q,
                            p_bits=p_bits,
                            q_bits=q_bits,
                            small_bits=small_bits,
                            large_bits=large_bits,
                            factor_gap=factor_gap,
                            factor_log2_ratio=factor_log2_ratio,
                            n_bits=n_bits,
                            baseline=baseline,
                        )
                        processed_futures.add(future)

                    try:
                        for future in as_completed(futures):
                            collect(future)
                    except KeyboardInterrupt:
                        interrupted = True
                        print(json.dumps({
                            "event": "interrupt_received",
                            "message": (
                                "Cancelling queued jobs and saving every already-running "
                                "job that finishes; completed CSV rows are flushed."
                            ),
                            "case": case_id,
                        }), flush=True)
                        for future in futures:
                            future.cancel()
                        remaining = [
                            future for future in futures
                            if not future.cancelled()
                        ]
                        for future in as_completed(remaining):
                            try:
                                collect(future)
                            except Exception as exc:
                                print(json.dumps({
                                    "event": "worker_error_during_shutdown",
                                    "error": repr(exc),
                                }), flush=True)
                        break

                    if interrupted:
                        break
            except KeyboardInterrupt:
                interrupted = True
                print(json.dumps({
                    "event": "interrupt_received",
                    "message": "Stopping after the current safe CSV checkpoint.",
                }), flush=True)

    summarize_results(args.csv, args.summary_csv)
    print(json.dumps({
        "event": "finished",
        "interrupted_by_user": interrupted,
        "stopped_by_time_limit": stopped_by_time,
        "completed_grid_runs": len(completed),
        "expected_grid_runs": expected_runs,
        "expected_cases": expected_cases,
        "parameter_configurations": len(configs),
        "rho_baselines_cached": len(baseline_by_case),
        "workers": workers,
        "available_cpus": available_cpus,
        "input_mode": input_mode,
        "results_csv": str(args.csv),
        "baseline_csv": str(args.baseline_csv),
        "summary_csv": str(args.summary_csv),
        "resume_hint": (
            "Rerun the same command with --resume to continue."
            if interrupted or stopped_by_time
            else "All requested cases completed."
        ),
    }), flush=True)
    return 130 if interrupted else 0

if __name__ == "__main__":
    raise SystemExit(main())
