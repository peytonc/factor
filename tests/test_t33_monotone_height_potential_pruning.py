"""Validates T33's monotone height potential and depth-free modular pruning."""

from __future__ import annotations

from collections import deque

from checker import Checker


def pair_step(pair: tuple[int, int], generator: str, modulus: int | None = None):
    p, q = pair
    if generator == "A":
        out = (p, q + 2 * p)
    elif generator == "B":
        out = (q, p + 2 * q)
    elif generator == "C":
        out = (q, 2 * q - p)
    else:
        raise ValueError(generator)
    if modulus is None:
        return out
    return out[0] % modulus, out[1] % modulus


def height_potential(p: int, q: int) -> int:
    return min(p * p, q * (q - p))


def remaining_depth_bound(p: int, q: int, target: int) -> int:
    current = p * q
    if current > target:
        return -1
    return (target - current) // (2 * height_potential(p, q))


def exact_product_union(
    start: tuple[int, int], modulus: int, max_depth: int
) -> set[int]:
    layer = {start}
    products = {p * q % modulus for p, q in layer}
    for _ in range(max_depth):
        next_layer = set()
        for state in layer:
            for generator in "ABC":
                next_layer.add(pair_step(state, generator, modulus))
        layer = next_layer
        products.update(p * q % modulus for p, q in layer)
    return products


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
            raise AssertionError(f"modular graph disconnected modulo {modulus}")
        diameter = max(diameter, max(distances.values()))
    return diameter


def tree_prefixes(depth: int):
    layers = [[((1, 3), "")]]
    for _ in range(depth):
        next_layer = []
        for pair, word in layers[-1]:
            for generator in "ABC":
                next_layer.append((pair_step(pair, generator), word + generator))
        layers.append(next_layer)
    return layers


def classify_prefix(
    pair: tuple[int, int], target: int, modulus: int, horizon: int
) -> str:
    p, q = pair
    r_max = remaining_depth_bound(p, q, target)
    if r_max < 0:
        return "height"
    if r_max >= horizon:
        return "horizon"
    target_residue = target % modulus
    possible = target_residue in exact_product_union(
        (p % modulus, q % modulus), modulus, r_max
    )
    return "pass" if possible else "modular"


def test_t33() -> None:
    chk = Checker("T33")

    # Exhaustively verify monotonicity of H and the one-step lower bound
    # across primitive odd factor pairs in a finite region.
    checked = 0
    for p in range(1, 152, 2):
        for q in range(p + 2, 502, 2):
            from math import gcd
            if gcd(p, q) != 1:
                continue
            h = height_potential(p, q)
            a = p * q
            checked += 1
            for generator in "ABC":
                child = pair_step((p, q), generator)
                child_h = height_potential(*child)
                increment = child[0] * child[1] - a
                chk.check(
                    child_h >= h,
                    f"height potential decreased under {generator} at {(p, q)}",
                )
                chk.check(
                    increment >= 2 * h,
                    f"odd-leg increment below 2H under {generator} at {(p, q)}",
                )
    chk.check(checked > 1000, "height-potential test covered too few pairs")

    # Check the multi-step lower bound on deterministic paths from several starts.
    starts = ((1, 3), (3, 5), (5, 7), (11, 17), (101, 103))
    words = ("", "A", "C", "ACB", "CCCCC", "BACACB")
    for start in starts:
        for word in words:
            pair = start
            for generator in word:
                pair = pair_step(pair, generator)
            lower = start[0] * start[1] + 2 * len(word) * height_potential(*start)
            chk.check(
                pair[0] * pair[1] >= lower,
                f"multi-step height bound failed from {start} along {word}",
            )

    # T33 example: N=143, target path C^5, modulus 35.
    target = 143
    modulus = 35
    vertices = pair_orbit(modulus)
    diameter = directed_diameter(modulus, vertices)
    horizon = 2 * diameter
    chk.check(diameter == 10 and horizon == 20,
              "mod-35 example saturation horizon changed")

    expected = {
        2: {"height": 0, "modular": 5, "horizon": 1, "pass": 3},
        3: {"height": 15, "modular": 8, "horizon": 1, "pass": 3},
        4: {"height": 76, "modular": 2, "horizon": 1, "pass": 2},
    }
    layers = tree_prefixes(4)
    for depth, counts_expected in expected.items():
        counts = {"height": 0, "modular": 0, "horizon": 0, "pass": 0}
        for pair, _word in layers[depth]:
            counts[classify_prefix(pair, target, modulus, horizon)] += 1
        chk.check(
            counts == counts_expected,
            f"depth-free pruning counts changed at depth {depth}: {counts}",
        )

        # The actual C^5 target prefix must never be discarded.
        actual = (1, 3)
        for _ in range(depth):
            actual = pair_step(actual, "C")
        chk.check(
            classify_prefix(actual, target, modulus, horizon) == "pass",
            f"actual C^5 prefix was rejected at depth {depth}",
        )

    chk.finalize()
