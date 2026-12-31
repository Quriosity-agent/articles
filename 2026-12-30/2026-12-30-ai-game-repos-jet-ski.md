---
source: https://x.com/JamesDa55049936/status/2138417351460864376
video: https://x.com/0xcarrera/status/2138022361802702867
physics: https://rapier.rs/docs/user_guides/javascript/rigid_bodies/
bundler: https://github.com/richardtallent/vite-plugin-singlefile
date: 2026-12-30
---

# AI 做水上摩托游戏：20 个 GitHub 项目怎么选，为什么船会飞上天？

[English](2026-12-30-ai-game-repos-jet-ski-en.md) · 2026 年 12 月 30 日 · [路遥的清单](https://x.com/JamesDa55049936/status/2138417351460864376) · [Carrera 的原视频](https://x.com/0xcarrera/status/2138022361802702867)

假设你让 AI 写一款水上摩托竞速游戏。第一版先不画海，不建码头，甚至不做船模。只拿一个 1 公斤的小球当船，重力往下拉 9.81 牛顿，给它一个同样大的力往上托。油门没开，一秒之后，它应该还在原地。

我在浏览器里跑了三遍。两遍如愿，另一遍，小球以 **289.39 米/秒** 的速度往天上飞。

三遍用的是同一个物理引擎 Rapier。区别只在于，程序员以为自己在给这一帧**设置**浮力，调用的函数却把力**加到**了上一次的结果上。

[路遥](https://x.com/JamesDa55049936/status/2138417351460864376)整理了 20 个 GitHub 项目，建议让 Claude Code 或 Codex 复用成熟的库，最后给了一道题：用 Three.js、Rapier、Postprocessing 和 ZzFX 做一款有海浪、漂移、碰撞、对手和计时的水上摩托游戏。碰巧，这道题能把一份工具清单的价值和局限都试出来。

![Carrera 把网页游戏拆成引擎、世界、物理、灯光、操作、声音和联机七层](imgs/ai-game-repos-jet-ski/layers.jpg)

*图源：[Carrera 12 月 29 日的视频](https://x.com/0xcarrera/status/2138022361802702867)，约 1.9 秒。视频演示了七层分工。两条帖文都没附这款水上摩托的完整工程。下面是我为核对物理和打包行为写的最小实验，飞出去的小球不是原视频里的故障。*

## 为什么恰好是 289.39？

[Rapier 的刚体文档](https://rapier.rs/docs/user_guides/javascript/rigid_bodies/)里有条很容易漏读的说明：加在刚体上的力会持续到后续模拟步，直到手动清除。我把模拟固定在每秒 60 步，让力始终穿过球心，不加阻力，也没有别的物体参与碰撞。

| 施力方法 | 第 60 步的向上外力 | 一秒后的竖直速度 |
| --- | ---: | ---: |
| 第一步加一次，后来不碰它 | 9.81 N | 0 m/s |
| 每步再加一次，保留旧值 | 588.60 N | 289.39 m/s |
| 每步先清空，再加一次 | 9.81 N | 0 m/s |

第二种写法第一步刚好平衡。第二步有两份向上的力，却只有一份重力。到最后一步，向上的净力已经有 59 份。把这 60 步的速度增量加起来，得到 `9.81 × (0 + 1 + … + 59) / 60 = 289.395` 米/秒。浏览器实际返回 `289.3949279785156`。**不用看画面，也能算出这个错会把船推多快。**

只加一次能通过静水测试，可真遇到浪，浮力就得随吃水深度变化。我会让一个地方负责清掉上一步的外力和力矩，再由浮力、发动机、阻力依次贡献本步的力，最后推进物理世界。如果发动机模块在浮力模块之后再清一次，它会顺手把刚算好的浮力抹掉。

## 看上去有浪，船底却是平的

假设画面里的浪先顶到船头，半秒后才到船尾。玩家会等着看船头抬起，再看船身拍回水面。如果只有着色器在挪动水面顶点，物理引擎仍按一张平面算，远处再漂亮的反光也掩盖不了近处的穿帮。

我会把第一版拆成三个能逐个检查的动作：

1. **让一条浪先跑对。** 用同一组波幅、波长、方向、速度和模拟时钟，给画面和物理各算一次水面高度 `h(x, z, t)`。先只做一条正弦波。暂停时，在船底画四根线，线端应该正好碰到画面里的水面。
2. **让船头先抬。** 在船头、船尾的左右两侧各放一个采样点。只对水下的点施力，入水越深托力越大，再用相对水面的竖直速度抑制弹跳。通过 `addForceAtPoint` 在对应位置施力，船就有机会俯仰和侧倾。这是街机手感的近似，离真实快艇滑行还有距离。
3. **让水花晚一点来。** 跳出水面时停止喷水，重新入水时按相对速度触发拍水声和水花。关掉粒子后，玩家仍应能从船身姿态看出什么时候着水。

这也改变了我选库的顺序。开工先用 **Three.js + Rapier** 把这一段做出来。第一次试开，我只想知道松开油门后，能不能贴着第二个浮标转过去。等答案稳定了，再给加速加辉光、给落水配声音。

## 20 个仓库，按要解决的问题挑

![Carrera 视频约 23.2 秒的 20 个仓库总表](imgs/ai-game-repos-jet-ski/list.jpg)

*原视频约 23.2 秒的汇总画面。下面按工程用途重新分类。例如，视频把 Babylon.js 排在物理下面，但它本身就能当整款游戏的主引擎。*

| 眼下要解决什么 | 原帖里的项目 | 我会怎么用 |
| --- | --- | --- |
| 谁来画这一帧？ | [Three.js](https://github.com/mrdoob/three.js)、[Babylon.js](https://github.com/BabylonJS/Babylon.js)、[PlayCanvas](https://github.com/playcanvas/engine)、[LittleJS](https://github.com/KilledByAPixel/LittleJS) | 先选一个主框架。只做俯视绕标，我会试 LittleJS；要精调浪面和跟拍镜头，这次选 Three.js。 |
| 想看别人怎样压缩体积？ | [Q1K3](https://github.com/phoboslab/q1k3) | 它是一款小型第一人称射击游戏，适合读源码，别把它当成另一个待安装的引擎。 |
| 赛道和岸边从哪来？ | [WaveFunctionCollapse](https://github.com/mxgmn/WaveFunctionCollapse)、[Procedural Terrains](https://github.com/ZyFou/ProceduralTerrains)、[EZ-Tree](https://github.com/dgreenheck/ez-tree)、[Spark](https://github.com/sparkjsdev/spark) | 分别处理图块约束、地形、树和高斯泼溅场景。WFC 原仓库是 C#，拼对邻接关系后还得检查航道能否跑通。Spark 能画出码头，撞上去需要另做碰撞体。 |
| 玩家怎么开，船怎么撞？ | [Rapier](https://github.com/dimforge/rapier)、[camera-controls](https://github.com/yomotsu/camera-controls)、[nipplejs](https://github.com/yoannmoinet/nipplejs) | 分别负责刚体与碰撞、镜头过渡、触屏摇杆。转弯半径、镜头滞后和松手回正都得试。 |
| 海面和加速特效怎么画？ | [LYGIA](https://github.com/patriciogonzalezvivo/lygia)、[Postprocessing](https://github.com/pmndrs/postprocessing)、[00GameDevs VFX](https://github.com/00vchannel/00GameDevs-VFX-Library)、[WebGL Fluid Simulation](https://github.com/PavelDoGreat/WebGL-Fluid-Simulation) | 着色器函数、画面后处理、现成 Three.js 特效和流体演示是四种不同的东西。喷流好看，不能据此推算船受了多大的力。 |
| 玩家怎么知道冲线了？ | [ZzFX](https://github.com/KilledByAPixel/ZzFX)、[Anime.js](https://github.com/juliangarnier/anime) | 让同一个有效过线事件触发提示音和计时牌动画。别让动画播完的时刻决定成绩。 |
| 发给朋友，还是和朋友对战？ | [vite-plugin-singlefile](https://github.com/richardtallent/vite-plugin-singlefile)、[Trystero](https://github.com/dmotz/trystero) | 前者管文件，后者管浏览器之间的连接。做个人计时赛，先用前者就够了。 |

还有一笔容易漏掉的成本。[LYGIA 的公开许可](https://github.com/patriciogonzalezvivo/lygia/blob/main/LICENSE.md)写明非商业使用免费，商业试用期为 30 天，同一家公司的员工共享这个期限。准备商用时，应在选材阶段就核对[项目列出的商业许可途径](https://github.com/patriciogonzalezvivo/lygia#license)。把代码打进一个 HTML，不会改变原有条款。

## 单文件实验：只把 HTML 拖走

我用上面第一张图做了个小测试。它宽 720 像素，文件大小 83,735 字节。页面只需要显示这张图，再算出开头的三个速度。两次构建都用了 [vite-plugin-singlefile](https://github.com/richardtallent/vite-plugin-singlefile)，以及[把 WebAssembly 嵌进 JavaScript 的 Rapier 兼容包](https://rapier.rs/docs/user_guides/javascript/getting_started_js/)。

测试方法很简单：先在原输出目录打开，再只把 `index.html` 复制到另一个空目录。两处都用断网的 Chromium 143 通过 `file://` 打开，读取图片的原始宽度和三次模拟结果。

| 图片怎么进页面 | HTML 字节数，未压缩 | 原目录图宽 | 单独拿走后图宽 | 物理计算 |
| --- | ---: | ---: | ---: | --- |
| 从 `public` 复制，按相对路径读取 | 2,236,861 | 720 | 0 | 正常 |
| 用 [`?inline`](https://vite.dev/guide/assets#explicit-inline-handling) 导入图片 | 2,348,532 | 720 | 720 | 正常 |

第一版报了 `ERR_FILE_NOT_FOUND`，但三个速度照常显示。第二版的 HTML 多了 **111,671 字节**，换来一张不会丢的图。这里测的是一个物理测试页的文件大小，不是完整游戏的体积。换成赛道贴图，这个错误可能要到第二关才暴露。

<details>
<summary>复现实验：两个文件、一张图、两次构建</summary>

在空目录用 Node.js 22.22.3，放入这张 [layers.jpg](imgs/ai-game-repos-jet-ski/layers.jpg) 和下面两个文件，再执行命令。两次构建后，分别只拿走各自的 HTML。页面上三个数字依次对应只施加一次、不断累加、每步清空后重加。构建环境不同，字节数可能略有变化。

```sh
npm install -D vite@7.3.1 vite-plugin-singlefile@2.3.0 @dimforge/rapier3d-compat@0.19.3
mkdir -p public
cp layers.jpg public/layers.jpg
npx vite build --mode loose
npx vite build --mode packed
```

`vite.config.mjs`

```js
import { viteSingleFile } from "vite-plugin-singlefile";

export default ({ mode }) => ({
  plugins: [viteSingleFile()],
  publicDir: mode === "loose" ? "public" : false,
  build: { outDir: "dist-" + mode }
});
```

`index.html`

```html
<!doctype html>
<meta charset="utf-8">
<title>Rapier: one second</title>
<pre></pre>
<img alt="Layers" width="240">
<script type="module">
import R from "@dimforge/rapier3d-compat";
import picture from "./layers.jpg?inline";
document.querySelector("img").src =
  import.meta.env.MODE === "loose" ? "./layers.jpg" : picture;

function speed(mode) {
  const world = new R.World({ x: 0, y: -9.81, z: 0 });
  world.timestep = 1 / 60;
  const b = world.createRigidBody(R.RigidBodyDesc.dynamic());
  world.createCollider(R.ColliderDesc.ball(0.1).setMass(1), b);
  for (let i = 0; i < 60; i++) {
    if (mode === "reset") {
      b.resetForces(true);
      b.resetTorques(true);
    }
    if (i === 0 || mode !== "once")
      b.addForceAtPoint({ x: 0, y: 9.81, z: 0 }, b.translation(), true);
    world.step();
  }
  const v = b.linvel().y;
  world.free();
  return v;
}
R.init().then(() => {
  const results = ["once", "repeat", "reset"].map(speed);
  document.querySelector("pre").textContent = JSON.stringify(results);
});
</script>
```

</details>

[之前拆过的 Salmon Run](../2026-12-19/2026-12-19-salmon-run-webgpu.md)给了一个很好的取舍：把能玩的河、贴图和声音放进文件，演示短片留在线上。对朋友说“断网也能玩”，比承诺所有按钮都能离线工作更准确。

联机又是另一个问题。[Trystero](https://github.com/dmotz/trystero#readme) 可以借公共信令服务让两台浏览器找到彼此。即使两台机器已经连上，一台说自己先过线，另一台说没看见它绕过最后一个浮标，谁来判？如果只想让朋友挑战自己的成绩，我宁可先发一条带时间戳的行驶轨迹，让对方跟着半透明的上一圈比赛。

## 我会把第一条提示词缩到一个弯

> 用 Three.js 和 Rapier 做一段三浮标的水上摩托计时赛。先用灰盒，不做对手、排行榜和后期。固定每秒 60 个物理步，在船底显示四个水面采样点。记录一次过弯的油门和转向，按物理步回放，分别以 30 和 60 帧渲染，报告过标时间、轨迹偏差和碰撞次数。跳过第二个浮标不得计圈。最后把 HTML 单独复制到空目录，断网打开并跑完一圈，列出缺失资源。

这道题的答案我最想看两遍。第一遍开着调试线，看船头是不是在浪来时抬起来。第二遍关掉调试线，把键盘递给朋友。要是他撞了第二个浮标，立刻按下重来，想把刚才那一下油门松早一点，这时再花时间做漂亮的海，才值得。
