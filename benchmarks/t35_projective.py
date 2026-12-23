"""Exact T35 projective-collision algorithms (standard library only).

All search routines receive N and an RNG only. The outer benchmark harness
may retain known factors to verify outputs, but never passes them to a search.
Polynomial coefficients are ascending and arithmetic is in Z/NZ.
"""
from __future__ import annotations

from math import gcd, isqrt
from random import Random
from typing import Optional, Sequence


def _trim(a: Sequence[int]) -> list[int]:
    out = list(a)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out or [0]


def poly_mul(a: Sequence[int], b: Sequence[int], n: int) -> list[int]:
    """Exact schoolbook polynomial product in Z/NZ."""
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % n
    return _trim(out)


def rem_monic(a: Sequence[int], b: Sequence[int], n: int) -> list[int]:
    """Remainder by a monic polynomial; no nonunit inversion is needed."""
    divisor = _trim([x % n for x in b])
    if divisor[-1] != 1:
        raise ValueError("divisor must be monic")
    out = _trim([x % n for x in a])
    while len(out) >= len(divisor) and out != [0]:
        shift = len(out) - len(divisor)
        lead = out[-1]
        for j, value in enumerate(divisor):
            out[shift + j] = (out[shift + j] - lead * value) % n
        out = _trim(out)
    return out


def product_tree(roots: Sequence[int], n: int) -> list[list[list[int]]]:
    """Balanced product tree for factors (T-root), represented low-first."""
    if not roots:
        raise ValueError("at least one root is required")
    levels = [[ [(-x) % n, 1] for x in roots ]]
    while len(levels[-1]) > 1:
        old = levels[-1]
        nxt = []
        for i in range(0, len(old), 2):
            nxt.append(old[i] if i + 1 == len(old)
                       else poly_mul(old[i], old[i + 1], n))
        levels.append(nxt)
    return levels


def multipoint_eval(poly: Sequence[int], levels: list[list[list[int]]],
                    n: int) -> list[int]:
    """Evaluate at all roots using the product/remainder tree."""
    values = [0] * len(levels[0])

    def descend(rem: list[int], level: int, index: int) -> None:
        if level == 0:
            values[index] = rem[0] % n if rem else 0
            return
        children = levels[level - 1]
        left = 2 * index
        descend(rem_monic(rem, children[left], n), level - 1, left)
        right = left + 1
        if right < len(children):
            descend(rem_monic(rem, children[right], n), level - 1, right)

    root_poly = levels[-1][0]
    initial = _trim([x % n for x in poly])
    descend(initial if len(initial) < len(root_poly)
            else rem_monic(initial, root_poly, n), len(levels) - 1, 0)
    return values


