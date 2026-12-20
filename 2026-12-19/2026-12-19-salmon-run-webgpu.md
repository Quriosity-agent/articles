---
source: https://x.com/petergostev/status/2134354362520723467
canonical: https://github.com/petergpt/salmon-run
date: 2026-12-19
---

# Salmon Run：9 张贴图怎么撑起一条能游的河？再算算那 193 美元

[English](2026-12-19-salmon-run-webgpu-en.md) · 2026 年 12 月 19 日 · [开源公告](https://x.com/petergostev/status/2134354362520723467) · [在线试玩](https://salmon.petergostev.chatgpt.site/) · [30 秒实录](https://salmon.petergostev.chatgpt.site/film.html) · [GitHub](https://github.com/petergpt/salmon-run)

一块已经切好的三文鱼排逆流而上。镜头正好卡在水线上，鱼肉上半截带起一串水珠，下半截透过青绿色的水，轮廓错开了一点。整个画面里最不合常理的是主角，最让人信服的却是它碰到水的那一瞬间。

![半截鱼排跃出水面，水线以下仍能看见鱼肉和河床](imgs/salmon-run-webgpu/leap.jpg)

Peter Gostev [12 月 18 日发了演示](https://x.com/petergostev/status/2133740637417591225)，第二天又放出了源码。按他的描述，起点是一张 AI 把三文鱼洄游画成鱼排洄游的图片。现在你可以自己掌舵，按住 E 潜到倒木下面，按空格跃出急流，松手就顺水漂。

我翻了[这次发布的代码](https://github.com/petergpt/salmon-run/tree/47a7e3463c0968861c001becc584ace90245aae0)，想弄清楚两件事：这样的画面要生成多少张图？作者说在 Codex 里用 GPT-6.3 Astra 做游戏，按 API 价格折算只花了 193 美元，这笔钱究竟买到了什么？

## 先把那段电影拿掉

仓库里有一个 22 MB 的 MP4，很容易让人怀疑，漂亮的河是不是预先拍好的背景。看 [build.py](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/build.py) 就能做个干净的区分：单文件版把脚本、着色器、贴图和河流声打进 HTML，电影按钮另外指向网上的短片。断开网络，单文件版仍能玩，短片则需要联网。

我按构建脚本实际选取的文件类型统计了 [assets 目录](https://github.com/petergpt/salmon-run/tree/47a7e3463c0968861c001becc584ace90245aae0/assets)。进入游戏的位图共 **9 张，合计 12,934,075 字节，约 12.9 MB**。这里不算网页图标、社交分享图和演示视频，也不代表作者在开发过程中只生成过九次图片。

| 文件 | 张数 | 用途 |
|---|---:|---|
| `king.webp`、`salmon.webp` | 2 | 鱼肉切面的颜色和脂肪纹理 |
| `rock.jpg`、`gravel.jpg` 和各自的法线图 | 4 | 岩石与河床表面，法线图让光照显出凹凸 |
| `canopy.jpg`、`froth.jpg`、`swell.jpg` | 3 | 林冠、泡沫和水波细节 |

![鱼排近景中可以看清弯曲的白色脂肪纹理和湿润表面](imgs/salmon-run-webgpu/cut.jpg)

作者在[制作说明](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/DEVELOPMENT.md#credits)里把鱼肉纹理归给 ImageGen，环境素材来自 Poly Haven。真正把这两张鱼肉图变成一群会游泳的鱼排，还需要解决一件图像模型不必负责的事：**玩家突然转向时，哪一段肉先弯，哪一段还留在水里？**

## 一次入水，三套计算

**先让鱼排弯起来。** [geometry.js](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/geometry.js) 把身体沿长度分成 96 段，[motion.js](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/motion.js) 用 97 个沿身体排列的局部坐标架描述姿态。转弯会占用一部分尾部可弯曲的幅度，离水后还保留摆动惯性。判断鱼排和水面在哪儿相交时，代码沿用绘制鱼肉的切面轮廓和姿态。鱼排一侧先入水，水花才有理由从那一侧冒出来。

**再让水记住刚才发生的事。** [GPU 管线](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/gpu.js)给水面模拟分配了 640 × 1280 的网格。[solver.wgsl](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/solver.wgsl) 读取前一时刻的状态，沿流速回溯，结合鱼排穿过水面的面积变化和入水动量，更新波动和泡沫。石头背水面另有旋涡。水面那层短命的白沫与水下缓慢上浮的气泡分开处理，鱼排游走后留下的痕迹也就不会同时消失。

![鱼排落水后，白色水花和细碎气泡留在身后](imgs/salmon-run-webgpu/splash.jpg)

**最后才轮到相机。** [water.wgsl](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/water.wgsl) 处理反射和折射。贴着水面看，天空和树林的倒影会变强。潜到下面仰视，超过临界角的那部分水面又成了镜子。程序还要防一个穿帮：一道折射采样跨过鱼肉边缘、落到更远的河床上，可能把同一块鱼排画出重影。代码会再检查一次采样位置与深度是否吻合。

![水下视角中，画面中央的鱼排映在上方起伏的水面](imgs/salmon-run-webgpu/dive.jpg)

这是一套为河流镜头挑选的近似。运动控制里的[基础水流](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/play.js)、GPU 上的局部波动和相机看到的光学效果各有自己的计算。它没有求解整条河里每一立方厘米水的运动。最值得学的是取舍：把精度留给鱼肉碰水的边界、离开后的尾迹，以及镜头穿过水线的瞬间。

## 河道向前延伸，画质可以退一步

![俯视河道，鱼群分散在礁石和白色急流之间](imgs/salmon-run-webgpu/shoal.jpg)

[reach.js](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/src/reach.js) 在浏览器的后台线程里生成下一段河谷和植被，把网格、障碍物和地形数据交回主线程。仓库里能数到 13 个 WGSL 文件。Python 负责拼装和提供文件，游戏运行时由 JavaScript 和 WebGPU 接手，玩家不需要填模型 API 密钥。

我在 Node.js 22.22.3 下跑了提交 `47a7e34` 的两项测试：

- [运动压力测试](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/tests/gauntlet.cjs)：漂流、冲刺、逆流、急转、触控和反向操作，分别模拟 24 Hz、60 Hz 和混合间隔，18 组都通过。以冲刺为例，三组都记录到 62 次跳跃。
- [自动画质测试](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/tests/quality.cjs)：单次 800 毫秒卡顿不会触发降档。连续两个 1.2 秒窗口都慢且负载高才降档，恢复则要连续七个窗口有余量。

降档时，画面每个方向的像素数最多减 18%，反射缓冲区变小，雾、景深和泛光减少采样。水面模拟、鱼排模型和操控仍然保留。这样，电脑一忙，玩家首先损失的是画面细节，而不会突然发现同一个弯过不去了。

测试用的是模拟输入，运动脚本还跳过了喷溅等效果。**这 18 组结果不能用来声称某款电脑实测跑到了 60 帧。** 文中五张图均截自作者的[游戏内录屏](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/media/salmon.mp4)，并非本机性能测试截图。

## 193 美元里，最贵的是读过的内容

作者的[成本表](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/DEVELOPMENT.md#game-development-cost)覆盖截至 12 月 18 日的主会话和 7 个开发智能体，共 2,158 次请求。按表中列出的当时单价复算：

| 类别 | Token 数 | 每百万单价 | 费用 |
|---|---:|---:|---:|
| 未缓存输入 | 4,081,895 | $8 | $32.66 |
| 缓存输入 | 318,365,644 | $0.40 | $127.35 |
| 输出 | 831,507 | $40 | $33.26 |

先用未取整的金额相加，结果是 **193.26 美元**。输入中 98.73% 命中缓存，单价只有普通输入的二十分之一，仍占总费用约 66%。如果请求长度和输出完全不变，唯独所有输入都按未缓存价计费，等价成本会变成 **2,612.84 美元**。这是反事实计算，不能当成另一张真实账单。

因此，想复刻这个预算，除了看模型会不会写水面着色器，还得看几千轮开发里有多少上下文可以按缓存价复用。作者没有公开逐次请求日志供本文审计。这份估算也不含短片拍摄、剪辑、配乐、视频导出、仓库打包和单独的工具费用，更没有给人的工时定价。

对做影像的人，我觉得最有用的实验是把同一次入水拍三遍：一次贴着水面，一次从水下，一次俯拍。若要精确复现同一条运动轨迹，还需要固定输入和时间。这个项目已经示范了更基础的一步：鱼肉、岸石、泡沫和相机各自有可修改的规则。导演要把机位压低十厘米时，原来的鱼肉纹理仍然能用，水面会按新视角重新计算。**这才是那九张图能拍出远多于九个镜头的原因。**

*截图：Peter (petergpt) 与 Salmon Run 贡献者，取自仓库短片约 0.55、5.35、27.5、14.5 和 7.5 秒处。[项目许可与署名](https://github.com/petergpt/salmon-run/blob/47a7e3463c0968861c001becc584ace90245aae0/LICENSE)。*
