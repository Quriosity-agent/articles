# Code as Pixels：说好画四只羊，AI 怎么在第 34 步删掉第五只？

[English](2026-12-03-code-as-pixels-en.md) · [作者原帖](https://x.com/HongyangDu182/status/2128380275042521266) · [项目演示](https://hongyang-du.github.io/code_as_pixels/) · [源码](https://github.com/Hongyang-Du/code_as_pixels) · 2026 年 12 月 3 日

让图像模型画四只羊和一把小号，第一遍却出了五只。通常会换种说法、换一个随机种子，或拿成图去做局部重绘。[Code as Pixels](https://github.com/Hongyang-Du/code_as_pixels) 试的是另一条路：**在去噪过程中把画面的预览交给编码 Agent，明确改掉多出来的东西，再让同一个图像模型把这块画自然。** 它没重新训练 FLUX；改变的是生成时谁可以动手、在哪一步动手。

![四格比较：第 34 步预览有五只羊，代码草稿替换了右侧一只，遮罩标出改动区域，最终生成四只羊和一把小号](imgs/code-as-pixels/sheep-masked-reentry.png)

*左上：第 34 步预览；右上：Python 改过的草稿；左下：改动遮罩；右下：重新去噪后的四只羊。这四帧来自作者的[公开轨迹](https://hongyang-du.github.io/code_as_pixels/data/cases/case01_four_sheep_trumpet/tree.json)，不是我重新跑出来的。*

## 删掉第五只羊，为什么要回到第 30 步？

第一遍先走完 50 步，并留下若干中间状态；Agent 可以看第 34 步解码出的**干净画面估计**，而不用看一团噪声。画面已经看得出，最右边多了一只羊。轨迹中的 Python 脚本从右侧取背景色，再借用草地的纹理覆盖那只羊。右上图能看出，它交给模型的是一块近似的草地，不是修完的照片。

接下来，[采样代码](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/src/code_as_pixels/t2i/engine.py#L204)将修改后的图编码回潜空间，用遮罩区分改过和没改过的区域，再把图放回第 30 步的噪声水平，接着去噪。这次分支记录了 **20 次额外的模型求值**。稍早一点回去，模型有余地重新组织草纹和边缘；太晚，粗糙补丁更容易原样留下。也别把遮罩理解成 Photoshop 的锁定图层：回退时，框外会按新噪声水平重建输入，之后仍会随去噪变化。对比画面，羊毛和天空并没有逐像素固定。

## 比直接让 Codex 改图多了什么？

Codex 写 Pillow 代码就能擦掉第五只羊；生成图像模型也能单独接到「删掉最右边那只」的提示。这个项目多出来的是**把脚本改动接回同一次采样轨迹**：数量、坐标和遮罩归代码控制，边缘、材质和细节交给模型补。前提是管线能读写中间潜变量、调节噪声、恢复去噪；只有黑盒出图 API 时，普通的后期修图不是同一种操作。

对于已经有原图的编辑，项目还有另一条路：先从原图起草局部改动，再让冻结模型渲染。公开实现既有更保留原图的 FlowEdit 路径，也有更自由的重绘控制；精确文字或图形不需要模型再画时，还可以选 `code_only`。[实现与模式说明](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/README.md#overview)

## 跑分好在哪里，没好在哪里？

- **文生图：** 作者表里，Qwen-Image 加上这层流程后，GenEval 2 从 **41.18 升到 77.98**，OneIG 从 **53.74 升到 56.35**；DPG-Bench 则从 **88.99 略降到 88.86**。所以项目的 DPG 分数虽高过对照列里 GPT-Image-2 的 **85.98**，这项却不是 Agent 给 Qwen 带来的提升。网页也把闭源模型的报道分数单列，不纳入排名。[项目跑分表](https://hongyang-du.github.io/code_as_pixels/#bench) · [网页表格数据](https://hongyang-du.github.io/code_as_pixels/app.js?v=6e341896e2)
- **图像编辑：** 在作者的 GEditBench v2 同评委竞技场里，LongCat 版测得 **1095.0 Elo**，略高于 **Nano-Banana 的 1090.1**。这不是 Nano-Banana-Pro，也不是每个编辑指标都赢。比如 ImgEdit 的 Macro，LongCat 版是 **3.942**，低于 Nano-Banana 的 **3.979**。[同一份编辑评测表](https://github.com/Hongyang-Du/code_as_pixels/blob/eaa126202287f0fec7e51928dfb1166374c8804a/README.md#benchmark-summary-with-flowedit_fresh)

项目有一个用预存轨迹的 [Studio 演示](https://hongyang-du.github.io/code_as_pixels/#how)，不必先下载模型就能看它怎么分支；真正跑生成，仓库文档要求 CUDA 环境，另需配置视觉 Agent。我核查的是发布的轨迹、源码和表格，没有重跑 GPU 评测。四只羊证明了这个例子里**能按位置修正一次计数错误**。它没证明每种改动都会更好，尤其当你最在乎的是「删除主体，但背景必须一像素都不变」。
