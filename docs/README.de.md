[English](../README.md) | [Türkçe](./README.tr.md) | **Deutsch** | [Español](./README.es.md) | [中文](./README.zh.md)

# Quanteninterpretationen mit Agenten testen (Quantum Interpretations Agent Lab)

[![PyTorch complex128](https://img.shields.io/badge/PyTorch-complex128-EE4C2C?logo=pytorch&logoColor=white)](../core/quantum_kernel.py)
[![Tests 38/38](https://img.shields.io/badge/pytest-38%2F38%20passed-2ea44f)](../tests/)
[![AST Zero-Circularity](https://img.shields.io/badge/AST%20Audit-Zero--Circularity%20PASSED-0ea5e9)](../core/epistemic_boundary.py)
[![7 Interpretations](https://img.shields.io/badge/Interpretations-7%20Backends-8b5cf6)](../backends/)
[![Three.js 3D](https://img.shields.io/badge/3D%20Visualization-Three.js%20%2B%20MP4-f59e0b)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4)

Eine experimentelle Forschungsplattform zum Vergleich von **Everett (Viele-Welten)**, **Kopenhagen**, **Bohmsche Mechanik (Pilotwelle)**, **GRW Spontaner Kollaps**, **QBism**, **Relationale Quantenmechanik (RQM)** und **Superdeterminismus** über **Phasen 0–8** auf einem zirkularitätsfreien (*non-circular*), transparenten (*glass-box*) PyTorch-`complex128`-Tensorkern — mittels lernender Agenten, symbolischer Regression, spektraler Pointer-Basis-Ausrichtung, Kripke/Bell-Logikprüfern, Bayes/Occam-Modellauswahl und einer Engine für kontrafaktische Kausalität.

> **Schnellzugriff:**
> - [Einfache Einführung (README_SIMPLE.md)](../README_SIMPLE.md) — Verständlicher Überblick ohne Vorkenntnisse (Englisch)
> - [Interaktive Präsentationsfolien (slides/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) | [Türkçe (slides/index_tr.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html)
> - [Interaktive Labor-Oberfläche (lab_ui/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) — Offline im Browser oder live über `lab_server.py`
> - [3D-Experimentvideo (quantum_experiments_3d.mp4)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) — 3D-Visualisierung erstellt mit Three.js + SwiftShader
> - [Automatischer Wissenschaftlicher Bericht (summary_report.md)](../reports/summary_report.md) — Direkt aus den Experimentausgaben generierter Rohbericht

---

## 3D-Experimentvideo-Vorschau (Autoplay)

<p align="center">
  <a href="https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4">
    <img src="../video_3d/output/preview.gif" alt="3D-Experimentvideo-Vorschau" width="720" />
  </a>
</p>

> **Ansehen & Interagieren:** [Full-HD 1280×720 MP4](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) · [Live-3D-Player (EN/TR)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/) · [Live-Präsentation (EN)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) · [Folien-PDF (GitHub-Ansicht)](../slides/Quantum_Interpretations_Slides_EN.pdf)

---

## Visuelle Galerie (3D-Schlüsselbilder)

| Phase 1: Everett 16-Zweig-Born-Baum | Phase 4: 24 nicht-kreuzende Bohmsche Doppelspalt-Trajektorien |
| :---: | :---: |
| ![Everett 16-branch Born tree](../video_3d/output/keyframes/ch1.png) | ![24 non-crossing Bohmian double-slit trajectories](../video_3d/output/keyframes/ch4.png) |
| Unitäre $`M=16`$ Envariance-Mikroverzweigung und Erlernen der Born-Wahrscheinlichkeiten ($`\cos^2(\theta/2)`$) | 24 nicht-kreuzende Bohmsche Trajektorien im Pilotwellen-Geschwindigkeitsfeld und Komplementarität $`V^2 + D^2 = 1`$ |

---

## Systemarchitektur

Die Plattform basiert auf einer vierschichtigen **Glass-Box-Architektur**, die verhindert, dass lernende Agenten auf verborgene Amplituden oder fest einprogrammierte Born-Formeln im physikalischen Kern zugreifen:

```mermaid
flowchart LR
    A["Glass-Box Tensor Core<br/>(PyTorch complex128, Unitary/Kraus)"] --> B["Leak-Proof Epistemic Wall<br/>(ObservationFilter & AST Auditor)"]
    B --> C["Learning Agents<br/>(Betting Policy, Autoencoder, Adam/LHV)"]
    C --> D["Formal & Counterfactual Explainers<br/>(Symbolic Regression, Spectral, Kripke, Causal)"]
```

1. **Glass-Box Tensor Core ([core/quantum_kernel.py](../core/quantum_kernel.py)):** Reine `complex128`-unitäre Zeitentwicklung, Partialspur (*partial trace*), Kraus-Kanäle und 5 Interpretations-Backends ([backends/](../backends/)).
2. **Leak-Proof Epistemic Wall ([core/epistemic_boundary.py](../core/epistemic_boundary.py)):** Lecksicherer Beobachtungsfilter, der Agenten ausschließlich beobachtbare Subsystem- und Registerinformationen liefert, sowie ein statischer AST-Prüfer, der `Born`- oder Wahrscheinlichkeits-Abkürzungen im Kern und im Everett-Code verbietet.
3. **Learning Agents ([experiments/](../experiments/)):** Verzweigende Wett-Agenten, Autoencoder-Repräsentationslerner, Active-Inference-Agenten und Bell/CHSH-Winkeloptimierer.
4. **Formal & Counterfactual Explainers ([explain/](../explain/)):** Symbolische Regression, spektrale Ausrichtung, Kripke-/Bell-Axiomprüfer und eine Engine für kontrafaktische Interventionen (*do-intervention*).

---

## Phase 0 – Phase 5: Wissenschaftliche Befunde & Verifizierte Metriken

### Phase 0: Zero-Circularity-Audit (Zirkularitätsprüfung)
- **AST-Prüfstatus:** `PASSED`
- **Geprüfte Module:** [`quantum_kernel.py`](../core/quantum_kernel.py), [`everett.py`](../backends/everett.py)
- **Verifikation:** Durch statische AST-Analyse wurde nachgewiesen, dass weder im Quantenkern noch in der Everett-Verzweigungslogik eine fest kodierte Born-Regel oder Wahrscheinlichkeitsabkürzung existiert.

---

### Phase 1: Verzweigendes Wetten & Entdeckung der Born-Regel (Symbolische Regression)
Agenten erlernen Wettstrategien ausschließlich anhand von Zweig-Labels und Belohnungsfeedback; die symbolische Regression extrahiert daraus das analytische Gesetz:

$$
P(\text{up} \mid \theta) = \cos^2\!\left(\frac{\theta}{2}\right)
$$

| Experiment-Arm | Entdeckte Formel | MSE (Born) | MSE (0.5 Innenbereich) | $`R^2`$ |
| :--- | :--- | ---: | ---: | ---: |
| `naive_branch_counting` | `1/2` | 0.09563 | 0.00520 | -0.0013 |
| `zurek_envariance` | `cos(theta/2)**2` | 0.00006 | 0.10882 | 0.9997 |
| `deutsch_wallace` | `cos(theta/2)**2` | 0.00008 | 0.11311 | 0.9993 |
| `deutsch_wallace_no_diachronic` | `1/2` | 0.09063 | 0.00771 | -0.0000 |
| `deutsch_wallace_no_symmetry` | `1 - sin(theta/2)**6.9051` | 0.06481 | 0.15812 | 0.9998 |
| `copenhagen_baseline` | `cos(theta/2)**2` | 0.00016 | 0.10490 | 0.9986 |

**Kontrafaktische Befunde:**
- **Zurek Envariance** ($`M=16`$ gleichnormierte Mikrozweige): Ohne Symmetrie/Envariance konvergiert ungewichtetes Zweigzählen gegen die konstante Politik `1/2` ($`\mathrm{MSE}_{0.5} = 0.00520`$). Aktiviert man unitäre Mikroverzweigungen ($`M=16`$), verschiebt sich das entdeckte Gesetz zu $`\cos^2(\theta/2)`$ ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00006`$).
- **Deutsch–Wallace Ablation der diachronen Konsistenz (`use_diachronic=False`):** Vollständige Deutsch–Wallace-Agenten entdecken $`\cos^2(\theta/2)`$ ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00008`$), während das Deaktivieren der diachronen Konsistenz die Strategie auf `1/2` kollabieren lässt ($`\mathrm{MSE}_{0.5} = 0.00771`$).
- **Deutsch–Wallace Ablation der Austauschsymmetrie (`use_symmetry=False`):** Wird die Symmetrie entfernt, weichen die Agenten auf asymmetrische Nicht-Born-Gesetze aus (`1 - sin(theta/2)**6.9051`, $`\mathrm{MSE}_{\mathrm{Born}} = 0.06481`$).

**Multi-Seed-Statistikvergleich (5 Seeds: `[11, 22, 33, 42, 55]`, 95-%-Konfidenzintervall):**
- **Welch-t-Test (Naive vs. Zurek Envariance):** $`p = 3.943 \times 10^{-8}`$
- **Welch-t-Test (Naive vs. Deutsch–Wallace):** $`p = 3.923 \times 10^{-8}`$

| Phase-1A-Arm | Mittlerer MSE | Std | 95-%-Konfidenzintervall |
| :--- | ---: | ---: | :---: |
| `naive_branch_counting` | 0.09234 | 0.00186 | `[0.09003, 0.09465]` |
| `zurek_envariance` | 0.00007 | 0.00002 | `[0.00005, 0.00009]` |
| `deutsch_wallace` | 0.00008 | 0.00003 | `[0.00004, 0.00012]` |
| `deutsch_wallace_no_diachronic` | 0.09025 | 0.00285 | `[0.08670, 0.09379]` |
| `copenhagen_baseline` | 0.00020 | 0.00010 | `[0.00009, 0.00032]` |

---

### Phase 2: Quantendarwinismus & Entdeckung der Pointer-Basis
Agenten, die das System aus Umgebungsfragmenten (*environment fragments*) rekonstruieren, entdecken beim Überschreiten der Dekohärenzschwelle selbstständig die Pointer-Basis:

- **Schwellenkopplung** ($`g_c`$): `0.050` (`0.05`) — Punkt, an dem die 0.90-Pointer-Ausrichtungsschwelle überschritten wird.
- $`g = 0`$ **(Keine Dekohärenz):** Umgebungsfragmente tragen null Systeminformation ($`\mathrm{latent}\ R^2 = 0.0000`$).
- $`g = \pi/4`$ **Pointer-Achsen-Ausrichtung:** `1.0000` (Fidelity: `1.0000`).
- **Ausrichtung bei gedrehter Achse:** `1.0000`.

| Phase-2-Bedingung (5 Seeds) | Mittlere Ausrichtung | Std | 95-%-Konfidenzintervall |
| :--- | ---: | ---: | :---: |
| `g_0.0` | 0.0000 | 0.0000 | `[0.0000, 0.0000]` |
| `g_pi_4` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |
| `rotated_axis` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |

---

### Phase 3: Wigners Freund, Frauchiger–Renner Kripke-Verifikation & QBism
- **Unitäres** $`P(W_1 = \mathrm{ok}, W_2 = \mathrm{ok})`$: `0.083333` (Theoretisch: $`1/12 = 0.083333`$).
- **Strategiewechsel:** Für Everett, Bohm und QBism wechselt Wigners optimale Strategie bei der Rauschschwelle $`\gamma_c = 0.5`$ von `interference_test` → `record_read`.
- **GRW-Kritische Skala:** Selbst bei $`\gamma = 0`$ zerstört der spontane Kollaps ($`\lambda = 0.05`$) die Interferenz oberhalb von $`N_c = 13.86`$ Teilchen.
- **Verschiebung des Kopenhagener Schnitts:** Eine Verschiebung des Heisenberg-Schnitts von Wigner zum Freund senkt $`P(\Phi^+)`$ von `1.0` → `0.5`.

**Frauchiger–Renner Kripke-Axiommatrix (`Q / S / C / M`):**

| Interpretation | Q (Unitarität) | S (Einzelergebnis) | C (Agentenkonsistenz) | M (Speicherstabilität) | Verletztes Axiom |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `everett` | ✓ | ✗ | ✓ | ✓ | `S` |
| `grw` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_friend_cut` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_wigner_cut` | ✓ | ✓ | ✓ | ✓ | `Keine (Schnittabhängig)` |
| `bohm_equilibrium` | ✓ | ✓ | ✓ | ✗ | `M` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | `C` |

**QBism SIC-POVM Active Inference & *Urgleichung*:**
- **Anfangsentropie:** `3.2581` → **Endentropie:** `1.9309`
- **Maximaler *Urgleichung*-Fehler:** `2.78e-16`
- **Dutch-Book-Gewinnmarge (*Urgleichung* / Verletzung):** `0.000000` / `0.2500`

---

### Phase 4: Doppelspalt, Delayed-Choice-Quantenradierer & Bohmsche Trajektorien

$$
V^2 + D^2 = 1
$$

- **Englert-Komplementaritätsrelation:** $`V^2 + D^2 = 1.0000`$ — maximale Abweichung über alle Detektor-Überlappungen hinweg: $`\lvert V^2 + D^2 - 1 \rvert = 4.44 \times 10^{-16}`$.
- **Delayed-Choice-Quantenradierer:** In den Teilensembles (+ / −) wird die Sichtbarkeit $`V_{\mathrm{erased}} = 1.000`$ vollständig wiederhergestellt, während die Gesamtsichtbarkeit auf dem Schirm bei `0.000` bleibt (**Null-Retrokausales-Signalisieren:** `True`, Spurabstand / *Trace Distance*: `1.67e-16`).
- **Interpretationsunterschiede:** Das Platzieren des Kopenhagener Schnitts am Detektor reduziert $`V_{\mathrm{erased}}`$ von `1.0` → `0.0`, während GRW $`V_{\mathrm{erased}}`$ bei $`N=80`$ exponentiell auf `0.0183` unterdrückt.
- **Bohmsche Pilotwellen-Trajektorien:** `24` Trajektorien wurden simuliert, und die **Nicht-Kreuzungs-Verifikation** ergab `True`.

---

### Phase 5: Bell/CHSH-Nichtlokalität, Tsirelson-Lernen & GRW-Kollaps

$$
S(N) = 2\sqrt{2}\,\exp(-\lambda N \tau)
$$

- **Klassische Lokale Versteckte Variablen (LHV):** Alle 16 deterministischen Strategien sind durch $`S = 2.0000`$ ($`P_{\mathrm{win}} = 0.75`$ / 75 %) begrenzt.
- **Erlernte Quantenstrategie:** Differenzierbare Adam-Agenten entdecken die Tsirelson-Schranke: $`S = 2.8284`$ ($`P_{\mathrm{win}} = 0.8536`$ / 85.4 %).
- **GRW Spontaner Kollaps:** $`S(N) = 2\sqrt{2}\exp(-\lambda N \tau)`$ fällt exponentiell ab und unterschreitet die Bell-Grenze ($`S=2.0`$) bei der kritischen Skala $`N_{\mathrm{Bell}} = 6.93`$ (erster diskreter Übergang bei $`N=7`$, berichteter GRW-Wert $`S = 1.7155`$).

**Bell/CHSH-Axiommatrix (`L / S / R / I`):**

| Interpretation | L (Lokalität) | S (Einzelergebnis) | R (Realismus) | I (Messunabhängigkeit) | $`S`$-Wert | Verletztes Axiom |
| :--- | :---: | :---: | :---: | :---: | ---: | :--- |
| `classical_lhv` | ✓ | ✓ | ✓ | ✓ | 2.0000 | `Keine (S <= 2.0)` |
| `bohm` | ✗ | ✓ | ✓ | ✓ | 2.8284 | `L` |
| `everett` | ✓ | ✗ | ✓ | ✓ | 2.8284 | `S` |
| `copenhagen` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `grw` | ✗ | ✓ | ✓ | ✓ | 1.7155 | `L` |

---

## Terminologie-Glossar

| Begriff | Erklärung |
| :--- | :--- |
| **Zero-Circularity (Zirkularitätsfreiheit)** | Prinzip, dass Agenten die Born-Regel oder Messwahrscheinlichkeiten ausschließlich über Belohnungen und Beobachtungen entdecken, ohne sie aus dem Kern-Code zu kopieren (`epistemic_boundary.py`-AST-Prüfung). |
| **Envariance (Entanglement-assisted Invariance)** | Zureks Symmetrieprinzip, das aus der Invarianz verschränkter System-Umgebungs-Zustände unter lokalen unitären Transformationen die Born-Gewichte ableitet. |
| **Deutsch–Wallace-Theorem** | Theorem, das zeigt, dass rationale Entscheidungstheorie-Axiome (Austauschsymmetrie + diachrone Konsistenz) in einer Viele-Welten-Theorie zwingend zur Born-Regel führen. |
| **Quantendarwinismus & Pointer-Basis** | Prozess, bei dem die Umgebung ausschließlich stabile (*Pointer*-)Zustände eines Systems vervielfältigt und so klassische Objektivität hervorbringt. |
| **Frauchiger–Renner & Kripke-Modell** | Modallogischer Rahmen für Beobachter-in-Beobachter-Szenarien, der zeigt, dass Unitarität (`Q`), Einzelergebnis (`S`), Konsistenz (`C`) und Speicher (`M`) nicht gleichzeitig erfüllt sein können. |
| **SIC-POVM & *Urgleichung*** | Informationsvollständige symmetrische Messungen (*Symmetric Informationally Complete POVM*) im QBism und ihre Konsistenzgleichung; jede Verletzung eröffnet eine **Dutch-Book**-Wettfalle (garantierter Verlust). |
| **Englert-Komplementarität** ($`V^2 + D^2 = 1`$) | Quadratische Schranke zwischen Interferenzsichtbarkeit (`V`, *visibility*) und Pfadunterscheidbarkeit (`D`, *distinguishability*) am Doppelspalt. |
| **Bell / CHSH & Tsirelson-Schranke** | Klassische lokal-realistische Grenze $`S \le 2.0`$ gegenüber der maximalen quantenmechanischen Korrelation $`S = 2\sqrt{2} \approx 2.8284`$. |
| **GRW Spontaner Kollaps** | Nichtlineares Kollapsmodell, bei dem Wellenfunktionen mit Teilchenzahl (`N`) und Rate $`\lambda`$ spontan lokalisieren ($`N_c = 13.86`$, $`N_{\mathrm{Bell}} = 6.93`$). |
| **Symbolische Regression & Kontrafaktische Engine** | Erklärbarkeitsschicht, die aus trainierten Agentenpolitiken geschlossene Formeln extrahiert (`symbolic_regression.py`) und per `do(...)`-Intervention kausale Aussagen trifft (`counterfactual.py`). |

---

## Phase 6 – Phase 8 Erweiterte Experimente (Stresstests, Bayes/Occam & Realgrenzen)

- **Phase 6 (Everett Born-Stresstest, 3/4 bestanden):** Irrationale Envariance konvergiert mit $`O(1/M)`$ (Steigung `-0.96`), Kelly/CRRA und Qutrit ($`d=3`$, MSE `0.00000`) gelingen; nicht-additives `maximin_worst_case` kollabiert jedoch auf `1/2` (`MSE_half = 0.00224`).
- **Phase 7 (7-Interpretationen-Bell-Matrix & Bayes/Occam):** Ergänzt **RQM** (`R`-Verletzung) und **Superdeterminismus** (`I`-Verletzung, $`M = 0.4142`$ / `0.77` Bit Fine-Tuning). Bei `balanced_scientific` führt **Everett** (`0.8200`), bei `strict_falsifiability_popper` führt **GRW** (`0.8995`); Übergangsschwelle $`w_f^* = 0.2342`$.
- **Phase 8 (Leggett–Garg** $`K_3`$ **& Reale GRW-Grenzen):** Adam-Agent entdeckt die Lüders-Grenze $`K_3^* = 1.5000`$ ($`N_{\mathrm{LG}} = 5.96`$). Reale CSL/GRW-Schranken (Majorana, Vinante, LISA Pathfinder, Fein) schließen **Adler 2007** aus, während **GRW 1986** überlebt (`44.85%` Parameterraum), was die Bayes-Schwelle auf `0.2615` verschiebt.

---

## Schnellstart (Reproduzierbare Ausführung)

```bash
# 1. Alle Unit- und physikalischen Tiefentests ausführen (38/38)
pytest -v

# 2. Phase-0-bis-8-Experimente, Multi-Seed-Statistiken und summary_report.md generieren
python run_all.py

# 3. Interaktiven Labor-Server starten (http://127.0.0.1:8765)
python lab_server.py

# 4. 3D-Three.js-Video und Schlüsselbilder neu rendern (optional Audio via audio_synth.py)
python video_3d/audio_synth.py
python video_3d/render_video.py
```

- **Offline-Labor:** Öffnen Sie [`lab_ui/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) direkt im Browser ohne laufenden Server (nutzt `lab_ui/data/results_bundle.js`).
- **Präsentationsfolien:** Öffnen Sie [`slides/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) (Englisch) oder [`slides/index_tr.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) (Türkisch) im Browser für eine visuelle Zusammenfassung aller Phasen.

---

## Modulstruktur

```text
quantum-agent-interpretations/
├── core/
│   ├── quantum_kernel.py        # PyTorch complex128 Unitär-/Kraus-Tensorkern
│   └── epistemic_boundary.py    # Lecksicherer Beobachtungsfilter & AST-Zirkularitätsprüfer
├── backends/
│   ├── base.py                  # Gemeinsame Interpretationsschnittstelle
│   ├── everett.py               # Viele-Welten (M=16 Envariance-Mikroverzweigung)
│   ├── copenhagen.py            # Heisenberg-Schnitt & projektiver Kollaps
│   ├── bohm.py                  # Pilotwellen-Geschwindigkeitsfeld & 24 nicht-kreuzende Trajektorien
│   ├── grw.py                   # Spontaner Kollaps (N_c=13.86, N_Bell=6.93)
│   └── qbism.py                 # SIC-POVM Active Inference & Urgleichung / Dutch-Book
├── experiments/
│   ├── phase1_born_betting.py   # Phase 1: Born-Regel-Entdeckung & Deutsch-Wallace-Ablationen
│   ├── phase2_pointer_darwinism.py # Phase 2: Quantendarwinismus & Pointer-Achse
│   ├── phase3_wigners_friend.py # Phase 3: Wigners Freund & Frauchiger-Renner
│   ├── phase4_double_slit_eraser.py # Phase 4: Doppelspalt, Radierer & Bohmsche Trajektorien
│   ├── phase5_bell_chsh.py      # Phase 5: Bell/CHSH, Tsirelson & GRW-Kollaps
│   └── stats_benchmark.py       # 5-Seed-Statistikvergleich & Welch-t-Test
├── explain/
│   ├── symbolic_regression.py   # Geschlossene Formel-Extraktion aus Strategien
│   ├── spectral_alignment.py    # Pointer-Basis-Ausrichtung & Fidelity-Analyse
│   ├── epistemic_logic.py       # Kripke- (Q/S/C/M) & Bell- (L/S/R/I) Verifikatoren
│   └── counterfactual.py        # Kontrafaktische Kausalitäts-Engine (do-Intervention)
├── docs/                        # Mehrsprachige READMEs und verständliche Einführungen
├── lab_ui/                      # Interaktives HTML5/Canvas/SVG-Labor & JSON/JS-Datenpaket
├── slides/                      # Interaktive Präsentationsfolien (index.html, index_tr.html)
├── video_3d/                    # Three.js + Playwright 3D-Video- & Schlüsselbild-Generator
├── reports/
│   └── summary_report.md        # Automatisch generierter wissenschaftlicher Bericht
├── tests/                       # Phase-0-5- und Physik-Tiefentest-Suite (23/23 pytest)
├── lab_server.py                # Abhängigkeitsfreier Live-Experiment-HTTP-Server
├── run_all.py                   # Haupt-Orchestrator für Experimente und Berichte
├── pyproject.toml               # Projektabhängigkeiten und pytest-Konfiguration
├── README.md                    # Englische Hauptdokumentation
├── README_SIMPLE.md             # Englische verständliche Einführung
└── .gitignore                   # Schließt Caches und reproduzierbare ambient_score.wav aus
```
