<p align="center">
  <strong>English</strong> |
  <a href="./docs/README.tr.md">Türkçe</a> |
  <a href="./docs/README.de.md">Deutsch</a> |
  <a href="./docs/README.es.md">Español</a> |
  <a href="./docs/README.zh.md">中文</a>
</p>

# Testing Quantum Interpretations with Learning Agents (Quantum Interpretations Agent Lab)

[![PyTorch complex128](https://img.shields.io/badge/PyTorch-complex128-EE4C2C?logo=pytorch&logoColor=white)](./core/quantum_kernel.py)
[![Tests 38/38](https://img.shields.io/badge/pytest-38%2F38%20passed-2ea44f)](./tests/)
[![AST Zero-Circularity](https://img.shields.io/badge/AST%20Audit-Zero--Circularity%20PASSED-0ea5e9)](./core/epistemic_boundary.py)
[![7 Interpretations](https://img.shields.io/badge/Interpretations-7%20Backends-8b5cf6)](./backends/)
[![Three.js 3D](https://img.shields.io/badge/3D%20Visualization-Three.js%20%2B%20MP4-f59e0b)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4)

An experimental research platform that evaluates **Everett (Many-Worlds)**, **Copenhagen**, **Bohmian Mechanics (Pilot-Wave)**, **GRW Spontaneous Collapse**, **QBism**, **Relational Quantum Mechanics (RQM)**, and **Superdeterminism** on a non-circular, glass-box PyTorch `complex128` tensor kernel across **Phases 0–8** using learning agents, symbolic regression, spectral pointer-basis alignment, Kripke/Bell modal logic verifiers, Bayesian/Occam model selection, and a counterfactual causal intervention engine.

> **Quick Access:**
> - [Plain-Language Guide (README_SIMPLE.md)](./README_SIMPLE.md) — Intuition-first overview for everyone
> - [Interactive Presentation — English (slides/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) | [Türkçe (slides/index_tr.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html)
> - [Interactive Lab UI (lab_ui/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) — Run offline in your browser or live via `lab_server.py`
> - [3D Experiment Video (quantum_experiments_3d.mp4)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) — Three.js + SwiftShader 3D walkthrough (English primary + selectable [EN](./video_3d/output/subtitles_en.srt) / [TR](./video_3d/output/subtitles_tr.srt) subtitles, or [live EN/TR 3D player](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/))
> - [Automated Scientific Summary Report (summary_report.md)](./reports/summary_report.md) — Raw report compiled directly from experiment outputs

---

## 3D Experiment Video Preview (Auto-Playing)

<p align="center">
  <a href="https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4">
    <img src="./video_3d/output/preview.gif" alt="Quantum Interpretations 3D Video Preview" width="720" />
  </a>
</p>

> **Watch & Interact:** [Full-HD 1280×720 MP4](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) · [Live 3D Three.js Player (EN/TR)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/) · [Live 18-Slide Deck (EN)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) · [Slides PDF (GitHub Viewer)](./slides/Quantum_Interpretations_Slides_EN.pdf)

---

## Visual Gallery (3D Keyframes)

| Phase 1: Everett 16-Branch Born Tree | Phase 4: 24 Non-Crossing Bohmian Double-Slit Trajectories |
| :---: | :---: |
| ![Everett 16-branch Born tree](./video_3d/output/keyframes/ch1.png) | ![24 non-crossing Bohmian double-slit trajectories](./video_3d/output/keyframes/ch4.png) |
| Unitary $`M=16`$ envariance micro-branching and discovery of Born probabilities $`\cos^2(\theta/2)`$ | 24 non-crossing Bohmian trajectories under the pilot-wave velocity field and $`V^2 + D^2 = 1`$ complementarity |

---

## System Architecture

The platform is built on a four-layer **glass-box** architecture that prevents learning agents from leaking hidden amplitudes or hard-coded Born formulas from the physical kernel:

```mermaid
flowchart LR
    A["Glass-Box Tensor Core<br/>(PyTorch complex128, Unitary/Kraus)"] --> B["Leak-Proof Epistemic Wall<br/>(ObservationFilter & AST Auditor)"]
    B --> C["Learning Agents<br/>(Betting Policy, Autoencoder, Adam/LHV)"]
    C --> D["Formal & Counterfactual Explainers<br/>(Symbolic Regression, Spectral, Kripke, Causal)"]
```

1. **Glass-Box Tensor Core ([core/quantum_kernel.py](./core/quantum_kernel.py)):** Pure `complex128` unitary evolution, partial trace, Kraus channels, and 5 interpretation backends ([backends/](./backends/)).
2. **Leak-Proof Epistemic Wall ([core/epistemic_boundary.py](./core/epistemic_boundary.py)):** A leak-proof observation filter exposing only observable subsystem/register records to agents, paired with an AST auditor forbidding `Born` or probability heuristics in the kernel and Everett code.
3. **Learning Agents ([experiments/](./experiments/)):** Branching betting agents, autoencoder representation learners, active inference agents, and Bell/CHSH angle optimizers.
4. **Formal & Counterfactual Explainers ([explain/](./explain/)):** Symbolic regression, spectral alignment, Kripke/Bell axiom verifiers, and a counterfactual `do(...)` intervention engine.

---

## Phase 0 – Phase 5 Scientific Findings & Verified Metrics

### Phase 0: Zero-Circularity Audit
- **AST Audit Status:** `PASSED`
- **Audited Modules:** [`quantum_kernel.py`](./core/quantum_kernel.py), [`everett.py`](./backends/everett.py)
- **Verification:** Static AST analysis proves that no probability heuristics or hard-coded Born rules exist anywhere in the tensor kernel or Everett branching logic.

---

### Phase 1: Branching Betting & Born Rule Discovery (Symbolic Regression)
Agents learn betting policies solely from branch labels and reward feedback; symbolic regression extracts the closed-form analytical law of the learned policy:

| Experiment Arm | Discovered Formula | MSE (Born) | MSE (0.5 Interior) | $`R^2`$ |
| :--- | :--- | ---: | ---: | ---: |
| `naive_branch_counting` | `1/2` | 0.09563 | 0.00520 | -0.0013 |
| `zurek_envariance` | `cos(theta/2)**2` | 0.00006 | 0.10882 | 0.9997 |
| `deutsch_wallace` | `cos(theta/2)**2` | 0.00008 | 0.11311 | 0.9993 |
| `deutsch_wallace_no_diachronic` | `1/2` | 0.09063 | 0.00771 | -0.0000 |
| `deutsch_wallace_no_symmetry` | `1 - sin(theta/2)**6.9051` | 0.06481 | 0.15812 | 0.9998 |
| `copenhagen_baseline` | `cos(theta/2)**2` | 0.00016 | 0.10490 | 0.9986 |

$$
P_{\mathrm{Born}}(\theta) = \cos^2\!\left(\frac{\theta}{2}\right)
$$

**Counterfactual Findings:**
- **Zurek Envariance** ($`M=16`$ equal-norm micro-branches): Without symmetry/envariance, unweighted branch counting converges to the constant `1/2` policy ($`\mathrm{MSE}_{0.5} = 0.00520`$). Enabling unitary $`M=16`$ micro-branching shifts the discovered law to $`\cos^2(\theta/2)`$ ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00006`$).
- **Deutsch–Wallace Diachronic Consistency Ablation (`use_diachronic=False`):** Full Deutsch–Wallace converges to $`\cos^2(\theta/2)`$ ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00008`$), whereas disabling diachronic consistency collapses the policy back to `1/2` ($`\mathrm{MSE}_{0.5} = 0.00771`$).
- **Deutsch–Wallace Exchange Symmetry Ablation (`use_symmetry=False`):** Removing exchange symmetry allows non-Born asymmetric laws (`1 - sin(theta/2)**6.9051`, $`\mathrm{MSE}_{\mathrm{Born}} = 0.06481`$).

**Multi-Seed Statistical Comparison (5 Seeds: `[11, 22, 33, 42, 55]`, 95% Confidence Interval):**
- **Welch's t-test (Naive vs Zurek Envariance):** $`p = 3.943 \times 10^{-8}`$
- **Welch's t-test (Naive vs Deutsch–Wallace):** $`p = 3.923 \times 10^{-8}`$

| Phase 1A Arm | Mean MSE | Std | 95% Confidence Interval |
| :--- | ---: | ---: | :---: |
| `naive_branch_counting` | 0.09234 | 0.00186 | `[0.09003, 0.09465]` |
| `zurek_envariance` | 0.00007 | 0.00002 | `[0.00005, 0.00009]` |
| `deutsch_wallace` | 0.00008 | 0.00003 | `[0.00004, 0.00012]` |
| `deutsch_wallace_no_diachronic` | 0.09025 | 0.00285 | `[0.08670, 0.09379]` |
| `copenhagen_baseline` | 0.00020 | 0.00010 | `[0.00009, 0.00032]` |

---

### Phase 2: Quantum Darwinism & Pointer Basis Discovery
Agents attempting to reconstruct the system state from environment fragments spontaneously discover the pointer basis once decoherence coupling crosses a critical threshold:

- **Critical Coupling** ($`g_c`$): `0.05` (`0.050`) — threshold where pointer-axis alignment crosses `0.90`.
- $`g = 0`$ **(No Decoherence):** Environment fragments carry zero system information ($`\mathrm{latent}\ R^2 = 0.0000`$).
- $`g = \pi/4`$ **Pointer Axis Alignment:** `1.0000` (Fidelity: `1.0000`).
- **Rotated Axis Test Alignment:** `1.0000`.

| Phase 2 Condition (5 Seeds) | Mean Alignment | Std | 95% Confidence Interval |
| :--- | ---: | ---: | :---: |
| `g_0.0` | 0.0000 | 0.0000 | `[0.0000, 0.0000]` |
| `g_pi_4` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |
| `rotated_axis` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |

---

### Phase 3: Wigner's Friend, Frauchiger–Renner Kripke Verification & QBism
- **Unitary** $`P(W_1 = \mathrm{ok}, W_2 = \mathrm{ok})`$: `0.083333` (Theoretical: $`1/12 = 0.083333`$).
- **Strategy Transition:** For Everett, Bohm, and QBism, Wigner's optimal strategy flips from `interference_test` to `record_read` at noise threshold $`\gamma_c = 0.5`$.
- **GRW Critical Scale:** Even at $`\gamma = 0`$, spontaneous collapse ($`\lambda = 0.05`$) destroys interference above $`N_c = 13.86`$ particles.
- **Copenhagen Cut Shift:** Shifting Copenhagen's Heisenberg cut from Wigner to the Friend flips $`P(\Phi^+)`$ from `1.0` to `0.5`.

**Frauchiger–Renner Kripke Axiom Matrix (`Q / S / C / M`):**

| Interpretation | Q (Unitarity) | S (Single Outcome) | C (Agent Consistency) | M (Memory Stability) | Violated Axiom |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `everett` | ✓ | ✗ | ✓ | ✓ | `S` |
| `grw` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_friend_cut` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_wigner_cut` | ✓ | ✓ | ✓ | ✓ | `None (Cut-dependent)` |
| `bohm_equilibrium` | ✓ | ✓ | ✓ | ✗ | `M` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | `C` |

**QBism SIC-POVM Active Inference & *Urgleichung*:**
- **Initial Entropy:** `3.2581` → **Final Entropy:** `1.9309`
- ***Urgleichung* Maximum Error:** `2.78e-16`
- **Dutch-Book Profit Margin (*Urgleichung* / Violation):** `0.000000` / `0.2500`

---

### Phase 4: Double-Slit, Delayed-Choice Eraser & Bohmian Trajectories

$$
V^2 + D^2 = 1
$$

- **Englert Complementarity:** $`V^2 + D^2 = 1.0000`$ — maximum deviation across all detector overlaps is $`\lvert V^2 + D^2 - 1 \rvert = 4.44 \times 10^{-16}`$.
- **Delayed-Choice Quantum Eraser:** Sub-ensembles (+ / −) recover fringe visibility $`V_{\mathrm{erased}} = 1.000`$, while total pattern visibility remains `0.000` (**zero retrocausal signaling:** `True`, Trace Distance: `1.67e-16`).
- **Interpretation Divergence:** Placing Copenhagen's cut at the detector collapses $`V_{\mathrm{erased}}`$ from `1.0` to `0.0`, while GRW suppresses $`V_{\mathrm{erased}}`$ exponentially to `0.0183` by $`N = 80`$.
- **Bohm Pilot-Wave Trajectories:** `24` trajectories simulated with **non-crossing verification:** `True`.

---

### Phase 5: Bell/CHSH Nonlocality, Tsirelson Learning & GRW Collapse

$$
S(N) = 2\sqrt{2}\,\exp(-\lambda N \tau)
$$

- **Classical Local Hidden Variables (LHV):** All 16 deterministic strategies are capped at $`S = 2.0000`$ ($`P_{\mathrm{win}} = 0.75`$ / 75%).
- **Learned Quantum Strategy:** Differentiable Adam agents discover Tsirelson angles achieving $`S = 2.8284`$ ($`P_{\mathrm{win}} = 0.8536`$ / 85.4%).
- **GRW Spontaneous Collapse:** $`S(N)`$ decays exponentially and crosses below the Bell bound $`S = 2.0`$ at critical scale $`N_{\mathrm{Bell}} = 6.93`$ (first discrete crossing at $`N = 7`$, reported GRW value $`S = 1.7155`$).

**Bell/CHSH Axiom Matrix (`L / S / R / I`):**

| Interpretation | L (Locality) | S (Single Outcome) | R (Realism) | I (Measurement Independence) | $`S`$ Value | Violated Axiom |
| :--- | :---: | :---: | :---: | :---: | ---: | :--- |
| `classical_lhv` | ✓ | ✓ | ✓ | ✓ | 2.0000 | `None (S <= 2.0)` |
| `bohm` | ✗ | ✓ | ✓ | ✓ | 2.8284 | `L` |
| `everett` | ✓ | ✗ | ✓ | ✓ | 2.8284 | `S` |
| `copenhagen` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `grw` | ✗ | ✓ | ✓ | ✓ | 1.7155 | `L` |

---

## Terminology Glossary

| Term | Definition |
| :--- | :--- |
| **Zero-Circularity** | The principle that agents discover the Born rule or measurement probabilities solely from rewards and observations without reading them from kernel code (enforced by `epistemic_boundary.py` AST audit). |
| **Envariance (Entanglement-Assisted Invariance)** | Zurek's symmetry principle showing that an entangled system-environment state remains invariant under local unitary swaps, uniquely fixing Born weights. |
| **Deutsch–Wallace Theorem** | Decision-theoretic proof that rational agents in Many-Worlds obeying exchange symmetry and diachronic consistency must bet according to the Born rule. |
| **Quantum Darwinism & Pointer Basis** | The mechanism by which the environment redundantly copies stable *pointer* states of a system, giving rise to objective classical reality. |
| **Frauchiger–Renner & Kripke Model** | A modal-logic framework demonstrating that Unitarity (`Q`), Single Outcome (`S`), Agent Consistency (`C`), and Memory Stability (`M`) cannot all hold simultaneously in Wigner's Friend scenarios. |
| **SIC-POVM & *Urgleichung*** | Symmetric Informationally Complete POVMs used in QBism together with their probability consistency relation; violating it exposes an agent to a **Dutch-Book** (guaranteed loss). |
| **Englert Complementarity** ($`V^2 + D^2 = 1`$) | The strict quadratic trade-off in a double-slit interferometer between fringe visibility ($`V`$) and which-way distinguishability ($`D`$). |
| **Bell / CHSH & Tsirelson Bound** | Classical local-realistic theories are bounded by $`S \le 2.0`$, whereas quantum entanglement reaches the Tsirelson bound $`S = 2\sqrt{2} \approx 2.8284`$. |
| **GRW Spontaneous Collapse** | A nonlinear collapse model where wavefunctions localize spontaneously at a rate scaling with particle count $`N`$ and $`\lambda`$ ($`N_c = 13.86`$, $`N_{\mathrm{Bell}} = 6.93`$). |
| **Symbolic Regression & Counterfactual Engine** | The explainability layer extracting closed-form equations from trained policies (`symbolic_regression.py`) and testing causal claims via `do(...)` interventions (`counterfactual.py`). |

---

## Phase 6 – Phase 8 Extended Experiments (Stress Tests, Bayesian/Occam & Real-World Bounds)

### Phase 6: Everett Born Rule Adversarial Stress Tests (3/4 Passed)
- **Irrational Envariance Convergence:** Converges as $`O(1/M)`$ (log-log slope `-0.96`, $`M=64`$ max error `0.0071`).
- **Utility Invariance & Exposed Dependency:** Kelly log-utility (`MSE = 0.00010`) and CRRA (`MSE = 0.00018`) recover the Born rule, whereas non-additive `maximin_worst_case` collapses to the `1/2` trap (`MSE_half = 0.00224`) even with full $`M=16`$ Envariance.
- **Partial Decoherence & Qutrit** ($`d=3`$, Gleason Regime): Smooth stability ($`\epsilon = 0.1`$ arbitrage `0.0299`); naive `1/3` fails (`0.04297`), while Zurek Envariance and Deutsch–Wallace achieve `0.00000` MSE.

### Phase 7: 7-Interpretation Bell Matrix & Bayesian / Occam Model Selection
- **Complete Bell Axiom Matrix (`L, S, R, I`):** Adds **RQM** (drops `R`, forbids inter-agent fact pasting) and **Superdeterminism** (drops `I`, requires $`M = 0.4142`$ / `0.77` fine-tuning bits for Tsirelson $`S = 2.8284`$).
- **Epistemic Prior Sensitivity:** Under `balanced_scientific` ($`w_f = 0.20`$), **Everett** leads (`0.8200`) ahead of GRW (`0.7865`) and Bohm (`0.7438`). Under `strict_falsifiability_popper` ($`w_f = 0.55`$), **GRW** leads (`0.8995`). The analytical falsifiability crossover threshold is $`w_f^* = 0.2342`$.

### Phase 8: Leggett–Garg Temporal Macrorealism ($`K_3`$) & Real-World GRW Exclusion Bounds
- **Leggett–Garg** ($`K_3`$): Differentiable Adam agent on `complex128` discovers the Lüders bound $`K_3^* = 1.5000`$ at $`\tau = \pi/3`$ (classical macrorealism $`\le 1.0`$). GRW temporal collapse drops below `1.0` at $`N_{\mathrm{LG}} = 5.96`$ (discrete `N = 6`).
- **Real-World GRW/CSL Exclusion Map:** Evaluates Majorana X-ray, Vinante cantilever, LISA Pathfinder, and Fein matter-wave bounds: **Adler 2007** is `EXCLUDED`, while **GRW 1986** `SURVIVES` (`44.85%` parameter space survives), shifting the Bayesian falsifiability crossover upward from `0.2342` to `0.2615`.

---

## Quick Start (Reproducible Execution)

```bash
# 1. Run all unit and physical-depth tests (38/38)
pytest -v

# 2. Execute Phase 0-8 experiments, multi-seed stats, and regenerate summary_report.md
python run_all.py

# 3. Launch the interactive lab server (http://127.0.0.1:8765)
python lab_server.py

# 4. Regenerate the 3D Three.js video and keyframes (optional audio via audio_synth.py)
python video_3d/audio_synth.py
python video_3d/render_video.py
```

- **Offline Lab:** Open [`lab_ui/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) directly in any browser without starting a server (powered by `lab_ui/data/results_bundle.js`).
- **Presentation Slides:** Open [`slides/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) (English) or [`slides/index_tr.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) (Türkçe) in your browser for the 21-slide visual walkthrough.

---

## Module Tree

```text
quantum-agent-interpretations/
├── core/
│   ├── quantum_kernel.py           # PyTorch complex128 unitary/Kraus tensor core
│   └── epistemic_boundary.py       # Leak-proof observation filter & AST zero-circularity auditor
├── backends/
│   ├── base.py                     # Shared interpretation interface
│   ├── everett.py                  # Many-Worlds (M=16 envariance micro-branching)
│   ├── copenhagen.py               # Heisenberg cut & projective collapse
│   ├── bohm.py                     # Pilot-wave velocity field & 24 non-crossing trajectories
│   ├── grw.py                      # Spontaneous collapse (N_c=13.86, N_Bell=6.93)
│   └── qbism.py                    # SIC-POVM active inference & Urgleichung / Dutch-Book
├── experiments/
│   ├── phase1_born_betting.py      # Phase 1: Born rule discovery & Deutsch-Wallace ablations
│   ├── phase2_pointer_darwinism.py # Phase 2: Quantum Darwinism & pointer axis
│   ├── phase3_wigners_friend.py    # Phase 3: Wigner's Friend & Frauchiger-Renner
│   ├── phase4_double_slit_eraser.py# Phase 4: Double-slit, eraser & Bohm trajectories
│   ├── phase5_bell_chsh.py         # Phase 5: Bell/CHSH, Tsirelson & GRW collapse
│   └── stats_benchmark.py          # 5-seed statistical benchmark & Welch's t-test
├── explain/
│   ├── symbolic_regression.py      # Closed-form equation discovery from policies
│   ├── spectral_alignment.py       # Pointer-basis alignment & fidelity analysis
│   ├── epistemic_logic.py          # Kripke (Q/S/C/M) & Bell (L/S/R/I) verifiers
│   └── counterfactual.py           # Counterfactual causal (do-intervention) engine
├── docs/                           # Multilingual READMEs (TR, DE, ES, ZH & simple TR)
├── lab_ui/                         # Interactive HTML5/Canvas/SVG lab & JSON/JS data bundle
├── slides/                         # Interactive 18-slide decks (index.html & index_tr.html)
├── video_3d/                       # Three.js + Playwright 3D video & keyframe renderer
├── reports/
│   └── summary_report.md           # Automated scientific summary report
├── tests/                          # Phase 0-5 & physical-depth test suite (23/23 pytest)
├── lab_server.py                   # Zero-dependency live experiment HTTP server
├── run_all.py                      # Main experiment & reporting orchestrator
├── pyproject.toml                  # Project dependencies & pytest configuration
├── README_SIMPLE.md                # Plain-language guide for general readers
└── .gitignore                      # Excludes caches and reproducible ambient_score.wav
```
