# 三维色散 Maxwell 神经降阶方法研究档案

当前数值版本v0.12，2026-12-05。[E049通俗总结与25案例完整报告](results/u1_missing_directions_20261205/README.md)为最新入口；新增1次、累计116次运行，无新训练。小预算≤32全部失败；三种局部起点首个已测通过预算分别为290、64、128。20维粗修正加64时η误差0.07126%、双场距离0.9357%，五根无额外根。

[22号冻结问题与U1-N/O/P证明](22_u1_missing_test_directions.md)覆盖缺失方向、投影和秩性质。所有24个增广候选使用全局精确测试教师，6个精度通过也只能算离线潜力；最终场系数仍576，中间空间576+m，未证明加速。下一步[目标谱区加权的条件式分析](results/u1_missing_directions_20261205/next_step.md)已写出，尚未实验；U2/U3未启动。以下旧计数保留对应阶段语境。

当前数值版本v0.11，最新入口为[E048完整总结](results/u1_local_test_20261204/README.md)。新增1次运行、9个冻结候选，累计115次，无新训练。局部测试空间首次试验未通过：三个无重叠候选秩为495/498/521，三个有重叠候选的双场空间误差为9.57%/12.24%/6.61%。精确稀疏/稠密参考一致，约0.7954%；局部方案本轮也没有成本收益。

[21号冻结理论](21_u1_local_test_spaces.md)给出局部/粗空间、平衡恒等式、伴随残差和稀疏等价的完整证明；[整理报告](results/u1_local_test_20261204/reports/E048_report_r1.md)自包含全部依赖。[下一步](results/u1_local_test_20261204/next_step.md)推导空间秩限制与缺失方向的离线低秩诊断；后者尚未实验，不能当作部署算法。U1继续，U2/U3未启动；以下是历史状态。

当前数值版本v0.10，2026-12-04，北京时间。[E046/E047通俗总结与完整报告](results/u1_projection_20261204/README.md)是最新入口。新增2次运行、14个案例，累计114次，无新训练。576维试探空间未变，三个逆移位测试均达到五根和双场目标；这是使用866阶参考解构造测试空间的精度潜力验证，尚非廉价在线成果。

[18号投影理论](18_u1_projection_stability.md)、[19号匹配源数据](19_u1_matched_source_data.md)、[20号完整场指标](20_u1_field_metrics.md)在运行前冻结；全部负结果与完整证明已随运行保存。U1现在有明确测试空间方向，但廉价局部测试与局部边界基仍待验证；U2/U3未启动。以下记录是此前各阶段状态。

当前数值版本v0.9，2026-12-04，北京时间。[U0与U1这一轮的通俗总结](results/u0_20261204/README.md)是最新入口。新增E043/E044/E045三次运行，累计112次，没有新训练；U0已完成，U1参考局部空间和边界数据诊断已完成，但实际共同压缩候选未通过验收，U2选组和U3训练尚未开始。

完整公式与条件式证明见[U0](15_u0_structure_and_sensitivity.md)、[U1局部空间](16_u1_local_space_pilot.md)、[U1边界数据](17_u1_trace_data_diagnostic.md)，另有[排版校勘](results/u0_20261204/theory_errata.md)。每次运行的整理报告附完整理论原件，原始配置、代码、输入输出和哈希均保持独立归档。

当前优先研究“空间已经能较好表示场，为什么投影后的求谱仍失败”。不把oracle已知答案对照当作网络成果，不因通过完整边界控制就进入训练。以下保留历次交付记录与旧版本状态，阅读其“未执行”或运行计数时以对应日期/阶段为准。

2026-12-04新增[P001完整方案](proposals/P001_complete_v1/README.md)，含可阅读PDF、网络/损失/选组定义、在线失败规则、阶段U0—U6和原理论证明快照。强调冻结生成器后重做选择标签，新问题不使用精确场在线选基，二次线性化按2r计数。原P001与CS补充保持不变；仍109次运行，E043未执行。

