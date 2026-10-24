---
id: T20
type: proof
title: Tail Separation
---

## Proof

**(a)** On factor pairs the generators act by the 2x2 matrices `[[1,0],[2,1]]`, `[[0,1],[1,2]]` and `[[0,1],[-1,2]]` (T01), each of determinant ±1. Let `W` be the product of the matrices of `G_(j+1), ..., G_d`. Then `x = W u_j` and `y_j = W (1, 3)`, so

    det[x | y_j] = det(W) * det[u_j | (1, 3)] = ±(3 p_u - q_u).

The length form follows from `Q(v - v') = -(p q' - q p')^2`, as in T19.

**(b)** For `j = 1` the prefix node is `(1, 5)`, `(3, 7)` or `(3, 5)` for A, B or C, giving `3 p_u - q_u = -2, 2, 4`. The tail `y_j` is the one-move tail of `y_(j-1)`, whose first move is `G_j`, so consecutive tails are 2 or 4 apart.

**(c)** Use `(p q' + q p')^2 - (p q' - q p')^2 = 4 (pq)(p'q')` with (a). Since `p, q, p', q'` are all odd, `p q' + q p'` is even, so `S` is an integer.

**(d)** Let `epsilon = (p q' - q p') / (2 alpha_1) = ±1`. Then `p q' = S + epsilon alpha_1` and `q p' = S - epsilon alpha_1`, so `S ≡ -epsilon alpha_1 (mod p)` and `S ≡ epsilon alpha_1 (mod q)`. By (c), `S^2 ≡ alpha_1^2 (mod a)`. Because `p, q > 1` are odd and coprime and `alpha_1` is 1 or 2, `2 alpha_1` is a unit modulo `p` and modulo `q`. So `S - alpha_1` is divisible by exactly one of `p, q` and is a unit modulo the other. Hence `S ≢ ±alpha_1 (mod a)` and `gcd(S - alpha_1, a)` is `p` or `q`.
