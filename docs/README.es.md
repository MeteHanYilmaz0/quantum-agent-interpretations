[English](../README.md) | [Türkçe](./README.tr.md) | [Deutsch](./README.de.md) | **Español** | [中文](./README.zh.md)

# Laboratorio de Agentes para Interpretaciones Cuánticas (Quantum Interpretations Agent Lab)

[![PyTorch complex128](https://img.shields.io/badge/PyTorch-complex128-EE4C2C?logo=pytorch&logoColor=white)](../core/quantum_kernel.py)
[![Tests 38/38](https://img.shields.io/badge/pytest-38%2F38%20passed-2ea44f)](../tests/)
[![AST Zero-Circularity](https://img.shields.io/badge/AST%20Audit-Zero--Circularity%20PASSED-0ea5e9)](../core/epistemic_boundary.py)
[![7 Interpretations](https://img.shields.io/badge/Interpretations-7%20Backends-8b5cf6)](../backends/)
[![Three.js 3D](https://img.shields.io/badge/3D%20Visualization-Three.js%20%2B%20MP4-f59e0b)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4)

Una plataforma de investigación experimental que compara **Everett (Mundos Múltiples)**, **Copenhague**, **Mecánica Bohmiana (Onda Piloto)**, **Colapso Espontáneo GRW**, **QBism**, **Mecánica Cuántica Relacional (RQM)** y **Superdeterminismo** a lo largo de las **Fases 0–8** sobre un núcleo tensorial PyTorch `complex128` de caja transparente (*glass-box*) y libre de circularidad (*non-circular*), utilizando agentes de aprendizaje, regresión simbólica, alineación espectral, verificadores Kripke/Bell, selección bayesiana/Occam y causalidad contrafáctica.

> **Acceso Rápido:**
> - [Explicación Simplificada (README_SIMPLE.md)](../README_SIMPLE.md) — Resumen accesible para todo público
> - [Diapositivas Interactivas (slides/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) — Presentación visual por capítulos
> - [Interfaz de Laboratorio Interactiva (lab_ui/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) — Experimentos sin conexión en el navegador o en vivo mediante `lab_server.py`
> - [Video 3D de Experimentos (quantum_experiments_3d.mp4)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) — Narración 3D generada con Three.js + SwiftShader
> - [Informe Científico Automático (summary_report.md)](../reports/summary_report.md) — Informe compilado directamente desde las salidas experimentales

---

## Vista Previa del Video 3D (Reproducción Automática)

<p align="center">
  <a href="https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4">
    <img src="../video_3d/output/preview.gif" alt="Vista previa de video 3D" width="720" />
  </a>
</p>

> **Ver e Interactuar:** [MP4 Full-HD 1280×720](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) · [Reproductor 3D en Vivo (EN/TR)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/) · [Presentación en Vivo (EN)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) · [PDF de Diapositivas (Visor GitHub)](../slides/Quantum_Interpretations_Slides_EN.pdf)

---

## Galería Visual (Fotogramas Clave 3D)

| Fase 1: Árbol de Born de Everett con 16 Ramas | Fase 4: 24 Trayectorias Bohmianas sin Cruces (Doble Rendija) |
| :---: | :---: |
| ![Árbol de Born de Everett con 16 ramas](../video_3d/output/keyframes/ch1.png) | ![24 trayectorias bohmianas de doble rendija sin cruces](../video_3d/output/keyframes/ch4.png) |
| Micro-ramificación unitaria de envarianza con $`M=16`$ y aprendizaje de las probabilidades de Born ($`\cos^2(\theta/2)`$) | 24 trayectorias bohmianas sin cruces bajo el campo de velocidad de onda piloto y complementariedad $`V^2 + D^2 = 1`$ |

---

## Arquitectura del Sistema

La plataforma se construye sobre una arquitectura de **caja transparente (*glass-box*)** de cuatro capas que impide que los agentes accedan a las amplitudes ocultas del núcleo físico o a fórmulas de Born preprogramadas:

```mermaid
flowchart LR
    A["Núcleo Tensorial Glass-Box<br/>(PyTorch complex128, Unitario/Kraus)"] --> B["Muro Epistémico Sin Fugas<br/>(ObservationFilter & Auditor AST)"]
    B --> C["Agentes de Aprendizaje<br/>(Política de Apuestas, Autoencoder, Adam/LHV)"]
    C --> D["Explicadores Formales y Contrafácticos<br/>(Regresión Simbólica, Espectral, Kripke, Causal)"]
```

1. **Núcleo Tensorial Glass-Box ([core/quantum_kernel.py](../core/quantum_kernel.py)):** Evolución unitaria pura en `complex128`, traza parcial (*partial trace*), canales de Kraus y 5 backends de interpretación ([backends/](../backends/)).
2. **Muro Epistémico Sin Fugas ([core/epistemic_boundary.py](../core/epistemic_boundary.py)):** Filtro de observación libre de fugas que entrega a los agentes únicamente registros/subsistemas observables, junto con un auditor AST que prohíbe cualquier atajo de Born o probabilidad en el código del núcleo y de Everett.
3. **Agentes de Aprendizaje ([experiments/](../experiments/)):** Agentes de apuestas en ramificación, aprendices de representación con *autoencoder*, agentes de inferencia activa (*active inference*) y optimizadores de ángulos Bell/CHSH.
4. **Explicadores Formales y Contrafácticos ([explain/](../explain/)):** Regresión simbólica, alineación espectral, verificadores de axiomas Kripke/Bell y motor de intervención contrafáctica (*do-intervention*).

---

## Fases 0 – 5: Hallazgos Científicos y Métricas Verificadas

### Fase 0: Auditoría de Cero Circularidad (*Zero-Circularity*)
- **Estado de Auditoría AST:** `PASSED`
- **Módulos Auditados:** [`quantum_kernel.py`](../core/quantum_kernel.py), [`everett.py`](../backends/everett.py)
- **Verificación:** El análisis estático AST demuestra que no existe ninguna estimación de probabilidad ni regla de Born preprogramada (*hard-coded*) en el núcleo ni en la lógica de ramificación de Everett.

---

### Fase 1: Apuestas en Ramificación y Descubrimiento de la Regla de Born (Regresión Simbólica)
Los agentes aprenden una política de apuestas observando únicamente etiquetas de rama y retroalimentación de recompensa; la regresión simbólica extrae la ley analítica de dicha política:

$$
P(\text{rama } 0) = \cos^2\!\left(\frac{\theta}{2}\right)
$$

| Rama Experimental | Fórmula Descubierta | MSE (Born) | MSE (Región Interior 0.5) | $`R^2`$ |
| :--- | :--- | ---: | ---: | ---: |
| `naive_branch_counting` | `1/2` | 0.09563 | 0.00520 | -0.0013 |
| `zurek_envariance` | `cos(theta/2)**2` | 0.00006 | 0.10882 | 0.9997 |
| `deutsch_wallace` | `cos(theta/2)**2` | 0.00008 | 0.11311 | 0.9993 |
| `deutsch_wallace_no_diachronic` | `1/2` | 0.09063 | 0.00771 | -0.0000 |
| `deutsch_wallace_no_symmetry` | `1 - sin(theta/2)**6.9051` | 0.06481 | 0.15812 | 0.9998 |
| `copenhagen_baseline` | `cos(theta/2)**2` | 0.00016 | 0.10490 | 0.9986 |

**Hallazgos Contrafácticos:**
- **Envarianza de Zurek** (micro-ramas de igual norma, $`M=16`$): Sin simetría ni envarianza, el conteo ingenuo de ramas converge a la política constante `1/2` ($`\mathrm{MSE}_{0.5} = 0.00520`$). Al habilitar la micro-ramificación unitaria de envarianza con $`M=16`$, la ley descubierta cambia a $`\cos^2(\theta/2)`$ ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00006`$).
- **Ablación de Consistencia Diacrónica de Deutsch–Wallace (`use_diachronic=False`):** Los agentes Deutsch–Wallace completos descubren $`\cos^2(\theta/2)`$ ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00008`$), mientras que desactivar la consistencia diacrónica colapsa la política a `1/2` ($`\mathrm{MSE}_{0.5} = 0.00771`$).
- **Ablación de Simetría de Intercambio de Deutsch–Wallace (`use_symmetry=False`):** Eliminar la simetría de intercambio permite leyes asimétricas ajenas a Born (`1 - sin(theta/2)**6.9051`, $`\mathrm{MSE}_{\mathrm{Born}} = 0.06481`$).

**Comparación Estadística Multi-Semilla (5 Semillas: `[11, 22, 33, 42, 55]`, IC del 95 %):**
- **Prueba t de Welch (Ingenuo vs. Envarianza de Zurek):** $`p = 3.943 \times 10^{-8}`$
- **Prueba t de Welch (Ingenuo vs. Deutsch–Wallace):** $`p = 3.923 \times 10^{-8}`$

| Rama de Fase 1A | MSE Promedio | Desv. Est. | IC del 95 % |
| :--- | ---: | ---: | :---: |
| `naive_branch_counting` | 0.09234 | 0.00186 | `[0.09003, 0.09465]` |
| `zurek_envariance` | 0.00007 | 0.00002 | `[0.00005, 0.00009]` |
| `deutsch_wallace` | 0.00008 | 0.00003 | `[0.00004, 0.00012]` |
| `deutsch_wallace_no_diachronic` | 0.09025 | 0.00285 | `[0.08670, 0.09379]` |
| `copenhagen_baseline` | 0.00020 | 0.00010 | `[0.00009, 0.00032]` |

---

### Fase 2: Darwinismo Cuántico y Descubrimiento de la Base Puntero (*Pointer Basis*)
Los agentes que intentan reconstruir el sistema a partir de fragmentos del entorno (*environment fragments*) descubren espontáneamente la base puntero una vez superado el umbral de decoherencia:

- **Acoplamiento Crítico** ($`g_c`$): `0.05` (`0.050`) — punto en el que se supera el umbral de alineación puntero de `0.90`.
- $`g = 0`$ **(Sin Decoherencia):** Los fragmentos del entorno transportan cero información del sistema ($`\mathrm{latent}\ R^2 = 0.0000`$).
- **Alineación del Eje Puntero en** $`g = \pi/4`$: `1.0000` (Fidelidad: `1.0000`).
- **Alineación en Prueba de Eje Rotado:** `1.0000`.

| Condición de Fase 2 (5 Semillas) | Alineación Promedio | Desv. Est. | IC del 95 % |
| :--- | ---: | ---: | :---: |
| `g_0.0` | 0.0000 | 0.0000 | `[0.0000, 0.0000]` |
| `g_pi_4` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |
| `rotated_axis` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |

---

### Fase 3: Amigo de Wigner, Verificación Kripke de Frauchiger–Renner y QBism
- **Probabilidad Unitaria** ($`P(W_1 = \text{ok}, W_2 = \text{ok})`$): `0.083333` (Teórico: $`1/12 = 0.083333`$).
- **Cambio de Estrategia:** Para Everett, Bohm y QBism, la estrategia óptima de Wigner cambia de `interference_test` a `record_read` en el umbral de ruido $`\gamma_c = 0.5`$.
- **Escala Crítica GRW:** Incluso con $`\gamma = 0`$, el colapso espontáneo ($`\lambda = 0.05`$) destruye la interferencia por encima de $`N_c = 13.86`$ partículas.
- **Desplazamiento del Corte de Copenhague:** Mover el corte de Heisenberg de Wigner al Amigo reduce $`P(\Phi^+)`$ de `1.0` a `0.5`.

**Matriz de Axiomas de Kripke para Frauchiger–Renner (`Q / S / C / M`):**

| Interpretación | Q (Unitariedad) | S (Resultado Único) | C (Consistencia entre Agentes) | M (Estabilidad de Memoria) | Axioma Violado |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `everett` | ✓ | ✗ | ✓ | ✓ | `S` |
| `grw` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_friend_cut` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_wigner_cut` | ✓ | ✓ | ✓ | ✓ | `Ninguno (Dependiente del corte)` |
| `bohm_equilibrium` | ✓ | ✓ | ✓ | ✗ | `M` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | `C` |

**Inferencia Activa SIC-POVM de QBism y *Urgleichung*:**
- **Entropía Inicial:** `3.2581` → **Entropía Final:** `1.9309`
- **Error Máximo de la *Urgleichung*:** `2.78e-16`
- **Margen de Ganancia Dutch-Book (*Urgleichung* / Violación):** `0.000000` / `0.2500`

---

### Fase 4: Doble Rendija, Borrador Cuántico de Elección Retardada y Trayectorias Bohmianas

$$
V^2 + D^2 = 1
$$

- **Relación de Complementariedad de Englert:** $`V^2 + D^2 = 1.0000`$ — desviación máxima en todos los solapamientos de detectores: $`\lvert V^2 + D^2 - 1 \rvert = 4.44 \times 10^{-16}`$.
- **Borrador Cuántico de Elección Retardada:** En los subconjuntos (+ / −) se recupera la visibilidad $`V_{\mathrm{erased}} = 1.000`$, mientras que la visibilidad del patrón total permanece en `0.000` (**nulidad de señalización retrocausal:** `True`, Distancia de Traza / *Trace Distance*: `1.67e-16`).
- **Divergencia entre Interpretaciones:** Colocar el corte de Copenhague en el detector colapsa $`V_{\mathrm{erased}}`$ de `1.0` a `0.0`, mientras que GRW suprime exponencialmente $`V_{\mathrm{erased}}`$ hasta `0.0183` en $`N = 80`$.
- **Trayectorias Bohmianas de Onda Piloto:** Se simularon `24` trayectorias y la **verificación de no-cruce** resultó `True`.

---

### Fase 5: No-Localidad de Bell/CHSH, Aprendizaje de Tsirelson y Colapso GRW

$$
S(N) = 2\sqrt{2}\,\exp(-\lambda N \tau)
$$

- **Variables Ocultas Locales Clásicas (LHV):** Las 16 estrategias deterministas quedan acotadas por $`S = 2.0000`$ ($`P_{\mathrm{win}} = 0.75`$ / 75 %).
- **Estrategia Cuántica Aprendida:** Los agentes diferenciables con Adam descubren los ángulos de Tsirelson alcanzando $`S = 2.8284`$ ($`P_{\mathrm{win}} = 0.8536`$ / 85.4 %).
- **Colapso Espontáneo GRW:** $`S(N)`$ decae como $`2\sqrt{2}\exp(-\lambda N \tau)`$ y cruza por debajo de la cota de Bell ($`S = 2.0`$) en la escala crítica $`N_{\mathrm{Bell}} = 6.93`$ (primer cruce discreto en $`N = 7`$, valor GRW reportado: $`S = 1.7155`$).

**Matriz de Axiomas de Bell/CHSH (`L / S / R / I`):**

| Interpretación | L (Localidad) | S (Resultado Único) | R (Realismo) | I (Independencia de Medición) | Valor $`S`$ | Axioma Violado |
| :--- | :---: | :---: | :---: | :---: | ---: | :--- |
| `classical_lhv` | ✓ | ✓ | ✓ | ✓ | 2.0000 | `Ninguno (S <= 2.0)` |
| `bohm` | ✗ | ✓ | ✓ | ✓ | 2.8284 | `L` |
| `everett` | ✓ | ✗ | ✓ | ✓ | 2.8284 | `S` |
| `copenhagen` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `grw` | ✗ | ✓ | ✓ | ✓ | 1.7155 | `L` |

---

## Glosario de Terminología

| Término | Descripción |
| :--- | :--- |
| **Cero Circularidad (*Zero-Circularity*)** | Principio según el cual los agentes descubren la regla de Born o las probabilidades de medición únicamente a través de recompensas y observaciones, sin copiarlas del núcleo (`epistemic_boundary.py`, auditoría AST). |
| **Envarianza (*Envariance*)** | Principio de simetría de Zurek (invarianza asistida por entrelazamiento) que aprovecha la invariancia del estado entrelazado sistema-entorno bajo transformaciones unitarias locales para derivar los pesos de Born. |
| **Teorema de Deutsch–Wallace** | Teorema que demuestra que los axiomas de la teoría de decisión racional en Mundos Múltiples (simetría de intercambio + consistencia diacrónica) conducen necesariamente a la regla de Born. |
| **Darwinismo Cuántico y Base Puntero** | Mecanismo por el cual el entorno replica únicamente ciertos estados estables (*pointer states*) del sistema, haciendo emerger la objetividad clásica. |
| **Frauchiger–Renner y Modelo de Kripke** | Marco de lógica modal que demuestra que, en escenarios de observador dentro de observador, los axiomas de Unitariedad (`Q`), Resultado Único (`S`), Consistencia (`C`) y Memoria (`M`) no pueden satisfacerse simultáneamente. |
| **SIC-POVM y *Urgleichung*** | Medidas informacionalmente completas y simétricas (*Symmetric Informationally Complete POVM*) en QBism y su ecuación de coherencia probabilística; su violación abre una brecha de **Dutch-Book** (pérdida garantizada). |
| **Complementariedad de Englert** ($`V^2 + D^2 = 1`$) | Límite cuadrático conjunto entre la visibilidad de interferencia ($`V`$) y la distinguibilidad de camino ($`D`$) en la doble rendija. |
| **Bell / CHSH y Límite de Tsirelson** | Frente al límite $`S \le 2.0`$ de las teorías realistas locales clásicas, la mecánica cuántica alcanza una correlación máxima de $`S = 2\sqrt{2} \approx 2.8284`$. |
| **Colapso Espontáneo GRW** | Modelo de colapso no lineal que postula la localización espontánea de la función de onda proporcional al número de partículas ($`N`$) y a la tasa $`\lambda`$ ($`N_c = 13.86`$, $`N_{\mathrm{Bell}} = 6.93`$). |
| **Regresión Simbólica y Motor Contrafáctico** | Capa de explicabilidad que extrae ecuaciones matemáticas cerradas de políticas entrenadas (`symbolic_regression.py`) y genera inferencias causales mediante intervenciones `do(...)` (`counterfactual.py`). |

---

## Fases 6 – 8 Experimentos Extendidos (Pruebas de Estrés, Bayes/Occam y Límites Reales)

- **Fase 6 (Prueba de Estrés de Everett, 3/4 superadas):** La envarianza irracional converge como $`O(1/M)`$ (pendiente `-0.96`), Kelly/CRRA y Qutrit ($`d=3`$, MSE `0.00000`) superan el test, pero `maximin_worst_case` colapsa a `1/2` (`MSE_half = 0.00224`).
- **Fase 7 (Matriz Bell de 7 Interpretaciones y Bayes/Occam):** Añade **RQM** (viola `R`) y **Superdeterminismo** (viola `I`, $`M = 0.4142`$ / `0.77` bits de ajuste fino). Con `balanced_scientific` lidera **Everett** (`0.8200`); con `strict_falsifiability_popper` lidera **GRW** (`0.8995`); umbral de cruce $`w_f^* = 0.2342`$.
- **Fase 8 (Leggett–Garg** $`K_3`$ **y Límites Experimentales GRW):** El agente Adam descubre el límite de Lüders $`K_3^* = 1.5000`$ ($`N_{\mathrm{LG}} = 5.96`$). Los límites reales (Majorana, Vinante, LISA Pathfinder, Fein) descartan **Adler 2007** mientras **GRW 1986** sobrevive (`44.85%` del espacio), desplazando el cruce bayesiano a `0.2615`.

---

## Inicio Rápido (Ejecución Reproducible)

```bash
# 1. Ejecutar todas las pruebas unitarias y de profundidad física (38/38)
pytest -v

# 2. Generar los experimentos de Fase 0-8, estadísticas multi-semilla y summary_report.md
python run_all.py

# 3. Iniciar el servidor de laboratorio interactivo (http://127.0.0.1:8765)
python lab_server.py

# 4. Regenerar el video 3D de Three.js y los fotogramas clave (audio_synth.py opcional para audio)
python video_3d/audio_synth.py
python video_3d/render_video.py
```

- **Laboratorio Sin Conexión:** Puede abrir [`lab_ui/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) directamente en el navegador sin iniciar el servidor (funciona mediante `lab_ui/data/results_bundle.js`).
- **Diapositivas de Presentación:** Abra [`slides/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) en su navegador para explorar la presentación resumida de todas las fases.

---

## Árbol de Módulos

```text
quantum-agent-interpretations/
├── core/
│   ├── quantum_kernel.py        # Núcleo tensorial PyTorch complex128 unitario/Kraus
│   └── epistemic_boundary.py    # Filtro de observación sin fugas y auditor AST de cero circularidad
├── backends/
│   ├── base.py                  # Interfaz común de interpretación
│   ├── everett.py               # Mundos Múltiples (micro-ramificación de envarianza M=16)
│   ├── copenhagen.py            # Corte de Heisenberg y colapso proyectivo
│   ├── bohm.py                  # Campo de velocidad de onda piloto y 24 trayectorias sin cruces
│   ├── grw.py                   # Colapso espontáneo (N_c=13.86, N_Bell=6.93)
│   └── qbism.py                 # Inferencia activa SIC-POVM y Urgleichung / Dutch-Book
├── experiments/
│   ├── phase1_born_betting.py   # Fase 1: Descubrimiento de Born y ablaciones Deutsch-Wallace
│   ├── phase2_pointer_darwinism.py # Fase 2: Darwinismo Cuántico y eje puntero
│   ├── phase3_wigners_friend.py # Fase 3: Amigo de Wigner y Frauchiger-Renner
│   ├── phase4_double_slit_eraser.py # Fase 4: Doble rendija, borrador y trayectorias bohmianas
│   ├── phase5_bell_chsh.py      # Fase 5: Bell/CHSH, Tsirelson y colapso GRW
│   └── stats_benchmark.py       # Comparación estadística de 5 semillas y prueba t de Welch
├── explain/
│   ├── symbolic_regression.py   # Descubrimiento de fórmulas cerradas desde políticas
│   ├── spectral_alignment.py    # Alineación de base puntero y análisis de fidelidad
│   ├── epistemic_logic.py       # Verificadores Kripke (Q/S/C/M) y Bell (L/S/R/I)
│   └── counterfactual.py        # Motor de causalidad contrafáctica (do-intervention)
├── lab_ui/                      # Laboratorio interactivo HTML5/Canvas/SVG y paquete JSON/JS
├── slides/                      # Diapositivas interactivas (slides/index.html)
├── video_3d/                    # Generador de video 3D y fotogramas clave (Three.js + Playwright)
├── reports/
│   └── summary_report.md        # Informe científico resumido generado automáticamente
├── tests/                       # Suite de pruebas Fase 0-5 y profundidad física (23/23 pytest)
├── lab_server.py                # Servidor HTTP de experimentos en vivo sin dependencias
├── run_all.py                   # Orquestador principal de experimentos e informes
├── pyproject.toml               # Dependencias del proyecto y configuración de pytest
├── README_SIMPLE.md             # Resumen simplificado para público general
└── .gitignore                   # Excluye cachés y ambient_score.wav reproducible
```
