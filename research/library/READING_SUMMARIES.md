# 全文阅读总结总索引（L004）

2026-12-02（北京时间）。文献库现有 **31 份 PDF，共 796 页**；已按实际保存版本通读，并为每篇建立一份独立的中文 Markdown 总结。另有 **2 篇只有书目信息和摘要、尚缺全文**，各建一份明确标注的待阅读记录。33 条记录与 33 个文件一一对应，后者不计入已完成阅读数。

每篇固定包含：**研究目的、研究内容、研究方案、研究过程、数值实验、研究结论**。相关章节同时交代输入输出、方程与边界条件、学习部分与数值求解部分、主要定理的假设和证明思路、实验设置及结果、局限，以及与我们问题的关系。纯理论论文明确写“本篇没有数值实验”。

阅读覆盖正文与所附附录/补充材料，参考文献用于追溯来源；本次没有重现实验，也没有完成所有证明的独立逐条审计。作者的结论、阅读中发现的疑点和我们可借鉴的想法分别叙述。引用定理用于后续实验时，仍需保存完整假设、证明和适用性核验。页码按库内 PDF 的实际页计；期刊印刷页码另行注明。

文件命名示例：`M01_...pdf` 对应 `M01_reading.md`；原有 `M01.md` 是版本、来源和分类证据卡。每份总结、证据卡及两个分类目录均可相互跳转。

## 第一类：实际三维 Maxwell 特征值数值计算（8 篇）

| 编号与阅读文档 | 本文实际解决的范围 | 主要方法或阅读重点 | 原文 |
| --- | --- | --- | --- |
| [M01 Monk–Sun：两种传输有限元](01_maxwell_3d_eigenpairs/M01_reading.md) | 三维双场；材料不随频率变 | 棱元、广义特征值、实谱搜索与球体基准 | [PDF](01_maxwell_3d_eigenpairs/M01_Monk_2012_journal.pdf) |
| [M02 Huang 等：稳健传输谱算法](01_maxwell_3d_eigenpairs/M02_reading.md) | 三维双场；低端实谱 | 二次特征值、割线迭代与不定 LOBPCG | [PDF](01_maxwell_3d_eigenpairs/M02_Huang_2015_journal.pdf) |
| [M03 Maxwell 后验误差估计](01_maxwell_3d_eigenpairs/M03_reading.md) | 三维 PEC 腔体；简单特征值 | 残差与跳跃指标、可靠性及奇异区域加密 | [PDF](01_maxwell_3d_eigenpairs/M03_Boffi_2017_1602.00675v1.pdf) |
| [M06 各向异性传输有限元](01_maxwell_3d_eigenpairs/M06_reading.md) | 三维非色散传输谱 | T-强制性、谱收敛及三维网格实验 | [PDF](01_maxwell_3d_eigenpairs/M06_Han_2026_2503.10165v1.pdf) |
| [M07 表面局域化与 Weyl 型规律](01_maxwell_3d_eigenpairs/M07_reading.md) | 三维传输谱与场结构 | 球体计数理论、边界集中及一般几何观察 | [PDF](01_maxwell_3d_eigenpairs/M07_Jiang_2026_2608.18872v1.pdf) |
| [M08 自适应多层 Maxwell 特征值算法](01_maxwell_3d_eigenpairs/M08_reading.md) | 三维 PEC 腔体 | Helmholtz 投影、Jacobi–Davidson 与多层校正 | [PDF](01_maxwell_3d_eigenpairs/M08_Liang_2026_2603.29718v1.pdf) |
| [M09 FieldTNN](01_maxwell_3d_eigenpairs/M09_reading.md) | 已有三维神经腔体特征对计算 | 向量张量基、Galerkin、散度筛选；非传输双场 | [PDF](01_maxwell_3d_eigenpairs/M09_Jiang_2026_2411.15828v1.pdf) |
| [M10 色散传输谱目标论文](01_maxwell_3d_eigenpairs/M10_reading.md) | 三维未知频率与两个电场 | 全纯边界算子、棱元、轮廓矩；本文为目标对照 | [PDF](01_maxwell_3d_eigenpairs/M10_Wang_2026_2610.34804v1.pdf) |

## 第一类：直接相关三维理论（2 篇）

| 编号与阅读文档 | 本文实际解决的范围 | 主要方法或阅读重点 | 原文 |
| --- | --- | --- | --- |
| [M11 Maxwell 自适应有限元收敛理论](01_maxwell_3d_eigenpairs/M11_reading.md) | 三维理论；本文没有数值实验 | 简单模态、拟正交、误差收缩与最优逼近类 | [PDF](01_maxwell_3d_eigenpairs/M11_Boffi_2019_1804.02377v1.pdf) |
| [M12 传输混合有限元误差分析](01_maxwell_3d_eigenpairs/M12_reading.md) | 三维理论；本文没有数值实验 | 辅助变量、定参数源谱及根误差的条件式分析 | [PDF](01_maxwell_3d_eigenpairs/M12_Wang_2024_doi_10.1051_m2an_2024033.pdf) |

