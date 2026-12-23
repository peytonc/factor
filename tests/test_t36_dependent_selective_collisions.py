"""Exact finite checks for the algebraic and finite-state parts of T36.

The squarefree expansion theorem and Markov birthday theorem used by T36 are
external mathematical inputs; finite tests do not attempt to validate them.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction

from checker import Checker

Matrix = tuple[tuple[int, int], tuple[int, int]]
State = tuple[int, int]

A: Matrix = ((1, 0), (2, 1))
B: Matrix = ((0, 1), (1, 2))
C: Matrix = ((0, 1), (-1, 2))
I: Matrix = ((1, 0), (0, 1))
S: Matrix = ((0, 1), (1, 0))
R: Matrix = ((0, 1), (-1, 0))
GENERATORS = {"A": A, "B": B, "C": C}


def matmul(x: Matrix, y: Matrix) -> Matrix:
    return tuple(
        tuple(sum(x[i][k] * y[k][j] for k in range(2)) for j in range(2))
        for i in range(2)
    )  # type: ignore[return-value]


def determinant(x: Matrix) -> int:
    return x[0][0] * x[1][1] - x[0][1] * x[1][0]


def inverse_unimodular(x: Matrix) -> Matrix:
    d = determinant(x)
    if d not in (-1, 1):
        raise ValueError("matrix is not unimodular")
    return ((d * x[1][1], -d * x[0][1]),
            (-d * x[1][0], d * x[0][0]))


def word(path: str) -> Matrix:
    out = I
    for letter in path:
        out = matmul(out, GENERATORS[letter])
    return out


def canonical(a: int, b: int, prime: int) -> State:
    a, b = a % prime, b % prime
    if b:
        return (a * pow(b, -1, prime) % prime, 1)
    if a:
        return (1, 0)
    raise ValueError("zero vector is not projective")


def act(matrix: Matrix, state: State, prime: int) -> State:
    a, b = state
    return canonical(
        matrix[0][0] * a + matrix[0][1] * b,
        matrix[1][0] * a + matrix[1][1] * b,
        prime,
    )


def projective_states(prime: int) -> list[State]:
    return [(x, 1) for x in range(prime)] + [(1, 0)]


def reachable(start: State, prime: int) -> set[State]:
    seen = {start}
    queue = deque([start])
    while queue:
        state = queue.popleft()
        for matrix in GENERATORS.values():
            target = act(matrix, state, prime)
            if target not in seen:
                seen.add(target)
                queue.append(target)
    return seen


def joint_reachable(p: int, q: int) -> set[tuple[State, State]]:
    start = (canonical(1, 3, p), canonical(1, 3, q))
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for matrix in GENERATORS.values():
            target = (act(matrix, x, p), act(matrix, y, q))
            if target not in seen:
                seen.add(target)
                queue.append(target)
    return seen


def lag_return(prime: int, lag: int) -> Fraction:
    states = projective_states(prime)
    total = 0
    for start in states:
        distribution = {start: 1}
        for _ in range(lag):
            updated: dict[State, int] = {}
            for state, count in distribution.items():
                for matrix in GENERATORS.values():
                    nxt = act(matrix, state, prime)
                    updated[nxt] = updated.get(nxt, 0) + count
            distribution = updated
        total += distribution.get(start, 0)
    return Fraction(total, (prime + 1) * 3**lag)


def joint_lag_one(p: int, q: int) -> Fraction:
    total = 0
    for x in projective_states(p):
        for y in projective_states(q):
            total += sum(
                act(matrix, x, p) == x and act(matrix, y, q) == y
                for matrix in GENERATORS.values()
            )
    return Fraction(total, (p + 1) * (q + 1) * 3)


def test_t36() -> None:
    chk = Checker("T36")

    # Exact support witnesses for eta = check(mu^2) * mu^2.
    g = matmul(matmul(matmul(inverse_unimodular(A), S), R), A)
    v = matmul(matmul(matmul(S, inverse_unimodular(A)), S), A)
    witnesses = (
        (matmul(inverse_unimodular(word("AA")), word("AB")), S, "S"),
        (matmul(inverse_unimodular(word("AA")), word("AC")), R, "R"),
        (matmul(inverse_unimodular(word("BA")), word("CA")), g, "G"),
        (matmul(inverse_unimodular(word("AB")), word("BA")), v, "V"),
    )
    for actual, expected, name in witnesses:
        chk.check(actual == expected, f"eta support witness {name} changed")

    u = matmul(A, A)
    v2 = matmul(v, v)
    chk.check(matmul(matmul(S, R), g) == u, "SRG != A^2")
    chk.check(u == ((1, 0), (4, 1)), "A^2 matrix changed")
    chk.check(v == ((-3, -2), (2, 1)), "V matrix changed")
    chk.check(v2 == ((5, 4), (-4, -3)), "V^2 matrix changed")
    chk.check(determinant(u) == determinant(v2) == 1,
              "the unipotent witnesses must have determinant one")
    chk.check(u != I and v2 != I, "unipotent witnesses must be nontrivial")
    chk.check((u[0][1], u[1][1]) == (0, 1),
              "A^2 must fix [0:1]")
    chk.check((v2[0][0] - v2[0][1], v2[1][0] - v2[1][1]) == (1, -1),
              "V^2 must fix [1:-1]")

    # All transition formulas, including the projective point at infinity.
    for prime in (3, 5, 7, 11, 13):
        states = projective_states(prime)
        infinity = (1, 0)
        chk.check(act(A, infinity, prime) == canonical(1, 2, prime),
                  f"A(infinity) wrong modulo {prime}")
        chk.check(act(B, infinity, prime) == (0, 1),
                  f"B(infinity) wrong modulo {prime}")
        chk.check(act(C, infinity, prime) == (0, 1),
                  f"C(infinity) wrong modulo {prime}")
        for matrix, label in ((A, "A"), (B, "B"), (C, "C")):
            image = [act(matrix, state, prime) for state in states]
            chk.check(len(set(image)) == len(states) and set(image) == set(states),
                      f"{label} is not a permutation modulo {prime}")
        root = canonical(1, 3, prime)
        chk.check(len(reachable(root, prime)) == prime + 1,
                  f"local projective orbit incomplete modulo {prime}")
        chk.check(act(A, (0, 1), prime) == (0, 1),
                  f"aperiodicity self-loop missing modulo {prime}")

    # Exact small coupled chains: the same letter drives both components.
    for p, q in ((3, 5), (3, 7), (5, 7), (5, 11)):
        chk.check(len(joint_reachable(p, q)) == (p + 1) * (q + 1),
                  f"coupled orbit incomplete modulo {p}*{q}")

    # The one-step Klein-four averaging factor has a nonconstant invariant.
    for prime in (3, 5, 7, 11):
        orbit_zero = {
            act(matrix, (0, 1), prime)
            for matrix in (I, S, R, matmul(S, R))
        }
        chk.check(len(orbit_zero) <= 2 < prime + 1,
                  f"Klein-four action unexpectedly transitive modulo {prime}")

    # Exact stationary lag returns and a coupled-dependence counterexample.
    for prime in (3, 5, 7, 11):
        for lag in range(7):
            value = lag_return(prime, lag)
            chk.check(value.denominator > 0,
                      f"invalid lag-return fraction modulo {prime}, lag {lag}")
    rp, rq = lag_return(3, 1), lag_return(5, 1)
    joint = joint_lag_one(3, 5)
    chk.check(rp == Fraction(1, 6), "lag-one return modulo 3 changed")
    chk.check(rq == Fraction(1, 9), "lag-one return modulo 5 changed")
    chk.check(joint == Fraction(1, 36),
              "coupled lag-one return modulo 15 changed")
    chk.check(joint != rp * rq,
              "coupled chain was incorrectly replaced by product of marginals")

    chk.finalize()
