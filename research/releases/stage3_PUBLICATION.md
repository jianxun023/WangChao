# 第三轮实验结果发布说明

日期 2026-12-01（Asia/Shanghai）。仓库 jianxun023/WangChao，本轮分支 research/maxwell-stage3，基于第二轮已上传提交 3865c69225efe11ae4ee1ab50e79fd8f591dd097。

## 本轮新增内容

- 第三轮报告、四面板图及 SVG、完整逐种子/汇总/配对差 CSV。
- E032P 物理求解预检、E032 的 15 次配对训练、E033 的 21 个冻结空间评价，共 17 次新增运行。
- 继续拟合、物理残差、残差加稳定性三个组的最佳/最终权重、优化器、501 个目标观测点及秩诊断。
- 可微 Schur 求解缓存、固定边界探测、完整源误差及其探测/补空间分解、谱/极点/场与全阶残差。
- N4–N7 的完整公式、假设、证明和适用范围，每次运行有不可变全文理论和源码快照。
- CPU PyTorch 环境、输入/输出哈希、配置、日志、时间、代码基线与工作区差异。

累计 39 次运行均保留。前两轮 22 个运行的全部文件字节不变，不回填历史 code_commit。第三轮同样记录 Git 基线并保存执行代码全文及 SHA-256；快照包括未提交文件，不能仅靠工作区 diff 复现。六个未变基线的谱文件逐字节复用 E031，记录哈希，所有新源点误差重新评价。

本轮源误差下降但谱位置退化，探测方向与未训练补空间差异明显，负结果全部保留。物理残差已经反向传播通过求解层；完整 VSR、FiLM、全边界训练消融、全轮廓可靠认证及连续谱收敛未执行。

## 复核

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage3_archive.py
```

第一条检查全部研究发布文件。第二条检查 39 次运行的清单和输入，15 个模型重载后的边积分及三个目标复现、配对初始权重、统一执行代码、冻结时序、缓存谱字节、语法、登记表与主文链接。验证结果见 results/stage3_validation.json 和 publication_validation.json。这些是归档与实现核验，不是谱认证。

不把重复 ZIP、虚拟环境、字节码或字体缓存放入 Git。原始数据及模型直接保存在仓库中，各运行 output_manifest.json 可独立验证。

## 历史记录

前两轮发布说明、验证及上传清单分别保存为 releases/stage1_* 与 releases/stage2_*。历史清单应在对应提交 8cd4fac 或 3865c69 的工作树中核对；主文已升级，不能用旧清单判断当前主文。更早的本地 ZIP 清单仍保留。

当前主报告为 [第三轮研究报告](results/stage3_report.md)，详细复现命令、统计定义、配对差及未完成理论任务均在报告中。
