# 六轮研究精编技术报告 v1.0

本版按用户要求，将完整研究档案压缩为约 30–40 页的中文 PDF。保留研究目标、连续与离散模型、架构选择、训练方法、八组关键命题的假设与证明、六轮主要数据、当前结论和后续问题。删除重复报告、96 次运行的逐条配置及大量原始数据附录；原始档案仍可从文内固定链接追溯。

- [精编版 PDF](Maxwell_Research_Concise_Report_v1.pdf)：正式交付文档；准确页数见 `pdf_validation.json`。
- [可编辑正文](report.md)：含公式与图表引用。
- `overview.md`、`core_theory.md`、`evidence.md`：本版摘要、完整关键证明和证据入口。
- `latest_comparison.pdf/png`、`figure_data.json`：第六轮对照图及原始汇总数据。
- `source_manifest.json`、`document_manifest.sha256`：输入和交付文件校验值。
- `pdf_validation.json`：页数、目录、数据转录、字体及版面检查结果。

科学数据固定于 `a937f99f7ed312e5914d46ac4b75c2dff6f18017`，完整版文档固定于 `11e6924207af6a41040e50d9a8d94c7974135011`。本版没有新增实验、重新选择模型或覆盖历史文件。K1–K8 是阅读索引，不是新增原创定理。关键证明补明半双线性约定、inf-sup 定义、独立列选择、对偶右端和一般边界维数的行列式符号，科学结论不变。

## 重建与核验

需要完整仓库副本、Python、Matplotlib、PyMuPDF、Pandoc、XeLaTeX，以及 Noto CJK、DejaVu Sans 和 Latin Modern Math 字体。当前云环境已有这些工具；不需要 GPU，不运行训练。

在仓库根目录执行：

```sh
python research/reports/compact_v1/build_compact.py
python research/reports/compact_v1/validate_compact.py
```

构建器读取完整版综合正文与固定科学数据，将长公式重新换行，并以 12 pt 正文排版。校验器核对直接输入哈希、与固定提交的一致性、20 个候选的逐种子数据、32 项均值/样本标准差及 PDF 完整性。通过后生成正式文件名和交付哈希。中间的 `report.pdf`、日志及预览图片不入库。

本项核验仅保证文档和数据转录一致，不构成连续 Maxwell 谱或全轮廓可靠认证。所有数字保持原统计口径；源误差与谱误差不能互相替代，当前严格五根目标仍未达成。
