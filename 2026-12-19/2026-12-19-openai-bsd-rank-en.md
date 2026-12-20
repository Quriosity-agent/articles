---
source: https://x.com/sama/status/2134459705598894566
canonical: https://www.alphaxiv.org/abs/2612.birch-and-swinnerton-dyer-rank-conjecture
date: 2026-12-19
---

# OpenAI’s 896-Page BSD Preprint: Why the “Weak” Conjecture Is the Millennium Problem

[中文](2026-12-19-openai-bsd-rank.md) · December 19, 2026 manuscript · Mathematics and AI

You have found two independent rational points on a curve. A month of searching has turned up no third point. Can you stop and report that the curve has rank two?

No. A third independent point might simply have coordinates with enormous numerators and denominators. One of the most tangible consequences of OpenAI’s [896-page preprint](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf), if correct, is a way to know when to stop looking.

On December 20 UTC, [Sam Altman posted a link](https://x.com/sama/status/2134459705598894566) to the previous day’s manuscript with little more than its title. The claim is that **the algebraic rank equals the analytic rank for every elliptic curve over the rational numbers**. The code calls the theorem `weakBSD`. Despite the adjective, the statement matches the Millennium Prize Problem on page 2 of [Andrew Wiles’s official description for the Clay Mathematics Institute](https://www.claymath.org/wp-content/uploads/2022/05/birchswin.pdf).

## Two ways to get the same integer

Take a nonsingular curve $y^2=x^3+ax+b$ and look for points whose coordinates are fractions. A geometric rule lets us add points. Set aside the finite group of points that eventually return to the identity under repeated addition. What remains has the structure of an integer lattice.

An integer line and a square lattice both have infinitely many points. Counting points cannot tell them apart. Asking how many independent directions you need to reach every position by taking integer steps can: one for the line, two for the plane. That number is the **algebraic rank**.

The other count starts with primes. For each prime $p$ of good reduction, count solutions to the equation modulo $p$. These local counts feed into a function $L(E,s)$. Continue it analytically to a neighborhood of $s=1$ and expand:

$$
L(E,s)=c_0+c_1(s-1)+c_2(s-1)^2+\cdots
$$

The index of the first nonzero coefficient is the **analytic rank**. If $c_0=c_1=0$ and $c_2$ is nonzero, the analytic rank is two. Birch and Swinnerton-Dyer predicted that this two is precisely the dimension of the lattice above. Why should counts taken separately at different primes know how many independent directions there are among all rational points?

## A picture of the proof strategy

Page 2 splits the equality into two claims. Starting with $m$ independent rational points, the authors argue that the first $m$ coefficients vanish. In the other direction, they argue that the vanishing of those coefficients forces the existence of at least $m$ independent rational points. The second direction is especially puzzling. How can the behavior of a function at one spot guarantee the existence of points on a curve?

![The values on two curves must agree at both crossings](imgs/openai-bsd-rank/intersections.png)

*Source: [Figure 1, page 3 of the manuscript](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf#page=3). Each crossing imposes a compatibility condition.*

Imagine recording values along the blue curve and the red curve separately. If both records come from a single assignment on the surface, the two records must agree wherever the curves cross. Under the assumptions of the example, two crossings cost exactly two degrees of freedom. **A geometric intersection count becomes a measurement of how much freedom the constraints remove.**

Over a finite field, intersecting the diagonal with the graph of the Frobenius map counts its fixed points. The difficulty is that different primes give different surfaces. There is no single picture on which to draw all the crossings. Section 1.3 describes how to impose congruences from many primes on a common space of sections and compare the dimensions that survive. In the reverse direction, the authors still have to turn the independent directions detected by that comparison into actual rational points. The picture explains the motivation for counting constraints. The passage back to rational points is where the argument needs specialist scrutiny.

## An exit condition for a search

Assume the rank equality holds. Now run two searches in parallel:

| Evidence | Conclusion |
|---|---|
| Two independent rational points | The algebraic rank is at least two. |
| A rigorous certificate that $c_2$ is nonzero | The analytic rank is at most two. |

The bounds meet. The rank must be two. Notice what the second search never had to establish: that $c_0$ and $c_1$ are exactly zero. A rigorous numerical interval can exclude zero, whereas a long string of tiny decimals cannot establish exact equality to zero. At the end of the introduction, the paper credits Stein for explaining this stopping rule. Eventual termination says little about how quickly the search will finish on a particular curve.

This example also explains the word “weak.” Knowing that the first nonzero term is quadratic does not tell you the exact value of $c_2$. Wiles lists the prediction for that value as a refinement. The [manuscript notes](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/README.md) explicitly leave the leading coefficient undetermined in general over the rationals. That limits the scope of the claim, but it does not put the Millennium problem beyond its scope.

## Which Lean file contains the proof?

Near the end of [BSD.lean](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/ComparatorChallenges/BSD.lean#L53-L56) there really is a `sorry`, Lean’s placeholder for an omitted proof. The directory name matters: `ComparatorChallenges` holds the target statement.

The [comparison configuration](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/ComparatorChallenges/BSD.json) names a separate solution module, [WeakBSD.lean](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/OAI/NumberTheory/BSD/WeakBSD.lean). Its final theorem invokes a main result elsewhere in the project and translates the conclusion into the required form. A screenshot of the challenge file alone would suggest an empty submission. Reading only the last lines of the solution would tell us just as little about the validity of all its dependencies.

The [formalization guide](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/docs/386.md) explicitly includes rank equality over the rationals. I checked the target, configuration and solution entry point. I have not independently run the full Lean check or verified the manuscript page by page. The [release notes](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/README.md) attribute the work to an unnamed internal model. An average compute figure across a collection of results cannot establish that a particular public model solved this problem on its own in three hours.

[Clay’s problem page](https://www.claymath.org/millennium/birch-and-swinnerton-dyer-conjecture/) still listed BSD as unsolved when checked. Under [its rules](https://www.claymath.org/millennium-problems/rules/), consideration requires publication in a qualifying outlet, at least two years since that publication, and general acceptance by the international mathematics community. A social post does not start that clock.

What I would most like to read next is an independent report identifying the exact release, the statement checked, its dependencies and the outcome of the run. **The preprint merits attention because it addresses the actual prize question and supplies evidence others can inspect. Whether the proof stands depends on what that inspection finds.**
