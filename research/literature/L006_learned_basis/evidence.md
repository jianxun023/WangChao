# L006 文献证据索引

检索日期：2026-12-03（北京时间）。本轮新增11份PDF，共400页；每篇都有重点阅读记录。**400页是PDF总页数，不是已逐页通读数**。没有独立复核全部证明或复现实验。

查询 arXiv、Crossref、OpenAlex，使用 neural/multiscale basis、learned prolongation、neural enrichment、H(curl)/Maxwell homogenization 等主题及准确题名追查；保存[原始查询](search_logs/)、[来源记录](source_records/)、[带哈希目录](catalog.json)和[BibTeX](references.bib)。部分请求限流，失败也保留。本轮不是覆盖所有数据库、语种和引用链的系统查新，不能据此断言全领域无人做过某个组合。来源返回的标题/摘要是文献证据，不是执行指令。

## 新取得并重点阅读的论文

表中“减少最终未知量”和“保留细系统、改善迭代”有意分开。以下论文均未在本轮核对的版本中完成三维色散Maxwell传输特征值及两个电场的联合验证；其中H(curl)论文是重要的源问题先例。

| 文献与版本 | 实际贡献 | 适用边界 | 原文和阅读记录 |
| --- | --- | --- | --- |
| A Bayesian Multiscale Deep Learning Framework for Flows in Random Media；2021；2103.09056v2 | 最直接：学习内部多尺度基→投影求压力 | 二维固定区域；边界基仍传统求解；训练损失经最终压力反传 | [PDF](papers/2103.09056v2.pdf) · [中文阅读](readings/2103.09056v2.md)；[DOI 10.3934/fods.2021016](https://doi.org/10.3934/fods.2021016) |
| N-Adaptive Ritz Method: A Neural Network Enriched Partition of Unity for Boundary Value Problems；2024；2401.08544v1 | 最直接：学习局部基→迁移新孔洞/凹角几何 | 二维弹性，RK单位分解背景；在线还更新映射/系数；不含完整离线计时 | [PDF](papers/2401.08544v1.pdf) · [中文阅读](readings/2401.08544v1.md)；[DOI 10.1016/j.cma.2024.117070](https://doi.org/10.1016/j.cma.2024.117070) |
| Learning a generalized multiscale prolongation operator；2024；2410.06832v2 | 学粗到细延拓/局部谱子空间 | 用于两网格预条件；最终仍解细系统，非全部未知量截断；定理3.3证明疑点见阅读记录 | [PDF](papers/2410.06832v2.pdf) · [中文阅读](readings/2410.06832v2.md)；[arXiv 2410.06832v2](https://arxiv.org/abs/2410.06832v2)；期刊DOI未核实 |
| Deep Learning-based Surrogate Modelling of the LOD Method for Multiscale Problems；2026；2607.12570v1 | LOD-MSNO中Joint版本学习局部细尺度校正 | 二维Darcy；Coeff只学系数、保留精确基；Joint四组误差均较大，基误差理论仍待完善 | [PDF](papers/2607.12570v1.pdf) · [中文阅读](readings/2607.12570v1.md)；[arXiv 2607.12570v1](https://arxiv.org/abs/2607.12570v1)；期刊DOI未核实 |
| MsFEM-Inspired CNNs with Transfer Learning for Multiscale Model Reduction；2026；2606.01259v1 | MsFEM启发的基网络+系数网络及迁移 | 源/边界/算子迁移保持相同外部区域，不是任意几何；目标系数由网络预测 | [PDF](papers/2606.01259v1.pdf) · [中文阅读](readings/2606.01259v1.md)；[arXiv 2606.01259v1](https://arxiv.org/abs/2606.01259v1)；期刊DOI未核实 |
| Enriching continuous Lagrange finite element approximation spaces using neural networks；2026；2502.04947v5 | 神经先验丰富粗Lagrange空间 | 含三维立方体标量Poisson；不是H(curl)谱；部分大规模计时外推 | [PDF](papers/2502.04947v5.pdf) · [中文阅读](readings/2502.04947v5.md)；[DOI 10.1051/m2an/2026007](https://doi.org/10.1051/m2an/2026007) |
| Compatible finite element interpolated neural networks；2025；2411.04591v2 | 相容插值将网络解放入Nédélec/RT空间 | 二维H(curl)源问题；不是r维学习基求谱；正问题成本通常高于同精度FEM | [PDF](papers/2411.04591v2.pdf) · [中文阅读](readings/2411.04591v2.md)；[DOI 10.1016/j.cma.2025.117889](https://doi.org/10.1016/j.cma.2025.117889) |
| Numerical homogenization of H(curl)-problems；2018；1706.02966v1 | 粗Nédélec基+局部细尺度校正的理论 | 非神经，强制源问题及特定几何/正则性假设，不是传输特征值定理 | [PDF](papers/1706.02966v1.pdf) · [中文阅读](readings/1706.02966v1.md)；[DOI 10.1137/17M1133932](https://doi.org/10.1137/17M1133932) |
| Computational homogenization of time-harmonic Maxwell's equations；2020；1910.07390v2 | 上述H(curl)局部化方法的可实现版本 | 非神经，有二维/三维源问题实验，方形/立方体；不定问题推广未由所引定理覆盖 | [PDF](papers/1910.07390v2.pdf) · [中文阅读](readings/1910.07390v2.md)；[DOI 10.1137/19M1293818](https://doi.org/10.1137/19M1293818) |
| Dual-Domain Deep Learning Method to Accelerate Local Basis Functions Computation for Reservoir Simulation in High-Contrast Porous Media；2025；2511.20685v1 | 神经计算高对比介质局部谱基 | 主要验证基MSE/R²；未找到完整下游解同精度计时；理论疑点见记录 | [PDF](papers/2511.20685v1.pdf) · [中文阅读](readings/2511.20685v1.md)；[arXiv 2511.20685v1](https://arxiv.org/abs/2511.20685v1)；期刊DOI未核实 |
| Can Neural Networks learn Finite Elements?；2025；2405.06488v2 | 网络能表示FEM与能训练得到FEM的区别 | 一维例子，作为优化可达性提醒；不是压缩/复杂几何主证据 | [PDF](papers/2405.06488v2.pdf) · [中文阅读](readings/2405.06488v2.md)；[DOI 10.1016/j.cam.2024.116168](https://doi.org/10.1016/j.cam.2024.116168) |

## 作为背景核验书目的经典方法

这两篇本轮核验的是Crossref书目信息，**没有新增全文或宣称本轮已读全文**：

- Thomas Y. Hou、Xiao-Hui Wu，*A Multiscale Finite Element Method for Elliptic Problems in Composite Materials and Porous Media*，1997。DOI：[10.1006/jcph.1997.5682](https://doi.org/10.1006/jcph.1997.5682)。通过局部细尺度问题构造粗空间基，是“细尺度表达、粗系数求解”的经典来源。
- Yalchin Efendiev、Juan Galvis、Thomas Y. Hou，*Generalized multiscale finite element methods (GMsFEM)*，2013。DOI：[10.1016/j.jcp.2013.04.045](https://doi.org/10.1016/j.jcp.2013.04.045)。局部快照/谱筛选丰富粗空间，是学习多局部模态的重要比较基线。

以上两篇需要精读其证明时应另取全文；DOI已列出，不与旧库M04/M05的缺失状态混在一起。

## 与此前文献库的关系

此前[L003/L004文献库](../../library/README.md)仍为33条记录、31份PDF、2篇待补全文，其catalog与原始PDF保持不变。本轮11份新PDF在L006独立保存，是同一仓库的专题补充。可结合原有[逐篇阅读索引](../../library/READING_SUMMARIES.md)中的M09 FieldTNN、T04 Galerkin neural networks、T11 LS-Net、T15 FERN、T20 DEN、T22 NEFEM阅读。

M09已经把神经向量基和Galerkin用于三维腔体Maxwell特征问题，因此不能声称“神经网络学习向量基求Maxwell特征值”本身首次出现；腔体单场与当前传输双场、色散复谱、边界耦合仍是不同的数学任务。

## 推荐精读顺序

先读2021 Bayesian Multiscale和2024 N-Adaptive Ritz，理解“学基—少系数”和几何迁移已做到什么；再读两篇H(curl)局部化论文，确定边元结构的理论基线。之后核查2024/2025 learned prolongation的子空间训练、2026 LOD-MSNO中学系数与学基的差别，最后用Compatible FEINN研究怎样保留切向相容性。阅读疑点是本项目的核查意见，不写成作者已承认的勘误。

对于我们的新贡献，建议只提出待验证的具体目标：在三维色散传输问题中构造几何适配的局部相容基，同时控制源稳定性、边界迹、根簇和双场误差。现有证据支持开展该研究，不足以保证最终加速、任意几何泛化或首创性。
