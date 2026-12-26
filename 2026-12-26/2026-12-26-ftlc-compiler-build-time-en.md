---
date: 2026-12-26
type: article
---

# FTLC Builds RocksDB in 1.98 Seconds. How Much Faster Can a Coding Agent Go?

[中文](2026-12-26-ftlc-compiler-build-time.md) · December 26, 2026 · [Rysana’s announcement](https://x.com/rysana/status/2136552385015349402) · [Official benchmarks](https://rysana.com/ftlc) · [Source reviewed: 0.4.25](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/readme.md)

A coding agent changes one line in a database. How long until it knows whether the fix worked?

Two seconds after you open Rysana’s demonstration, FTLC has finished. The GCC row has more than nineteen minutes to go. It looks as though an agent could try over five hundred fixes with FTLC while GCC finishes one. But if the agent changed only one line, **why would it rebuild the entire database on every attempt?**

FTLC, the Faster Than Light Compiler, is an interesting way to examine the difference between turning a whole source tree into an executable and getting reliable feedback on a small edit.

## What did 1.98 seconds, 405× and 1.21× measure?

The [timer on the product page](https://rysana.com/ftlc) replays recorded timings from the moment the page opens. It shows a clean RocksDB build labeled `-O3`. Your browser isn’t compiling RocksDB.

| Tool | Time shown | Seconds | Time divided by FTLC’s |
|---|---:|---:|---:|
| FTLC | 1.98 seconds | 1.98 | 1 |
| GCC 16 | 19 min 7 sec | 1,147 | About 579× |
| Clang 23 | 15 min 57 sec | 957 | About 483× |

The **405×** figure on the same page is a different statistic: the geometric mean of build speedups over GCC 16 across multiple projects. **1.21×** describes how fast the resulting programs ran. The reported size ratio of 1.74 means the FTLC binaries were about 57% as large as the comparison binaries. None of this says database queries ran 405 times faster.

The most important detail is in the caption. GCC and Clang each ran on one thread. [FTLC’s command-line reference](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/docs/command-line.md#L30-L36) lists a default of one thread per core, adjustable with `-j`. The demo doesn’t specify the actual FTLC thread count. I wouldn’t assume it used every core, or treat 579× as a comparison at equal CPU budgets. To isolate the architectural contribution, I’d want two more runs: one thread each, then the same whole machine available to each build.

## A thousand files include the same header

Imagine a thousand C++ source files including a common header full of strings, containers, logging wrappers and templates. Separate compilation lets a team distribute work across machines. After a small edit, the build system can often rebuild one file and relink. The price is most visible on a clean build, when many translation units process the same declarations and templates.

FTLC coordinates the sources passed in one invocation inside one process. Its [design notes](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/docs/differences.md#L6-L13) say it reads each header once. It ships its own libraries and runtime and emits machine code directly. A whole-program invocation can avoid handing individual files off to an external assembler and linker. That gives it opportunities to cut repeated reads, intermediate files and handoffs between processes.

The same header can still mean different things under different macro definitions. Reading it once doesn’t mean every template gets instantiated only once. And mature GCC and Clang builds often use precompiled headers, unity builds, parallel jobs and caches. The baseline worth beating is the tuned command a team already uses.

## The engineering tradeoff inside util.o

Suppose one team builds a component called `util.o` and hands it to another team to link. FTLC accepts a familiar pair of commands:

```sh
ftlc -c util.cpp -o util.o
ftlc main.cpp util.o -o app
```

Look at [the code that serializes a compilation unit](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/src/driver/main.cpp#L2050-L2064). After the predefined macros, header records and symbol summaries comes a field named `source`. Its value is the source text. At the final step [the driver](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/src/driver/main.cpp#L3790-L3817) gathers the recovered units alongside fresh source inputs and calls the compiler on the collection.

That matters in two places:

1. **What you ship.** The [documentation](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/docs/command-line.md#L16-L26) says these objects and their archives carry source text, absolute paths and command-line definitions. Don’t send one to a contractor under the assumption that it contains no source. The warning concerns intermediates, not a claim that the finished executable contains all your source.
2. **What you can bring in.** A vendor that supplies only a precompiled static library leaves you without the source FTLC expects. An application that loads plugins with `dlopen` faces another obstacle. Extending the compiler with FTLC plugins is a different operation from loading a third-party library into the finished application.

Take the same audio algorithm into two products. An offline batch processor whose source you control is a plausible trial. In a workstation that has to load commercial plugins, compiling the core in one second still leaves the expensive compatibility problem unresolved.

## How many more attempts does an agent get?

Give the headline number every advantage. Suppose every build really does get 405 times faster. Everything else takes just as long, and each step waits for the previous one.

![Two 100-second workflows: 9.78 times faster when builds take 90 percent, 1.05 times faster when they take 5 percent](imgs/ftlc-compiler-build-time/loop-en.svg)

In the first loop, the build takes 90 seconds. Editing, testing and interpreting the result take ten. The new loop takes 10.22 seconds. In the second loop, the build took only five seconds to begin with. The other 95 seconds went to testing and evaluation. It still takes 95.01 seconds. Starting from 36 attempts per hour, the first team could theoretically reach about 352 attempts. The second gets about 38.

One feature may be more useful to an agent than the headline number. The compiler can [report facts about individual functions](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/docs/command-line.md#L45-L56), including possible allocations, exceptions and system calls. Suppose an agent edits an audio callback that must never allocate memory while processing sound. If the report points to an allocation introduced by a new string concatenation, the agent can reject that candidate before running the entire audio regression suite.

That report is a way to surface certain mistakes earlier. It can’t replace latency measurements or establish that the audio is correct.

## How I’d test it on a Mac

The [changelog](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/docs/changes.md#L3-L24) puts the first release, 0.4.22, on December 25. Version 0.4.23 added executables for ARM64 Linux and macOS. At 0.4.25, the version reviewed here, the project still labels its Apple silicon build experimental and identifies x86-64 Linux as its best-supported platform. The homepage timings aren’t a Mac mini benchmark.

I’d pick a command-line tool with all its sources available and outputs we can check. Fix the inputs, tests and optimization goals. Verify compatible behavior first, then time three different things:

| Change | Stop the clock when | Question |
|---|---|---|
| Remove build products and disable compiler caches | An executable is ready | How much does a clean build save? |
| Edit one implementation file, then try a shared header separately | The first relevant tests finish in each case | How does an ordinary edit compare with widespread invalidation? |
| Give an agent a real bug | The original release toolchain and regression suite pass | Did the savings reach delivery? |

Read the [compatibility notes](https://github.com/rysana-os/ftlc/blob/9100b970363dee285913c3fffadda33a41986435/docs/differences.md) before choosing the fixtures. The same seed can produce different random sequences. Builds without `-g` omit symbol and unwind tables by default. For a workload using random inputs, save the inputs to a file first. For a size comparison, match debug information and diagnostic capabilities.

**I’d give FTLC a turn screening candidate changes and keep the established toolchain for final acceptance.** If the first answer after a one-line change still comes from the same ninety-second integration test, that test is where I’d spend the next optimization budget.

*Scope: the post appeared at 19:59 UTC on December 25, 2026, already December 26 in Sydney. I reviewed the official demo, documentation and 0.4.25 source. Rysana reported the RocksDB and cross-project results. I did not reproduce those benchmarks locally. The chart illustrates two calculated scenarios.*
