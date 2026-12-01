# 六轮研究完整技术报告 v1.0

本目录是新增文档发布，不是第七轮实验。科学数据固定于
`a937f99f7ed312e5914d46ac4b75c2dff6f18017`，96 次历史运行及六轮报告均未修改。

## 文件

- `Maxwell_Research_Complete_Report_v1.pdf`：最终中文 PDF，含正文、六轮阶段报告、完整理论、逐种子表、96 次运行档案和原始汇总。
- `main.md`：本次新增综合分析正文。
- `report.md` / `report.tex`：从固定档案自动汇编的可编辑完整稿。
- `source_manifest.json`：汇编直接输入的 SHA-256。
- `artifact_inventory.csv`：96 次运行全部 5589 个文件的路径、大小、SHA-256；包含不可重复计为新增训练的历史模型。
- `archive_validation.json`：对 9094 条运行输出/快照哈希的核对。
- `pdf_validation.json`：最终页数、文本/目录覆盖、缺字与版面检查。
- `document_manifest.sha256`：本次发布文件的校验值。
- `Maxwell_Report_Editable_and_Evidence_v1.zip`：可编辑稿、构建脚本、原始研究文档、96 次运行的文本/指标及追溯清单。权重与大型矩阵仍在固定仓库版本，ZIP 不重复包含它们。

## 重建

需要 Python 3.12、fontTools、Matplotlib、PyMuPDF、Pandoc 3.1.11.1、XeLaTeX，以及 Noto Serif/Sans/Mono CJK、DejaVu Sans、Latin Modern Math 字体。当前云环境的排版依赖直接可用；无需 GPU，不启动神经训练。

在完整仓库副本中执行：

```sh
python research/reports/comprehensive_v1/make_figure.py
python research/reports/comprehensive_v1/build_report.py
python research/reports/comprehensive_v1/validate_pdf.py
```

构建器只读取科学档案，并只写本目录。完整哈希复核要求已有全部 96 次归档文件；文本与指标 ZIP 可用于查阅和编辑，不能代替缺少权重/缓存的完整研究仓库。

生成 PDF 用 `report.pdf` 为中间名称；通过校验后复制为最终名称。字体嵌入、真实公式、可检索文本和书签均保留。历史文档链接固定于科学基线提交；原文中的未来计划按当时阶段解释。

本次校验是文件与文档完整性检查，不是连续 Maxwell 谱或全轮廓误差认证。
