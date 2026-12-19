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

A theorem can reach the executable bytes and still depend on assumptions. Agreement between the processor model and actual hardware is tested. [What the project trusts](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)

## Why not just extend Rust?

**You can.** If the goal is to prove a contract for one Rust function, changing languages needn’t be the first step. [Verus](https://github.com/verus-lang/verus) and [Creusot](https://github.com/creusot-rs/creusot) let developers prove properties of the Rust code they support. [Kani](https://github.com/model-checking/kani) offers bounded model checking. The tools differ in the language features they handle, the work they ask of developers and the scope of their conclusions.

Even replacing the backend doesn’t require a new language. The [rustc development guide](https://rustc-dev-guide.rust-lang.org/backend/codegen.html) describes LLVM as the usual backend, not the only option. The hard part is that proving a property of a function doesn’t automatically prove that every subsequent optimization preserves it. Extending the guarantee to the executable takes additional work.

The advantage I see in building a separate toolchain is the freedom to decide two things together: what an expression promises, and what the backend must preserve. When adding verification to an existing Rust project, you usually want to keep the original behavior. A new language lets you try different defaults. Consider a single array index.

### One row of pixels, three rules

Suppose `row` is a slice of grayscale pixels. What happens if we write `row[i]` and the index is out of bounds?

| Who handles the expression? | What happens to the bounds check? |
| --- | --- |
| Standard Rust | Safe indexing panics on an invalid index. The compiler can remove a redundant check when it knows the index is valid. |
| Rattle’s Rust dialect | Indexing can retain a runtime check. An invalid index triggers a panic that aborts the process. A memory safety proof doesn’t rule that out. |
| Native Rattle with proofs enabled | Ordinary indexing creates a proof obligation: `i < row.len()` must hold whenever execution reaches this point. Without a proof, verification cannot succeed. |

If the index comes from a user, no theorem makes it valid by default. The program still has to decide what to do with an out-of-range coordinate. Say we want black outside the image. Check the range first and read the pixel only in the valid branch. That decision defines the appearance of the border and gives the proof something to work with.

I tried two versions of [slice indexing in Rust](https://doc.rust-lang.org/book/ch08-01-vectors.html):

```rust
#[no_mangle]
pub fn read(row: &[u8], i: usize) -> u8 {
    row[i]
}

#[no_mangle]
pub fn read_or_black(row: &[u8], i: usize) -> u8 {
    if i < row.len() { row[i] } else { 0 }
}
```

On Apple Silicon, I compiled both functions with `rustc 1.95.0` and `--edition=2021 --crate-type=lib -O --emit=asm`. Each had just one index comparison. The out-of-range branch in the first led to `panic_bounds_check`; the second returned zero. **Rust had already eliminated the redundant check.** A Rattle version would still have to implement the decision to return black. This was an inspection of Rust assembly, not a performance comparison between languages.

### If the rules differ, why accept .rs files?

[Rattle’s Rust dialect](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/dialect/README.md) gives existing code a way in. The Rattle compiler reads `.rs` files in that dialect by default. The front end translates the dialect into ordinary Rattle so the borrow checker, proof system and backends don’t each need two sets of rules. Modules in the two modes can call each other.

That’s a long way from supporting every Rust project unchanged. For instance, you can’t write a Rattle contract directly in a `.rs` file. Rename it to `.rt`, add `#![dialect(Rust)]` to keep dialect behavior, and then write the contract. Or adopt the native rules: in addition to checking indices, [ordinary integer addition requires a proof that it won’t overflow](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md#L199-L213). If wrapping is what you meant, say so with `wrapping_add`.

## Three different clocks

The [project overview](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/README.md) gives two speed targets: debug builds ten times faster than Rust and less than 100 milliseconds from an incremental edit to a binary. Both concern the first row below.

| What do you time? | What determines the result? |
| --- | --- |
| Edit to executable | How much compilation has to be redone and what can be reused |
| Edit to verified build | Building, finding and checking proofs, and sometimes revising the implementation or contract |
| Time to process one frame | Instructions, memory access, algorithm and hardware |

Verification costs time. The [build instructions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-without-proofs) explicitly offer `--unproved` for the fastest iteration, at the cost of the guarantees. Suppose compilation falls from ten seconds to one. That saves nine seconds. If you then spend another thirty seconds waiting for a proof, the verified result arrives later. That’s arithmetic, not a benchmark.

A team asking AI to optimize a decoder repeatedly might save time elsewhere. A stable reference specification lets the team check each revision against the same standard, potentially saving engineers from reviewing the same class of mistakes over and over. I’d hold hardware and acceptance criteria fixed, then measure total time to acceptance, human review hours and throughput of the finished decoder. **Compiler speed alone can’t tell us how many useful changes a team can accept in a day.**

## How can 98% of tests pass when only a quarter of inputs match?

These numbers come from [a separate migration of the Messages API from Python to Rust](https://www.anthropic.com/research/migrating-api-to-rust). They aren’t a Rattle benchmark. The first version of the core request path took about a week to write. By April, the Rust version passed about 98% of its tests. When the team ran production requests through both input pipelines, the initial match rate was about 24%.

![Production input parity starts at 24%, briefly falls to 6.5% and climbs to 99.6% as fixes roll out](imgs/rattle-verification/parity.png)

*Source: [Migration report, Figure 6](https://www.anthropic.com/research/migrating-api-to-rust). The comparison covers input checks, settings and prompt construction. It doesn’t say that three quarters of users got bad answers.*

A test case gets one vote. A bug in a common path gets thousands of votes in live traffic. The report gives a small example: one implementation escaped a character in a JSON tool call, while the other wrote it directly. The parsed values agreed. The prompts going to the model could differ by a few bytes.

I tried this with one JSON serializer. I used a single field called `tag`, set its value to the clapperboard character (U+1F3AC) and omitted optional spaces. With ASCII escapes, the output took **22 bytes**. Written directly in UTF-8, it took **14 bytes**. Both decoded to the same object. This reproduces the encoding difference, not the migration.

Ask an AI to prove that both versions parse to the same object and either representation passes. Require byte-for-byte agreement with the previous input pipeline and one has to change. Production traffic revealed a distinction worth specifying.

The migration team also ran the model once and replayed the same output through the other implementation. That kept natural variation between replies from masquerading as a migration bug. I’d use this technique alongside formal proofs. **Watch real workloads to discover questions nobody thought to ask. Turn the important, stable answers into rules a machine can check repeatedly.**

## What did the other demos establish?

[The screenshot in the post](imgs/rattle-verification/post.jpg) lists goals. The repository also includes two quite different kinds of evidence.

- **Self-hosting, Linux and Doom.** The compiler rebuilds itself, with a byte-for-byte check on the final two optimized builds. Separate exercises on the [x86 model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-examples/README.md) boot Linux, boot another Linux in a virtual machine and run Doom for 70 frames. Executing those programs doesn’t prove they are bug-free.
- **More than 230,000 theorems.** The [AnTT math library notes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/mathlib/README.md) describe translating and checking existing Lean work. The Generalized Riemann Hypothesis example for Dirichlet L-functions also uses an existing proof, which the repository flags as not yet peer-reviewed. This demonstrates the scale of proof the checker can handle.

The post also connects Rattle to a version control system called Scion. The [engineering team reports](https://www.anthropic.com/research/redesigning-source-control) that daily merged changes rose from roughly 2,500 in May 2026 to more than 30,000 in September. Scion manages changes at that scale. Rattle explores how to check programs. Faster AI coding makes both problems pressing, but the published accounts don’t establish that the Rust migration prompted the creation of Rattle.

## Where I’d start

I wouldn’t rewrite a Rust service in Rattle today. This research preview targets only x86-64 Linux, the language and standard library are incomplete, and the authors advise against production use. I reviewed the published code, contracts and engineering reports. I didn’t rebuild the compiler or independently recheck the full proofs.

For a decoder that AI will optimize repeatedly, I would invest in a short, slow reference implementation that a reviewer can understand. Let the alternatives compete against that standard, then compare throughput and memory. For a rapidly changing API, I’d keep production replay to find behaviors nobody thought to put in the contract.

That changes where I’d spend my code review time. An AI might eventually write thousands of lines of vectorized code and the accompanying proofs. The most valuable question in the review could be just one sentence: **If the file is corrupt, why do we let the program tell the user to try a bigger buffer?**
