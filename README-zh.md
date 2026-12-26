<div align="center">

# 正多边形的全等分割

[English](README.md) · [中文证明](proof/proof.pdf) · [矢量图](decagon/decagon8.svg) · [WebM 动画](decagon/decagon.webm) · [离线演示](decagon/demo.html) · [坐标证书](decagon/decagon8.json)

<p><a href="decagon/decagon8.svg"><img src="decagon/decagon8.svg" width="640" alt="正十边形的八份全等分割"></a></p>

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

## 正八边形十二等分

<p align="center"><a href="octagon/octagon12.svg"><img src="octagon/octagon12.svg" width="640" alt="正八边形十二等分"></a></p>

[坐标证书](octagon/octagon12.json) 给出同一原型的十二个刚体位置，每份由108个基本三角形组成，按正长度共边归并为38个连通块；全部1296个单元严格一重覆盖。[矢量图](octagon/octagon12.svg) 对照十二份及其对应碎片。[离线演示](octagon/demo.html) · [WebM](octagon/octagon.webm)。运行 `python -B octagon/verify.py` 核验。

## 两族全等分割构造

正 $2n$ 边形（$n\ge 2$）可作 $6n$ 等分；正 $4n$ 边形（$n\ge 1$）也可作 $6n$ 等分。原型分别由54和108个基本三角形构成，数量不随边数增加。[中文证明](proof/sector3.pdf) 利用两个有限三格棋盘以及旋转、反射和平移建立严格的一重覆盖。[整数验证程序](proof/sector3.py) 检验棋盘及全部覆盖单元。运行 `python -B proof/sector3.py 8 2`，不带参数则批量核验两族代表实例。

[超理论坛表格](https://chaoli.club/index.php/12478)（2026年12月26日核对）中正八边形十二等分仍标为未解决，本构造填补这一空缺。

## 参考

Qian Tang，[Regular polygons in four](https://github.com/dtq1997/regular-polygons-in-four)。

运行 python -B tools/planar_boundary.py 10 --write 重新生成图解与离线演示。
