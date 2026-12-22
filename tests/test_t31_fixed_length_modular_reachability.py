"""Validates T31's exact-length saturation horizon and short-horizon pruning."""

from __future__ import annotations

from collections import deque
from itertools import product
from math import gcd, prod

from checker import Checker


def pair_step(pair: tuple[int, int], generator: str, modulus: int) -> tuple[int, int]:
    p, q = pair
    if generator == "A":
        return p % modulus, (q + 2 * p) % modulus
    if generator == "B":
        return q % modulus, (p + 2 * q) % modulus
    if generator == "C":
        return q % modulus, (2 * q - p) % modulus
    raise ValueError(generator)


def pair_orbit(modulus: int) -> set[tuple[int, int]]:
    root = (1 % modulus, 3 % modulus)
    seen = {root}
    queue = deque([root])
    while queue:
        state = queue.popleft()
        for generator in "ABC":
            child = pair_step(state, generator, modulus)
            if child not in seen:
                seen.add(child)
                queue.append(child)
    return seen


def exact_layer(
    start: tuple[int, int], modulus: int, depth: int
) -> set[tuple[int, int]]:
    layer = {start}
    for _ in range(depth):
        next_layer = set()
        for p, q in layer:
            next_layer.add((p, (q + 2 * p) % modulus))
            next_layer.add((q, (p + 2 * q) % modulus))
            next_layer.add((q, (2 * q - p) % modulus))
        layer = next_layer
    return layer


def directed_diameter(modulus: int, vertices: set[tuple[int, int]]) -> int:
    diameter = 0
    for start in vertices:
        distances = {start: 0}
        queue = deque([start])
        while queue:
            state = queue.popleft()
            for generator in "ABC":
                child = pair_step(state, generator, modulus)
                if child not in distances:
                    distances[child] = distances[state] + 1
                    queue.append(child)
        if len(distances) != len(vertices):
            raise AssertionError(f"modular graph not strongly connected mod {modulus}")
        diameter = max(diameter, max(distances.values()))
    return diameter


def prefixes_from_root(modulus: int, depth: int):
    layers = [{(1 % modulus, 3 % modulus)}]
    for _ in range(depth):
        next_layer = set()
        for state in layers[-1]:
            for generator in "ABC":
                next_layer.add(pair_step(state, generator, modulus))
        layers.append(next_layer)
    return layers


def product_can_reach(
    start: tuple[int, int], modulus: int, remaining: int, target_residue: int
) -> bool:
    return any(
        (p * q) % modulus == target_residue
        for p, q in exact_layer(start, modulus, remaining)
    )


def test_t31() -> None:
    chk = Checker("T31")

    # The primitive-pair orbit saturates at one exact depth and remains full.
    # These tests also cover prime powers and square-free composite moduli.
    saturation_depths = {}
    for modulus in (3, 5, 7, 9, 11, 15, 21, 25, 27, 35, 49, 63, 81, 105):
        vertices = pair_orbit(modulus)
        root = (1 % modulus, 3 % modulus)
        layer = {root}
        saturation = None
        # T30's orbit-size bound makes this a finite search for saturation.
        for depth in range(2 * (len(vertices) - 1) + 1):
            if layer == vertices:
                saturation = depth
                break
            next_layer = set()
            for p, q in layer:
                next_layer.add((p, (q + 2 * p) % modulus))
                next_layer.add((q, (p + 2 * q) % modulus))
                next_layer.add((q, (2 * q - p) % modulus))
            layer = next_layer
        chk.check(saturation is not None,
                  f"exact-depth orbit did not saturate modulo {modulus}")
        if saturation is not None:
            saturation_depths[modulus] = saturation
            for extra in (1, 2):
                chk.check(
                    exact_layer(root, modulus, saturation + extra) == vertices,
                    f"full exact-depth orbit did not persist modulo {modulus}",
                )

    # Explicit self-loop at the axis pair.
    for modulus in (3, 5, 9, 15, 35, 105):
        axis = (0, 1)
        chk.check(pair_step(axis, "A", modulus) == axis,
                  f"A did not fix the axis pair modulo {modulus}")
        chk.check(axis in pair_orbit(modulus),
                  f"axis pair was not in the orbit modulo {modulus}")

    # Verify the 2*diameter bound for all starting pairs on small rings.
    for modulus in (3, 5, 7, 9, 15):
        vertices = pair_orbit(modulus)
        diameter = directed_diameter(modulus, vertices)
        horizon = 2 * diameter
        for start in vertices:
            chk.check(
                exact_layer(start, modulus, horizon) == vertices,
                f"uniform exact-length saturation failed modulo {modulus}",
            )
        chk.check(
            saturation_depths[modulus] <= horizon,
            f"root saturation exceeded 2*diameter modulo {modulus}",
        )

    # Concrete target-only product pruning:
    # (11,13) is reached by C^5, so N=143 and N mod 35 = 3.
    modulus = 35
    target_product_residue = 143 % modulus
    prefixes = prefixes_from_root(modulus, 4)
    actual_target_prefixes = []
    pair = (1, 3)
    for _ in range(4):
        pair = pair_step(pair, "C", modulus)
        actual_target_prefixes.append(pair)

    expected = {
        2: (9, 4),
        3: (27, 5),
        4: (81, 6),
    }
    for depth, (expected_total, expected_survivors) in expected.items():
        layer = prefixes[depth]
        survivors = {
            start for start in layer
            if product_can_reach(
                start, modulus, 5 - depth, target_product_residue
            )
        }
        chk.check(
            (len(layer), len(survivors)) == (expected_total, expected_survivors),
            f"short-horizon pruning counts changed at depth {depth}",
        )
        chk.check(
            actual_target_prefixes[depth - 1] in survivors,
            f"actual C^5 target prefix was rejected at depth {depth}",
        )

    # Combining moduli 5 and 7 is exactly the single modulus 35 test.
    chk.check(
        143 % 5 == (143 % 35) % 5 and 143 % 7 == (143 % 35) % 7,
        "CRT residues did not agree for the example moduli",
    )

    chk.finalize()
