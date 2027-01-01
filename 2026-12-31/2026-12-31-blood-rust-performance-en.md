---
source: https://x.com/Lovislexus/status/2138715563690237981
original_post: https://x.com/bebuu_ai/status/2138652653450043608
project: https://github.com/anomalyco/blood
benchmarks: https://github.com/anomalyco/blood-benchmarks
date: 2026-12-31
---

# Blood Beat Rust on Three Routes. How Much Faster Can the Same Chip Go?

[中文](2026-12-31-blood-rust-performance.md) · December 31, 2026 · [The post by @Lovislexus](https://x.com/Lovislexus/status/2138715563690237981) · [Original demo by @bebuu_ai](https://x.com/bebuu_ai/status/2138652653450043608)

From Priory Road to Trafalgar Square in London, both programs find a 7.04 km route. In the video, Blood has already drawn the route while Rust is still exploring side streets. The gap looks like a good two and a half seconds.

Undo the 2,000× slow motion and the gap is **1.282 milliseconds**. If I ran a routing service, I'd want to investigate. Before rewriting a Rust codebase in Blood, though, I'd want to know where those 1.282 milliseconds went.

So I tried an experiment on an M4 Pro. I didn't switch from Rust to Blood. I didn't even change compilers. Swapping two loops in a matrix multiplication brought the median from 107.426 milliseconds down to 8.578. Together the two examples raise a question: **Once a language can generate efficient machine code, how can the same chip still have so much speed to give?**

## Three wins in London. What did Blood do differently?

![First finish in the original video: 7.04 km on both sides, 3.073 ms in Rust and 1.791 ms in Blood](imgs/blood-rust-performance/priory-road.jpg)

*Frame from @bebuu_ai's video. Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The 2,000× label refers to playback. I read the medians from the finishes in the video; I did not rerun the London benchmark.*

The author reports running Dijkstra's shortest-path algorithm 21 times per route per language, including the work of tracing each step. Dividing the Rust median by the Blood median gives these ratios.

| Route | Rust | Blood | Speedup | Time saved |
|---|---:|---:|---:|---:|
| Priory Road → Trafalgar Square | 3.073 ms | 1.791 ms | 1.72× | 1.282 ms |
| Studholme Street → St Paul's | 2.014 ms | 1.496 ms | 1.35× | 0.518 ms |
| Richmond Road → Westminster Bridge | 3.954 ms | 2.865 ms | 1.38× | 1.089 ms |

[Blood](https://github.com/anomalyco/blood) compiles to native code. Like Rust, it uses ownership rules to catch a class of memory errors at compile time without a tracing garbage collector. [Blood's published benchmark configuration](https://github.com/anomalyco/blood-benchmarks) uses aggressive LLVM optimization for release builds. [Rust normally uses LLVM](https://rustc-dev-guide.rust-lang.org/backend/codegen.html) too. Those choices explain why Blood can compete with Rust. They don't identify what won this race.

Imagine the search examining the roads out of an intersection. Each time it discovers a shorter way to reach a neighbor, it updates a distance and adjusts a priority queue. To animate the search later, it also has to leave a record. Two programs can find the same route while inspecting different numbers of intersections or paying different costs per record.

Take tracing alone. One implementation might append an intersection ID to a preallocated array; another might allocate a new object per step and occasionally grow and copy a buffer. The maps could look identical. **Suppose** a query wrote 50,000 records and the difference were 25 nanoseconds per record. That would add up to 1.25 milliseconds, nearly the entire first margin. Both numbers are illustrative, not measurements from the author.

I couldn't locate both implementations, their build flags and per-run logs for this video. The first test I'd run would keep the graph and endpoints fixed, disable tracing, then restore it with identical record formats. I'd count visited intersections and queue operations in both versions. If the gap vanished without tracing, I'd start with the recorder. If the search did comparable work and the gap persisted, I'd compare memory layouts, cache misses and generated instructions.

The winner can change with the workload. In [independent M3 Max tests](https://www.rotecodefraktion.de/en/blog/blood-programmiersprache-rust-vergleich/), Blood sorted a million values by merge sort in 80.8 ms against Rust's 94.7 ms. On a parser, Blood took 65.7 ms and Rust took 54.7 ms. Three London routes are enough to make me curious about this particular implementation. They wouldn't decide my language choice for other programs.

## Hold the language fixed and swap two loops

Consider a task where it's easier to control the variables: multiplying square matrices of single-precision floats stored row by row. Both versions execute the same multiply-add statement. Only the two innermost loops trade places.

```c
// i-j-k: finish one output cell at a time
for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++)
        for (int k = 0; k < n; k++)
            c[i*n+j] += a[i*n+k] * b[k*n+j];

// i-k-j: reuse one value of A across a row of B
for (int i = 0; i < n; i++)
    for (int k = 0; k < n; k++)
        for (int j = 0; j < n; j++)
            c[i*n+j] += a[i*n+k] * b[k*n+j];
```

The first version finishes one output cell before starting the next. On a 512 × 512 matrix, stepping down a column of B jumps **2,048 bytes** each time. The second version holds one value of A and walks across rows of B and C. The next value is **4 bytes** away. The processor can use adjacent data it just fetched and update several neighboring outputs together.

I compiled both versions with Apple Clang 21.0.0 at `-O3` on an Apple M4 Pro and added Apple's Accelerate library as a third implementation. The handwritten loops use one thread. I set and read back single-thread mode for BLAS with [BLASSetThreading](https://developer.apple.com/documentation/accelerate/blassetthreading%28_%3A%29). I didn't pin a specific core. Each method got one warm-up per size and twelve measured runs, covering all six execution orders twice. Allocation, clearing the output and checking results were outside the timer.

| Matrix dimension | By cell, i-j-k | By row, i-k-j | Loop swap alone | Accelerate SGEMM |
|---|---:|---:|---:|---:|
| 500 | 93.862 ms | 8.064 ms | 11.64× | 0.193 ms |
| 512 | 107.426 ms | 8.578 ms | 12.52× | 0.188 ms |

These are medians. A fixed seed generated small multiples of 1/8 so every product and partial sum in this test could be represented exactly. I checked every output element against the first implementation after every call. All 262,144 outputs matched at size 512. Size 500 tests whether the effect survives a dimension that isn't a power of two.

**How much of that 12.52× comes from contiguous access?** Clang's optimization remarks said the first inner loop wasn't vectorized and the second processed four elements at a time. I rebuilt with both automatic vectorizers disabled. The two 512 cases took 102.307 and 21.315 ms, leaving a **4.80×** gap from the loop swap. Restoring vectorization took the row-wise version from 21.315 to 8.578 ms, another **2.49×** comparison.

Cache locality alone doesn't explain the whole result. Disabling vectorization also affects instruction selection, so the remaining 4.80× can't all be credited to the cache. Nor does comparing a tuned library against a textbook loop establish that an entire Mac has hundreds of times more performance waiting to be unlocked. A mature inference framework might already call the tuned library.

## Two kinds of microkernel, two different time budgets

An **operating-system microkernel** defines which mechanisms stay in the kernel and which services can run in user space. In [our look at EwokOS](../2026-12-13/2026-12-13-ewokos-en.md), the GPU service ran in user space. Replacing a service independently can be valuable when debugging a driver. Running a job also requires [communication between processes](https://docs.sel4.systems/Tutorials/ipc.html). Time to recover from a broken driver and time to finish a multiplication belong on different stopwatches.

Suppose a route takes 3 ms and only 0.1 ms on the critical path is removable operating-system overhead. Even eliminating all of it would give `3 / 2.9 ≈ 1.034` times the speed. To double performance through the OS alone, first identify where at least half the original time goes to work or waiting you can eliminate. This is a hypothetical bound, not a breakdown of the London video.

A **compute microkernel** is a small routine that performs the densest arithmetic over and over. In the [BLIS approach to matrix multiplication](https://www.cs.utexas.edu/~flame/laff/pfhp/week3-goto.html), outer loops arrange blocks to fit the cache. The inner routine holds a small tile of results in registers, repeatedly updates it and writes it back. Each fetch pays for more arithmetic.

At size 512 there was still a **45.63×** gap between my row-wise loop and Accelerate. That's a comparison of two complete implementations. It could include differences in blocking, packing, instruction selection and specialized hardware paths. Single-thread mode doesn't imply scalar instructions. I didn't isolate the contribution of any one microkernel.

There's also speed to be found without changing a multiply-add instruction. Imagine applying exposure, contrast and saturation to a 4K frame. If each pointwise pass reads a frame and writes a frame, that's six frame transfers. A fused pass can read once, do all three adjustments and write once. **Ideal traffic falls to one third. Time need not follow.** Caches may already absorb some traffic, and fusion can increase register pressure.

The [Roofline model](https://docs.nersc.gov/tools/performance/roofline/) helps frame the choice: for compute-bound work, ask how much arithmetic throughput is available; for bandwidth-bound work, ask how much useful work you get per byte. [FlashAttention](https://arxiv.org/abs/2205.14135) uses tiling to reduce transfers between high-bandwidth GPU memory and on-chip storage. Its original paper reported a 3× speedup in a particular GPT-2 training comparison and a 15% end-to-end speedup in a different BERT-large comparison. Different models, baselines and tasks don't yield a universal multiplier for kernel optimization.

## The most useful AI decision is what to change next

Two numbers from [the AlphaEvolve report](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) belong together. A better way to partition large matrix multiplications sped up a key Gemini kernel by **23%**. Total training time fell by **1%**. In a separate project, AlphaEvolve proposed a Verilog change that removed redundant bits in a matrix multiplication circuit. After verification, the change went into a subsequent TPU design. One result measures training time. The other is a hardware design outcome. They don't add up to one speedup.

If a step accounts for a fraction `p` of the original elapsed time and becomes `s` times as fast, with no overlap and everything else unchanged, overall speedup is:

```text
1 / ((1 - p) + p / s)
```

Make a kernel that accounts for 10% of the runtime ten times faster and a 100 ms job still takes 91 ms. Fuse the kernel into its neighbor so the intermediate output disappears, and speeding up the write of that intermediate result has little value. Measure again after every change.

I'd like to see an AI optimizer follow one real workload across several layers. Here's what that would look like for a routing service:

1. **Improve the experiment first.** Replay held-out commutes, river crossings and detours. Time graph loading, pure search, tracing and queueing under load separately. Check one-way streets, turn restrictions and total distance. Two legal routes of equal length needn't visit identical intersections.
2. **Ask whether the system can do less work.** On a stable network serving millions of queries a day, try [contraction hierarchies](https://ae.iti.kit.edu/download/contract.pdf). Precompute shortcuts that preserve shortest distances so each query visits fewer intersections. Charge the system for building the index, updating traffic weights and storing extra data. For a single daily query the economics may reverse.
3. **Let the remaining bottleneck pick the layer.** If search dominates, try queues, layouts and compiler options. If requests spend their time waiting, examine scheduling and interprocess transfers. Score candidates on tail latency, energy per query and errors as well as the median.
4. **Consider changing the chip last.** If the same memory access pattern remains expensive across software releases, cities and loads, let AI compare cache and prefetch designs in a simulator. Give hardware engineers the latency, power, area and verification costs together. A single video isn't a chip specification.

My near-term bet is on AI finding better algorithms, libraries and layouts for machines already deployed. The bigger long-term change would be a feedback loop in which software measurements inform the next chip, and chip designers can test how new software would use it before tape-out.

Now go back to London. If the product teaches students how Dijkstra works, recording every step is a feature. Removing the trace breaks the product. If the product gets passengers to Trafalgar Square, even Dijkstra is negotiable. **The performance ceiling depends on what the system has to deliver.** I'd settle that before choosing between Blood and Rust.

## Reproduction

[Matrix benchmark](sources/blood-rust-performance/matmul.c) · [Default timings](sources/blood-rust-performance/timings.csv) · [Timings without autovectorization](sources/blood-rust-performance/no-vectorize.csv) · [Our earlier test of smear, a Blood utility](../2026-12-30/2026-12-30-smear-ffmpeg-en.md)

Run on macOS 15 or later with the command-line developer tools installed. Round 0 in each CSV is the warm-up. Take the median of the next twelve rounds. The vectorization flags only affect the C translation unit being compiled. They don't rebuild Accelerate.

```bash
clang -O3 -std=c11 matmul.c -framework Accelerate -o matmul
./matmul
clang -O3 -std=c11 -fno-vectorize -fno-slp-vectorize matmul.c -framework Accelerate -o matmul-scalar
./matmul-scalar
clang -O3 -std=c11 -Rpass=loop-vectorize -Rpass-missed=loop-vectorize -c matmul.c -o matmul.o
```
