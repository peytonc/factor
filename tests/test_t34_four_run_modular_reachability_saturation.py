"""Validates T34's four-run modular reachability construction."""

from __future__ import annotations

from math import gcd
from random import Random

from checker import Checker


def prime_power_components(modulus: int) -> list[int]:
    """Return the pairwise-coprime prime-power factors of an odd modulus."""
    if modulus < 3 or modulus % 2 == 0:
        raise ValueError("T34 requires an odd modulus >= 3")
    components: list[int] = []
    remaining = modulus
    divisor = 3
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            power = 1
            while remaining % divisor == 0:
                power *= divisor
                remaining //= divisor
            components.append(power)
        divisor += 2
    if remaining > 1:
        components.append(remaining)
    return components


def a_period(modulus: int, p: int) -> int:
    return modulus // gcd(modulus, 2 * p)


def c_period(modulus: int, difference: int) -> int:
    return modulus // gcd(modulus, difference)


def crt_pairwise(congruences: list[tuple[int, int]]) -> tuple[int, int]:
    """Combine pairwise-coprime congruences; modulus-one constraints are inert."""
    residue, combined_modulus = 0, 1
    for local_residue, local_modulus in congruences:
        if local_modulus == 1:
            continue
        if gcd(combined_modulus, local_modulus) != 1:
            raise ValueError("local run periods must be pairwise coprime")
        step = (
            (local_residue - residue)
            * pow(combined_modulus, -1, local_modulus)
        ) % local_modulus
        residue = (residue + combined_modulus * step) % (
            combined_modulus * local_modulus
        )
        combined_modulus *= local_modulus
    return residue, combined_modulus


def positive_crt_exponent(congruences: list[tuple[int, int]]) -> int:
    residue, period = crt_pairwise(congruences)
    return residue if residue > 0 else period


def four_run_exponents(
    source: tuple[int, int], target: tuple[int, int], modulus: int
) -> tuple[int, int, int, int]:
    """Find positive exponents for C^x A^y C^z A^w from source to target."""
    components = prime_power_components(modulus)
    p0, q0 = source
    r0, s0 = target
    slots: list[list[tuple[int, int]]] = [[], [], [], []]

    for component in components:
        p = p0 % component
        difference = (q0 - p0) % component
        r = r0 % component
        target_difference = (s0 - r0) % component

        if gcd(target_difference, component) == 1:
            # Target difference is a unit: use C^x A^y C^z, then pad by A.
            x = 0 if gcd(p, component) == 1 else 1
            p_after_c = (p + x * difference) % component
            y = (
                (target_difference - difference)
                * pow((2 * p_after_c) % component, -1, component)
            ) % component
            z = (
                (r - p_after_c)
                * pow(target_difference, -1, component)
            ) % component
            residues = (x, y, z, 0)
            periods = (
                c_period(component, difference),
                a_period(component, p_after_c),
                c_period(component, target_difference),
                a_period(component, r),
            )
        else:
            # Target first coordinate is a unit: pad by C, then use A^x C^y A^z.
            x = 0 if gcd(difference, component) == 1 else 1
            difference_after_a = (difference + 2 * x * p) % component
            y = (
                (r - p)
                * pow(difference_after_a, -1, component)
            ) % component
            z = (
                (target_difference - difference_after_a)
                * pow((2 * r) % component, -1, component)
            ) % component
            residues = (0, x, y, z)
            periods = (
                c_period(component, difference),
                a_period(component, p),
                c_period(component, difference_after_a),
                a_period(component, r),
            )

        for slot, residue, period in zip(slots, residues, periods):
            slot.append((residue % period, period))

    return tuple(positive_crt_exponent(slot) for slot in slots)


def apply_run(
    pair: tuple[int, int], generator: str, exponent: int, modulus: int
) -> tuple[int, int]:
    p, q = pair
    if generator == "A":
        return p % modulus, (q + 2 * exponent * p) % modulus
    if generator == "C":
        difference = q - p
        return (
            (p + exponent * difference) % modulus,
            (q + exponent * difference) % modulus,
        )
    raise ValueError(f"unsupported generator {generator}")


def apply_four_runs(
    source: tuple[int, int], exponents: tuple[int, int, int, int], modulus: int
) -> tuple[int, int]:
    state = (source[0] % modulus, source[1] % modulus)
    for generator, exponent in zip("CACA", exponents):
        state = apply_run(state, generator, exponent, modulus)
    return state


def append_identity_runs(
    pair: tuple[int, int], modulus: int, additional_runs: int
) -> tuple[int, int]:
    """Append alternating positive C/A periods without changing the residue."""
    state = (pair[0] % modulus, pair[1] % modulus)
    for index in range(additional_runs):
        if index % 2 == 0:
            exponent = c_period(modulus, state[1] - state[0])
            state = apply_run(state, "C", exponent, modulus)
        else:
            exponent = a_period(modulus, state[0])
            state = apply_run(state, "A", exponent, modulus)
    return state


def is_primitive_pair(pair: tuple[int, int], modulus: int) -> bool:
    return gcd(gcd(pair[0], pair[1]), modulus) == 1


def test_t34() -> None:
    chk = Checker("T34")

    # Exhaust all source/target primitive pairs on small odd moduli.
    for modulus in (3, 5, 7, 9, 15, 21, 35):
        primitive_pairs = [
            (p, q)
            for p in range(modulus)
            for q in range(modulus)
            if is_primitive_pair((p, q), modulus)
        ]
        for source in primitive_pairs:
            for target in primitive_pairs:
                exponents = four_run_exponents(source, target, modulus)
                result = apply_four_runs(source, exponents, modulus)
                chk.check(
                    all(exponent > 0 for exponent in exponents),
                    f"nonpositive run exponent modulo {modulus}",
                )
                chk.check(
                    result == target,
                    f"four-run construction failed modulo {modulus}: "
                    f"{source} -> {target} via {exponents}, got {result}",
                )

    # Larger composite moduli, including several prime-power components.
    # The seed makes every test case reproducible.
    rng = Random(20261222)
    for modulus in (45, 63, 105, 315, 945, 10403, 15015):
        for _ in range(1000):
            source = (rng.randrange(modulus), rng.randrange(modulus))
            target = (rng.randrange(modulus), rng.randrange(modulus))
            if not is_primitive_pair(source, modulus):
                continue
            if not is_primitive_pair(target, modulus):
                continue

            exponents = four_run_exponents(source, target, modulus)
            result = apply_four_runs(source, exponents, modulus)
            chk.check(
                all(exponent > 0 for exponent in exponents),
                f"nonpositive run exponent modulo {modulus}",
            )
            chk.check(
                result == target,
                f"random four-run construction failed modulo {modulus}: "
                f"{source} -> {target}",
            )

            # Exact run counts 5 through 8 are obtained by identity-run padding.
            for extra in range(1, 5):
                padded = append_identity_runs(target, modulus, extra)
                chk.check(
                    padded == (target[0] % modulus, target[1] % modulus),
                    f"identity padding failed for {extra + 4} runs modulo {modulus}",
                )

    chk.finalize()
