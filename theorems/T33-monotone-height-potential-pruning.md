---
id: T33
type: theorem
title: Monotone Height Potential and Depth-Free Modular Prefix Pruning
depends_on: [T04, T30, T31]
variables: [p, q, a, N, H, r_max, M, eta_M, P]
---

## Summary

> The integer potential H(p,q)=min(p^2,q(q-p)) is nondecreasing under every Berggren generator, and every move increases the odd leg by at least 2H. This gives an input-dependent upper bound on the number of remaining moves. Combined with T31, it yields a sound modular pruning test that does not require knowing the target's exact tree depth.

## Definitions

For a factor pair \(1\le p<q\), define

\`\`\`
H(p,q) = min(p^2, q*(q-p)).
a(p,q) = p*q.
\`\`\`

Let \(N\) be the known target odd leg. For a candidate prefix with current pair \((p,q)\) and \(a=pq\le N\), define its height-based remaining-depth bound

\`\`\`
r_max(p,q;N) = floor((N-pq)/(2*H(p,q))).
\`\`\`

For an odd modulus \(M\), let \(\eta_M=2\Delta_M\) be the certified exact-length saturation horizon from T31. A larger certified upper bound, such as \(2(J_2(M)-1)\), may be used in place of \(\eta_M\).

For a prefix residue \(u=(p,q)\bmod M\), define

\`\`\`
P_(M,<=R)(u) =
  { x*y mod M :
      (x,y) = G_w(u) for some word w with |w| <= R }.
\`\`\`

## Statement

**(a) Monotonicity of the height potential.** For each \(G\in\{A,B,C\}\),

\`\`\`
H(G(p,q)) >= H(p,q).
\`\`\`

**(b) Minimum odd-leg growth.** The one-step odd-leg increments are

\`\`\`
a(A(p,q)) - a(p,q) = 2*p^2,
a(B(p,q)) - a(p,q) = 2*q^2,
a(C(p,q)) - a(p,q) = 2*q*(q-p).
\`\`\`

Consequently, every generator satisfies

\`\`\`
a(G(p,q)) - a(p,q) >= 2*H(p,q).
\`\`\`

**(c) Remaining-depth bound.** For every continuation word \(W\) of length \(r\),

\`\`\`
a(W(p,q)) >= p*q + 2*r*H(p,q).
\`\`\`

Therefore, if a descendant has odd leg exactly \(N\), its remaining depth necessarily satisfies

\`\`\`
r <= r_max(p,q;N).
\`\`\`

If \(pq>N\), the prefix can be discarded immediately by monotonicity.

**(d) Depth-free modular pruning criterion.** Suppose \(pq\le N\), \(M\) is odd, and \(r_{\max}<\eta_M\). If

\`\`\`
N mod M not in P_(M,<=r_max)((p,q) mod M),
\`\`\`

then the candidate prefix cannot have any descendant whose odd leg is \(N\), and may be safely pruned.

This test does not require the target's exact depth: it checks every remaining length permitted by the height bound.

If \(r_{\max}\ge\eta_M\), T31 guarantees that the union of exact-length modular reachable sets includes every target pair residue at length \(\eta_M\). Thus a modular product-residue test over all lengths \(0,\ldots,r_{\max}\) cannot reject the prefix. A larger certified saturation bound may be substituted for \(\eta_M\); it is more conservative but remains valid.

**(e) Example.** Take \(N=143\), target path \(C^5\), and modulus \(M=35\). The directed diameter of the primitive-pair graph modulo 35 is 10, so \(\eta_{35}=20\). Applying the height and modular tests to all tree prefixes gives:

| Prefix depth | Total prefixes | Height overshoots | Long-horizon skips | Modular rejections | Retained |
| :-- | --: | --: | --: | --: | --: |
| 2 | 9 | 0 | 1 | 5 | 3 |
| 3 | 27 | 15 | 1 | 8 | 3 |
| 4 | 81 | 76 | 1 | 2 | 2 |

The actual prefixes \(CC\), \(CCC\), and \(CCCC\) survive. The filter uses only the target product \(143\), the exact candidate-prefix pair, and modular reachability; it does not use the target factors or the target depth.

## Scope and limitations

The height bound is necessary, not sufficient: a continuation whose length is below \(r_{\max}\) may still overshoot \(N\). The modular test is also necessary, not sufficient. Passing both tests does not establish that an integer continuation to \(N\) exists.

The filter is useful when \(r_{\max}<\eta_M\). When \(r_{\max}\ge\eta_M\), unrestricted length choices within the height bound already include a modularly unrestricted length, so this modular test cannot certify rejection. The theorem is a safe branch-pruning rule, not an end-to-end factoring algorithm.
