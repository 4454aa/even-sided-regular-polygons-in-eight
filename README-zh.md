<div align="center">

# 正多边形的全等分割

[English](README.md) · [中文证明](proof/proof.pdf) · [矢量图](decagon/decagon8.svg) · [坐标证书](decagon/decagon8.json)

<p><a href="decagon/decagon8.svg"><img src="decagon/decagon.webp" width="640" alt="正十边形的八份全等分割"></a></p>

正十边形的八等分

</div>

## 正十边形

将正十边形分成八个全等的有限闭多边形并集，各份内部两两不交。每份由 34 个凸单元组成，按正长度共边计算有 21 个连通块，仅在一点接触的单元不视为连通。

令 ζ = exp(2πi/5)，A = ζ²/2，G(z) = A + ζ(z − A)。取 H = {恒等、共轭、中心反演、负共轭}，八份由 h(P) 和 h(G(P))（h ∈ H）给出。

[坐标证书](decagon/decagon8.json) 使用整数代数运算核验：全部 272 个凸单元均在母图形内，36,856 对凸单元内部两两不交，且总面积恰等于母图形面积。

在仓库根目录运行（仅需 Python 3 标准库）：

    python -B decagon/verify.py

## 一般构造

[中文证明](proof/proof.pdf) 讨论任意正 n 边形及其正因子 a 所对应的 4a 等分，通过二面体子群与轨道匹配建立有限构造规则。附录给出八等分的显式有限论证，其局部流及整数界可由[辅助程序](proof/check8.py)检查：

    python -B proof/check8.py

一般证明为 AI 辅助研究手稿，供独立数学审阅，尚未形式化验证；正十边形的具体坐标证书可以独立进行精确核验。

## 参考

Qian Tang，[Regular polygons in four](https://github.com/dtq1997/regular-polygons-in-four)。
