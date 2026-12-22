"""Checks T30's complete odd-modulus orbit and modular-pruning obstruction."""

from __future__ import annotations

from collections import Counter, deque
from itertools import product
from math import gcd, prod

from checker import Checker
from core import GENS, V_ROOT, orbit


def prime_power_factors(value: int) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            exponent = 0
            while value % divisor == 0:
                value //= divisor
                exponent += 1
            out.append((divisor, exponent))
        divisor += 1
    if value > 1:
        out.append((value, 1))
    return out


def primitive_pair(p: int, q: int, modulus: int) -> bool:
    return gcd(gcd(p, q), modulus) == 1


def phi_state(p: int, q: int, modulus: int) -> tuple[int, int, int]:
    return (p * p % modulus, q * q % modulus, p * q % modulus)


def pair_step(
    pair: tuple[int, int], generator: str, modulus: int
) -> tuple[int, int]:
    p, q = pair
    if generator == "A":
        return p % modulus, (q + 2 * p) % modulus
    if generator == "B":
        return q % modulus, (p + 2 * q) % modulus
    if generator == "C":
        return q % modulus, (2 * q - p) % modulus
    raise ValueError(f"unknown generator: {generator}")


def pair_orbit(modulus: int) -> set[tuple[int, int]]:
    start = (1 % modulus, 3 % modulus)
    seen = {start}
    queue = deque([start])
    while queue:
        pair = queue.popleft()
        for generator in ("A", "B", "C"):
            child = pair_step(pair, generator, modulus)
            if child not in seen:
                seen.add(child)
                queue.append(child)
    return seen


def expected_pair_count(modulus: int) -> int:
    return prod(
        prime ** (2 * exponent) - prime ** (2 * exponent - 2)
        for prime, exponent in prime_power_factors(modulus)
    )


def expected_state_count(modulus: int) -> int:
    factors = prime_power_factors(modulus)
    return expected_pair_count(modulus) // (2 ** len(factors))


def totient(modulus: int) -> int:
    result = modulus
    for prime, _ in prime_power_factors(modulus):
        result = result // prime * (prime - 1)
    return result


def state_step(
    state: tuple[int, int, int], generator: str, modulus: int
) -> tuple[int, int, int]:
    matrix = GENS[generator]
    return tuple(
        sum(matrix[i][j] * state[j] for j in range(3)) % modulus
        for i in range(3)
    )


def state_from_path(path: str, modulus: int) -> tuple[int, int, int]:
    state = tuple(value % modulus for value in V_ROOT)
    for generator in path:
        state = state_step(state, generator, modulus)
    return state


def state_closure(
    start: tuple[int, int, int], modulus: int
) -> set[tuple[int, int, int]]:
    start = tuple(value % modulus for value in start)
    seen = {start}
    queue = deque([start])
    while queue:
        state = queue.popleft()
        for generator in ("A", "B", "C"):
            child = state_step(state, generator, modulus)
            if child not in seen:
                seen.add(child)
                queue.append(child)
    return seen


def test_t30() -> None:
    chk = Checker("T30")

    # Compare the factor-pair orbit with every primitive residue pair.
    # The largest exhaustive pair ring here has fewer than 100,000 pairs.
    pair_moduli = (
        3, 5, 7, 9, 15, 21, 25, 27, 35, 45,
        49, 63, 75, 81, 105, 125, 135, 175, 225, 315,
    )
    for modulus in pair_moduli:
        reached = pair_orbit(modulus)
        expected = {
            (p, q)
            for p in range(modulus)
            for q in range(modulus)
            if primitive_pair(p, q, modulus)
        }
        chk.check(
            reached == expected,
            f"pair orbit is not the complete primitive-pair set modulo {modulus}",
        )

        projected = {
            phi_state(p, q, modulus)
            for p, q in reached
        }
        actual = orbit(modulus)
        chk.check(
            projected == actual,
            f"pair-to-state image disagrees with the 3D orbit modulo {modulus}",
        )

        fibers = Counter(
            phi_state(p, q, modulus)
            for p, q in reached
        )
        expected_fiber = 2 ** len(prime_power_factors(modulus))
        chk.check(
            len(fibers) == expected_state_count(modulus),
            f"wrong state cardinality modulo {modulus}",
        )
        chk.check(
            set(fibers.values()) == {expected_fiber},
            f"wrong or nonuniform state fibers modulo {modulus}",
        )

    # Check the cardinality and unit-product fiber formulas, including a
    # larger composite modulus where explicit pair enumeration is avoided.
    for modulus in (3, 9, 15, 25, 27, 35, 45, 49, 63, 75, 81,
                    105, 125, 135, 175, 225, 315, 945):
        states = orbit(modulus)
        chk.check(
            len(states) == expected_state_count(modulus),
            f"wrong complete-orbit cardinality modulo {modulus}",
        )
        counts = Counter(state[2] % modulus for state in states)
        expected_unit_fiber = totient(modulus) // (
            2 ** len(prime_power_factors(modulus))
        )
        for residue in range(modulus):
            if gcd(residue, modulus) == 1:
                chk.check(
                    counts[residue] == expected_unit_fiber,
                    f"wrong unit-product fiber for {residue} modulo {modulus}",
                )

    # Verify that CRT gives the full Cartesian product, not just a subset.
    for modulus, components in (
        (105, (3, 5, 7)),
        (315, (9, 5, 7)),
        (945, (27, 5, 7)),
    ):
        global_orbit = orbit(modulus)
        projected = {
            tuple(
                tuple(coordinate % component for coordinate in state)
                for component in components
            )
            for state in global_orbit
        }
        local_orbits = [tuple(orbit(component)) for component in components]
        full_product = set(product(*local_orbits))
        chk.check(
            projected == full_product,
            f"CRT image is not the full local-orbit product for modulus {modulus}",
        )

    # Verify uniform prime-power fibers over the corresponding prime orbit.
    for prime_power, prime, exponent in (
        (9, 3, 2), (25, 5, 2), (27, 3, 3), (49, 7, 2), (121, 11, 2)
    ):
        local = orbit(prime_power)
        projected = Counter(
            tuple(coordinate % prime for coordinate in state)
            for state in local
        )
        chk.check(
            set(projected) == orbit(prime),
            f"prime-power projection is not onto modulo {prime_power}",
        )
        chk.check(
            set(projected.values()) == {prime ** (2 * (exponent - 1))},
            f"prime-power fibers are not uniform modulo {prime_power}",
        )

    # T30(d): from a valid prefix, every target node in the same modular
    # orbit is reachable by some forward continuation. Include even moduli;
    # the odd-modulus characterization alone would not cover these cases.
    for modulus in (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 21, 35, 60, 105):
        prefix = state_from_path("BCAC", modulus)
        target = state_from_path("CABBC", modulus)
        root_orbit = orbit(modulus)
        chk.check(prefix in root_orbit and target in root_orbit,
                  f"test nodes are not in the root orbit modulo {modulus}")
        from_prefix = state_closure(prefix, modulus)
        chk.check(
            from_prefix == root_orbit and target in from_prefix,
            f"unrestricted modular continuation failed modulo {modulus}",
        )

    # A finite collection of different moduli is equivalent to one test
    # modulo their least common multiple.
    moduli = (4, 9, 5)
    common_modulus = 1
    for modulus in moduli:
        common_modulus = common_modulus * modulus // gcd(common_modulus, modulus)
    prefix = state_from_path("BCAC", common_modulus)
    target = state_from_path("CABBC", common_modulus)
    chk.check(
        target in state_closure(prefix, common_modulus),
        "finite collection of modular constraints was not simultaneously reachable",
    )

    chk.finalize()
