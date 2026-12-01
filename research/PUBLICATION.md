# 第二轮实验结果发布说明

日期 2026-12-01（Asia/Shanghai）。仓库 jianxun023/WangChao，本轮分支 research/maxwell-stage2，基于首轮已上传提交 8cd4facdb82e5ce3f8804244da7d1d2c1a5ef23f。

## 本轮新增内容

- 第二轮报告、四面板图及 SVG、完整逐种子和汇总 CSV。
- E029 预检、E030 的 15 次真实训练、E031 全部冻结模型评价，共 17 次新增独立运行。
- 三类网络的最佳/最终权重、优化器、1001 个损失观测点、原始边积分、物理空间基、验证与测试指标。
- 全部广义特征值、两个源问题极点、预测场、严格根匹配、全阶与降阶残差。
- N1/N2/N3 的全部公式、假设、结论及完整证明，每次运行有当时的不可变理论与代码快照。
- CPU PyTorch 环境记录、输入/输出哈希、配置、日志、时间、代码基线与工作区差异。

累计 22 次运行均保留。第一轮五个运行的所有文件字节不变，不回填其历史 code_commit。第二轮在每次运行前记录 Git 基线，另保存执行代码原文及逐文件哈希；源码快照包括尚未提交文件，不能仅靠工作区 diff 复现。

任务型神经元的拟合与根数改善、较大的源误差、额外根和降阶极点均已如实保留。完整 VSR、FiLM、端到端物理残差训练、全轮廓可靠认证及连续谱收敛未执行。

## 复核

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_research_archive.py
```

第一条检查本次分支的全部研究发布文件。第二条检查 22 次运行的独立清单、输入数据、所有模型重载后边积分复现、共同训练实现、代码语法、登记表、主报告链接与首轮记录未变。验证结果见 results/stage2_validation.json 和 publication_validation.json。这些是归档与实现核验，不是谱认证。

不把重复 ZIP、虚拟环境、字节码或字体缓存放入 Git。原始数据及模型直接保存在仓库中，各运行 output_manifest.json 可独立验证。

## 历史记录

原首轮发布说明、发布验证及当时上传清单保存在 releases/stage1_publication.md、stage1_publication_validation.json 和 stage1_uploaded_archive_manifest.sha256。首轮清单应在提交 8cd4fac 对应工作树中核对；其中主文此后已升级，不能用历史清单判断当前主文。更早的本地 ZIP 清单仍在 releases/stage1_local_archive_manifest.sha256。

当前主报告为 [第二轮研究报告](results/stage2_report.md)，详细复现命令、统计定义与未完成理论任务均在报告中。
