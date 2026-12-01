# 三维色散 Maxwell 神经降阶方法研究档案

版本 v0.2，更新日期 2026-12-01，时区 Asia/Shanghai。

本档案把研究目标、条件式理论、开放问题和实验记录规则放在同一处。当前已完成 E000、E010 和三次 E020 实际运行。首先阅读 [第一阶段研究报告](results/stage1_report.md)，其中包含参考谱、粗轮廓采样失败、POD 基线与互易性对照。神经网络及 VSR 尚未训练。

建议按以下顺序阅读。

1. [研究方案](01_research_plan.md) 定义问题、方法、理论主线、阶段及实验矩阵。
2. [数学基础与证明台账](02_theory_ledger.md) 给出统一符号、假设、引理、定理、完整证明和未解决问题。
3. [实验归档规范](03_experiment_protocol.md) 规定每次运行必须保存的公式、证明、配置和证据。
4. [首个实验预案](experiments/E000_reference_audit/plan.md) 保存原始计划，实际结果见该目录 runs/ 下的独立报告。
5. [实验报告模板](templates/experiment_report.md)、[运行配置模板](templates/run_config.yaml)、[命题记录模板](templates/theorem_record.md) 用于后续研究。
6. [实验登记表](experiment_register.csv) 追踪所有预案及实际运行。
7. [来源与版本记录](references/README.md) 保存参考 PDF、哈希及引用范围。
8. [离散参考理论](04_discrete_reference_theory.md)、[边界保留 POD 理论](05_boundary_pod_theory.md)、[互易性与对偶误差](06_reciprocity_and_dual_error.md) 是首轮研究增加的完整公式和证明。

研究暂定题目为《面向三维色散 Maxwell 传输特征值问题的结构保持神经降阶方法与条件式谱误差分析》。任务型神经元是否产生更好的逼近效率是需要验证的子问题。

本文中的“已给出证明”表示文档包含在明确假设下的完整推导，不表示新定理已经过外部同行审查。“计划”“待证”与“经验假设”均不作为已成立结论使用。

工程位置说明

- 本地工作目录为 /workspace/WangChao。编写时该目录为尚无提交的 Git 工作区。
- 参考 MATLAB 程序原样保存在 reference/，独立 Python 实现在 src/maxwell_research/，运行入口在 scripts/。
- 核对用源代码来自此前的只读检出，其提交为 2d379f1c3981e17f0f01eebacc472bf0c9878a31。原始 3D.zip、解压文件、网格和哈希已保存。
- 本档案随附两篇本次直接使用的 PDF。来源信息见 references/source_manifest.json。

v0.1 计划及其清单保存在最初的 Maxwell_Research_Plan_v0.1.zip 内。历史运行使用各自的不可变理论快照，后续新增理论不自动改变旧实验依据。
