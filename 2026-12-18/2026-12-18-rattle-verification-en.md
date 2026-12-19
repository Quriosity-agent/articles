# Will Rattle Replace Rust? Who Checks the Code AI Writes?

[中文](2026-12-18-rattle-verification.md) · December 18, 2026 · Analysis

A ray hits two walls at exactly the same distance. One is red, the other blue. What color should the pixel be?

A renderer could take the color of whichever wall it encounters first. Then somebody speeds up the program by changing the order in which it visits objects, and a thin blue line appears on the wall. Which version has the bug?

When I read [Julian’s post about Rattle](https://x.com/tyay2015/status/2133952811528565130), my first question was why Anthropic had built a language so much like Rust right after moving a critical API to Rust. The ray tracer in the repository gives a better reason to care about Rattle than the headline compilation targets do. **Before a machine can check whether an optimization changed the answer, somebody has to say which answers are acceptable.**

## A proof that turned up 64 overlaps

![Sunlight falls across a leather chair and shelves in the room scene from the Rattle ray tracer](imgs/rattle-verification/room.jpg)

*Source: [Rattle’s ray tracer example](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md). This is room. The overlaps discussed below were in a different scene called town.*

The example has two implementations. One follows the mathematical description closely. The other groups objects in a hierarchy of bounding boxes so a ray can skip whole groups it cannot hit. It also uses vector instructions and multiple threads. It has good reasons to visit objects in a different order.

To prove convergence under stated conditions, the team first had to exclude scenes with ambiguous answers. One requirement: where two shapes share an exposed face, they must agree on the material. Otherwise a ray could hit both colors at once and the mathematical description itself wouldn’t settle the question.

Checking that rule revealed **64 places** in `town` where differently colored shapes shared a sliver of surface. In `hall`, **675 shapes** reflected all the light in at least one color channel, violating a separate absorption requirement. The team fixed the scenes and built a checker that runs before rendering. All five examples now pass. [Scene assumptions and findings](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md#L191-L197)

The authors set out to check a program and ended up fixing the artwork. There’s a limit to what we can infer about the image above, though. The team proved a convergence property for an idealized specification and showed that the floating-point implementations satisfy that specification. Those results don’t give us an error bound for every pixel in this particular picture.

## From a function to machine instructions

Rattle is a dependently typed systems language that borrows heavily from Rust’s syntax, ownership and borrowing rules. Two words in [the project overview](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/README.md) are worth remembering. A `requires` clause states what must hold before a call. An `ensures` clause says what the function promises on return. AnTT is the companion system for expressing those contracts and checking proofs.

Take a more familiar assignment. You ask an AI to speed up a decompressor. How do you know it hasn’t started accepting corrupt files?

The [zlib example](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/zlib/README.md) keeps a slow, readable reference decoder of about 500 lines. Three implementations of compression and decompression answer to the same specification. One even includes handwritten AVX-512 assembly.

| What do we want to know? | What does the contract require? |
| --- | --- |
| Can we recover the original after compression? | Given enough output space, the reference decoder must recover the input from the compressed data. |
| What if the optimized decoder reports success? | The bytes it wrote must match what the reference decoder returns. |
| Must it report a corrupt file as invalid? | No. The contract also permits a buffer-too-small error for malformed input. |

The last row is the one I’d bring to a review. Suppose the product has to distinguish “allocate a larger buffer” from “download the file again.” A fully verified implementation could still give the user the wrong advice. It’s the contract that needs work.

What does verification down to machine code mean here? Follow [the compiler pipeline](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md):

1. The front end translates source code into an intermediate representation called MIR. For now, we trust this translation.
2. The compiler turns contracts into statements to prove about MIR. The borrow checker handles some obligations. Others need proof tactics or handwritten proofs.
3. The verified backend must show that turning MIR into an executable preserves the promised behavior under formal models of x86 and Linux.

A theorem can reach the executable bytes and still depend on assumptions. Agreement between the processor model and actual hardware is tested. There’s also a development option, `--unproved`, that skips the proofs and gives up the guarantees. [What the project trusts](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)

## How can 98% of tests pass when only a quarter of inputs match?

These numbers come from [a separate migration of the Messages API from Python to Rust](https://www.anthropic.com/research/migrating-api-to-rust). They aren’t a Rattle benchmark. The first version of the core request path took about a week to write. By April, the Rust version passed about 98% of its tests. When the team ran production requests through both input pipelines, the initial match rate was about 24%.

![Production input parity starts at 24%, briefly falls to 6.5% and climbs to 99.6% as fixes roll out](imgs/rattle-verification/parity.png)

*Source: [Migration report, Figure 6](https://www.anthropic.com/research/migrating-api-to-rust). The comparison covers input checks, settings and prompt construction. It doesn’t say that three quarters of users got bad answers.*

A test case gets one vote. A bug in a common path gets thousands of votes in live traffic. The report gives a small example: one implementation escaped a character in a JSON tool call, while the other wrote it directly. The parsed values agreed. The prompts going to the model could differ by a few bytes.

I tried this with one JSON serializer. I used a single field called `tag`, set its value to the clapperboard character (U+1F3AC) and omitted optional spaces. With ASCII escapes, the output took **22 bytes**. Written directly in UTF-8, it took **14 bytes**. Both decoded to the same object. This reproduces the encoding difference, not the migration.

Ask an AI to prove that both versions parse to the same object and either representation passes. Require byte-for-byte agreement with the previous input pipeline and one has to change. Production traffic revealed a distinction worth specifying.

The migration team also ran the model once and replayed the same output through the other implementation. That kept natural variation between replies from masquerading as a migration bug. I’d use this technique alongside formal proofs. **Watch real workloads to discover questions nobody thought to ask. Turn the important, stable answers into rules a machine can check repeatedly.**

## Three claims worth separating

The key word in [the original screenshot](imgs/rattle-verification/post.jpg) is “aims.” Several different experiments are being discussed as if they belonged on a single scorecard.

- **Ten times faster and 100 milliseconds.** The first is a target for debug builds relative to Rust. The second is a target for incremental edits to produce a binary. Neither promises tenfold runtime speed or completion of every proof in 100 milliseconds.
- **Self-hosting, Linux and Doom.** The compiler rebuilds itself, with a byte-for-byte check on the final two optimized builds. Separate exercises on the [x86 model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-examples/README.md) boot Linux, boot another Linux in a virtual machine and run Doom for 70 frames. Executing those programs doesn’t prove they are bug-free.
- **More than 230,000 theorems.** The [AnTT math library notes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/mathlib/README.md) describe translating and checking existing Lean work. The Generalized Riemann Hypothesis example for Dirichlet L-functions also uses an existing proof, which the repository flags as not yet peer-reviewed. This demonstrates the scale of proof the checker can handle.

The post also connects Rattle to a version control system called Scion. The [engineering team reports](https://www.anthropic.com/research/redesigning-source-control) that daily merged changes rose from roughly 2,500 in May 2026 to more than 30,000 in September. Scion manages changes at that scale. Rattle explores how to check programs. Faster AI coding makes both problems pressing, but the published accounts don’t establish that the Rust migration prompted the creation of Rattle.

## Where I’d start

I wouldn’t rewrite a Rust service in Rattle today. This research preview targets only x86-64 Linux, the language and standard library are incomplete, and the authors advise against production use. I reviewed the published code, contracts and engineering reports. I didn’t rebuild the compiler or independently recheck the full proofs.

For a decoder that AI will optimize repeatedly, I would invest in a short, slow reference implementation that a reviewer can understand. Let the alternatives compete against that standard, then compare throughput and memory. For a rapidly changing API, I’d keep production replay to find behaviors nobody thought to put in the contract.

That changes where I’d spend my code review time. An AI might eventually write thousands of lines of vectorized code and the accompanying proofs. The most valuable question in the review could be just one sentence: **If the file is corrupt, why do we let the program tell the user to try a bigger buffer?**
