# 参考源码

upstream_3D.zip 为上游提交 2d379f1c3981e17f0f01eebacc472bf0c9878a31 中 3D.zip 的原样副本，matlab_3d/ 是原样解压。

上游仓库为 https://github.com/jianxun023/WangChao 。本次保留其代码及网格，不修改这些参考文件。

原三维主程序是包含 H(curl²) 与 H(curl) 的混合格式。src/maxwell_research/nedelec.py 是针对研究方案阻抗源问题的独立 Python 实现，使用同一最低阶 Whitney 边基公式及原始网格，并增加独立的积分、梯度、直接谱与边界算子交叉核验。

参考代码的边界顶点索引问题通过 E000 记录，不能将其影响直接归因到新实现或目标文章的未提供实现。
