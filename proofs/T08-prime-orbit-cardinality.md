---
id: T08
type: proof
title: Prime Modular Orbit Cardinality
---

## Proof

Every non-zero pair (p, q) mod M is reached. The 2x2 moves of T01 include `[[1,0],[2,1]]` and, conjugating by the swap `A^-1 B = [[0,1],[1,0]]`, `[[1,2],[0,1]]`. As 2 is invertible mod M, their powers give every elementary matrix, so they generate `SL(2, Z/MZ)`, which is transitive on non-zero vectors; by T06 forward moves reach the same set. The state `[p^2, q^2, pq]` fixes `(p, q)` up to sign. Excluding the zero vector leaves M^2 - 1 pairs, and since M is an odd prime, (p, q) is never equal to (-p, -q) for a non-zero pair, giving (M^2 - 1)/2 states.

For the zero residue (v[2] ≡ 0), this implies the product of factors `pq ≡ 0`. Since M is prime, either p or q must be 0. Geometrically this corresponds to the axes of the (p, q) parameter space. There are M-1 vectors on the p-axis and M-1 on the q-axis. Summing and adjusting for sign equivalence yields M-1 states.

For any non-zero residue k, fixing one coordinate p (M-1 choices) uniquely determines q (since `q = k p^-1`). This results in M-1 vectors, which form (M-1)/2 sign-invariant states.