## 第二类：可借鉴的方法与理论（21 篇）

| 编号与阅读文档 | 本文实际解决的范围 | 主要方法或阅读重点 | 原文 |
| --- | --- | --- | --- |
| [T01 Beyn 非线性谱轮廓方法](02_transferable_methods/T01_reading.md) | 通用矩阵非线性特征值 | Keldysh 展开、矩、SVD 与高阶矩补秩 | [PDF](02_transferable_methods/T01_Beyn_2012_1003.1580v1.pdf) |
| [T02 POD–NN](02_transferable_methods/T02_reading.md) | 二维参数化流动与标量问题 | 有限元快照、POD、网络预测降阶系数 | [PDF](02_transferable_methods/T02_Hesthaven_2018_journal.pdf) |
| [T04 Galerkin 神经网络](02_transferable_methods/T04_reading.md) | 正定变分问题；一维/二维实验 | 逐步学习残差方向、Galerkin 校正与条件式收缩 | [PDF](02_transferable_methods/T04_Ainsworth_2021_2105.14094v1.pdf) |
| [T05 RNN 最优网格细化策略](02_transferable_methods/T05_reading.md) | 标量有限元；二维实验 | 构造型网络理论与有限训练示例分开 | [PDF](02_transferable_methods/T05_Bohn_2021_1909.04275v2.pdf) |
| [T06 Graph Galerkin](02_transferable_methods/T06_reading.md) | 含三维弹性；非 Maxwell 谱 | 图网络输出节点值、有限元弱残差与边界约束 | [PDF](02_transferable_methods/T06_Gao_2022_2107.12146v1.pdf) |
| [T07 学习网格标记策略](02_transferable_methods/T07_reading.md) | 含三维 Poisson 源问题 | 强化学习选择 h/hp 标记；成本代理与时间分开 | [PDF](02_transferable_methods/T07_Gillette_2023_2207.06339v2.pdf) |
| [T09 GPT-PINN](02_transferable_methods/T09_reading.md) | 参数化 PDE；非 Maxwell | 预训练完整 PINN 作基、在线求物理系数 | [PDF](02_transferable_methods/T09_Chen_2024_2303.14878v3.pdf) |
| [T10 TGPT-PINN](02_transferable_methods/T10_reading.md) | 移动前沿与参数化 PDE | 输入变换形成非线性逼近族；需核查参考解 | [PDF](02_transferable_methods/T10_Chen_2024_2403.03459v1.pdf) |
| [T11 LS-Net](02_transferable_methods/T11_reading.md) | 稳定线性参数源问题 | 学习基＋最小二乘系数层；inf-sup 决定残差效力 | [PDF](02_transferable_methods/T11_Baharlouei_2025_2410.15089v2.pdf) |
| [T12 多层神经 Maxwell 求解器](02_transferable_methods/T12_reading.md) | 已有二维给定频率 Maxwell 源计算 | FNO 局部校正、FGMRES、Schwarz；非特征频率 | [PDF](02_transferable_methods/T12_Mao_2025_2509.03622v1.pdf) |
| [T13 Deep Fourier Residual](02_transferable_methods/T13_reading.md) | 已有三维给定频率 Maxwell 源计算 | H(curl) 弱残差、显式测试基与 Fourier 积分 | [PDF](02_transferable_methods/T13_Taylor_2025_2305.09578v1.pdf) |
| [T14 Extended Galerkin NN](02_transferable_methods/T14_reading.md) | 二维奇异变分问题 | 显式奇异函数＋网络校正；条件式误差控制 | [PDF](02_transferable_methods/T14_Ainsworth_2025_2405.00815v2.pdf) |
| [T15 FERN](02_transferable_methods/T15_reading.md) | 一维演化 PDE 算子学习 | 局部可训练帽函数；不自动构成相容有限元网格 | [PDF](02_transferable_methods/T15_Zhang_2025_2510.26962v1.pdf) |
| [T16 降阶与谱扰动理论](02_transferable_methods/T16_reading.md) | 自伴算子；一维 Schrödinger 实验 | 子空间投影误差、参数导数和高阶展开 | [PDF](02_transferable_methods/T16_Garrigue_2025_2408.11924v3.pdf) |
| [T17 ReBaNO](02_transferable_methods/T17_reading.md) | Poisson、Darcy、Navier–Stokes | 完整物理网络作基、函数输入与在线系数优化 | [PDF](02_transferable_methods/T17_Zheng_2025_2509.09611v1.pdf) |
| [T18 H(curl²) 混合传输有限元](02_transferable_methods/T18_reading.md) | 三维理论；实际实验均为二维 | 四阶拆分、梯度约束、特征值与分级网格 | [PDF](02_transferable_methods/T18_Wang_2026_doi_10.1016_j.cam.2025.117198.pdf) |
| [T19 平面波 DG 神经网络](02_transferable_methods/T19_reading.md) | 已有三维给定频率 Maxwell 源计算 | 满足局部方程的神经元、跳跃最小二乘和外层校正 | [PDF](02_transferable_methods/T19_Yuan_2026_2506.09309v3.pdf) |
| [T20 Deep Eigenspace Network](02_transferable_methods/T20_reading.md) | 二维非自伴 Steklov 特征问题 | 学整个子空间、包含损失、再做 Rayleigh–Ritz | [PDF](02_transferable_methods/T20_Li_2026_2512.20058v2.pdf) |
| [T21 dR-Eig-PIELM](02_transferable_methods/T21_reading.md) | 三维空间构造；实际实验均为二维 | 多项式 de Rham 结构、梯度核消除与参数导数 | [PDF](02_transferable_methods/T21_Kang_2026_2611.02337v1.pdf) |
| [T22 Neural Enrichment FEM](02_transferable_methods/T22_reading.md) | 二维标量扩散与界面问题 | 局部网络丰富有限元、线性系数求解、残差标记 | [PDF](02_transferable_methods/T22_Guo_2026_2605.09700v1.pdf) |
| [T23 任务型神经元](02_transferable_methods/T23_reading.md) | 通用回归与分类；无 Maxwell/FEM 实验 | 向量符号回归选公式；当前固定二次神经元仅用到部分思想 | [PDF](02_transferable_methods/T23_Fan_2026_2405.02369v2.pdf) |

