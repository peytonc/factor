---
id: T33
type: proof
title: Monotone Height Potential and Depth-Free Modular Prefix Pruning
---

## Proof

**(a) Monotonicity.**

Write \(H(p,q)=\min(X,Y)\), where \(X=p^2\) and \(Y=q(q-p)\).

For A,

\`\`\`
A(p,q) = (p, q+2p).
\`\`\`

The first candidate for the minimum remains \(p^2\), while

\`\`\`
(q+2p)((q+2p)-p) - q(q-p)
= (q+2p)(q+p) - q(q-p)
= 4*p*q + 2*p^2
> 0.
\`\`\`

Thus both entries defining H after A are at least their respective entries before A, so H does not decrease.

For B,

\`\`\`
B(p,q) = (q, 2q+p).
\`\`\`

The new two entries are

\`\`\`
q^2
(2q+p)((2q+p)-q) = (2q+p)(q+p).
\`\`\`

Since \(q>p>0\), the first is greater than \(p^2\), and the second is greater than \(q(q-p)\). Hence H does not decrease.

For C,

\`\`\`
C(p,q) = (q, 2q-p).
\`\`\`

The new two entries are

\`\`\`
q^2
(2q-p)((2q-p)-q) = (2q-p)(q-p).
\`\`\`

Again \(q^2>p^2\), and \(2q-p>q\), so the second entry is greater than \(q(q-p)\). Thus H does not decrease under C either.

**(b) One-step growth.**

Directly from the three factor-pair transitions,

\`\`\`
a(A(p,q)) = p*(q+2p) = p*q + 2*p^2,
a(B(p,q)) = q*(2q+p) = p*q + 2*q^2,
a(C(p,q)) = q*(2q-p) = p*q + 2*q*(q-p).
\`\`\`

By definition, \(H(p,q)\le p^2\) and \(H(p,q)\le q(q-p)\). Also \(q^2\ge p^2\ge H(p,q)\). Every increment is therefore at least \(2H(p,q)\).

**(c) Remaining-depth bound.**

Let a continuation have successive states \((p_j,q_j)\), for \(j=0,\ldots,r\), with \((p_0,q_0)=(p,q)\). By part (a),

\`\`\`
H(p_j,q_j) >= H(p,q)
\`\`\`

at every step. By part (b), each one-step odd-leg increment is at least \(2H(p_j,q_j)\), hence at least \(2H(p,q)\). Summing the r increments gives

\`\`\`
a(p_r,q_r) - p*q >= 2*r*H(p,q).
\`\`\`

If the terminal odd leg equals \(N\), rearranging gives \(r\le(N-pq)/(2H(p,q))\), and integrality gives the stated floor bound. If \(pq>N\), every descendant has a still larger odd leg, so it cannot be the target.

**(d) Modular pruning.**

Any actual integer continuation of the candidate prefix to the target has some remaining length \(r\) satisfying part (c), so \(0\le r\le r_{\max}\). Reducing its factor pair modulo M gives a state among the exact-length reachable sets used to define \(P_{(M,\le r_{\max})}\). Its coordinate product must be \(N\bmod M\).

If this residue is absent from the union, no continuation of any permitted length can reach the target product, so rejecting the prefix is sound.

Now suppose \(r_{\max}\ge\eta_M\). Since \(\eta_M\) itself lies in the permitted interval, T31 says that from the prefix residue there is a continuation of exactly \(\eta_M\) moves to the target factor-pair residue. In particular its product is the target product residue. Therefore the union contains \(N\bmod M\), and this modular test cannot reject the prefix. The same argument works with any larger certified saturation horizon.

**(e) Example.**

For \(M=35\), direct breadth-first enumeration of the pair graph gives directed diameter 10. Thus T31 supplies \(\eta_{35}=20\). For each prefix in the first four tree levels, compute \(H\), \(r_{\max}\), and the union of product residues over all exact continuation lengths through \(r_{\max}\), unless \(r_{\max}\ge20\), in which case the prefix is a long-horizon skip. The resulting counts are those displayed in the theorem. The actual path \(C^5\) has prefixes \(CC\), \(CCC\), and \(CCCC\), and each is retained by construction. This establishes the example and completes the proof.
