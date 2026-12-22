---
id: T22
type: theorem
title: Common-Suffix Determinant and Lattice Fingerprint
depends_on: [T01]
variables: [u_i, z_i, W, D_ij, L]
---

## Summary

> The nine depth-two prefix factor pairs have a signed pairwise-determinant matrix that is preserved by every common Berggren suffix up to one global sign. They generate the full same-parity lattice. Their determinants also satisfy the universal Plucker relations for rank-two configurations.

## Definitions

Let the nine depth-two prefix pairs, in the order
`AA, AB, AC, BA, BB, BC, CA, CB, CC`, be

```
(1,7), (5,11), (5,9), (3,13), (7,17),
(7,11), (3,11), (5,13), (5,7).
```

Write these column vectors as `u_1,...,u_9`. Let `W` be any finite product of the factor-pair Berggren matrices

```
A = [[1,0],[2,1]], B = [[0,1],[1,2]], C = [[0,1],[-1,2]].
```

Set `z_i = W u_i` and define the signed determinant `D_ij = det(u_i,u_j)`.

Let `L = {(x,y) in Z^2 : x == y (mod 2)}`.

## Statement

**(a) Common-suffix fingerprint.** For every pair i,j,

```
det(z_i,z_j) = det(W) D_ij,
```

where `det(W) in {+1,-1}`. Thus the entire signed determinant matrix is preserved up to one global sign, and its absolute-value matrix is invariant.

**(b) Lattice generation.** The integer span of the nine prefix vectors is exactly `L`. The nine transformed vectors also generate exactly `L`.

**(c) Determinant gcd.** The gcd of all pairwise determinants is exactly 2, before and after every common suffix.

**(d) Plucker identity (universal rank-two relation).** For any four indices i,j,k,l, the signed determinants satisfy

```
D_ij D_kl - D_ik D_jl + D_il D_jk = 0.
```

The same identity holds for the transformed determinant matrix. This relation is a general identity for any four vectors in two dimensions; it is included as a consistency relation, not as a Berggren-specific restriction.

## Remarks

The project-specific content is the explicit determinant fingerprint and its integral-lattice consequence. Projective cross-ratios are also preserved by a common suffix, but they do not replace this integer-valued fingerprint: projective invariants discard the chosen integral representatives and the lattice-index information.

## Example

For the first three prefixes,

```
det(u_AA,u_AB) = -24,
det(u_AA,u_AC) = -26.
```

Their gcd is 2. Every pair of odd-coordinate vectors has even determinant, so the gcd of all nine-prefix pairwise determinants is exactly 2.

For the common suffix `W = ACB`, the transformed vectors have the same absolute pairwise-determinant matrix as the original nine prefixes.
