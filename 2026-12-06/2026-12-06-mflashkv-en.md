# How MiniMax-M4 Kept Its 14.2 ms Token Time with KV History on SSD

[中文](2026-12-06-mflashkv.md) · December 6, 2026 · [Ryan Lee’s announcement](https://x.com/RyanLeeMiniMax/status/2129608621751505135) · [Paper](https://github.com/MiniMax-AI/MFlashKV/blob/main/docs/MFlashKV-MiniMax.pdf) · [Repository](https://github.com/MiniMax-AI/MFlashKV)

A coding agent can spend one turn reading a hundred thousand tokens of source and tool output, then receive a five-word instruction: “Run those tests again, please.” Reprocessing the whole history is wasteful. Keeping every session's history in expensive GPU memory is a costly way to avoid that work. MiniMax's MFlashKV asks a more useful question: if the history lives on SSDs, how early can the model tell the storage system which pieces to fetch?

![MiniMax's announcement graphic compares capacity costs and reports median output token time at 768 concurrent sessions](imgs/mflashkv/announcement.jpg)

*Source: [Ryan Lee / MiniMax Research](https://x.com/RyanLeeMiniMax/status/2129608621751505135). The left side estimates capacity prices. The right side measures serving latency under one workload, not the access speed of two storage devices.*

## Move the read earlier

The KV cache holds keys and values computed for earlier tokens, not the conversation text or the model weights. Sparse attention reads only some of that history at each step. A block skipped now can still matter later, so keeping the history and retrieving today's working set are different jobs.

MFlashKV keeps a compressed index in high-bandwidth memory (HBM). A trained selector chooses historical blocks **two layers ahead**. The later attention layer actually consumes that selection; it does not make a second, authoritative list after a speculative fetch. The accelerator can issue batched NVMe reads while the intervening computation runs. A late read still stalls decoding. The SSD hasn't become faster; the system has given it a head start. [Figure 7 and section 5 of the paper](https://github.com/MiniMax-AI/MFlashKV/blob/main/docs/MFlashKV-MiniMax.pdf) describe the corresponding model changes.

## Read the 14.2 ms number with its denominator

The team replayed recorded DeepSWE coding sessions. The average prompt in the replay was about 114,400 tokens, roughly 113,800 of them history. At 768 concurrent sessions, the cache still fit in HBM, so the team could compare an SSD-backed run against a genuine all-HBM baseline. [Section 8 and Figure 13](https://github.com/MiniMax-AI/MFlashKV/blob/main/docs/MFlashKV-MiniMax.pdf) report:

| Metric | All-HBM KV | MFlashKV with SSD-backed history |
|---|---:|---:|
| Median time per output token | 14.2 ms | 14.2 ms |
| Aggregate output throughput | 38,800 tokens/s | 38,500 tokens/s |

The medians matched. That doesn't establish identical tail latency, and neither number measures the wait for the first token. The more revealing result is **time spent waiting for reads**: 1.7% of decode time for MFlashKV, versus 23.4% for Janus on the same SSDs at that load. When comparing storage designs, it matters how much of a read is still outstanding at the moment attention needs the data.

## What the release gives you

The [public repository](https://github.com/MiniMax-AI/MFlashKV) contains an accelerator-driven NVMe I/O engine. It reads and writes 4 KiB blocks and provides paths for NVIDIA CUDA and Ascend 950 AIV. It isn't a plug-in that gives an arbitrary model the paper's results. The serving experiment also used an adapted model, cache scheduling and 32 SSDs across four nodes. The target takes exclusive control of the chosen NVMe controller; a system disk or a disk holding valuable files is the wrong place to try its write example.

The announcement estimates capacity at $220 per GB for HBM, $10–34 for host DRAM and $1.25 for SSD. Those figures explain the incentive to move history; they are not a forecast of the reduction in a serving bill. Before pricing drives, I'd measure how much history real requests reuse, then check the slowest requests' token times at peak load. A workload with little reuse is a different purchasing decision from this agent replay. This article checks the team's paper and release, not an independent cluster run.