2026-12-04新增[P001-CS补充](proposals/P001_CS_sparsity/README.md)：先在冻结候选字典中按公共迹/双场结构选少量组，再研究减少残差观测。CS-A至D明确RIP不能直接套在具有稀疏特征核的矩阵上，并推导固定字典、有限候选族和有限仿射频率展开下的高斯残差范数嵌入及准最优关系。P001原文和哈希不变；谱完整性仍需原条件，没有新的全文阅读、训练或数值运行。

2026-12-04新增[P001具体方案](proposals/P001_joint_local_basis/README.md)：共同压缩边界与两个场的局部内部方向，最终只求小空间系数；直接耦合形式避免把低秩响应塞回完整边界行列式。谱计数需另满足补空间稳定与全轮廓反馈条件，廉价可靠界仍待研究。见[通俗说明](proposals/P001_joint_local_basis/plain_summary.md)、[完整条件式证明](proposals/P001_joint_local_basis/theory.md)和[验证计划](proposals/P001_joint_local_basis/validation_plan.md)。数值版本仍v0.8、109次运行，E043未执行。

版本 v0.8，更新日期 2026-12-02，时区 Asia/Shanghai。

2026-12-03新增[L006学习基函数专题](literature/L006_learned_basis/README.md)：补充11份PDF及重点阅读记录，与L004的31篇全文总结分开统计。主候选是学习局部多尺度H(curl)基，在细网格上表达局部细节、以较少全局系数求传输谱和双电场；L005保留完整方程的校正作为对照与备选。检索限定了已有先例和几何适用范围，未宣称全领域首创、任意区域通用或已证明加速。数值版本仍v0.8、109次运行，E043未执行。

2026-12-03新增[L005可研方案](literature/L005_feasible_direction/README.md)：研究根簇与双电场误差驱动的局部神经校正及内外层精度分配，先保留完整边元方程。现有稠密求解环节须先建立稀疏强基线；先做E043诊断与非神经局部校正试验，再决定训练。[理论附件](literature/L005_feasible_direction/theory.md)区分标准代数证明与待证谱/场结果。数值版本仍v0.8、109次运行，E043未执行。

最新交付为[L004逐篇全文阅读总结](library/READING_SUMMARIES.md)：31份PDF共796页，每篇对应一份中文Markdown，按研究目的、内容、方案、过程、数值实验、结论展开；另2篇尚缺全文，单列待阅读记录。总结含公式、定理条件和证明思路、原文实验数据、适用边界及阅读疑点。没有完成全部证明的独立审计，也没有新增数值运行。

[L003建立的文献库](library/README.md)现为v1.2：33条记录、31份实际PDF、2篇待补全文。[待下载DOI清单](library/DOWNLOAD_REQUESTS.md)、[CSV目录](library/catalog.csv)和[BibTeX](library/references.bib)可直接使用。分两类保存，第一类的三维数值、直接理论与候选分开，第二类不宣称全领域从未应用。

最新方向分析见[L002报告](literature/L002_frontier_and_direction/README.md)：17篇原文重点章节核读后，推荐研究三维色散传输根簇与双场目标相关的神经局部校正，先保留完整有限元离散，再考虑局部富集。[证据](literature/L002_frontier_and_direction/evidence.md)与[理论附件](literature/L002_frontier_and_direction/theory.md)分开保存。L002是方案建议，尚未实现，不新增实验或改变v0.8数值结论。

同日新增文献初查 L001：[通俗说明](literature/2026-12-02/plain_summary.md)、[完整定位报告](literature/2026-12-02/README.md)、[文献卡片](literature/2026-12-02/evidence_notes.md)和[数学说明](literature/2026-12-02/mathematical_notes.md)。降阶和神经基加物理求解已有直接先例；潜在贡献需要落实到本问题的谱、两场和可计算误差保证。初查不代替完整数据库查新，未新增数值运行或更新数值版本。

