# 完整研究方案 v1.0

2026-12-04（北京时间）。将P001与P001-CS整合为统一的离线训练、在线小空间求解及理论/实验计划。原方案、证明、文献和历史109次运行保持不变；没有新算法成绩或训练。

建议先读[方案正文](plan.md)，完整可阅读版为[PDF](Maxwell_Unified_Research_Plan_v1.pdf)。PDF共26页，包括正文和两个完整证明附录；[构建源稿](report.md)与[构建脚本](build_pdf.py)一并保存。

重建需要Python 3、Pandoc、XeLaTeX、Noto CJK与DejaVu Sans字体。在仓库根目录运行 `python research/proposals/P001_complete_v1/build_pdf.py`。构建脚本只修正汇编稿中的下标括号、有限网最大值的一处损坏排版记号、长公式换行与章节分页；两份证明快照保持原件字节。理论状态不因排版修改改变。

本版重点补齐：新区域没有精确电场时怎样选组；候选生成器冻结后怎样重新形成重要性标签；公共迹/梯度约束与局部成本的边界；二次谱问题的2r阶线性化；经验验证、独立参考比较与固定离散认证的区别。

- [附录A：P001七项条件式证明](appendices/P001_theory.md)
- [附录B：CS四项条件式证明](appendices/CS_theory.md)
- [证明原件与副本哈希](appendices/source_manifest.json)
- [设计起点配置](design_defaults.json)：研究建议，不是可直接启动的实验配置
- [来源与版本](provenance.json)
- [文档/PDF验证](validation.json)
- [全部文件哈希](manifest.sha256)

首期沿用历史B0搜索域 $1.2<\Re\eta<2.4$、$-0.6<\Im\eta<0.6$核对实现。几何和材料扩展后须重新核查适用性与轮廓，不能默认根数不变。E043仍未执行，阶段U0—U6尚未开始。
