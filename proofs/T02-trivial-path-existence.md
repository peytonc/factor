---
id: T02
type: proof
title: Trivial Path (Unique Existence)
---

## Proof

From T01, row 3 of matrix A gives `a_next = a + 2p^2`, and row 1 (`[1, 0, 0]`) gives `p_next^2 = p^2`. Since `p_root^2 = 1`, `p^2` stays 1 on the branch, so `a_next = a + 2`. Starting from `a = 3` at the root, the odd leg after `d` A-moves is `3 + 2d`. Every odd `a >= 3` therefore occurs exactly once, at depth `(a - 3)/2`.
