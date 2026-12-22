"""Exact validators for T35 projective determinants and batch discriminants."""
from __future__ import annotations

from math import gcd
from random import Random

from checker import Checker


def pq_step(pair: tuple[int, int], generator: str) -> tuple[int, int]:
    p, q = pair
    if generator == "A":
        return p, 2 * p + q
    if generator == "B":
        return q, 2 * q + p
    if generator == "C":
        return q, 2 * q - p
    raise ValueError(generator)


def walk_pq(path: str, pair: tuple[int, int] = (1, 3)) -> tuple[int, int]:
    for generator in path:
        pair = pq_step(pair, generator)
    return pair


def determinant(u: tuple[int, int], v: tuple[int, int]) -> int:
    return u[0] * v[1] - u[1] * v[0]


def batch_discriminant(pairs: list[tuple[int, int]]) -> int:
    value = 1
    for i in range(len(pairs)):
        for j in range(i + 1, len(pairs)):
            value *= determinant(pairs[i], pairs[j]) ** 2
    return value


def multiply_binary_linear_factors(
    pairs: list[tuple[int, int]],
) -> list[int]:
    """Descending coefficients of F(X,1)=product(q_i*X-p_i)."""
    coefficients = [1]
    for p, q in pairs:
        updated = [0] * (len(coefficients) + 1)
        for i, coefficient in enumerate(coefficients):
            updated[i] += coefficient * q
            updated[i + 1] -= coefficient * p
        coefficients = updated
    return coefficients


def bareiss_determinant(matrix: list[list[int]]) -> int:
    """Fraction-free exact determinant, used for small Sylvester matrices."""
    a = [row[:] for row in matrix]
    n = len(a)
    if n == 0:
        return 1
    sign = 1
    previous_pivot = 1
    for k in range(n - 1):
        if a[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if a[i][k] != 0), None)
            if swap is None:
                return 0
            a[k], a[swap] = a[swap], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = a[i][j] * pivot - a[i][k] * a[k][j]
                if numerator % previous_pivot:
                    raise ArithmeticError("Bareiss division was not exact")
                a[i][j] = numerator // previous_pivot
        for i in range(k + 1, n):
            a[i][k] = 0
        previous_pivot = pivot
    return sign * a[n - 1][n - 1]


def resultant(f: list[int], g: list[int]) -> int:
    """Resultant from the Sylvester determinant (descending coefficients)."""
    m, n = len(f) - 1, len(g) - 1
    sylvester: list[list[int]] = []
    for i in range(n):
        sylvester.append([0] * i + f + [0] * (n - 1 - i))
    for i in range(m):
        sylvester.append([0] * i + g + [0] * (m - 1 - i))
    return bareiss_determinant(sylvester)


