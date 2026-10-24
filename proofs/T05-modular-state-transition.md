---
id: T05
type: proof
title: Modular Algebraic State Transition
---

## Proof

The state transition `v_(d+1) = G_(d+1) * v_d` represents a linear transformation in Z^3. The natural projection map `phi : Z -> Z/MZ` is a ring homomorphism, which implies that it commutes with matrix multiplication, satisfying `phi(G_(d+1) * v_d) = phi(G_(d+1)) * phi(v_d)`.

By induction, the state at any depth d is given by the composite transformation of the generator sequence modulo M: `v_d ≡ (G_d * ... * G_2 * G_1) * v_root (mod M)`. Since the cardinality of (Z/MZ)^3 is finite (M^3), the infinite sequence of transitions is mapped into a finite set of states.

**Corollary.** Nothing above uses a property of M, so the projection applies for `M = 4`. Every node has odd p and q, so `p^2 ≡ q^2 ≡ 1 (mod 4)` and `a = pq` is odd: the state is `[1, 1, 1]` or `[1, 1, 3]` modulo 4. The third rows of A, B and C give `a' = 2p^2 + a`, `2q^2 + a` and `2q^2 - a`, i.e. `a' ≡ a + 2`, `a + 2` and `2 - a ≡ a (mod 4)`, the last because a is odd. So A and B exchange the two states and C fixes them. The root has `a = 3`, so after P the residue is 3 exactly when `N_AB(P)` is even. For the example modulo 8, the paths AC and CA take the root `(1, 3)` to `(5, 9)` and `(3, 11)`, with `a = 45 ≡ 5` and `a = 33 ≡ 1 (mod 8)`.
