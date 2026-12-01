# 第六轮实验结果发布说明

2026-12-01（Asia/Shanghai）。仓库jianxun023/WangChao，分支research/maxwell-stage6，基于第五轮提交72c3fdc7e5853c449f9b60c38f08f5f9917e3add。

新增第六轮报告、PNG/SVG、逐种子/曲线/配对/二因素/首步/额外根CSV；E038P预检、E038的15次训练、E038V新验证、E039的26空间评价，共18次，累计96次。RH5个历史模型不重复计为新运行。前78次及旧报告字节不变。

验证选择reset_low。新源与持续谱的五种子平均最大相对误差为RH：源90.855%、η0.993%；RL：源57.617%、η1.093%；CH：源107.681%、η1.065%；CL：源61.223%、η1.058%。五根全部≤0.1%且无额外根为0/20候选；额外根模型0/20。 最后共同目标高于初始的数量：{'reset_high': 3, 'reset_low': 0, 'carry_high': 5, 'carry_low': 0}。 主模型全部最后500步，诊断最优不替换主评价。RH历史成本、POD与前轮训练保留，11个不变谱文件逐字节复用E037；所有新源量重算。N12/N13的完整公式、假设和证明随每次新运行归档。

主/最优/最后权重、优化器初始/最终状态、501点曲线、11点秩/稳定性、单步梯度/增量、完整谱/极点/场、配置、日志及输入输出哈希均入库。逆加权目标留为E041，未执行。

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage6_archive.py
```

校验覆盖96次归档、20主/诊断最优损失与边积分重载、15新模型优化器初始/最终状态、冻结先于测试、11个谱字节复用、配对/二因素统计、链接和登记。见results/stage6_validation.json及publication_validation.json。这些不是Lipschitz常数、全轮廓或连续谱证书。

历史发布说明/验证/清单保存在releases/stage1_*至stage5_*，应在各自历史提交中复核。不上传虚拟环境、字节码、字体缓存、重复ZIP。当前入口为 [第六轮报告](results/stage6_report.md)。
