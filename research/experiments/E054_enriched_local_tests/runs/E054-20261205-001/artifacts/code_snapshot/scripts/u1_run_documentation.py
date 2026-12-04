"""Shared report-template text for the E046/E047 preregistrations."""
import json
from maxwell_research.archive import sha256


def preregister(root, eid, cfg, title, names):
    proofs = "\n".join(f"- [{n}](theory_snapshot/{n})，SHA-256 {sha256(root/'research'/n)}。" for n in names)
    return f"""# {eid}：{title}

本报告按research/templates/experiment_report.md的0—10节结构建立。

## 0. 身份与版本

状态：运行前planned。run_id、开始/结束时间、代码基线、源代码逐字快照、
输入/网格SHA-256、Python依赖、硬件和线程见本目录config.json、provenance.json、
snapshot_manifest.json、status.json。当前设计为float64/complex128、单线程，未训练。
所有候选/节点/随机种子在配置中冻结，不修改历史档案。

## 1. 问题、主张与反驳条件

{title}。本轮仅在固定开发实例上诊断，完整控制变量、案例矩阵和失败规则
在下列不可变附件和配置中。不能把小空间表示良好当作谱完整性保证。

## 2. 完整数学模型

Ω=(0,1)³，A=2I、N=16I，η=k²、主值平方根，无量纲。

$$2\\operatorname{{curl}}\\operatorname{{curl}}u-16\\eta u=0,\\quad
\\operatorname{{curl}}\\operatorname{{curl}}v-\\eta v=0,$$
$$ (u-v)\\times n=0,\\quad
(2\\operatorname{{curl}}u-\\operatorname{{curl}}v)\\times n=0.$$

同一h=1/4轴向网格，Nédélec边元604个单场边自由度，288个共同边界自由度，
完整双场920维；剔除54个内部梯度方向后的完整约束空间866维。
场采用联合L²归一化，主评价范数H(curl)。搜索区Reη∈(1.2,2.4)、Imη∈(−0.6,0.6)。

## 3. 全部假设及证据

M与物理Gram正定、边元相容、共享迹、梯度约束和坐标转换在代码中检查。
所有逆移位/源解/补空间逆都记录可逆性或残差；失效时记录失败，不延用其公式。
基在每次求谱中固定，投影为线性矩阵铅笔。没有全轮廓可逆性证书、连续谱保证或新几何测试。

## 4. 定理、引理及完整证明附件

以下为本次固定附件的完整公式、假设、结论、逐步证明与适用边界；均为标准条件式推导。
它们构成本报告的一部分，不依赖可变主文。15号原件排版校勘在20号附件中写明。

{proofs}

## 5. 离散模型与方法

所有有向边、矩阵、积分、源载荷、物理提升、试探/测试空间和直接投影公式在上述附件写全。
本次无新增网络、神经元、FiLM、优化器或训练损失；对这些项目记为不适用。
参考根只作开发评分，不用来删根、选移位或在线生成基。

## 6. 数据、配置与算法

按冻结附件的步骤顺序执行，所有数据路径与哈希在provenance中。
运行使用scripts目录中本实验入口、--run-id唯一编号，已有编号不可覆盖。
没有Beyn轮廓求根或随机残差筛选；所有有限广义谱照实保留。

~~~json
{json.dumps(cfg,ensure_ascii=False,indent=2)}
~~~

## 7. 指标的精确定义

η/k误差、一一匹配、漏根/额外根、两场联合及各自根簇距离、单根共同相位、
完整弱对偶残差、β及费用见20号固定附件。精度目标η≤0.001、双场簇距离≤0.01，
全部五根匹配且无额外根。参考离散误差尚未包含。有限节点结果不能写成ρ_cert。

## 8. 实际结果与原始证据

运行前未执行。运行完成后，本报告末尾追加实际结果，metrics、artifacts保存所有案例，
包括未达标与失败案例，output_manifest.json固定全部文件哈希。

## 9. 理论解释与限制

结果只说明当前网格和冻结配方的表现，数值不代替条件式命题的假设。
精确补空间反馈和全局逆测试构造是昂贵参考，不能作为已有廉价神经求解器成绩。
本轮不自动触发U2/U3训练，需结合稳定性、局部成本和后续独立参数验证。

## 10. 复现、归档与后续

运行前源码和理论逐字保存，失败也留存。只允许新编号重新运行。
结束时更新登记表、理论台账与自然语言总结，不覆盖112次历史运行。
"""
