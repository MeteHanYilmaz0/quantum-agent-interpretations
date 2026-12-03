[English](../README.md) | [Türkçe](./README.tr.md) | [Deutsch](./README.de.md) | [Español](./README.es.md) | **中文**

# 量子诠释智能体实验平台 (Quantum Interpretations Agent Lab)

[![PyTorch complex128](https://img.shields.io/badge/PyTorch-complex128-EE4C2C?logo=pytorch&logoColor=white)](../core/quantum_kernel.py)
[![Tests 38/38](https://img.shields.io/badge/pytest-38%2F38%20passed-2ea44f)](../tests/)
[![AST Zero-Circularity](https://img.shields.io/badge/AST%20Audit-Zero--Circularity%20PASSED-0ea5e9)](../core/epistemic_boundary.py)
[![7 Interpretations](https://img.shields.io/badge/Interpretations-7%20Backends-8b5cf6)](../backends/)
[![Three.js 3D](https://img.shields.io/badge/3D%20Visualization-Three.js%20%2B%20MP4-f59e0b)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4)

一个基于无循环论证（*non-circular*）、透明白盒（*glass-box*）PyTorch `complex128` 张量内核的实验研究平台，涵盖 **第 0–8 阶段**，通过学习智能体、符号回归、谱指针基对齐、Kripke/Bell 模态逻辑验证器、贝叶斯/奥卡姆模型评估与反事实因果引擎，系统对比 **Everett（多世界）**、**哥本哈根**、**Bohm 力学**、**GRW 自发坍缩**、**QBism**、**关系量子力学（RQM）** 与 **超决定论（Superdeterminism）** 七大量子诠释。

> **快速导航：**
> - [通俗导读 (README_SIMPLE.md)](../README_SIMPLE.md) — 面向大众的简明科普总结
> - [交互式演示文稿 (slides/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) — 分章节可视化幻灯片
> - [交互式实验界面 (lab_ui/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) — 浏览器离线运行，或通过 `lab_server.py` 启动实时实验
> - [3D 实验讲解视频 (quantum_experiments_3d.mp4)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) — 基于 Three.js + SwiftShader 渲染的 3D 可视化视频
> - [自动科学摘要报告 (summary_report.md)](../reports/summary_report.md) — 由实验输出直接编译生成的原始数据报告

---

## 3D 实验视频预览（自动播放）

<p align="center">
  <a href="https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4">
    <img src="../video_3d/output/preview.gif" alt="3D 实验视频预览" width="720" />
  </a>
</p>

> **观看与交互：** [Full-HD 1280×720 MP4](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) · [实时 3D 播放器 (EN/TR)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/) · [实时幻灯片 (EN)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) · [幻灯片 PDF（GitHub 在线预览）](../slides/Quantum_Interpretations_Slides_EN.pdf)

---

## 视觉画廊（3D 关键帧）

| 第 1 阶段：Everett 16 分支玻恩树 | 第 4 阶段：24 条互不相交的 Bohm 双缝轨迹 |
| :---: | :---: |
| ![Everett 16-branch Born tree](../video_3d/output/keyframes/ch1.png) | ![24 non-crossing Bohmian double-slit trajectories](../video_3d/output/keyframes/ch4.png) |
| 幺正 $`M=16`$ 纠缠方差（envariance）微分支演化与玻恩概率（$`\cos^2(\theta/2)`$）的涌现学习 | 导航波速度场下互不相交的 24 条 Bohm 轨迹及 $`V^2 + D^2 = 1`$ 互补性验证 |

---

## 系统架构

本平台采用四层**透明白盒（*glass-box*）**架构，严格阻断智能体偷窥底层物理内核中的隐藏振幅或硬编码玻恩公式：

```mermaid
flowchart LR
    A["透明白盒张量内核<br/>(PyTorch complex128, 幺正演化/Kraus)"] --> B["防泄漏认知隔离墙<br/>(ObservationFilter & AST 审计器)"]
    B --> C["学习智能体<br/>(分支下注策略, 自编码器, Adam/LHV)"]
    C --> D["形式化与反事实解释器<br/>(符号回归, 谱对齐, Kripke, 因果干预)"]
```

1. **透明白盒张量内核 ([core/quantum_kernel.py](../core/quantum_kernel.py))：** 纯 `complex128` 幺正演化、偏迹（*partial trace*）、Kraus 量子通道与 5 种诠释后端 ([backends/](../backends/))。
2. **防泄漏认知隔离墙 ([core/epistemic_boundary.py](../core/epistemic_boundary.py))：** 仅向智能体暴露可观测子系统与测量记录的防泄漏观测过滤器，以及在内核和 Everett 代码中严禁任何硬编码 `Born`/概率捷径的 AST 静态审计器。
3. **学习智能体 ([experiments/](../experiments/))：** 分支下注智能体、自编码器（*autoencoder*）表征学习器、主动推理（*active inference*）智能体与 Bell/CHSH 角度优化器。
4. **形式化与反事实解释器 ([explain/](../explain/))：** 符号回归、谱指针基对齐、Kripke/Bell 公理验证器以及反事实干预（*do-intervention*）因果引擎。

---

## 第 0 – 5 阶段：科学发现与已验证指标

### 第 0 阶段：零循环论证（Zero-Circularity）审计
- **AST 审计状态：** `PASSED`
- **已审计模块：** [`quantum_kernel.py`](../core/quantum_kernel.py), [`everett.py`](../backends/everett.py)
- **验证结论：** 静态 AST 分析严格证明，底层内核与 Everett 分支演化逻辑中不存在任何预置（*hard-coded*）的玻恩规则或概率估计捷径。

---

### 第 1 阶段：分支下注与玻恩规则发现（符号回归）
智能体仅通过分支标签与奖励反馈学习下注策略，随后由符号回归从策略中提取解析数学定律：

$$
P(\text{分支 } 0) = \cos^2\!\left(\frac{\theta}{2}\right)
$$

| 实验分支 | 发现的公式 | MSE (Born) | MSE (0.5 内部区域) | $`R^2`$ |
| :--- | :--- | ---: | ---: | ---: |
| `naive_branch_counting` | `1/2` | 0.09563 | 0.00520 | -0.0013 |
| `zurek_envariance` | `cos(theta/2)**2` | 0.00006 | 0.10882 | 0.9997 |
| `deutsch_wallace` | `cos(theta/2)**2` | 0.00008 | 0.11311 | 0.9993 |
| `deutsch_wallace_no_diachronic` | `1/2` | 0.09063 | 0.00771 | -0.0000 |
| `deutsch_wallace_no_symmetry` | `1 - sin(theta/2)**6.9051` | 0.06481 | 0.15812 | 0.9998 |
| `copenhagen_baseline` | `cos(theta/2)**2` | 0.00016 | 0.10490 | 0.9986 |

**反事实因果发现：**
- **Zurek 纠缠方差**（$`M=16`$ 等范数微分支）： 在缺乏对称性与纠缠方差机制时，无权重的朴素分支计数收敛至常数策略 `1/2`（$`\mathrm{MSE}_{0.5} = 0.00520`$）。开启幺正 $`M=16`$ 微分支后，发现的定律转变为 $`\cos^2(\theta/2)`$（$`\mathrm{MSE}_{\mathrm{Born}} = 0.00006`$）。
- **Deutsch–Wallace 历时一致性消融（`use_diachronic=False`）：** 完整的 Deutsch–Wallace 智能体发现 $`\cos^2(\theta/2)`$（$`\mathrm{MSE}_{\mathrm{Born}} = 0.00008`$），而关闭历时一致性后策略坍缩为 `1/2`（$`\mathrm{MSE}_{0.5} = 0.00771`$）。
- **Deutsch–Wallace 交换对称性消融（`use_symmetry=False`）：** 移除交换对称性后，智能体退化为非玻恩的非对称定律（`1 - sin(theta/2)**6.9051`，$`\mathrm{MSE}_{\mathrm{Born}} = 0.06481`$）。

**多种子统计对比（5 个随机种子：`[11, 22, 33, 42, 55]`，95% 置信区间）：**
- **Welch t 检验（朴素计数 vs. Zurek 纠缠方差）：** $`p = 3.943 \times 10^{-8}`$
- **Welch t 检验（朴素计数 vs. Deutsch–Wallace）：** $`p = 3.923 \times 10^{-8}`$

| 第 1A 阶段分支 | 平均 MSE | 标准差 | 95% 置信区间 |
| :--- | ---: | ---: | :---: |
| `naive_branch_counting` | 0.09234 | 0.00186 | `[0.09003, 0.09465]` |
| `zurek_envariance` | 0.00007 | 0.00002 | `[0.00005, 0.00009]` |
| `deutsch_wallace` | 0.00008 | 0.00003 | `[0.00004, 0.00012]` |
| `deutsch_wallace_no_diachronic` | 0.09025 | 0.00285 | `[0.08670, 0.09379]` |
| `copenhagen_baseline` | 0.00020 | 0.00010 | `[0.00009, 0.00032]` |

---

### 第 2 阶段：量子达尔文主义与指针基发现
尝试从环境碎片（*environment fragments*）重构系统状态的智能体，在跨越退相干阈值后自发发现了指针基：

- **临界耦合强度**（$`g_c`$）： `0.05`（`0.050`）—— 跨越 `0.90` 指针基对齐阈值的临界点。
- $`g = 0`$ **（无退相干）：** 环境碎片携带零系统信息（$`\mathrm{latent}\ R^2 = 0.0000`$）。
- $`g = \pi/4`$ **指针轴对齐度：** `1.0000`（保真度 Fidelity：`1.0000`）。
- **旋转轴测试对齐度：** `1.0000`。

| 第 2 阶段条件（5 个种子） | 平均对齐度 | 标准差 | 95% 置信区间 |
| :--- | ---: | ---: | :---: |
| `g_0.0` | 0.0000 | 0.0000 | `[0.0000, 0.0000]` |
| `g_pi_4` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |
| `rotated_axis` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |

---

### 第 3 阶段：Wigner 的朋友、Frauchiger–Renner Kripke 验证与 QBism
- **幺正演化** $`P(W_1 = \text{ok}, W_2 = \text{ok})`$： `0.083333`（理论值：$`1/12 = 0.083333`$）。
- **策略相变：** 对于 Everett、Bohm 与 QBism，Wigner 的最优策略在噪声阈值 $`\gamma_c = 0.5`$ 处从 `interference_test` 切换为 `record_read`。
- **GRW 临界尺度：** 即使在 $`\gamma = 0`$ 时，自发坍缩（$`\lambda = 0.05`$）也会在粒子数超过 $`N_c = 13.86`$ 时摧毁干涉。
- **哥本哈根切割偏移：** 将海森堡切割（Heisenberg cut）从 Wigner 移至 Friend 会使 $`P(\Phi^+)`$ 从 `1.0` 跌落至 `0.5`。

**Frauchiger–Renner Kripke 公理矩阵（`Q / S / C / M`）：**

| 诠释 | Q（幺正性） | S（单一结果） | C（智能体一致性） | M（记忆稳定性） | 违反的公理 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `everett` | ✓ | ✗ | ✓ | ✓ | `S` |
| `grw` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_friend_cut` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_wigner_cut` | ✓ | ✓ | ✓ | ✓ | `无（依赖切割位置）` |
| `bohm_equilibrium` | ✓ | ✓ | ✓ | ✗ | `M` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | `C` |

**QBism SIC-POVM 主动推理与 *Urgleichung*：**
- **初始熵：** `3.2581` → **最终熵：** `1.9309`
- ***Urgleichung* 最大误差：** `2.78e-16`
- **Dutch-Book 套利利润率（*Urgleichung* / 违反时）：** `0.000000` / `0.2500`

---

### 第 4 阶段：双缝干涉、延迟选择量子擦除与 Bohm 轨迹

$$
V^2 + D^2 = 1
$$

- **Englert 互补关系：** $`V^2 + D^2 = 1.0000`$ —— 在所有探测器重叠度下最大偏差为 $`\lvert V^2 + D^2 - 1 \rvert = 4.44 \times 10^{-16}`$。
- **延迟选择量子擦除：** 在（+ / −）子系综中可恢复干涉条纹可见度 $`V_{\mathrm{erased}} = 1.000`$，而总图样的可见度始终保持 `0.000`（**无逆因果信号传递：** `True`，迹距离 Trace Distance：`1.67e-16`）。
- **诠释分化：** 将哥本哈根切割置于探测器处会使 $`V_{\mathrm{erased}}`$ 从 `1.0` 坍缩至 `0.0`；而 GRW 在 $`N = 80`$ 时会将 $`V_{\mathrm{erased}}`$ 指数级抑制至 `0.0183`。
- **Bohm 导航波轨迹：** 模拟了 `24` 条轨迹，**互不相交验证**结果为 `True`。

---

### 第 5 阶段：Bell/CHSH 非定域性、Tsirelson 界学习与 GRW 坍缩

$$
S(N) = 2\sqrt{2}\,\exp(-\lambda N \tau)
$$

- **经典定域隐变量（LHV）：** 全部 16 种确定性策略均受限于 $`S = 2.0000`$（$`P_{\mathrm{win}} = 0.75`$ / 75%）。
- **学习到的量子策略：** 可微 Adam 智能体发现 Tsirelson 最优角度，达到 $`S = 2.8284`$（$`P_{\mathrm{win}} = 0.8536`$ / 85.4%）。
- **GRW 自发坍缩：** $`S(N)`$ 按 $`2\sqrt{2}\exp(-\lambda N \tau)`$ 衰减，并在临界尺度 $`N_{\mathrm{Bell}} = 6.93`$ 处跌破 Bell 界限 $`S = 2.0`$（首个离散跨越点为 $`N = 7`$，报告中的 GRW 值为 $`S = 1.7155`$）。

**Bell/CHSH 公理矩阵（`L / S / R / I`）：**

| 诠释 | L（定域性） | S（单一结果） | R（实在性） | I（测量独立性） | $`S`$ 值 | 违反的公理 |
| :--- | :---: | :---: | :---: | :---: | ---: | :--- |
| `classical_lhv` | ✓ | ✓ | ✓ | ✓ | 2.0000 | `无 (S <= 2.0)` |
| `bohm` | ✗ | ✓ | ✓ | ✓ | 2.8284 | `L` |
| `everett` | ✓ | ✗ | ✓ | ✓ | 2.8284 | `S` |
| `copenhagen` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `grw` | ✗ | ✓ | ✓ | ✓ | 1.7155 | `L` |

---

## 专业术语表

| 术语 | 说明 |
| :--- | :--- |
| **零循环论证（Zero-Circularity）** | 智能体不从物理内核复制玻恩规则或测量概率，而是仅通过奖励与观测自行发现概率规律的原则（由 `epistemic_boundary.py` 进行 AST 审计）。 |
| **纠缠方差（Envariance）** | Zurek 提出的对称性原理（纠缠辅助不变性），利用系统-环境纠缠态在局域幺正变换下的不变性推导玻恩权重。 |
| **Deutsch–Wallace 定理** | 证明在多世界诠释中，理性决策论公理（交换对称性 + 历时一致性）必然唯一导出玻恩规则的定理。 |
| **量子达尔文主义与指针基** | 环境仅选择性地复制系统的特定稳定态（*pointer states*），从而使经典客观性得以涌现的机制。 |
| **Frauchiger–Renner 与 Kripke 模型** | 证明在“观测者嵌套观测者”场景下，幺正性（`Q`）、单一结果（`S`）、一致性（`C`）与记忆稳定性（`M`）四条公理无法同时满足的模态逻辑框架。 |
| **SIC-POVM 与 *Urgleichung*** | QBism 中的对称信息完备正算子值测度（*Symmetric Informationally Complete POVM*）及其概率一致性方程；违背该方程会导致 **Dutch-Book**（必亏套利）漏洞。 |
| **Englert 互补性**（$`V^2 + D^2 = 1`$） | 双缝干涉中条纹可见度（$`V`$）与路径可区分度（$`D`$）之间的平方和上界约束。 |
| **Bell / CHSH 与 Tsirelson 界** | 相对于经典定域实在论的 $`S \le 2.0`$ 上界，量子力学可达到 $`S = 2\sqrt{2} \approx 2.8284`$ 的最大关联界限。 |
| **GRW 自发坍缩** | 假设波函数会随粒子数（$`N`$）和坍缩速率 $`\lambda`$ 自发局域化的非线性坍缩模型（$`N_c = 13.86`$，$`N_{\mathrm{Bell}} = 6.93`$）。 |
| **符号回归与反事实引擎** | 从训练好的智能体策略中提取闭式数学方程（`symbolic_regression.py`），并通过 `do(...)` 干预生成因果判断（`counterfactual.py`）的可解释性模块。 |

---

## 第 6–8 阶段扩展实验（压力测试、贝叶斯/奥卡姆评估与真实实验边界）

- **第 6 阶段（Everett 玻恩规则压力测试，通过 3/4）：** 无理数纠缠方差以 $`O(1/M)`$ 收敛（斜率 `-0.96`），Kelly/CRRA 与 Qutrit（$`d=3`$，MSE `0.00000`）均通过，但非加性 `maximin_worst_case` 退化回 `1/2` 陷阱（`MSE_half = 0.00224`）。
- **第 7 阶段（7 诠释 Bell 矩阵与贝叶斯/奥卡姆选择）：** 新增 **RQM**（违背 `R`）与 **超决定论**（违背 `I`，Tsirelson 需 $`M = 0.4142`$ / `0.77` bit 微调）。在 `balanced_scientific` 下 **Everett** 领先（`0.8200`）；在 `strict_falsifiability_popper` 下 **GRW** 领先（`0.8995`）；交叉阈值 $`w_f^* = 0.2342`$。
- **第 8 阶段（Leggett–Garg** $`K_3`$ **与真实 GRW 实验边界）：** Adam 智能体发现 Lüders 界 $`K_3^* = 1.5000`$（$`N_{\mathrm{LG}} = 5.96`$）。结合 Majorana、Vinante、LISA Pathfinder 与 Fein 物质波边界，**Adler 2007** 被排除，**GRW 1986** 存活（`44.85%` 参数空间），贝叶斯交叉阈值上移至 `0.2615`。

---

## 快速开始（可复现运行）

```bash
# 1. 运行全部单元测试与物理深度测试 (38/38)
pytest -v

# 2. 运行第 0-8 阶段实验、多种子统计分析并生成 summary_report.md
python run_all.py

# 3. 启动交互式实验室服务器 (http://127.0.0.1:8765)
python lab_server.py

# 4. 重新生成 Three.js 3D 视频与关键帧（可选运行 audio_synth.py 生成配乐）
python video_3d/audio_synth.py
python video_3d/render_video.py
```

- **离线实验室：** 无需启动服务器，直接在浏览器中打开 [`lab_ui/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) 即可运行（基于 `lab_ui/data/results_bundle.js`）。
- **演示文稿：** 在浏览器中打开 [`slides/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) 即可浏览各阶段的交互式总结幻灯片。

---

## 模块结构树

```text
quantum-agent-interpretations/
├── core/
│   ├── quantum_kernel.py        # PyTorch complex128 幺正/Kraus 张量内核
│   └── epistemic_boundary.py    # 防泄漏观测过滤器 & AST 零循环审计器
├── backends/
│   ├── base.py                  # 统一诠释接口
│   ├── everett.py               # 多世界诠释 (M=16 纠缠方差微分支)
│   ├── copenhagen.py            # 海森堡切割 & 投影坍缩
│   ├── bohm.py                  # 导航波速度场 & 24 条互不相交轨迹
│   ├── grw.py                   # 自发坍缩 (N_c=13.86, N_Bell=6.93)
│   └── qbism.py                 # SIC-POVM 主动推理 & Urgleichung / Dutch-Book
├── experiments/
│   ├── phase1_born_betting.py   # 第 1 阶段: 玻恩规则发现 & Deutsch-Wallace 消融实验
│   ├── phase2_pointer_darwinism.py # 第 2 阶段: 量子达尔文主义 & 指针轴
│   ├── phase3_wigners_friend.py # 第 3 阶段: Wigner 的朋友 & Frauchiger-Renner
│   ├── phase4_double_slit_eraser.py # 第 4 阶段: 双缝、量子擦除 & Bohm 轨迹
│   ├── phase5_bell_chsh.py      # 第 5 阶段: Bell/CHSH、Tsirelson & GRW 坍缩
│   └── stats_benchmark.py       # 5 种子统计基准 & Welch t 检验
├── explain/
│   ├── symbolic_regression.py   # 从策略中发现闭式数学公式
│   ├── spectral_alignment.py    # 指针基对齐 & 保真度分析
│   ├── epistemic_logic.py       # Kripke (Q/S/C/M) & Bell (L/S/R/I) 验证器
│   └── counterfactual.py        # 反事实因果 (do-intervention) 引擎
├── lab_ui/                      # 交互式 HTML5/Canvas/SVG 实验室 & JSON/JS 数据包
├── slides/                      # 交互式演示幻灯片 (slides/index.html)
├── video_3d/                    # Three.js + Playwright 3D 视频与关键帧生成器
├── reports/
│   └── summary_report.md        # 自动生成的科学摘要报告
├── tests/                       # 第 0-5 阶段与物理深度测试套件 (23/23 pytest)
├── lab_server.py                # 零依赖实时实验 HTTP 服务器
├── run_all.py                   # 主实验与报告编排入口
├── pyproject.toml               # 项目依赖与 pytest 配置
├── README_SIMPLE.md             # 面向大众的简明科普总结
└── .gitignore                   # 排除缓存及可重新生成的 ambient_score.wav
```
