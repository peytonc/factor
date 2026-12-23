# Factorization via PPT Tree Navigation

Factor odd semiprimes by navigating the **Berggren tree of Primitive Pythagorean
Triples (PPTs)** with linear factor-state vectors. Each tree node is encoded as a
state vector `v = [p^2, q^2, a]^T`, and the three Berggren generators are realized
as integer matrices **A**, **B**, **C** acting on `v`. The research goal is to locate
the node whose odd leg equals a known semiprime `a_target` whose factors are unknown.

> **Symbols:** notation shared by several theorems is defined once in
> [`glossary.md`](glossary.md); a symbol used by only one theorem is defined in that theorem.

## Project Goal

- **Input:** an odd semiprime `a_target` (the odd leg `a` of an unknown PPT node).
- **Output:** the non-trivial factor pair `(p_target, q_target)` with `1 < p_target < q_target`.
- **Method:** navigate or constrain the PPT tree efficiently.

## Theorem Catalog

| ID | Title | Core Purpose |
| :-- | :-- | :-- |
| [T01](theorems/T01-linearized-state-transition.md) | Linearized Algebraic State Transition | Maps PPT geometry (c,b) to algebraic factors via linear matrices A/B/C acting on v=[p^2,q^2,a]^T. |
| [T02](theorems/T02-trivial-path-existence.md) | Trivial Path (Unique Existence) | The trivial factorization 1*a_target sits on the all-A branch at depth (a_target - 3)/2. |
| [T03](theorems/T03-nontrivial-path-existence.md) | Non-Trivial Unique Path (Unique Existence) | Exactly one non-trivial path reaches the (p_target, q_target) node; it must use at least one B or C transition. |
| [T04](theorems/T04-monotonic-growth.md) | Monotonic Growth | The odd leg a strictly increases at every transition, guaranteeing a monotonic descent. |
| [T05](theorems/T05-modular-state-transition.md) | Modular Algebraic State Transition | Projects the infinite tree into a finite ring (Z/MZ)^3 via a ring homomorphism that commutes with the generators; modulo 4 it shows that a fixes the parity of the number of A and B moves. |
| [T06](theorems/T06-modular-orbit-graph.md) | Modular Orbit Graph (Finite State Machine) | The modular state graph is strongly connected because the generators are invertible permutations of a finite space; hence no residue test modulo any M that leaves the number of remaining moves free can rule out a prefix. |
| [T07](theorems/T07-prime-axis-alignment.md) | Prime Modular Axis Alignment | For prime M, a zero odd-leg residue holds iff exactly one factor (p or q) is congruent to zero. |
| [T08](theorems/T08-prime-orbit-cardinality.md) | Prime Modular Orbit Cardinality | Gives exact state counts per odd-leg residue class in the prime modular orbit. |
| [T09](theorems/T09-squarefree-orbit-decomposition.md) | Square-Free Modular Orbit Decomposition | CRT identifies the global orbit with the synchronized same-word orbit in the product of prime state spaces; T30 proves that this synchronized subset is the full Cartesian product. |
| [T10](theorems/T10-generalized-orbit-decomposition.md) | Generalized Modular Orbit Decomposition | Extends the synchronized CRT description to prime-power components; T30 proves full-product surjectivity and the predicted uniform prime-power fibers. |
| [T11](theorems/T11-sibling-divergence.md) | Sibling Divergence | The difference between sibling children is strictly linear in the parent's odd leg (B vs C) or even leg (B vs A). |
| [T12](theorems/T12-path-bc-congruence.md) | Path B/C Modular Congruence | A B<->C swap keeps every descendant congruent to the key path modulo 2*a_parent. |
| [T13](theorems/T13-path-ab-congruence.md) | Path A/B Modular Congruence | An A<->B swap keeps every descendant congruent to the key path modulo 2*b_parent. |
| [T14](theorems/T14-multiswap-congruence.md) | Multiple Swaps Modular Congruence | After k swaps, the leaf stays congruent to the key path modulo the GCD of the per-swap moduli. |
| [T15](theorems/T15-differential-suffix-propagation.md) | Differential Suffix Propagation | Gives the exact single-swap leaf error vector: v_shadow - v_key = sigma * alpha * (R * delta). |
| [T16](theorems/T16-geometric-parent-determinism.md) | Geometric Parent Determinism | For a node with known (p,q), the generating parent's matrix is read off from the ratio lambda = q/p; the last k moves confine lambda to one of 3^k tiling intervals, which for a_target is an interval for p_target, so reading the target's path is the same problem as bracketing its factor. |
| [T17](theorems/T17-multiswap-differential.md) | Multi-Swap Differential | Gives the exact 3D leaf difference for k swaps as a linear combination lying inside the lattice Lambda. |
| [T18](theorems/T18-sibling-right-triangle.md) | Sibling Right Triangle and Branch Reflections | B = R_a C = R_b A for two fixed perpendicular reflections, so the three children of every node form a right triangle with sides 2a, 2b, 2c. |
| [T19](theorems/T19-shadow-separation.md) | Shadow Separation | For a key node (p, q) and its shadow (p', q'), the cross-determinant \|p q' - q p'\| equals 2*alpha at every depth, where alpha is the fork's a, b or c; hence a*a' + alpha^2 is a perfect square and the key's factors follow from its shadow. |
| [T20](theorems/T20-tail-separation.md) | Tail Separation | Deleting the first j moves of a node's path moves the node by exactly \|3 p_u - q_u\|, where u is the node those j moves reach (2 or 4 for a single move); hence a*a' + alpha^2 is a perfect square and the one-move tail yields a factor of a. |
| [T21](theorems/T21-grandchild-grid.md) | Grandchild Grid | Applying T18 at a node and again at each child places the nine grandchildren on a 3x3 grid whose rows are the children's T18 triangles, whose columns are copies of the node's own T18 triangle, and whose 2x2 blocks all have equal diagonals given by linear forms in a, b, c. |
| [T22](theorems/T22-common-suffix-determinant-lattice-fingerprint.md) | Common-Suffix Determinant and Lattice Fingerprint | The nine depth-two prefixes retain their signed pairwise determinants up to one global suffix sign and generate the same-parity lattice; their Plucker identities are the universal rank-two determinant relations. |
| [T23](theorems/T23-synthetic-tail-reconstruction.md) | Synthetic Common-Tail Reconstruction | For every two-move target prefix, three other complete shadow vectors linearly reconstruct the common root-tail vector, with an exact T19 separation; this does not imply scalar-product reconstruction. |
| [T24](theorems/T24-common-suffix-quadratic-form.md) | Common-Suffix Quadratic Form and Factor Separation | The two rows of a common suffix factor a discriminant-one quadratic form; the target and tail products determine it, and the row cross-products yield a GCD factor split under the stated coprimality condition. |
| [T25](theorems/T25-scalar-shadow-interpolation.md) | Scalar Shadow Interpolation | Reconstructs the root-tail quadratic-form value from three shadow products using exact, suffix-independent rational coefficients. |
| [T27](theorems/T27-pure-generator-run-algebra.md) | Pure-Generator Run Algebra | Gives exact A/C run formulas and inverses, plus the B-run recurrence and uniqueness of its run length. |
| [T28](theorems/T28-ac-modular-run-periods-crt.md) | A/C Modular Run Periods and CRT Synchronization | Gives exact factor-pair periods for pure A/C runs and synchronizes chosen local run offsets by CRT without scanning exponents. |
| [T29](theorems/T29-b-run-modular-periods-generalized-crt.md) | B-Run Modular Periods and Generalized CRT Synchronization | Gives an explicit return-exponent bound, exact pair-period divisor reduction, and compatibility conditions for synchronizing local B-run phases. |
| [T30](theorems/T30-complete-odd-modulus-orbit.md) | Complete Odd-Modulus Orbit and Unrestricted Residue-Pruning Obstruction | Characterizes the orbit as all primitive pairs for odd moduli, proves exact cardinalities and full CRT products, and formalizes why unrestricted eventual modular residue tests cannot prune a valid prefix. |
| [T31](theorems/T31-fixed-length-modular-reachability.md) | Fixed-Length Modular Reachability and Saturation Horizon | Proves exact-length reachability saturates after at most twice the modular graph diameter; modular product pruning is confined to shorter, known remaining-depth horizons. |
| [T32](theorems/T32-logarithmic-maximal-run-bound.md) | Logarithmic Bound on Maximal Generator Runs | Proves every two maximal inverse runs reduce the larger factor by at least 3, bounding the number of runs logarithmically in the known target product. |
| [T33](theorems/T33-monotone-height-potential-pruning.md) | Monotone Height Potential and Depth-Free Modular Prefix Pruning | Establishes a monotone integer height potential, bounds remaining moves using the known target product, and combines that bound with T31 for safe modular prefix pruning without knowing the target depth. |
| [T34](theorems/T34-four-run-modular-reachability-saturation.md) | Four-Run Modular Reachability Saturation | Proves every primitive pair residue can reach every other in exactly four C-A-C-A runs modulo odd M, so modular run reachability saturates from four runs onward. |
| [T35](theorems/T35-projective-determinant-discriminant-factor-extraction.md) | Projective Determinant GCD and Binary Discriminant Factor Extraction | Shows that selective projective collisions reveal a semiprime factor through a determinant GCD, batches all pairwise tests into a binary-form discriminant, and proves uniform stationarity of the random Berggren walk. |
| [T36](theorems/T36-dependent-selective-collisions.md) | Dependent Selective Collisions in the Coupled Berggren Walk | Uses squarefree expansion and the Markov birthday theorem to prove an expected (O(\sqrt p+\log N)) selective-collision upper bound for sufficiently large prime factors, without assuming independent observations. |