本档案保存全部研究目标、数学证明和实验记录。累计109次运行，先读[第七轮通俗总结](results/stage7_plain_summary.md)，再读[完整报告](results/stage7_report.md)。本轮没有得到整体更好的方案。新验证按原定规则选择逆加权组。直接边界拟合：平均最大源误差59.059%，最大匹配η误差1.126%；逆加权边界拟合：分别为67.299%和1.103%。五根全部达到0.1%且无额外根的模型为0/10；有额外根的模型为0/10。逆加权虽在五个种子上都减小有限点逆扰动，但相对历史残差模型，五个种子的源误差和两场H(curl)空间距离都更大。 本轮首次加入同网格两场子空间比较；前六轮报告与96次运行保持原样。

建议按以下顺序阅读。

1. [研究方案](01_research_plan.md) 定义问题、方法、理论主线、阶段及实验矩阵。
2. [数学基础与证明台账](02_theory_ledger.md) 给出统一符号、假设、引理、定理、完整证明和未解决问题。
3. [实验归档规范](03_experiment_protocol.md) 规定每次运行必须保存的公式、证明、配置和证据。
4. [首个实验预案](experiments/E000_reference_audit/plan.md) 保存原始计划，实际结果见该目录 runs/ 下的独立报告。
5. [实验报告模板](templates/experiment_report.md)、[运行配置模板](templates/run_config.yaml)、[命题记录模板](templates/theorem_record.md) 用于后续研究。
6. [实验登记表](experiment_register.csv) 追踪所有预案及实际运行。
7. [来源与版本记录](references/README.md) 保存参考 PDF、哈希及引用范围。
8. [离散参考理论](04_discrete_reference_theory.md)、[边界保留 POD 理论](05_boundary_pod_theory.md)、[互易性与对偶误差](06_reciprocity_and_dual_error.md) 是首轮研究增加的完整公式和证明。
9. [神经基方案与 N1/N2](07_neural_basis_experiment.md)、[源与谱评价及 N3](08_neural_spectral_evaluation.md) 保存第二轮全部模型、证明、冻结划分和评价规则。
10. [物理训练与 N4/N5/N6](09_physics_training_experiment.md)、[探测覆盖限制 N7](10_probe_coverage_theory.md) 保存第三轮可微 Schur 求解、残差界、稳定性关系及覆盖非充分性的完整证明。

11. [完整边界与自适应方向N8/N9](11_boundary_coverage_experiment.md) 保存第四轮精确残差压缩、贪心方向最优性的完整证明及公共检查点规则。

12. [谱参数覆盖、边界目标与N10/N11](12_spectral_coverage_goal_experiment.md) 包含二因素方案、全对偶残差恒等式、同空间退化、点态逆扰动界和完整证明。

13. [优化器状态/学习率二因素与N12/N13](13_optimizer_restart_experiment.md) 包含固定目标协议、完整AdamW公式、裁剪反例、局部下降条件及证明。

14. [逆加权边界目标与两场比较](14_inverse_weighted_goal_experiment.md)保存冻结方案、N14/N15完整证明、反例及解释范围。

研究暂定题目为《面向三维色散 Maxwell 传输特征值问题的结构保持神经降阶方法与条件式谱误差分析》。任务型神经元是否产生更好的逼近效率是需要验证的子问题。

本文中的“已给出证明”表示文档包含在明确假设下的完整推导，不表示新定理已经过外部同行审查。“计划”“待证”与“经验假设”均不作为已成立结论使用。

工程位置说明

- 当前工作目录为 /workspace/publish/WangChao，本次文献库分支为 research/literature-library-20261202，基于L002提交4367c3d；L001基于第七轮提交f3aae6b；第七轮数值工作起点为精编报告提交 8751b31。首轮最初在未提交工作区运行，之后上传为 8cd4fac；全部历史 provenance 保持原样。
- 参考 MATLAB 程序原样保存在 reference/，独立 Python 实现在 src/maxwell_research/，运行入口在 scripts/。
- 核对用源代码来自此前的只读检出，其提交为 2d379f1c3981e17f0f01eebacc472bf0c9878a31。原始 3D.zip、解压文件、网格和哈希已保存。
- 本档案随附两篇本次直接使用的 PDF。来源信息见 references/source_manifest.json。

v0.1 计划及其清单保存在最初的 Maxwell_Research_Plan_v0.1.zip 内。历史运行使用各自的不可变理论快照，后续新增理论不自动改变旧实验依据。
