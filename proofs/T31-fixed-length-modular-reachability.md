---
id: T31
type: proof
title: Fixed-Length Modular Reachability and Saturation Horizon
---

## Proof

**(a) Aperiodicity by an explicit self-loop.**

The pair \(e=(0,1)\) is primitive modulo every \(M\), because its coordinates together with \(M\) have gcd one. Therefore \(e\in U_M\). The A transition is

\`\`\`
A(p,q) = (p, 2p+q).
\`\`\`

It follows immediately that \(A(0,1)=(0,1)\). T30 proves that the directed graph on \(U_M\) is strongly connected, so it is a strongly connected directed graph with a self-loop.

**(b) Exact-length saturation.**

Fix arbitrary \(u,v\in U_M\). By strong connectivity, there is a directed path from \(u\) to \(e\) and a directed path from \(e\) to \(v\). By the definition of directed diameter, choose such paths of lengths \(a,b\le\Delta_M\).

Let \(d\ge2\Delta_M\). Then

\`\`\`
t = d - a - b >= 0.
\`\`\`

At \(e\), the generator A fixes the state. Insert exactly \(t\) copies of A between the path from \(u\) to \(e\) and the path from \(e\) to \(v\). The resulting continuation has length

\`\`\`
a + t + b = d
\`\`\`

and still maps \(u\) to \(v\). Since \(u,v\) were arbitrary, every exact-length reachable set is all of \(U_M\) for every \(d\ge2\Delta_M\).

**(c) Explicit finite upper bound.**

A shortest directed path cannot repeat a vertex: deleting the portion between two occurrences of the same vertex would produce a shorter directed path with the same endpoints. Hence every shortest path has at most \(|U_M|-1\) edges and

\`\`\`
Delta_M <= |U_M| - 1.
\`\`\`

T30 gives

\`\`\`
|U_M| = product_(ell^e || M) (ell^(2e) - ell^(2e-2))
      = J_2(M).
\`\`\`

Therefore

\`\`\`
eta_M = 2 Delta_M <= 2 (J_2(M)-1).
\`\`\`

**(d) Factoring consequence.**

A target PPT node has a primitive factor pair modulo \(M\), because its integer factors are coprime. Thus its residue pair belongs to \(U_M\). If a candidate prefix has \(d\ge\eta_M\) moves remaining, part (b) says that its continuation can reach that particular target pair residue in exactly \(d\) moves. It therefore also reaches the target odd-leg residue.

For several odd moduli, simultaneous congruences are equivalent by CRT to one congruence modulo their least common multiple. Applying part (b) to that combined odd modulus proves the stated finite-collection obstruction.

**(e) Short-horizon pruning.**

Every genuine continuation of length \(d\) from prefix \(u\) is one of the words used to construct \(R_(M,d)(u)\). Its terminal odd leg is the product of the two terminal coordinates. Therefore, if \(N\bmod M\) is absent from \(P_(M,d)(u)\), no genuine continuation of that exact remaining length can have odd leg \(N\). Rejecting the prefix is consequently sound.

For the example, direct application of \(C\) gives

\`\`\`
(1,3) -> (3,5) -> (5,7) -> (7,9) -> (9,11) -> (11,13).
\`\`\`

The product is \(143\equiv3\pmod{35}\). Enumerating the exact-length continuation sets from each distinct prefix residue gives the counts in the theorem. The actual prefix from \(C^5\) belongs to every corresponding passing set, so the test does not reject the target path.