def discriminant_mod(roots: Sequence[int], n: int) -> tuple[int, list[int]]:
    """Monic-root discriminant modulo n, after removing duplicate residues."""
    xs = sorted({int(x) % n for x in roots})
    if len(xs) < 2:
        return 1, xs
    levels = product_tree(xs, n)
    p = levels[-1][0]
    derivative = [(i * p[i]) % n for i in range(1, len(p))]
    values = multipoint_eval(derivative, levels, n)
    product = 1
    for value in values:
        product = product * value % n
    if (len(xs) * (len(xs) - 1) // 2) & 1:
        product = -product
    return product % n, xs


def cross_resultant_mod(left: Sequence[int], right: Sequence[int],
                        n: int) -> int:
    """Product of (right_root-left_root) over all cross pairs, modulo n."""
    if not left or not right:
        return 1
    tree = product_tree(right, n)
    q = tree[-1][0]
    vals = multipoint_eval(q, product_tree(left, n), n)
    result = 1
    for value in vals:
        result = result * value % n
    return result


def _resolve_cross(left: list[int], right: list[int], n: int) -> Optional[int]:
    if not left or not right:
        return None
    g = gcd(cross_resultant_mod(left, right, n), n)
    if 1 < g < n:
        return g
    if g == 1:
        return None
    if len(left) == len(right) == 1:
        raise ArithmeticError("distinct residues collided modulo both factors")
    if len(left) >= len(right) and len(left) > 1:
        mid = len(left) // 2
        return (_resolve_cross(left[:mid], right, n)
                or _resolve_cross(left[mid:], right, n))
    mid = len(right) // 2
    return (_resolve_cross(left, right[:mid], n)
            or _resolve_cross(left, right[mid:], n))


def _resolve_block(roots: list[int], n: int) -> Optional[int]:
    if len(roots) < 2:
        return None
    delta, xs = discriminant_mod(roots, n)
    g = gcd(delta, n)
    if 1 < g < n:
        return g
    if g == 1:
        return None
    mid = len(xs) // 2
    left, right = xs[:mid], xs[mid:]
    return (_resolve_block(left, n)
            or _resolve_block(right, n)
            or _resolve_cross(left, right, n))


def factor_from_batch(roots: Sequence[int], n: int) -> Optional[int]:
    """Return a proper factor exposed by an affine projective batch.

    If gcd(discriminant,N)=N, recursively inspect within-block
    discriminants and cross-resultants. Duplicate residues modulo N are
    removed because they collide in both prime components and add no split.
    """
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    xs = sorted({int(x) % n for x in roots})
    if len(xs) < 2:
        return None
    return _resolve_block(xs, n)


def ceil_fourth_root(n: int) -> int:
    r = isqrt(isqrt(n))
    return r if r ** 4 == n else r + 1


def target_only_batch_size(n: int, multiplier: int = 2) -> int:
    """A deliberately simple N-only sample budget, not an optimal claim."""
    if n < 9 or n % 2 == 0:
        raise ValueError("expected an odd composite N >= 9")
    return max(2, multiplier * ceil_fourth_root(n))


def factor_iid_projective(n: int, rng: Random,
                          multiplier: int = 2) -> Optional[int]:
    count = target_only_batch_size(n, multiplier)
    roots = [rng.randrange(n) for _ in range(count)]
    return factor_from_batch(roots, n)


def factor_berggren_walk(n: int, rng: Random,
                         multiplier: int = 2) -> Optional[int]:
    count = target_only_batch_size(n, multiplier)
    p, q = 1 % n, 3 % n
    roots: list[int] = []
    for _ in range(count):
        g = gcd(q, n)
        if 1 < g < n:
            return g
        if g == 1:
            roots.append(p * pow(q, -1, n) % n)
        choice = rng.randrange(3)
        if choice == 0:
            p, q = p, (2 * p + q) % n
        elif choice == 1:
            p, q = q, (p + 2 * q) % n
        else:
            p, q = q, (2 * q - p) % n
    return factor_from_batch(roots, n)


def brent_pollard_rho(n: int, rng: Random,
                      max_iterations: Optional[int] = None,
                      batch_size: int = 128) -> Optional[int]:
    """Brent's batched Pollard rho; limits and choices depend only on N/RNG."""
    if n % 2 == 0:
        return 2
    limit = max_iterations or 20 * ceil_fourth_root(n)
    for _ in range(12):
        y, c = rng.randrange(1, n), rng.randrange(1, n)
        g, r, q, steps = 1, 1, 1, 0

        def f(x: int) -> int:
            return (x * x + c) % n

        while g == 1 and steps < limit:
            x = y
            for _ in range(r):
                if steps >= limit:
                    break
                y = f(y)
                steps += 1
            k = 0
            while k < r and g == 1 and steps < limit:
                ys = y
                block = min(batch_size, r - k, limit - steps)
                q = 1
                for _ in range(block):
                    y = f(y)
                    q = q * abs(x - y) % n
                    steps += 1
                g = gcd(q, n)
                k += block
            r *= 2
        if g == n:
            while steps < limit:
                ys = f(ys)
                steps += 1
                g = gcd(abs(x - ys), n)
                if g > 1:
                    break
        if 1 < g < n:
            return g
    return None
