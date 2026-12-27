---
source: https://mp.weixin.qq.com/s/M55kMMRZrnAjZeW1TivHqg
canonical: https://github.com/google/GNM/blob/main/gnm/shape/README_BODY.md
date: 2026-12-27
---

# Google GNM Body：能把笑容搬到全身模型上，为什么搬不过去同一张脸？

[English](2026-12-27-google-gnm-body-en.md) · [开源星探的微信原文](https://mp.weixin.qq.com/s/M55kMMRZrnAjZeW1TivHqg) · [GNM Body 交互演示](https://google.github.io/GNM/body/index.html) · [上一篇：眼睛和视线](../2026-12-21/2026-12-21-google-gnm-head.md)

演员坐在桌边，抿嘴笑了一下，端起杯子。剪辑从脸部特写切到全景。两条镜头里，嘴角抬起的时机分毫不差，观众却觉得换了演员。定格一看，全景里那个人的下巴短了一截。

这正好能解释 Google GNM 这次更新里一个反直觉的地方：**你可以把特写里的笑容原样交给全身模型，但不能用同样的办法把演员的长相也交过去。**

[项目发布记录](https://github.com/google/GNM#news)里相隔四天的两项更新，解决的是两个方向的问题。12 月 17 日的 Head Prediction 读入照片或单机位视频，估计头部参数。12 月 21 日的 Body 预览版读入人体参数，算出一整个人的三维网格。把两个接口接起来，中间还缺一段：这张脸究竟长在一副什么样的骨架上？

## 先看三个小人

![官方动画并排展示骨架比例、固定骨架下的体型变化，以及姿态和整个人体的变化](imgs/google-gnm-body/gnm_body_demo.gif)

*图源：[GNM Body 官方指南](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md)。先盯着左边的膝盖看，再看中间的腰围。*

左边改的是骨头的比例。中间让骨架保持不动，改变包在外面的形状。两个角色穿同一件外套觉得袖口短，原因可能完全不同：一个前臂长，另一个上臂粗。要让手掌仍然落在杯柄上，动画师得知道自己究竟改了哪一项。

Body 在同一套拓扑里放了 **37,105 个顶点**，包括头、手、眼球、牙齿和舌头。它有 930 个控制自由度。这个数字最容易让人误会成「一张照片里能测出 930 个量」。实际上，它列的是模型接受哪些输入。

| 输入 | 全身模型怎么用 | 从头部特写能带走什么 |
|---|---|---|
| 身份 352 维 | 61 个骨长尺度，加上体型 100、脸部 100、牙齿 80、手 8、眼球 3 | 头部几何可用作拟合目标，看不到的腿长仍需另找依据 |
| 表情 383 维 | 左右眼周各 100、下半脸 150、舌头 32、瞳孔 1 | 完整版 Head 的这组向量可以直接复用 |
| 姿态 195 维 | 64 个关节各 3 个旋转量，另加根节点 3 个平移量 | 头颈和眼球旋转需要对齐骨架坐标，手怎样去拿杯子还得另外做 |

## 同样的 17,821 个顶点，为什么会换脸？

![GNM Head 官方演示：滑块分别控制身份、表情和姿态](imgs/google-gnm-body/gnm_head_demo.gif)

*图源：[GNM Head 参数演示](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_HEAD.md)。*

独立头模有 17,821 个顶点。全身模型里也有一组同样拓扑的头部顶点。它们给了我们一套共同的参照：可以比较两张脸的鼻尖、下巴和嘴角落在什么位置。

但生成这些位置的公式不同。独立头模用 170 个系数描述头部形状，加上眼球和牙齿，共 253 维。全身模型先让骨架和体型决定一部分头部形状，留给脸的 100 个系数只描述**在这个基础上还差多少**。就像一个裁缝记的是整条裤子的长度，另一个记的是相对样裤要放长几厘米。把前一张单子截短，填进后一张，结果当然不对。

[兼容性说明](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md#compatibility-with-gnm-head)特意把表情列为例外。两边的 383 个表情分量使用同一套基底，名字和顺序也一致。可以直接传过去的是「怎么笑」。笑起来露出哪几颗牙，仍会受目标角色的牙弓和嘴唇形状影响。

## 一段会悄悄丢掉身份的代码

微信教程里有个很容易照抄的细节：先用表情生成一张笑脸，再用身份生成另一张脸，最后导出第一张。查一下[模型调用代码](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/gnm_xnp.py#L535-L584)就知道，没传的参数会补零。第二次调用不会回头修改第一次算出来的顶点。

如果已经有独立头模 `head`，也采样好了 `identity_sample` 和 `happy_expression`，想导出「指定的这个人在笑」，要把两项交给同一次计算：

```python
import trimesh

vertices = head(identity=identity_sample, expression=happy_expression)
mesh = trimesh.Trimesh(vertices=vertices, faces=head.triangles, process=False)
mesh.export("smiling_head.obj")
```

这只修正了 **Head 内部**的组合。把 `head` 改名叫 `body` 没用，它仍然拿不到合适的 352 维身份。导出的 OBJ 也只记录这一刻的形状，之后想把笑容推迟半秒，还得留着逐帧表情参数。

## 如果要拍端杯子这个镜头

我会先锁定身高和大致身体比例，再把重建出的中性头部和 Body 的头部放到同一坐标系，核对顶点对应，比较鼻梁、颧骨和下颌的位置。调整 Body 的脸部系数，让这些位置尽量靠近。留一张没参与拟合的侧脸，专门看额头到下巴的轮廓。这是我会尝试的拟合流程，官方没承诺单张自拍能自动完成它。

接下来固定这套身份，让逐帧表情驱动全身角色。手握住杯柄以后，再把手腕向外翻。这个动作很适合验收另一个卖点：64 个控制关节背后，还有 24 个程序自动算出的扭转辅助关节。

[变形代码](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/gnm_deformation_rig.py#L851-L862)把沿肢体长轴的扭转分摊开。举个简单例子，若提取出的扭转是 80°，三个辅助关节就分别取 20°、40°、60°，让前臂沿途逐渐转过去。它们不是动画师要再手调的 24 条动作轨道。

等杯子送到嘴边，问题又变了。手肘深弯时，肘窝会不会陷进去？手指会不会穿过杯壁？[预览版目前还没有训练好的姿态修正](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/README_BODY.md#limitations)，极端弯曲仍可能丢失体积或发生自穿插，杯子的接触也要单独验收。最后还得补上皮肤材质、头发、衣服和灯光。灰模上的笑容对了，离能剪进成片仍有几道工序。

**我会先用它做一套能反复试戏的角色底模。** 让两个身材不同的角色演同一条表情，导演当天就能选哪个停顿更好。真到特写和全景要剪在一起时，我反而会先暂停在两张都没笑的画面上。那一刻都不像同一个人，后面的表情再同步也救不回来。

---

本文依据微信原文、官方规格与源码撰写，未在本地运行整套拟合或渲染。两张动图来自 Google GNM 仓库，附[原许可文本](imgs/google-gnm-body/LICENSE.txt)。
