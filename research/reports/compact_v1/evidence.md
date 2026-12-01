# 证据来源、复现与文献 {#reproducibility}

## 固定科学基线与复现原则

本精编版使用已完成的六轮结果，不生成新训练、不重选模型、不修改历史报告。科学数据基线为 `a937f99f7ed312e5914d46ac4b75c2dff6f18017`，完整版文档发布为 `11e6924207af6a41040e50d9a8d94c7974135011`。原 MATLAB 审计来源为 `2d379f1c3981e17f0f01eebacc472bf0c9878a31`。

96 次运行均有独立 run_id，保存 report、config、preregistration、provenance、status、metrics、artifacts、理论/源码快照和输入输出哈希。运行时的实际代码以对应快照为准，不将后来的提交冒充当时版本。原档案的 9,094 条输出及快照哈希在完整版构建时已核对；本版核对直接使用的文档与数据源。

同一组的五个种子不能挑选最好者作为主要结果；复用历史空间的谱数据不计成新增训练。机器记录中的 null 表示不可用或不适用，不等于零。原始数据与完整证明保留在固定仓库，精简排版不改变它们的效力或范围。

重建本文只需读取固定结果并运行文档构建脚本，不需要训练。若重做科学实验，应在独立副本使用新 run_id，并同步冻结输入引用；不可在现有归档目录直接覆盖运行。依赖、命令、线程数及浮点精度以各 provenance/config 为准。

## 六轮结果的准确入口

| 轮次 | 固定文档 | 主要原始证据 |
|---|---|---|
| 1 | stage1_report.md | E000、E010、E020；三层参考谱、结构、POD |
| 2 | stage2_report.md | E029–E031；15 模型及冻结评价 |
| 3 | stage3_report.md | E032P、E032、E033；探测与补空间 |
| 4 | stage4_report.md | E034P、E034、E035；全边界与方向记录 |
| 5 | stage5_report.md | E036P、E036、E037；交互效应和额外根 |
| 6 | stage6_report.md | E038P、E038、E038V、E039；优化器协议 |

上述报告位于固定版本的 [research/results](https://github.com/jianxun023/WangChao/tree/a937f99f7ed312e5914d46ac4b75c2dff6f18017/research/results)，逐次原始文件位于 [research/experiments](https://github.com/jianxun023/WangChao/tree/a937f99f7ed312e5914d46ac4b75c2dff6f18017/research/experiments)。逐种子 CSV、配对差值及全量 summary 都可从阶段报告继续追溯。正文显示值经过舍入，论文再制表应直接读取 CSV/JSON。

## 两篇主要文献与引用边界

**R01.** Chao Wang. *Numerical Approximation of Maxwell Transmission Eigenvalue Problem in Dispersive Media via Holomorphic Operator Function*. 用户提供的 `ex_article.pdf`，23 页；不根据模板推定期刊或发表年份。

计算目标及源问题框架见第 3 节；连续谱逼近涉及第 2 节定理 2.5、第 4 节假设 A 和定理 4.7；轮廓算法见第 5 节；材料及区域见第 17–18 页。原文关于迹空间、Hermitian 材料、Fredholm 性、正则性和正则逼近的假设尚未逐项独立核验，不能据此声称本神经方法已获得连续谱误差阶。印刷 $F_2$ 的非对称性问题仍需核对。

**R02.** Feng-Lei Fan, Meng Wang, Hang-Cheng Dong, Jianwei Ma, Tieyong Zeng. *No One-Size-Fits-All Neurons: Task-based Neurons for Artificial Neural Networks*. arXiv:2405.02369v2，所附版本封面日期为 15 Jun 2026。

借鉴第 3 节的任务型聚合公式思想及补充材料第 1.7 节的三角扩展。本文仅训练固定公式对照，未复现完整 VSR；R02 的一般机器学习结果不能替代 Maxwell 的空间逼近或谱收敛证明。

原 PDF、来源记录与哈希见固定版本的 [research/references](https://github.com/jianxun023/WangChao/tree/a937f99f7ed312e5914d46ac4b75c2dff6f18017/research/references)。38 项完整理论及各运行当时的理论快照，以完整版与原档案为准。
