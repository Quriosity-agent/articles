---
source: https://x.com/Stefan_3D_AI/status/2138983012218130829
project: https://github.com/iamNCJ/MatDuet
paper: https://arxiv.org/abs/2612.49288v1
revision: be7b808aa00f7bf4bc54322a32d19a454e7ad7c1
date: 2027-01-01
---

# MatDuet 实测：把 Blender 的「锈蚀覆盖率」调高，为什么锈反而少了？

[English](2027-01-01-matduet-blender-materials-en.md) · [Stefan 3D AI 原帖](https://x.com/Stefan_3D_AI/status/2138983012218130829) · [项目与材质下载](https://matduet-agent.github.io/#gallery) · [论文](https://arxiv.org/abs/2612.49288v1) · [代码](https://github.com/iamNCJ/MatDuet)

假设你在给一艘船做旧，美术指导说：「白漆再多露一点，左边接缝那条锈别动。」

我从 MatDuet 展示页下载了[这块船板的 Blender 文件](https://matduet-agent.github.io/assets/video-gallery/ab9bfab7767200b2/material.blend)，找到一个再直白不过的参数：`PARAM rust coverage`。我把它从 0.52 往上推到 0.62。白漆露出来了，左边那条锈也还在。

| 0.42 | 原值约 0.52 | 0.62 |
|:---:|:---:|:---:|
| ![低门槛时白漆几乎被锈色盖满](imgs/matduet-blender-materials/rust-0.png) | ![原始船板，白漆间有大片锈斑](imgs/matduet-blender-materials/rust-1.png) | ![高门槛时只剩左缘一道锈带](imgs/matduet-blender-materials/rust-2.png) |

*本地 Cycles 渲染。每次从原文件开始，只改这一个数。看左半边的竖梁，右边蓝漆上的剥落和铆钉可以用来对位置。*

[Stefan 的演示](https://x.com/Stefan_3D_AI/status/2138983012218130829)里，MatDuet 做的是船板表面的材质，不是整艘船的模型。给它一张照片或一段描述，完整流程会写出一份能在 Blender 里搭建材质节点的 Python 程序。展厅把搭好的结果存成了 `.blend`，可以直接打开。

拿到这份文件，我最想知道的是：导演第二天要改其中一处，**我能不能找出是哪条规则画出了它？**

## 那条锈带是怎么留下来的

[打开这张节点图](https://matduet-agent.github.io/assets/video-gallery/ab9bfab7767200b2/graph.svg)，沿 `rust coverage` 往后走，会遇到一个 `Map Range` 节点。它拿每个位置算出来的一个数，和两道门槛比较。低于第一道，锈色信号是 0；高于第二道，信号是 1；中间平滑过渡。两道门槛相差 0.075。

举个例子。某处算出的数是 0.56。旋钮在 0.42 时，它超过了上限 0.495，这一路输出 1。把旋钮推到 0.62，它连下限都没到，这一路就归零了。**名字写的是覆盖率，实际调的是锈迹出现的门槛。**

另一条路径只看位置。程序用竖梁的中心和半宽算出左边界，沿边界画出一宽一窄两道渐变。两个 `Maximum` 节点逐点取较大值，所以即便中间的斑点消失了，边缘仍能保住锈色。

要验证这件事，我保留 0.62，把那两路边缘信号断开，输入改成 0。

| 0.62，保留边缘规则 | 0.62，只断开两路边缘信号 |
|:---:|:---:|
| ![左边黑缝旁仍有一条棕色锈带](imgs/matduet-blender-materials/rust-2.png) | ![黑缝和孔洞还在，旁边的棕色锈带消失](imgs/matduet-blender-materials/rust-3.png) |

怎么量锈少了多少？直接数棕色像素会把灯光和阴影也算进去。我另外渲染了一张黑白遮罩，读取油漆和锈色混合前的权重。把权重大于 0.5 的像素算作偏向锈色，分母是整张 640 × 640 画面的 409,600 个像素。

| 旋钮 | 边缘规则 | 偏向锈色的像素 | 画面占比 |
|---:|:---:|---:|---:|
| 0.42 | 保留 | 167,938 | 41.00% |
| 0.52003（原值） | 保留 | 59,080 | 14.42% |
| 0.62 | 保留 | 22,399 | 5.47% |
| 0.62 | 断开 | 0 | 0% |

这些数描述的是[这张构图里的一层混合遮罩](sources/matduet-blender-materials/report.json)，不是船体的实际腐蚀面积。最后一行也不意味着金属焕然一新。黑缝、孔洞和掉漆还在，各有自己的控制。

## 皮革改色，布料改密度

我们又从同一个展厅拿了两份文件。左边是原值，右边各改一个参数。

| 原材质 | 修改后 |
|:---:|:---:|
| ![接近黑色的绗缝皮革，金属纽扣](imgs/matduet-blender-materials/leather-0.png) | ![底色改成酒红，纽扣和褶皱位置不变](imgs/matduet-blender-materials/leather-1.png) |
| ![每个单元 42 根线的细密织物](imgs/matduet-blender-materials/weave-0.png) | ![密度设为 21 后，织物交错结构变大](imgs/matduet-blender-materials/weave-1.png) |

[皮革](https://matduet-agent.github.io/assets/video-gallery/0e15cea2548d6302/material.blend)只换了底色。纽扣的金属色和皮面向内收拢的褶皱都留在原处。[亚麻](https://matduet-agent.github.io/assets/video-gallery/d296d38f25e83c50/material.blend)把每个重复单元的线数从 42 改成了 21。看右下角，线束变宽，缝隙和交叠的阴影也跟着变了。

从材质输出反查，皮革、织物、船板分别有 **103、134、168 个节点**，其中标了 `PARAM` 的有 22、24、20 个。三份原文件的材质图里，图像纹理节点都是零。这只说明这三份材质的图案由节点生成，不能据此推断整个展厅的情况。

## 从一张照片到一百多个节点

一张皮革照片上有块亮斑。它是磨白的皮面，还是灯的倒影？换个角度打光就容易分辨。难的是，用户往往只给了一张图。

来自斯坦福、加州大学圣迭戈分校和 NVIDIA 的团队把这个问题拆成了几步：

1. **先给材料换光。** [VideoNeuMat](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/README.md#L92-L117) 根据图片或文字合成 81 帧。前 40 帧相机不动，灯绕一圈；后 41 帧灯不动，相机斜着绕一圈。MatDuet 从两段各取 6 帧。它得到了一种可能的解释，并没有真的拿到那块皮革去测。
2. **决定节点怎么接。** 编程代理写一个 Python 函数，在 Blender 里搭出材质。船板上的斑点和边缘是否分两路画，属于这一层。它还要把打算让人改的数值集中写进 `main_params()`，接到带标签的节点上。[程序约束](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/templates/first.md#L34)
3. **固定接线再调数。** [diff-bpy](https://github.com/iamNCJ/diff-bpy/tree/c1cc663e788b2fe650fbb986b19ca12bc6396215) 把节点运算转到 PyTorch，用 6 张正面换光图的纹理和颜色误差，计算哪些数值该往哪个方向调。它可以移动门槛，不能凭空多接一条边缘分支。
4. **交回 Blender 验收。** Cycles 渲染调整前后的版本。新版本必须有效，且六种正面光照的平均 LPIPS 严格下降，才会被采用。斜视图帮助下一轮发现深度、遮挡和视差的问题，但不参与这次取舍。代理读完反馈可以改接线。[最终导出](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/export_best.py)的是历轮中正面分数最好的有效程序，不一定是最后一版。

![原帖中左边是视频生成的浮雕，右边是 Blender 材质，卷草、中心花纹与外框不同](imgs/matduet-blender-materials/marble.jpg)

*取自[原帖视频约 7.5 秒](https://x.com/Stefan_3D_AI/status/2138983012218130829)。左边是 AI 合成的参考视频，右边是 Blender 着色器。留意左边花心上方的两道卷草，右边换成了圆弧。*

这里要给视频字幕补一个限定。[论文附录 B](https://arxiv.org/pdf/2612.49288v1#page=17) 说，调参数时用的近似渲染器仍在平面上计算，用改变表面朝向的方式近似起伏带来的明暗。真正把表面顶起来、计算遮挡的是后面验收用的 Cycles。**能生成带真实位移的材质，不等于量准了原浮雕有多深。**

## 赢了四种方法，具体赢在哪儿？

[论文表 1](https://arxiv.org/pdf/2612.49288v1#page=8) 把 MatDuet 和 Material Apprentice、VLMaterial、BlenderAlchemy、VIGA 放在一起比较。四组数据上，MatDuet 的 LPIPS 和 DreamSim 距离都是最低的。下面列的是每组 LPIPS 最好的对手，数值越低，渲染结果与参考图在这个指标下越接近。

| 数据集 | 材质数 | 最强对手 | 对手 LPIPS | MatDuet | 相对下降 |
|---|---:|---|---:|---:|---:|
| MatSynth | 89 | BlenderAlchemy、VIGA 并列 | 0.4323 | 0.3195 | 26.1% |
| Blender | 44 | VLMaterial | 0.3900 | 0.3399 | 12.8% |
| Substance | 64 | BlenderAlchemy | 0.4086 | 0.3234 | 20.9% |
| 真实照片 | 64 | BlenderAlchemy | 0.4533 | 0.4110 | 9.3% |

前三组有原始材质可供重新渲染，能对照六种光照和六个视角。最后一组只有输入照片可对照。真实照片的视觉模型评分反而是 BlenderAlchemy 更高，9.88 对 9.32。这既不是人类盲测，也不是在新灯位下验证过实物。

更能说明两种优化为何要交替的是[表 2](https://arxiv.org/pdf/2612.49288v1#page=8)。在同一组 MatSynth 测试里，等代理写完所有轮次，再给每轮的程序分别调参、挑最好的一版，LPIPS 是 0.3570。每轮调完就把结果交回去，让代理看过再改，降到了 0.3195。我的理解是，先把能拧的旋钮拧到位，才容易看出缺了哪条线。

## 现在能直接用什么？

想先试手感，去[材质展厅](https://matduet-agent.github.io/#gallery)下载 `.blend`，在着色器编辑器里找 `PARAM`。想从自己的照片生成，当前[公开入口](https://github.com/iamNCJ/MatDuet/blob/be7b808aa00f7bf4bc54322a32d19a454e7ad7c1/run_material.py#L105-L116)要求提供符合上述轨迹的方形视频，照片或文字要先经过 VideoNeuMat。公开版可用 Codex 或 Claude Code，输出 `best_shader.py`。[论文实验](https://arxiv.org/pdf/2612.49288v1#page=15)用 Claude Code 里的 Opus 5 写程序，Gemini 3.1 Pro 评图。换用其他模型组合，效果还要另测。

这次我们验证的是**交付后的编辑**。没有重新生成视频或重跑论文基准。用 Python 3.13、`bpy==5.2.0`，在空目录里放入[复现脚本](sources/matduet-blender-materials/replay.py)，运行 `python replay.py`。脚本会校验三份样本，用 Cycles CPU 渲染 8 张对照图和 4 张浮点遮罩。两轮重复的 7 张图逐像素一致。[实测记录](sources/matduet-blender-materials/report.json)

回到那条美术意见：要多露一点白漆，调门槛就行。要连左侧那条锈也去掉，得改另两条线。拿到节点图的价值，就在于第二条意见来了，第一条已经做好的部分还能留下。
