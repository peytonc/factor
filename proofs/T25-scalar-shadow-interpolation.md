---
id: T25
type: proof
title: Scalar Shadow Interpolation
---

## Proof

Let Q(x,y)=a*x^2+b*x*y+c*y^2. It is enough to verify each identity as an equality of coefficient triples (coefficient of x^2, xy, y^2).

The depth-two prefix pairs are AA=(1,7), AB=(5,11), AC=(5,9), BA=(3,13), BB=(7,17), BC=(7,11), CA=(3,11), CB=(5,13), CC=(5,7).

For the AA row, the coefficient triples of Q(1,3), Q(5,9), Q(7,17), Q(3,11) are (1,3,9), (25,45,81), (49,119,289), (9,33,121). Direct arithmetic gives
-13(25,45,81)+21(49,119,289)+33(9,33,121)=1001(1,3,9).

For the AB/CC row, the triples for Q(1,3), Q(1,7), Q(5,9), Q(5,13) are (1,3,9), (1,7,49), (25,45,81), (25,65,169). Direct arithmetic gives
15(1,7,49)-11(25,45,81)+39(25,65,169)=715(1,3,9).

For the remaining prefixes, the triples for Q(1,3), Q(1,7), Q(5,11), Q(5,7) are (1,3,9), (1,7,49), (25,55,121), (25,35,49). Direct arithmetic gives
5(1,7,49)+7(25,55,121)-3(25,35,49)=105(1,3,9).

The identities hold for every a,b,c and hence for Q_W. This proves T25.
