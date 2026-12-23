"""Compare factor-size-blind adaptive T35 schedules on balanced and unbalanced inputs.

The worker receives only N and an RNG seed. Hidden factors remain in the
parent harness and are used only to validate returned factors.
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
from pathlib import Path
from random import Random

from run_t35_benchmarks import make_semiprime
from t35_projective import (
    brent_pollard_rho,
    factor_iid_projective_adaptive,
    target_only_batch_size,
)


def run_worker(
    algorithm: str, n: int, seed: int, initial_batch: int,
    max_samples: int,
) -> dict[str, object]:
    started = time.perf_counter_ns()
    if algorithm == "brent_pollard_rho":
        answer = brent_pollard_rho(n, Random(seed))
        stats: dict[str, int] = {}
    else:
        stats = {}
        answer = factor_iid_projective_adaptive(
            n,
            Random(seed),
            initial_batch=initial_batch,
            max_samples=max_samples,
            backend="flint",
            stats=stats,
        )
    elapsed_ns = time.perf_counter_ns() - started
    return {
        "answer": answer,
        "seconds": elapsed_ns / 1e9,
        # Linux ru_maxrss includes FLINT/GMP native allocations.
        "process_peak_rss_kib": resource.getrusage(
            resource.RUSAGE_SELF
        ).ru_maxrss,
        "stats": stats,
    }


def invoke_worker(
    algorithm: str, n: int, seed: int, initial_batch: int,
    max_samples: int,
) -> dict[str, object]:
    command = [
        sys.executable, str(Path(__file__).resolve()), "--worker",
        "--algorithm", algorithm, "--n", str(n), "--seed", str(seed),
        "--initial-batch", str(initial_batch),
        "--max-samples", str(max_samples),
    ]
    completed = subprocess.run(
        command, check=False, capture_output=True, text=True
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"worker failed ({completed.returncode})\n"
            f"stdout={completed.stdout}\nstderr={completed.stderr}"
        )
    return json.loads(completed.stdout.strip().splitlines()[-1])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--scenarios",
        default="16x48,20x40,20x20,24x24",
        help="comma-separated prime-factor bit sizes",
    )
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--adaptive-sample-multiplier", type=int, default=8)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--worker", action="store_true",
                        help=argparse.SUPPRESS)
    parser.add_argument("--algorithm", choices=(
        "initial_16", "initial_32", "initial_64", "n_quarter",
        "brent_pollard_rho",
    ))
    parser.add_argument("--n", type=int)
    parser.add_argument("--worker-seed", type=int)
    parser.add_argument("--max-samples", type=int)
    parser.add_argument("--initial-batch", type=int)
    args = parser.parse_args()

    if args.worker:
        result = run_worker(
            args.algorithm, args.n, args.worker_seed,
            args.initial_batch, args.max_samples,
        )
        print(json.dumps(result, sort_keys=True))
        return

    if args.csv is None:
        parser.error("--csv is required outside worker mode")
    if args.trials < 1 or args.adaptive_sample_multiplier < 1:
        parser.error("--trials and adaptive-sample-multiplier must be positive")

    rows: list[dict[str, object]] = []
    for scenario_index, spec in enumerate(args.scenarios.split(",")):
        bits_p, bits_q = (int(part) for part in spec.split("x"))
        for trial in range(args.trials):
            case_seed = args.seed + scenario_index * 10000 + trial
            n, hidden_p, hidden_q = make_semiprime(
                bits_p, bits_q, Random(case_seed)
            )
            target = target_only_batch_size(n)
            max_samples = max(
                target, args.adaptive_sample_multiplier * target
            )
            algorithm_seed = case_seed + 503
            starts = {
                "initial_16": 16,
                "initial_32": 32,
                "initial_64": 64,
                "n_quarter": max(4, target // 4),
            }
            for algorithm, initial_batch in starts.items():
                result = invoke_worker(
                    algorithm, n, algorithm_seed, initial_batch, max_samples
                )
                answer = result["answer"]
                success = (
                    answer is not None and answer not in (1, n)
                    and n % answer == 0
                    and answer in (hidden_p, hidden_q)
                    and n // answer in (hidden_p, hidden_q)
                )
                row: dict[str, object] = {
                    "scenario": spec,
                    "trial": trial,
                    "seed": case_seed,
                    "N": n,
                    "algorithm": algorithm,
                    "initial_batch": initial_batch,
                    "max_samples": max_samples,
                    "success": int(success),
                    "seconds": result["seconds"],
                    "process_peak_rss_kib": result["process_peak_rss_kib"],
                    "python_version": platform.python_version(),
                    "platform": platform.platform(),
                }
                for key, value in result["stats"].items():
                    row[key] = value
                rows.append(row)

            rho = invoke_worker(
                "brent_pollard_rho", n, algorithm_seed + 1, 0, max_samples
            )
            answer = rho["answer"]
            success = (
                answer is not None and answer not in (1, n)
                and n % answer == 0
                and answer in (hidden_p, hidden_q)
                and n // answer in (hidden_p, hidden_q)
            )
            rows.append({
                "scenario": spec,
                "trial": trial,
                "seed": case_seed,
                "N": n,
                "algorithm": "brent_pollard_rho",
                "initial_batch": "",
                "max_samples": "",
                "success": int(success),
                "seconds": rho["seconds"],
                "process_peak_rss_kib": rho["process_peak_rss_kib"],
                "python_version": platform.python_version(),
                "platform": platform.platform(),
            })

    args.csv.parent.mkdir(parents=True, exist_ok=True)
    fields = sorted({key for row in rows for key in row})
    with args.csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    for algorithm in (
        "initial_16", "initial_32", "initial_64", "n_quarter",
        "brent_pollard_rho",
    ):
        group = [row for row in rows if row["algorithm"] == algorithm]
        times = sorted(float(row["seconds"]) for row in group)
        median = times[len(times) // 2]
        print(json.dumps({
            "algorithm": algorithm,
            "successes": sum(int(row["success"]) for row in group),
            "trials": len(group),
            "median_seconds": median,
        }, sort_keys=True))


if __name__ == "__main__":
    main()
