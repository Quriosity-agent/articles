# The Anonymous Langlands Proof: What Did Four of Eight Checks Verify?

[中文](2026-12-29-langlands-lean-gln.md) · [Sahibzada Allahyar’s post](https://x.com/singularity_bly/status/2137879075347673222) · [Anonymous repository](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/README.md) · [Andrew Sutherland’s verification record](https://math.mit.edu/~drew/gln/)

A GitHub repository signed “anonymous” puts Langlands reciprocity over number fields, the Ramanujan conjecture and questions about the zeros of families of L-functions in a single file. On December 29, a widely shared post said that MIT mathematician Andrew Sutherland had verified four of eight mathematical results.

One detail in the verification table changes the story. **There is one row for the challenge and eight columns for checks.** One of the passes records that the challenge was successfully exported. That matters, but it does not settle a conjecture.

**The record does not establish the full Langlands program, and 4/8 does not mean it is halfway done.** The central claim here concerns GLₙ reciprocity over number fields across dimensions, together with related results. If the claims hold in their classical sense, the payoff is a method that can be used again and again on different equations.

![The anonymous README and its two dates, as pictured in the original post](imgs/langlands-lean-gln/post.jpg)

## Why would these connections matter?

Try an example you can check on paper. Take the equation **y² + y = x³ − x²**. Work with remainders after division by 5, so each of x and y can be 0, 1, 2, 3 or 4. Testing all 25 pairs gives four solutions: (0, 0), (0, 4), (1, 0) and (1, 4). Counting the point at infinity on this elliptic curve brings the total to 5.

Now turn to a different object, a highly symmetric function called a modular form. Its power series starts like this:

```text
q − 2q² − q³ + 2q⁴ + q⁵ + 2q⁶ − 2q⁷ + …
```

The coefficient of q⁵ is 1. Our point count gives the same number: **5 + 1 − 5 = 1**. Change the prime to 7 and the curve has 10 points. Now **7 + 1 − 10 = −2**, the coefficient of q⁷. The LMFDB database links [curve 11.a3](https://www.lmfdb.org/EllipticCurve/Q/11/a/3) directly to [modular form 11.2.a.a](https://www.lmfdb.org/ModularForm/GL2/Q/holomorphic/11/2/a/a/).

Two examples illustrate the pattern. Modularity tells us that for this curve the correspondence holds at every prime except the bad prime 11. On one side we count solutions to an equation. On the other we read coefficients of a function. A hard question on one side can become tractable on the other.

That was the decisive move in [Andrew Wiles’s proof of Fermat’s Last Theorem](https://abelprize.no/abel-prize-laureates/2016). A hypothetical counterexample would yield a semistable elliptic curve that could not be modular. Wiles proved that such curves must be modular. This example stands independently of the new repository.

## What does a correspondence buy you?

Suppose you want to understand the curve at all primes. You cannot just keep counting. Mathematicians package the data from the primes into a single object called an **L-function**. The catch is that the infinite series used to define it converges in only part of the complex plane. Outside that region, the original summation formula is no longer enough.

Modularity gives us another route. The curve and its modular form have the same L-function, and analysts already know how to work with the latter. We can extend the curve’s L-function beyond the region where its series converges and obtain a symmetry relating values at different points. These are [analytic continuation and a functional equation](https://math.mit.edu/classes/18.783/2025/LectureNotes24.pdf#page=14). **One correspondence lets us bring back a whole set of results proved on the other side.** Knowing how far a function extends, however, does not tell us where all its zeros lie.

The [Langlands program](https://www.ias.edu/ideas/modern-mathematics-and-langlands-program) asks how far that strategy can travel. On the arithmetic side, Galois representations use matrices to describe symmetries such as permutations of the roots of equations that preserve algebraic relations. On the analytic side, automorphic representations organize highly symmetric functions such as modular forms. **Reciprocity** asks which objects on the two sides match and which data agree. **Functoriality** asks a further question: given a suitable link between two groups, can we transfer an automorphic representation from one to the other and predict its new data?

This is why GLₙ matters. It is the group of invertible n-by-n matrices. The modularity example above belongs to the world of GL₂. A systematic correspondence over number fields in arbitrary dimensions would let researchers tackle whole families of problems without guessing a new matching rule for each dimension.

## Reading the eight columns

![Eight verification statuses on Sutherland’s MIT page](imgs/langlands-lean-gln/checks.png)

*Source: [Sutherland’s table](https://math.mit.edu/~drew/gln/#checks), marked December 29, 2026, 06:34 UTC. This is a snapshot. The live page may have changed.*

| Status | Checks | What the record says |
|---|---|---|
| 4 passed | Challenge export, `con-leche --compare`, `nanoda`, `con-leche` | The challenge exported successfully. A checker compared challenge and solution, and kernels rechecked the proof declarations. |
| 2 running | `comparator`, Lean paranoid | Neither had reported a result at the timestamp above. |
| 2 without a verdict | Both the comparison and standalone runs of `con-ron` | The 99.7 GB export exceeded the checker's capacity for expressions. It stopped without rejecting the proofs. |

A substantial part of the work lies in separating the build from the check. On a second isolated machine, the verifier built the challenge independently and received the exported proof data from the first machine, without the proof library’s source files. This lets a reviewer check the derivations without rerunning the author's entire project. The four passes are not four independent mathematical reviews.

## Open line 37,736

We downloaded [Challenge.lean](https://raw.githubusercontent.com/constantterm/gln/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean) and [comparator.json](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/comparator.json) at commit `9924a35`. Both SHA-256 digests matched Sutherland’s published values. The manifest names **3,858 distinct theorems**. Of these, 29 belong to the `Results` namespace. Of the 3,829 auxiliary entries, 3,337 have names ending in `_proof_` followed by digits. Counting them all as newly solved conjectures would include helper proofs Lean generates inside definitions.

Consider [`grandRiemann` on line 37,736](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37736). The line joins two earlier statements with a logical AND: one about [standard and pair L-functions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37634-L37638), the other about [automorphic forms and Sato–Tate](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37664-L37670). One name expands into a collection of propositions with their own definitions and hypotheses.

The line also ends in `sorry`, Lean’s placeholder for a proof. Here we are looking at the **challenge**. A different module, `Results.All`, supplies the solution. Calling the project an empty submission because the question sheet has blanks would miss the point of the comparison: does the solution prove the exact statements on that sheet using only the permitted axioms?

Sutherland explicitly leaves a further question open: **Do the formal statements say what mathematicians expect from their names?** In our example, a flawless proof covering only 5 and 7 would not justify the title “All primes of good reduction.” That illustrates why definitions need review. It is not an allegation about the repository.

## What does this submission cover?

**The public record confirms that some machine checks passed. It does not certify any particular classical conjecture as solved.** Here are four groups of targets from the challenge, not four independently confirmed breakthroughs.

| Area | What the author asks the proof to establish | What a reader still needs to check |
|---|---|---|
| GLₙ reciprocity over number fields | Separate statements run [from Galois to automorphic](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37661-L37662) and [from automorphic to Galois](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37672-L37676), including compatibility between local and global data. | Which representations qualify in each direction? Do the maps invert each other on the same domain? |
| Functoriality and transfer | Clauses cover [base change, induction and strong Artin](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37639-L37642), alongside [functorial lifts](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37658-L37659). | Which groups and maps are included? The name `all_representations` cannot settle that. |
| Ramanujan and Selberg | [One entry](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37630-L37632) combines properties of representations, the Laplacian and spectral bounds for classical forms. | Which forms and groups qualify? Are the bounds as strong as the classical conjectures require? |
| Riemann-type questions about zeros | [`grandRiemann`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37736) joins two statements. [A separate entry](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37732) concerns motives. | Which L-functions, normalizations and zeros are covered? Reciprocity alone does not settle those questions. |

Take the first direction of reciprocity. [Line 37,661](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37661) states what follows given data satisfying `IsLocalLanglandsData`. Do such data exist? At [line 8,289](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L8289-L8292), the definition of `LLC` explicitly includes an existence claim. At [line 37,621](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37621), the theorem `Results.words` lists `LLC` as a required conclusion. **The challenge separates existence from what follows once the data are in hand.** That explains where the premise comes from. Whether the formal definitions capture their classical counterparts still needs review.

### Which questions does this leave open?

- **The program for general groups.** Even when n runs over all positive integers, GLₙ is still one family. Symplectic and special orthogonal groups preserve additional structure. [Functoriality for general reductive groups](https://abelprize.no/sites/default/files/2021-04/citation_English_Abel_2018%20Robert%20Langlands.pdf) calls for a wider range of transfers. Even a proof of all the GLₙ claims would need further arguments to cover those groups and maps.
- **The classical Riemann hypothesis.** To establish from this library that [every nontrivial zero of the Riemann zeta function lies on the critical line](https://www.claymath.org/millennium/riemann-hypothesis/), a reader needs to trace that precise statement through the library’s definitions and conclusions. The verification table does not supply that derivation or certify the classical claim separately.
- **Geometric Langlands has its own history.** A result outside this submission’s scope need not be an open problem. A series by Gaitsgory, Raskin and collaborators gives a proof of the geometric Langlands conjecture in characteristic zero. See [the setting in Part I](https://arxiv.org/abs/2405.03599) and [the conclusion in Part V](https://arxiv.org/abs/2409.09856). That result and the number-field questions here are related, but neither substitutes for the other.

## The sixty-year signature

The README pairs Christmas Day 1966 with Christmas Day 2026. The Institute for Advanced Study dates [Langlands’s letter to André Weil](https://publications.ias.edu/sites/default/files/letter-to-weil-rpl.pdf) to January 1967. The signature reads naturally as a tribute. It supplies no evidence about the author's identity, the role of any AI system or the status of a particular classical conjecture.

The most useful next document would put a standard statement of one named conjecture alongside its Lean definitions and hypotheses, clause by clause. That would answer the question missing from all eight columns.

*Scope: We checked the two file digests, counted manifest entries, inspected the cited lines and read the public verification record. We did not rebuild the proof library or independently audit all its mathematical definitions.*
