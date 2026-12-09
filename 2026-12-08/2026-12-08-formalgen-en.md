# FormalGen Certified 59,653 Chains. Would the Stem Actually Stiffen?

Could a stem grow harder to bend as it bends toward light? MIT researchers Lee Marom and Markus J. Buehler used that question to test FormalGen. Their system joined a model of sunflower bending to one of fiber reinforcement in bamboo. The resulting design predicted a **2.46-fold** increase in flexural rigidity; a finite-element simulation gave **2.45**. The important detail is which part of the proposed mechanism the simulation took as an input. [Read the preprint.](https://arxiv.org/html/2611.41809v1)

![Video thumbnail from the researchers' introduction to FormalGen](imgs/formalgen/author-video.jpg)

*Source: [Buehler’s video introducing the work](https://x.com/ProfBuehlerMIT/status/2130251572093276311).*

## Two angles, two different experiments

The proposed coupling goes like this: as the stem bends toward light, its reinforcing fibers turn toward its long axis. The new orientation makes the stem resist further bending. The authors found no report of this sequence in their corpus of 2,225 papers. That makes it a candidate worth testing, not a claim that no one has ever thought of it.

In the finite-element comparison, the fiber orientations were **prescribed**. The simulation answers the second half of the question: given the change in orientation, how much stiffer would the structure be? It does not establish the first half: will bending actually rotate fibers that far in a physical specimen? A useful next experiment would track fiber angles in the same specimen as it bends, then measure its flexural rigidity. Comparing two specimens manufactured with different fiber angles would still leave the coupling untested.

## What the proof buys the next designer

Two papers can both discuss bending and still have equations that cannot be connected. One might return an angle while the other needs curvature along the length of a stem. Even when the quantities and units match, the first equation might produce values outside the range where the second holds.

Category theory gives FormalGen a way to describe these connections. Lean checks the proofs. If one law takes inputs in A to outputs in B, and a second takes inputs in B to outputs in C, their proofs can be joined into a guarantee from A to C. A later designer can reuse the guarantee without proving the intermediate steps again. No amount of proof reuse establishes that a particular piece of material meets condition A.

## What grew 27-fold

With 32 source mechanisms, the researchers counted **4,766** chains spanning two mechanisms, **14,872** spanning three and **40,015** spanning four: **59,653** in total. Every counted chain had at least one input compatible with all its domain conditions. Its domain guarantee could be assembled from existing proofs without another proof search. Distinct chains need not represent distinct physical effects, let alone distinct materials that have been built.

Growing the library from eight mechanisms to 32 took the two-mechanism count from a median of 175 to 4,766, roughly a 27-fold increase. A separate result translates more directly into a design decision. To find 100 direct connections with a verified feasible state, ranking by graph connectivity alone took an average of 15,166 candidates. Ranking by physical interface and domain compatibility took 455. That is a saving in candidates examined, not a measured reduction in laboratory time.

The [Chinese commentary](https://x.com/Phoenixyin13/status/2130442224378806548) calls this a second scaling law beyond model size. [Figure 5 of the preprint](https://arxiv.org/html/2611.41809v1#S2.F5) makes a narrower case: a proof can earn its keep in many more designs than the one for which it was written. For the stem, though, the decisive result would not be chain number 59,654. It would be watching the fibers turn as predicted in a bending specimen.
