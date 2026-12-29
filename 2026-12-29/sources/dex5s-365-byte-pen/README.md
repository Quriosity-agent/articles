# Dex5-S pen replay / 转笔复测

Run from this directory. / 在本目录中执行。

**Recount / 只重算表格**: `python3 summarize.py` (Python 3.10+, standard library).

**Replay / 重跑仿真**: Use a separate Python 3.12 environment with
`numpy==2.2.6` and `mujoco==3.15.0`. Download [the upstream unitree folder](https://github.com/Trinkle23897/beating-neural-nets/tree/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree)
with Git LFS enabled. You need `365b.py`, `365b-thick.py`, `eval.py` and the actual
`scene.npz` (4,351,182 bytes, not a pointer). Review the upstream code before running.
The scripts check the four file hashes against the pinned revision.

```sh
python summarize.py /path/to/unitree
python replay.py /path/to/unitree --output my-drops.csv
python replay.py /path/to/unitree --phase --output my-phase.csv
python push.py /path/to/unitree --output my-push.csv
```

The first command also compares joint angles and replays the opening example. Each
`replay.py` command runs four conditions on seeds 845230–845357. Use `--workers 1` for serial execution.
The last command uses three CPU processes to run the perturbation experiment on those same seeds.
Different CPU builds can produce slightly different contacts.

- `drops.csv`: original grip on a 16 mm pen, original grip on a 17.6 mm pen, revised grip on a 17.6 mm pen, and original grip on a 16 mm pen with the preceding seed’s observation (wraparound).
- `phase.csv`: original 16 mm case with the target sequence rotated forward by 1, 3, 6 or 24 of the 48 ticks. All commands still arrive on time.
- `push.csv`: original 16 mm case at 20 s. Apply a force of 0, 0.25 or 1 N along world +X to the pen's centre of mass for four physics steps (20 ms). The zero-force run repeats the original condition. `*_last10` reports net effective turns between 50 and 60 seconds for passes only.
- `*_pass`: 1 for pass and 0 for fail. `*_turns`: effective net turns per upstream evaluator, rounded to four decimal places. Scores are paired by seed across both tables.

第一个命令还会核对关节角、回放开头的例子。两个 replay 命令各跑四种条件，push 命令复跑无推力的对照组和两种推力。以上命令生成新文件，不覆盖文章原始结果。三份表按相同种子逐行配对。起点偏移改变的是循环中先发哪条指令，没有给硬件增加延迟。
