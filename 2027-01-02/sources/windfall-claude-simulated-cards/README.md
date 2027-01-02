# Breaking Windfall's drivers on purpose / 故意改坏 Windfall 的驱动

Tested with [Windfall](https://github.com/geerlingguy/windfall) `8607fbd713211e6e2e3b6c0801b269196ab97c3d` on an M4 Pro Mac mini, macOS 27.2.1, Homebrew LLVM 22.1.5. No graphics card, no installed driver. / 不需要显卡，也不用安装驱动。

| File / 文件 | What it is / 内容 |
|---|---|
| `run-on-a-mac.patch` | What the checks needed to run on this Mac / 在这台 Mac 上跑检查所需的改动 |
| `mutate.py`, `explain.py` → `amd-start-up-mutations.csv` | One break at a time in `amdgpu/gfx11.cpp` (Navi 32) / 每次改坏 AMD 启动代码的一处 |
| `mutate_nvidia.py` → `nvidia-header-mutations.csv` | Two neighboring fields swapped in `nvidia/gsp_abi.hpp` / 每次对调头文件里相邻的两个字段 |
| `saxpy.metal`, `compile_all.py` → `cycles-5.1.2-kernels.csv` | Metal programs compiled for four kinds of cards / 把 Metal 程序编成四类显卡的机器码 |
| `commits-per-day.csv` | Commits without merges, by author and UTC day / 每天的提交数，不含合并 |

## Run it again / 重跑

Use a copy of the repository for this, not one you work in. / 请用单独的副本。

```sh
git clone https://github.com/geerlingguy/windfall lab
git -C lab checkout 8607fbd713211e6e2e3b6c0801b269196ab97c3d
git -C lab apply "$PWD/run-on-a-mac.patch"
(cd lab && ci/gfx11_sim.sh)     # downloads the Linux headers, then runs the unchanged simulator
python3 mutate.py lab lab/build/linux-pm-v6.18 work-amd amd.csv --jobs 8        # about 10 minutes
python3 explain.py lab lab/build/linux-pm-v6.18 work-explain explain.csv
python3 mutate_nvidia.py lab work-nvidia nvidia.csv --jobs 8                    # about 4 minutes
```

`delete` leaves out one register write. `driver` moves one register's offset up by one in the driver only. `both` makes the same mistake in the driver and the simulated card, as a wrong shared header would. The last two columns of the AMD table come from `explain.py`: how often a write ran in the simulator, and how often it changed the register's value.

`delete` 漏掉一次写入；`driver` 只把驱动里的地址加一；`both` 让驱动和模拟显卡一起加一，相当于共用的头文件写错。AMD 表的最后两列说明这次写入在模拟时跑了几次、有几次真的改变了数值。

For Blender's Cycles, build Windfall's compiler first (`aco/build.sh`, with `WINDFALL_NAK=1` for Nvidia cards), then:

```sh
S=/Applications/Blender.app/Contents/Resources/5.1/scripts/addons_core/cycles/source
xcrun -sdk macosx metal -std=metal3.1 -ffast-math -D__KERNEL_METAL_APPLE__ -D__KERNEL_METAL_MACOS__=27 \
  -I$S -c $S/kernel/device/metal/kernel.metal -o cycles.air
python3 -I compile_all.py PATH/TO/windfall-aco cycles.air PATH/TO/llvm-dis cycles.csv 11,12,sm86,sm120 --jobs 4 --timeout 250
```

Running the 156 `both` cases a second time gave the same result every time. / 156 个 `both` 又跑了一遍，结果逐条相同。

The snippets of driver code in the tables and the patch are Windfall's: MIT for the drivers, the simulators and `ci/`, GPL-3.0-or-later for `compiler/air2nir.c`. / 表格和补丁里的代码片段来自 Windfall：驱动、模拟器和 `ci/` 是 MIT，`compiler/air2nir.c` 是 GPL-3.0-or-later。
