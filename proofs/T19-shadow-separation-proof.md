---
id: T19
type: proof
title: Shadow Separation (Proof)
depends_on: [T01, T12, T13, T15, T18]
---

# Proof

**(a)** On factor pairs the generators act by the 2x2 matrices `[[1,0],[2,1]]`, `[[0,1],[1,2]]` and `[[0,1],[-1,2]]` (T01), which have determinant ±1. For column vectors `w, w'`, `det[M w | M w'] = det(M) * det[w | w']`. So `|det[w | w']|` is unchanged by every suffix `R`.

At the fork:
- `det[B u | C u] = q_u(2q_u - p_u) - (2q_u + p_u) q_u = -2 p_u q_u = -2a_u`
- `det[A u | B u] = p_u(2q_u + p_u) - (2p_u + q_u) q_u = p_u^2 - q_u^2 = -2b_u`
- `det[A u | C u] = p_u(2q_u - p_u) - (2p_u + q_u) q_u = -(p_u^2 + q_u^2) = -2c_u`

For the state vectors, `Q(v) = Q(v') = 0` and `<v, v'> = (p q' - q p')^2 / 2`. Hence `Q(v - v') = -(p q' - q p')^2`, which gives the length form; it reduces to T18 when `R` is empty.

**(b)** Use the identity `(p q' + q p')^2 - (p q' - q p')^2 = 4 (pq)(p'q')`. Substituting (a) gives `(p q' + q p')^2 = 4(a a' + alpha^2)`. Since `p, q, p', q'` are all odd, `p q' + q p'` is even, so `S` is an integer.

**(c)** From `p q' + q p' = 2S` and `p q' - q p' = ±2alpha`, solve the 2x2 linear system: `p q' = S ± alpha` and `q p' = S ∓ alpha`.

**(d)** `v_A - v_C = (-2b, 8a - 6b, 2a - 4b)`, and `gcd(a, b) = 1` for a primitive triple, so the congruence argument of T12/T13 yields only a modulus of 2. The determinant invariant in (a) does not depend on that argument.
