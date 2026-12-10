# Terrabanana：你画的是河流走向，不是河岸线

看下面三张图的左下角。同一个河弯，在草图里是一笔等宽的蓝线；到了生成的俯视图里，河道贴着峡谷转弯，走向大致相同，宽度和终点都变了。假如直接把原先涂蓝的像素铺成水面，岸上的砂石也会泛蓝。这正是 Terrabanana 的作者修过的一个问题。

![同一个沙漠峡谷样例，从左到右是色块草图、生成的俯视图、从俯视图分割出的水体遮罩](imgs/terrabanana/canyon-comparison.jpg)

*从左至右：布局、生成的地表、水体遮罩。三图来自仓库自带的 [Desert Canyons 样例](https://github.com/donghaozhang/terrabanana/tree/8bc31b989e890c8de01a731650dfcbc418d0fcc7/public/samples/desert-canyons)，已等比例缩小并排。中图是生成图，不是真实卫星观测。*

## 四次模型调用，没一次直接输出 3D 网格

[你给的仓库](https://github.com/donghaozhang/terrabanana)是 [xikhar/terrabanana](https://github.com/xikhar/terrabanana) 的 fork。它给场景设计者的入口是一张色块图：在哪里摆山、留平地、让水流通过。点击生成后，[生成代码](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/src/fal/generate.js)先把草图上传到 fal，让 Nano Banana 3 画一张尽量不带投影的正俯视地表图。不要预先画死阴影，是因为稍后转动光源时，峡谷应该按新方向受光。

接下来是三次**并行**请求，输入都是刚生成的地表图：估计深度、估计表面法线、分割水体。最后一项回答的是“画完之后哪里看起来是水”，而不是“设计者在哪里落过蓝笔”。[处理代码](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/src/pipeline/worker.js)把遮罩中 RGB 最大通道值大于 48 的像素判为水，再轻微平滑边缘。按同一阈值数原始峡谷遮罩，2,048 × 2,048 个像素中有 **45,744 个，约 1.09%**，与[作者记录](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/docs/FINDINGS.md)的 1.1% 相符。这验证了覆盖比例，并不证明每一段岸线都分割正确。如果这次分割请求失败，地形仍能建起来：程序回退到手绘湖泊和海面，不再把河流笔画直接当水面。

## 两张图怎样变成一座山？

俯视图有岩石颜色，但不知道一个像素该抬多高。深度图给出山脊和谷底的大致高低；法线图描述地面在每个位置朝哪里倾斜。只看深度容易把山坡做得过于平滑；只按局部坡度一路累加，又可能把整个山谷抬歪。[高度融合代码](https://github.com/donghaozhang/terrabanana/blob/8bc31b989e890c8de01a731650dfcbc418d0fcc7/src/pipeline/math/fuse.js)先用坡度校准深度图的数值，再保留深度图里变化缓慢的大地形，把法线积分得到的细沟、棱线等局部起伏叠上去。到这里，才有了能从侧面看的高度场。

之后浏览器里的程序模拟水滴和热侵蚀，再按坡度、海拔、沉积等信息铺设六种可平铺材质，由 Three.js 渲染。因此，绕到山背后看到的是**同一份地形从另一个机位的渲染**，不是再让模型画一张山。代价也很明确：高度场每个水平位置只记录一个高度，能做峡谷和山脊，不能靠它单独表达同一位置上下两层的洞顶与洞底。导出 8K 高度图也不会把推测的山高变成实测数据。

## 不用密钥，先验哪一步？

打开[上游在线演示](https://xikhar.github.io/terrabanana/)，从侧栏的四个成品样例里选 **Desert Canyons**，先看俯视的河弯，再把机位压低检查两岸。若目的是把地形送进自己的引擎，比截图更值得检查的是 **16 位高度图、遮罩或 GLB 网格**：河岸是否对齐？地形比例是否适合镜头？如果需要的是一座能走进去的岩洞，就要另做几何。这些问题在付费生成前就可以用样例判断。

“浏览器应用”说的是重建、预览和导出不需要自建后端；从新草图生成地图仍要用自己的 fal 密钥调用远程服务。本文核对了源码和随库峡谷图，并复算了遮罩覆盖率，没有调用付费模型，也没有把样例当作本次新生成的地形。