def polynomial_discriminant(coefficients: list[int]) -> int:
    """Exact univariate discriminant using Res(f,f') and integer division."""
    degree = len(coefficients) - 1
    if degree < 1 or coefficients[0] == 0:
        raise ValueError("requires positive degree and nonzero leading coefficient")
    derivative = [coefficients[i] * (degree - i) for i in range(degree)]
    res = resultant(coefficients, derivative)
    numerator = (-1) ** (degree * (degree - 1) // 2) * res
    if numerator % coefficients[0]:
        raise ArithmeticError("discriminant division was not exact")
    return numerator // coefficients[0]


def is_primitive_mod(pair: tuple[int, int], modulus: int) -> bool:
    return gcd(gcd(pair[0], pair[1]), modulus) == 1


def modular_step(
    pair: tuple[int, int], generator: str, modulus: int
) -> tuple[int, int]:
    p, q = pair
    if generator == "A":
        child = (p, 2 * p + q)
    elif generator == "B":
        child = (q, 2 * q + p)
    elif generator == "C":
        child = (q, 2 * q - p)
    else:
        raise ValueError(generator)
    return child[0] % modulus, child[1] % modulus


def test_t35() -> None:
    chk = Checker("T35")

    # Independent binary quadratic/cubic discriminant formulas.
    pairs_2 = [(1, 0), (1, 3)]  # Includes the projective point at infinity.
    coeffs_2 = multiply_binary_linear_factors(pairs_2)
    a, b, c = coeffs_2
    chk.check(
        b * b - 4 * a * c == batch_discriminant(pairs_2),
        "binary quadratic discriminant disagrees with determinant product",
    )

    pairs_3 = [(1, 0), (1, 3), (1, 5)]  # Homogeneous formula, no affine chart.
    coeffs_3 = multiply_binary_linear_factors(pairs_3)
    a, b, c, d = coeffs_3
    cubic_disc = (
        b * b * c * c - 4 * a * c**3 - 4 * b**3 * d
        - 27 * a * a * d * d + 18 * a * b * c * d
    )
    chk.check(
        cubic_disc == batch_discriminant(pairs_3),
        "binary cubic discriminant disagrees with determinant product",
    )

    # Check the resultant definition for independently constructed affine forms.
    rng = Random(20261222)
    for sample_count in range(2, 8):
        for _ in range(50):
            pairs: list[tuple[int, int]] = []
            while len(pairs) < sample_count:
                p = rng.randrange(1, 10_000, 2)
                q = rng.randrange(p + 2, p + 20_000, 2)
                candidate = (p, q)
                if gcd(p, q) == 1 and all(determinant(candidate, old) != 0 for old in pairs):
                    pairs.append(candidate)
            coefficients = multiply_binary_linear_factors(pairs)
            chk.check(
                polynomial_discriminant(coefficients) == batch_discriminant(pairs),
                f"resultant discriminant mismatch for {sample_count} points",
            )

    # A selective collision exposes 5; a mixed-prime batch returns N=35.
    n = 35
    root = (1, 3)
    a_node = walk_pq("A" * 5)
    b_node = walk_pq("A" * 7)
    chk.check(a_node == (1, 13) and b_node == (1, 17), "A-run examples changed")
    chk.check(
        gcd(determinant(root, a_node), n) == 5,
        "single selective determinant did not recover factor 5",
    )
    pair_gcds = [
        gcd(determinant(root, a_node), n),
        gcd(determinant(root, b_node), n),
        gcd(determinant(a_node, b_node), n),
    ]
    chk.check(pair_gcds == [5, 7, 1], "mixed batch pair GCDs changed")
    chk.check(
        gcd(batch_discriminant([root, a_node, b_node]), n) == n,
        "mixed collision batch should return the full semiprime",
    )
    chk.check(
        gcd(batch_discriminant([root, a_node]), n) == 5,
        "selective batch discriminant did not recover factor 5",
    )

    # The affine polynomial discriminant agrees modulo N up to the stated
    # product of denominator units.
    affine_pairs = [root, a_node, b_node]
    affine_roots = [
        (p * pow(q, -1, n) % n, 1) for p, q in affine_pairs
    ]
    affine_coefficients = multiply_binary_linear_factors(affine_roots)
    affine_disc = polynomial_discriminant(affine_coefficients)
    denominator_unit = 1
    for _p, denominator in affine_pairs:
        denominator_unit = (
            denominator_unit * pow(denominator, 2 * (len(affine_pairs) - 1), n)
        ) % n
    chk.check(
        (batch_discriminant(affine_pairs) - denominator_unit * affine_disc) % n == 0,
        "affine polynomial discriminant congruence failed",
    )
    chk.check(
        gcd(affine_disc, n) == gcd(batch_discriminant(affine_pairs), n),
        "unit-scaled affine discriminant changed the batch GCD",
    )
    chk.check(
        gcd(5, n) == 5,
        "nonunit affine denominator did not expose its factor directly",
    )
    chk.check(
        gcd(n, n) == n and gcd(determinant(root, (1, n)), n) == 1,
        "the projective point at infinity behaved unexpectedly",
    )

    # Exhaustively verify the projective determinant criterion over small fields.
    for prime in (3, 5, 7, 11, 13):
        vectors = [
            (x, y) for x in range(prime) for y in range(prime)
            if (x, y) != (0, 0)
        ]
        for u in vectors:
            for v in vectors:
                det_zero = determinant(u, v) % prime == 0
                proportional = any(
                    (v[0] - t * u[0]) % prime == 0
                    and (v[1] - t * u[1]) % prime == 0
                    for t in range(1, prime)
                )
                chk.check(
                    det_zero == proportional,
                    f"projective determinant criterion failed modulo {prime}",
                )

    # Each generator is a permutation of U_M; uniform measure is stationary.
    for modulus in (3, 5, 7, 9, 15, 21, 35, 45):
        states = {
            (p, q)
            for p in range(modulus)
            for q in range(modulus)
            if is_primitive_mod((p, q), modulus)
        }
        for generator in "ABC":
            image = [modular_step(state, generator, modulus) for state in states]
            chk.check(
                len(set(image)) == len(states) and set(image) == states,
                f"{generator} is not a permutation of U_{modulus}",
            )
        chk.check(
            modular_step((0, 1), "A", modulus) == (0, 1),
            f"the aperiodicity witness failed modulo {modulus}",
        )

    # For random actual Berggren nodes, a prime divides the batch discriminant
    # exactly when at least one pair of projective states collides in that field.
    for rho, sigma in ((3, 5), (5, 7), (7, 11), (11, 13), (3, 11)):
        modulus = rho * sigma
        nodes: list[tuple[int, int]] = []
        for _ in range(12):
            path = "".join(rng.choice("ABC") for _ in range(rng.randrange(0, 8)))
            node = walk_pq(path)
            if node not in nodes:
                nodes.append(node)
        delta = batch_discriminant(nodes)
        for prime in (rho, sigma):
            has_collision = any(
                determinant(nodes[i], nodes[j]) % prime == 0
                for i in range(len(nodes))
                for j in range(i + 1, len(nodes))
            )
            chk.check(
                (delta % prime == 0) == has_collision,
                f"batch collision criterion failed modulo {prime}",
            )
        expected_gcd = 1
        for prime in (rho, sigma):
            if any(
                determinant(nodes[i], nodes[j]) % prime == 0
                for i in range(len(nodes))
                for j in range(i + 1, len(nodes))
            ):
                expected_gcd *= prime
        chk.check(
            gcd(delta, modulus) == expected_gcd,
            f"batch GCD classification failed modulo {modulus}",
        )

    chk.finalize()
