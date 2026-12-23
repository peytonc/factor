"""Public parameterized API for the T35 factorization experiments.

The factoring entry point receives only N and an immutable parameter object.
Benchmarking, semiprime generation, and hidden-factor verification live in
separate modules.
"""
from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Optional

try:
    from .t35_projective import (
        factor_berggren_adaptive,
        factor_iid_affine_adaptive,
        factor_iid_projective_adaptive,
        target_only_batch_size,
    )
except ImportError:  # direct execution from the benchmarks directory
    from t35_projective import (
        factor_berggren_adaptive,
        factor_iid_affine_adaptive,
        factor_iid_projective_adaptive,
        target_only_batch_size,
    )


@dataclass(frozen=True)
class T35Parameters:
    """Search controls for one T35 factoring attempt.

    sampler:
        iid_projective, iid_affine, berggren_root, or berggren_stationary.
    initial_batch:
        First checkpoint size. The default is the empirically selected 64.
    batch_growth:
        Multiplicative checkpoint growth. Values just above 1 give finer
        search resolution; larger values use fewer checkpoints.
    max_sample_multiplier:
        When max_samples is None, cap observations at this multiple of the
        N-only target_only_batch_size(N).
    max_samples:
        Optional absolute observation cap; overrides the multiplier.
    backend:
        python is the standard-library reference. flint uses python-flint.
    seed:
        Reproducibility seed; None requests a nondeterministic RNG seed.
    """

    sampler: str = "iid_projective"
    initial_batch: int = 64
    batch_growth: float = 2.0
    max_sample_multiplier: int = 8
    max_samples: Optional[int] = None
    backend: str = "flint"
    seed: Optional[int] = None

    def __post_init__(self) -> None:
        valid_samplers = {
            "iid_projective",
            "iid_affine",
            "berggren_root",
            "berggren_stationary",
        }
        if self.sampler not in valid_samplers:
            raise ValueError(
                "sampler must be one of "
                + ", ".join(sorted(valid_samplers))
            )
        if self.initial_batch < 2:
            raise ValueError("initial_batch must be at least 2")
        if (
            not isinstance(self.batch_growth, (int, float))
            or self.batch_growth <= 1
        ):
            raise ValueError("batch_growth must be greater than 1")
        if self.max_sample_multiplier < 1:
            raise ValueError("max_sample_multiplier must be positive")
        if self.max_samples is not None and self.max_samples < 1:
            raise ValueError("max_samples must be positive when supplied")
        if self.backend not in ("python", "flint"):
            raise ValueError("backend must be 'python' or 'flint'")

    def resolved_max_samples(self, n: int) -> int:
        if self.max_samples is not None:
            return self.max_samples
        target = target_only_batch_size(n)
        return max(target, self.max_sample_multiplier * target)


def factorize_t35(
    n: int,
    parameters: Optional[T35Parameters] = None,
    stats: Optional[dict[str, int]] = None,
) -> Optional[int]:
    """Attempt to factor odd composite N using only N and T35 parameters.

    The returned integer is a proper divisor when found, otherwise None.
    Hidden prime factors, benchmark scenarios, and benchmark metadata are
    never accepted by this function. Pass an optional stats dictionary to
    collect operation counters and path diagnostics.
    """
    if parameters is None:
        parameters = T35Parameters()
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")

    rng = Random(parameters.seed)
    max_samples = parameters.resolved_max_samples(n)
    common = {
        "initial_batch": parameters.initial_batch,
        "max_samples": max_samples,
        "batch_growth": parameters.batch_growth,
        "backend": parameters.backend,
    }
    if stats is not None:
        stats.update({f"parameter_{key}": int(value) if isinstance(value, bool) else value
                      for key, value in common.items()})

    if parameters.sampler == "iid_projective":
        return factor_iid_projective_adaptive(
            n,
            rng,
            initial_batch=parameters.initial_batch,
            max_samples=max_samples,
            backend=parameters.backend,
            stats=stats,
            batch_growth=parameters.batch_growth,
        )
    if parameters.sampler == "iid_affine":
        return factor_iid_affine_adaptive(
            n,
            rng,
            initial_batch=parameters.initial_batch,
            max_samples=max_samples,
            backend=parameters.backend,
            stats=stats,
            batch_growth=parameters.batch_growth,
        )
    if parameters.sampler in ("berggren_root", "berggren_stationary"):
        return factor_berggren_adaptive(
            n,
            rng,
            initial_batch=parameters.initial_batch,
            max_samples=max_samples,
            stationary_start=(
                parameters.sampler == "berggren_stationary"
            ),
            stats=stats,
            backend=parameters.backend,
            batch_growth=parameters.batch_growth,
        )
    raise AssertionError("T35Parameters validated an unknown sampler")