Each ID links to its statement in [`theorems/`](theorems/). Its proof has the same file name
in [`proofs/`](proofs/), and its test is `tests/test_tNN_*.py`.

## Numerical Validation

Every theorem has an automated numerical validator documented at [`tests/README.md`](tests/README.md).


## T35 Computational Experiments

The exact-arithmetic implementation, target-only search comparisons, recursive
batch-GCD recovery, and finite-state dependence diagnostics are documented in
[benchmarks/README.md](benchmarks/README.md). The mathematical interpretation
and limitations are summarized in
[docs/T35-computational-followup.md](docs/T35-computational-followup.md).
The T36 theorem, independent proof, exact finite validator, and limitations
are documented in
[theorems/T36-dependent-selective-collisions.md](theorems/T36-dependent-selective-collisions.md),
[proofs/T36-dependent-selective-collisions.md](proofs/T36-dependent-selective-collisions.md),
and [docs/T36-computational-followup.md](docs/T36-computational-followup.md).

The current implementation, benchmark evidence, and recommended practical
direction are recorded in [docs/practical-gap-audit.md](docs/practical-gap-audit.md).
The benchmark now compares Berggren walks with adaptive independent projective
sampling using the same batch arithmetic. Current results do not demonstrate
a practical advantage over even the Python Brent-rho baseline, so no further
collision theorem is proposed at this stage.

T36 proves an expected (O(\sqrt p+\log N)) selective-collision upper bound
for sufficiently large distinct prime factors. This is a trajectory-step
bound, not a factoring bit-complexity result or a claim of improvement over
Pollard rho.
