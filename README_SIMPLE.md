<p align="center">
  <strong>English</strong> |
  <a href="./docs/README_SIMPLE.tr.md">Türkçe</a>
</p>

# A Plain-Language Guide to the Quantum World

> "If you can't explain it simply, you don't understand it well enough." — Albert Einstein

Quantum physics is usually hidden behind intimidating equations and century-old philosophical debates. In this guide—with zero math prerequisites—you will see through everyday analogies **what this project does, what the 7 major quantum interpretations claim, and what real numbers came out of our 8 computer experiments (Phases 0–8)**.

---

## 1. What Is This Project? (The 5 Bridges Metaphor)

Imagine 5 different engineers bring you **5 different bridge designs** to cross the same river. On paper, every engineer insists: *"My bridge is solid, the others are flawed."* Can you figure out who is right just by arguing? No. The obvious thing to do is: **build all 5 bridges, drive blindfolded trucks across them, and measure exactly where each bridge bends or breaks.**

Physicists have been having the same argument for nearly 100 years: quantum equations work flawlessly, yet when asked *"What is actually happening behind the scenes?"*, 5 rival answers emerge (**Copenhagen, Everett/Many-Worlds, Bohm, GRW, QBism**).

In this project, instead of just debating philosophy:
1. We built **5 separate digital universes** (one physics engine per interpretation).
2. We placed **blindfolded AI agents** inside those universes (agents that do not know the right answer in advance and can only learn by trial and reward).
3. To make sure no agent could cheat, we ran a **Zero-Circularity Audit** (Phase 0 AST check: `PASSED` — meaning we never secretly wrote the answer into the agents' code).
4. Then we gave the agents 5 tough physics tests and measured which fundamental rule of reality each interpretation has to give up.

---

## 2. The Double-Slit Experiment from Scratch

The easiest way to see quantum weirdness is the famous **Double-Slit Experiment**. Picture a wall with two thin vertical slits in front of you, and a target screen behind it:

1. **If you shoot marbles (Classical Particles):** Marbles going through the right slit hit the right side; marbles going through the left slit hit the left side. You see **2 clean stripes** on the screen.
2. **If you send water waves (Classical Waves):** The wave passes through both slits at once, creating two new ripples on the other side that collide. Where two crests meet, the wave grows stronger; where a crest meets a trough, they cancel out. You see many **bright-and-dark stripes (an Interference Pattern)**.
3. **If you fire electrons one by one (The Quantum Shock!):** You fire single electrons one at a time, like tiny marbles. You expect 2 stripes. Yet after hundreds of electrons, **a water-wave interference pattern** appears on the screen! It is as if each single electron went through *both slits at once* and interfered with itself.
4. **If you put a camera/detector at the slits:** The moment you place a detector to catch which slit the electron used, the electron gets shy: the interference stripes vanish instantly, and **2 simple marble stripes** return!

The entire century-old debate boils down to one question: **Why does an electron act like a wave when nobody looks, and suddenly snap into a marble the moment we look?**

---

## 3. The 5 Quantum Interpretations (For Complete Beginners)

Each of the 5 major interpretations tells a completely different story about that same double-slit experiment:

### 1) Copenhagen — *"Don't Ask, Just Measure"*
* **What it says:** Asking where the electron is before measurement is meaningless; it is just a cloud of possibilities. The instant you look with a detector, **Wavefunction Collapse** happens and the cloud snaps into one concrete dot.
* **Everyday analogy:** Like asking what number a covered die rolled—it only becomes a definite number when you lift the cup.

### 2) Everett (Many-Worlds) — *"Everything Happens at Once"*
* **What it says:** There is no collapse! The electron genuinely goes through both slits. When you check the detector, the universe splits: in one branch there is a "you" who saw the left slit, and in a parallel branch there is another "you" who saw the right slit.
* **Everyday analogy:** At a fork in the road, instead of choosing left or right, reality duplicates into two copies of you taking both paths.

### 3) Bohm (Pilot-Wave) — *"The Invisible Surfboard"*
* **What it says:** The electron is always a real marble and always goes through one slit. However, an invisible **Pilot Wave** passes through both slits and guides the electron toward the interference stripes.
* **Everyday analogy:** A surfer (the electron) is in one specific spot, while the giant ocean wave beneath (the pilot wave) spreads across the whole bay and steers the surfer's path.

### 4) GRW (Spontaneous Collapse) — *"Natural Impatience"*
* **What it says:** A lone electron can spread out like a wave, but nature refuses to keep huge crowds in limbo. As the number of particles grows, the system **collapses spontaneously at random**. Because a detector has billions of atoms, touching it triggers an immediate collapse.
* **Everyday analogy:** You can balance 1 playing card upright, but stack 1,000 cards together and the tower collapses on its own even if nobody touches it.

### 5) QBism (Quantum Bayesianism) — *"It's Your Personal Bet"*
* **What it says:** The wavefunction is not a physical object floating in space; it is **the degree of belief and betting odds inside your own head**. Looking at the detector doesn't violently shake the universe—you simply update your forecast with new information.
* **Everyday analogy:** A "70% chance of rain" on a weather map is not a physical cloud in the sky; it is a forecaster's bet based on available data.

---

## 4. The 5 Experiments We Ran (Step by Step)

Now let's step inside our digital lab. For each experiment you will see the everyday metaphor, the real physics, and the **exact verified numbers** our computers produced:

### Phase 1: How Do You Bet in a Many-Worlds Universe? (Born Rule Discovery)
* **Metaphor:** If you knew you were about to split into two copies of yourself (one rich, one poor), how much money would you bet on a coin toss?
* **Real Physics:** In quantum mechanics, outcome probabilities follow the **Born Rule** ($`\cos^2(\theta/2)`$, the squared wave amplitude). Critics of Many-Worlds argue that if both outcomes happen, rational agents should just count branches equally and bet 50-50 (`1/2`). We tested this using **Symbolic Regression** (AI that discovers clean math formulas directly from data).
* **What Happened:**
  * When agents simply counted branches (`naive_branch_counting`), they got stuck on **`1/2`** (Born error `0.09563`).
  * As soon as we enabled the symmetry rules of quantum mechanics (**Zurek Envariance** and **Deutsch–Wallace**), the agents—with zero hints—discovered **`cos(theta/2)**2`**, the exact **Born Rule**! (Error only `0.00006` – `0.00008`; across 5 random seeds, the statistical difference is overwhelming: $`p = 3.943 \times 10^{-8}`$).
  * When we turned off time consistency (`use_diachronic=False`), agents collapsed back to `1/2`; when we turned off exchange symmetry (`use_symmetry=False`), they drifted to a broken asymmetric law (`1 - sin(theta/2)**6.9051`).

### Phase 2: Environment Tattling and the Birth of Classical Reality (Quantum Darwinism)
* **Metaphor:** If you tell a secret to 1 person, it stays private. If you whisper it to 100 people in a room, everyone knows it and it becomes "objective reality."
* **Real Physics:** **Quantum Darwinism** explains why tables and chairs don't look like they are in two places at once: surrounding photons and air molecules copy a system's stable **Pointer Basis** states over and over.
* **What Happened:**
  * With environment coupling turned off ($`g = 0`$), environment fragments carried **zero information** about the system (`0.0000` alignment).
  * The instant coupling crossed the critical threshold **`g_c = 0.05`**, the environment began broadcasting copies of the system.
  * At $`g = \pi/4`$, pointer-axis alignment hit **`1.0000`** (perfect fidelity `1.0000`), and even when we rotated the axis, agents tracked the new axis with **`1.0000`** accuracy.

### Phase 3: Wigner's Friend and the Logic Clash (Frauchiger–Renner Paradox)
* **Metaphor:** A detective calls an assistant locked inside a lab. The assistant says, *"I saw tails."* Yet when the detective measures the entire sealed room as a quantum box, it shows the assistant in a superposition of seeing both heads and tails! How can two observers both be right?
* **Real Physics:** The **Wigner's Friend / Frauchiger–Renner Paradox** proves that if observers themselves obey quantum mechanics, logical contradictions arise. We tested this with a **Kripke Model Checker** (a mathematical referee checking which rules of logic break across possible worlds).
* **What Happened:**
  * Under full unitary quantum rules, the paradoxical outcome occurred with probability **`1/12`** (`0.083333`).
  * Our referee caught exactly which sacred rule each interpretation sacrifices to survive:
    * **Everett:** Gives up Single Outcomes (`S`) (*"There is no single outcome; both happened"*).
    * **GRW** and **Copenhagen (Friend cut):** Give up Unitarity (`Q`). *(In GRW, interference dies spontaneously above `N_c = 13.86` particles; at noise `gamma_c = 0.5`, Wigner's optimal strategy flips).*
    * **Bohm:** Gives up Memory Stability (`M`).
    * **QBism:** Gives up Inter-Agent Consistency (`C`) (*"Your reality is yours, mine is mine"*).
  * We also watched QBism agents using **SIC-POVM** active inference drop their uncertainty (entropy) from `3.2581` down to `1.9309`, satisfy the **Urgleichung** consistency law to `2.78e-16` error, and saw that anyone violating it leaks a guaranteed **`0.2500`** (25%) profit to a **Dutch-Book** opponent.

### Phase 4: Delayed-Choice Quantum Eraser and Bohmian Trajectories
* **Metaphor:** You recorded a soccer match. If the referee cancels a goal after the match ends, can the players travel back in time and un-kick the ball? No! Yet by sorting the replay clips into two folders, you can reveal a hidden pattern.
* **Real Physics:** **Englert Complementarity** ($`V^2 + D^2 = 1`$) sets a strict trade-off between knowing the path ($`D`$) and seeing interference ($`V`$). The **Quantum Eraser** erases path tags afterward, seeming to rewrite the past.
* **What Happened:**
  * Across all detector settings, $`V^2 + D^2 = 1`$ held to machine precision (max deviation: **`4.44e-16`**).
  * After delayed erasing, total screen visibility remained **`0.000`**—proving **signaling from the future to the past is impossible** (`True`, trace distance **`1.67e-16`**). Only when sorting into `+` / `-` sub-ensembles does interference ($`V_{\mathrm{erased}} = 1.000`$) reappear.
  * In GRW at `N = 80` particles, spontaneous collapse crushes even this erased visibility down to `0.0183`.
  * In Bohmian mechanics, **all 24 simulated trajectories never crossed paths** (`True` — *pilot waves never let particle paths intersect*).

### Phase 5: Spooky Action at a Distance and Champion Agents (Bell/CHSH Test)
* **Metaphor:** Alice and Bob sit in separate rooms playing a quiz game where they cannot talk to each other. Under classical rules, no matter how clever their strategy, they can never win more than **75%** of the time.
* **Real Physics:** The **Bell / CHSH Inequality** ($`S \le 2.0`$) tests whether the universe runs on local classical rules. Quantum entanglement boosts the score up to the **Tsirelson Bound** of $`S = 2\sqrt{2} \approx 2.8284`$ (**85.4%** win rate).
* **What Happened:**
  * All 16 deterministic classical strategies hit a hard ceiling at **`S = 2.0000`** (**75%** win rate).
  * Our differentiable **Adam** AI agents discovered optimal measurement angles on their own and reached **`S = 2.8284`** (**85.36%**, ~**85.4%** win rate)!
  * In GRW, as the system grew, spontaneous collapse eroded the quantum advantage and dropped below `2.0` at **`N_Bell = 6.93`** (first integer step **`N = 7`**, yielding `S = 1.7155`).
  * Our referee logged the price each interpretation pays: **Bohm** and **GRW** give up *Locality (`L`)*, **Everett** gives up *Single Outcomes (`S`)*, and **Copenhagen** and **QBism** give up pre-measurement *Realism (`R`)*.

---

## 5. Why Does This Matter in the Real World?

This project is not just abstract physics curiosity—it has concrete real-world applications:

1. **Pinpointing Quantum Computer Errors:** Phase 2 (*Quantum Darwinism*) and Phase 5 (*GRW collapse scale `N_Bell = 6.93`*) help predict when a quantum chip's interaction with its surroundings will destroy entanglement and computation power.
2. **Unbreakable Quantum Encryption:** Just as our Phase 5 agents beat `S = 2.0000` to reach `S = 2.8284`, quantum communication links detect eavesdroppers the moment `S` drops below `2.0`.
3. **AI-Driven Scientific Law Discovery (Symbolic Regression):** Phase 1 shows that given only symmetry principles—without being told the answer—AI can rediscover fundamental laws like $`\cos^2(\theta/2)`$ from raw data, a technique transferable to physics and chemistry discovery.
4. **Catching Inconsistent AI Decisions:** The QBism *Dutch-Book* test provides a formal audit showing how an AI with inconsistent probability beliefs guarantees a measurable loss (`0.2500`) in financial or strategic settings.
5. **Interactive Physics Education:** Turning abstract equations into a live lab, 3D video, and Kripke logic tables makes quantum foundations tangible for students and curious readers alike.

---

## 6. Plain-Language Glossary

| Term | What It Means Simply | Where We Tested It |
| :--- | :--- | :--- |
| **Interference Pattern** | Alternating bright and dark stripes formed when two waves overlap and reinforce or cancel each other. | Phase 4 (Double-Slit) |
| **Wavefunction Collapse** | The sudden snapping of a particle's cloud of possibilities into one definite spot upon measurement. | Phase 1, 3, 4 |
| **Zero-Circularity** | Ensuring AI agents learn from scratch without secretly reading the answer from the physics code. | Phase 0 (AST Audit) |
| **Born Rule** | The core quantum formula giving outcome probabilities from squared wave amplitudes, $`\cos^2(\theta/2)`$. | Phase 1 |
| **Symbolic Regression** | An AI method that extracts clean, human-readable math equations from numerical data. | Phase 1 |
| **Quantum Darwinism** | How the environment (photons, air) copies a system's state so everyone agrees on one objective reality. | Phase 2 |
| **Pointer Basis** | The stable physical states that survive constant collisions with the environment. | Phase 2 |
| **Kripke Model Checker** | A mathematical referee checking which rules of logic or physics each interpretation breaks. | Phase 3 |
| **Dutch-Book** | A betting trap where someone's inconsistent probabilities guarantee they lose money no matter what happens. | Phase 3 (QBism) |
| **Englert Complementarity** | The strict balance ($`V^2 + D^2 = 1`$) between knowing the path ($`D`$) and seeing wave interference ($`V`$). | Phase 4 |
| **Quantum Eraser** | Erasing which-slit records afterward to recover interference fringes inside sorted sub-groups. | Phase 4 |
| **Bohmian Trajectory** | The real, non-crossing path a particle follows while steered by an invisible pilot wave. | Phase 4 |
| **Bell / CHSH Test** | The game testing whether reality obeys classical limits (75% / $`S=2`$) or quantum entanglement (85.4% / $`S=2.8284`$). | Phase 5 |
| **Tsirelson Bound** | The highest theoretical score quantum physics can achieve in the Bell game ($`2\sqrt{2} \approx 2.8284`$). | Phase 5 |
| **Bayesian / Occam Scorecard** | Comparing all 7 theories (adding RQM & Superdeterminism) by simplicity vs. testability: Everett leads below $`w_f^* = 0.2342`$, GRW above it. | Phase 6–7 |
| **Leggett–Garg & GRW Exclusion** | Testing time-correlations ($`K_3 = 1.5`$) and real lab limits: Adler 2007 is ruled out while GRW 1986 survives (`44.85%` space), shifting $`w_f^*`$ to `0.2615`. | Phase 8 |

---

## 7. Explore It Yourself in 5 Minutes

You don't just have to read about it—you can touch and watch every experiment:

* **Visual Presentation Slides:** Open [./slides/index.html](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) (English) or [./slides/index_tr.html](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) (Türkçe) in your browser for a step-by-step illustrated story.
* **Interactive Lab (Offline):** Open [./lab_ui/index.html](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) directly in your browser to play with all experiment results with zero setup.
* **Live Experiment Server:** Run live experiments on your own machine with:
  ```bash
  python lab_server.py
  ```
* **3D Experiment Animation:** Watch [./video_3d/output/quantum_experiments_3d.mp4](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) for a 3D visualization of the double-slit, Bohm trajectories, and Bell test.
* **Technical & Academic Documentation:** See [./README.md](./README.md) for the full code architecture, test commands, and formal tables.