## 待补全文（2 篇，不计入已读）

| 编号与阅读文档 | 本文实际解决的范围 | 主要方法或阅读重点 | 原文 |
| --- | --- | --- | --- |
| [M04 两层 Helmholtz 子空间迭代](01_maxwell_3d_eigenpairs/M04_reading.md) | 待全文；摘要涉及腔体根簇 | 待核验算法、定理条件和实验 | [DOI](https://doi.org/10.1137/21m1392012) |
| [M05 三维传输谱混合有限元](01_maxwell_3d_eigenpairs/M05_reading.md) | 待全文；摘要明确三维传输 | 待核验混合变量、块迭代及双场证据 | [DOI](https://doi.org/10.1088/1361-6420/adc597) |

## 读完后，对我们研究的直接帮助

最终目标仍是三维色散 Maxwell 传输问题：求未知特征频率和相应的两组电场。M10 是目标对照；M01、M02、M06 是非色散传输的有限元基线。腔体单场、给定频率源问题以及二维谱问题都有参考价值，但需要重新检查方程、边界和谱条件。

“神经基＋物理系数求解”“神经局部丰富”“学习特征子空间”“用 Maxwell 结构设计空间”均已有具体先例，分别可从 T02/T09/T11/T17、T04/T14/T22、T20、M09/T19/T21 读起。当前固定二次神经元没有完成 T23 的完整向量符号回归过程。第二类是迁移线索，不构成全球未应用或原创优先权的证明。

较值得继续核查的是：三维非自伴色散根簇与双场误差，怎样共同决定局部校正方向；怎样保证 H(curl) 相容和离散梯度核；怎样把可计算残差转成有稳定性条件的谱/场误差界。T11/T13 的源问题稳定性、T16 的自伴扰动以及 T20 的非自伴子空间思想各有适用边界，不能直接拼接成现成定理。

若干论文在具体设定下报告高精度或较少迭代，但离线教师、训练、积分、矩阵装配和在线求解成本并非都纳入同一预算。总结保留了反例和不占优的数据：例如 T12 的神经方案在其测试硬件上慢于所列直接求解器，T21 的去梯度核降低特征求解时间却增加该案例总时间，T22 增加训练轮数后可能超过其 FEM 对照。后续必须比较同目标精度下的完整成本。

以上是阅读形成的研究判断，不是新实验结论。本次累计数值运行仍为 109 次，E043 仍为计划。

## 记录与核验

[阅读建议](READING_GUIDE.md) · [CSV 目录](catalog.csv) · [JSON 目录](catalog.json) · [阅读版本与哈希](reading_manifest.json) · [文件和链接核验](reading_validation.json) · [缺失全文及 DOI](DOWNLOAD_REQUESTS.md) · [返回文献库](README.md)
