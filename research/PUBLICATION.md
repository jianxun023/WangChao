# 第四轮实验结果发布说明

2026-12-01（Asia/Shanghai）。仓库jianxun023/WangChao，分支research/maxwell-stage4，基于第三轮提交0ef7d9dcea1073129370f87e6cc52e29206c0112。

本轮新增完整研究报告、PNG/SVG图、逐种子/汇总/配对CSV；E034P预检、E034的15配对训练、E035的21空间评价，共17次新增运行。累计56次，前三轮39次运行全部字节不变。N8/N9完整公式、假设和证明随每个运行快照保存。原始方向、完整缓存、最佳/最终权重及优化器、501目标观测、11公共评分、谱/极点/场、配置、日志和输入/输出哈希均直接入库。

验证选择为full。新源测试最大X算子相对误差的五种子均值：initial 105.89%、fixed32 105.70%、full 62.82%、adaptive 107.70%、pod 12.82%；最大匹配η误差均值：fixed32 2.023%、full 1.052%、adaptive 1.278%、pod 1.475%。新增15模型中，五根全部达到0.1%且无额外根的模型为0/15。 负结果与第0步检查点全部保留；所有方法的训练边界信息访问和不同计算成本明确记录。六个未变谱文件逐字节复用E033，新源误差均重新计算。持续谱基准不是未知谱测试。

每次运行记录Git基线和执行源码全文；未提交源文件也在快照中，不能仅靠工作区diff复现。完整VSR、FiLM/FNO/PENN比较、连续谱收敛及全轮廓认证尚未执行。

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage4_archive.py
```

第一条验证发布文件；第二条核对56次归档、15模型重载后的边积分和完整/活动损失、11点公共最优选择、40次方向增益、统一训练代码、配对起点、冻结时序、缓存谱、登记表与链接。结果见results/stage4_validation.json和publication_validation.json。均为归档/实现核验，不是谱认证。

不上传重复ZIP、虚拟环境、字节码或字体缓存。前三轮发布说明、验证和上传清单保存于releases/stage1_*、stage2_*、stage3_*；历史清单应在对应历史提交中核对，主文已升级。当前入口为 [第四轮报告](results/stage4_report.md)，包含完整统计定义、复现命令与开放问题。
