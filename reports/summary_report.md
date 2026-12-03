# Kuantum Yorumlarını Ajanlarla Test Etme — Otomatik Bilimsel Özet Raporu

*(Bu rapor herhangi bir LLM olmadan, doğrudan biçimsel sembolik regresyon, spektral hizalama, Kripke model doğrulayıcısı ve karşı-olgusal müdahale motoru çıktılarından üretilmiştir.)*

## Faz 0: Sıfır-Döngüsellik (Zero-Circularity) Denetimi
- **AST Denetim Durumu:** `PASSED`
- **Denetlenen Modüller:** `quantum_kernel.py, everett.py`

## Faz 1: Dallanan Bahis ve Born Kuralı Keşfi (Sembolik Regresyon)
| Deney Kolu | Keşfedilen Formül | MSE (Born) | MSE (0.5 İç Bölge) | R² |
| :--- | :--- | ---: | ---: | ---: |
| `naive_branch_counting` | `1/2` | 0.09563 | 0.00520 | -0.0013 |
| `zurek_envariance` | `cos(theta/2)**2` | 0.00006 | 0.10882 | 0.9997 |
| `deutsch_wallace` | `cos(theta/2)**2` | 0.00008 | 0.11311 | 0.9993 |
| `deutsch_wallace_no_diachronic` | `1/2` | 0.09063 | 0.00771 | -0.0000 |
| `deutsch_wallace_no_symmetry` | `1 - sin(theta/2)**6.9051` | 0.06481 | 0.15812 | 0.9998 |
| `copenhagen_baseline` | `cos(theta/2)**2` | 0.00016 | 0.10490 | 0.9986 |

### Faz 1 Karşı-Olgusal Bulgular
- **Enable Zurek Envariance (M=16 equal-norm micro-branches):** Without symmetry/envariance, unweighted branch counting converges to 1/2 (MSE_half=0.00520). Enabling unitary M=16 envariance micro-branching shifts the discovered law to cos(theta/2)**2 (MSE_born=0.00006).
- **Ablate Deutsch-Wallace Diachronic Consistency (use_diachronic=False):** Full Deutsch-Wallace converges to cos(theta/2)**2 (MSE_born=0.00008). Disabling diachronic consistency collapses the policy to 1/2 (MSE_half=0.00771).
- **Ablate Deutsch-Wallace Exchange Symmetry (use_symmetry=False):** Removing exchange symmetry allows non-Born asymmetric laws (1 - sin(theta/2)**6.9051, MSE_born=0.06481).

## Faz 2: Kuantum Darwinizmi ve Pointer Bazı Keşfi
- **Eşik Çiftlenim** ($`g_c`$): `0.05`
- $`g = \pi/4`$ **Pointer Ekseni Hizalanması:** `1.0000` (Fidelity: `1.0000`)
- **Döndürülmüş Eksen Testi Hizalanması:** `1.0000`
- **Nedensel Çıkarım:** At g=0 (no decoherence), environment fragments carry zero system information (latent_R2=0.0000). Coupling crosses the 0.90 pointer-alignment threshold at g_c=0.050, reaching fidelity=1.0000 at g=pi/4 and tracking arbitrary rotated axes (alignment=1.0000).

## Faz 3: Wigner'in Arkadaşı ve Frauchiger-Renner Kripke Doğrulaması
- **Üniter** $`P(W_1=\mathrm{ok}, W_2=\mathrm{ok})`$: `0.083333` (Teorik: `1/12 = 0.083333`)
- **Nedensel Çıkarım:** Wigner's optimal strategy flips from interference_test to record_read at gamma_c=0.5 for Everett/Bohm/QBism. In GRW, even at gamma=0, spontaneous collapse destroys interference above N_c=13.86 (lambda=0.05). Shifting Copenhagen's Heisenberg cut from Wigner to Friend flips P(Phi+) from 1.0 to 0.5.

| Yorum | Q (Üniterlik) | S (Tekil Sonuç) | C (Ajan Tutarlılığı) | M (Hafıza Kararlılığı) | İhlal Edilen Aksiyom |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `everett` | ✓ | ✗ | ✓ | ✓ | `S` |
| `grw` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_friend_cut` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_wigner_cut` | ✓ | ✓ | ✓ | ✓ | `Yok (Kesim-bağımlı)` |
| `bohm_equilibrium` | ✓ | ✓ | ✓ | ✗ | `M` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | `C` |

## Çoklu-Tohum İstatistiksel Karşılaştırma (5 Tohum, %95 Güven Aralığı)
- **Tohumlar:** `[11, 22, 33, 42, 55]`
- **Welch t-testi (Naive vs Zurek Envariance):** `p = 3.943e-08`
- **Welch t-testi (Naive vs Deutsch-Wallace):** `p = 3.923e-08`

| Faz 1A Kolu | Ortalama MSE | Std | %95 Güven Aralığı |
| :--- | ---: | ---: | :---: |
| `naive_branch_counting` | 0.09234 | 0.00186 | [0.09003, 0.09465] |
| `zurek_envariance` | 0.00007 | 0.00002 | [0.00005, 0.00009] |
| `deutsch_wallace` | 0.00008 | 0.00003 | [0.00004, 0.00012] |
| `deutsch_wallace_no_diachronic` | 0.09025 | 0.00285 | [0.08670, 0.09379] |
| `copenhagen_baseline` | 0.00020 | 0.00010 | [0.00009, 0.00032] |

| Faz 2 Koşulu | Ortalama Hizalanma | Std | %95 Güven Aralığı |
| :--- | ---: | ---: | :---: |
| `g_0.0` | 0.0000 | 0.0000 | [0.0000, 0.0000] |
| `g_pi_4` | 1.0000 | 0.0000 | [1.0000, 1.0000] |
| `rotated_axis` | 1.0000 | 0.0000 | [1.0000, 1.0000] |

## QBism SIC-POVM Aktif Çıkarım ve Urgleichung
- **Başlangıç Entropisi:** `3.2581` → **Son Entropi:** `1.9309`
- **Urgleichung Maksimum Hatası:** `2.78e-16`
- **Dutch-Book Kâr Marjı (Urgleichung / İhlal):** `0.000000` / `0.2500`

## Faz 4: Çift Yarık, Gecikmeli Seçim Silgisi ve Bohm Yörüngeleri
- **Englert Tamamlayıcılık Maks. Sapma** ($`\lvert V^2+D^2-1 \rvert`$): `4.44e-16`
- **Geriye-Nedensel Sinyal Sıfırlığı:** `True` (İz Uzaklığı: `1.67e-16`)
- **Bohm Yörünge Kesişmeme Doğrulaması:** `True`
- **Nedensel Çıkarım:** Englert complementarity V^2 + D^2 = 1.0 holds exactly across all detector overlaps. Delayed-choice erasing recovers V_erased=1.000 in sub-ensembles (+/-) while total pattern visibility remains 0.000 (zero retrocausal signaling, trace_dist=1.67e-16). Placing Copenhagen's cut at the detector collapses V_erased from 1.0 to 0.0, while GRW suppresses V_erased exponentially to 0.0183 by N=80.

## Faz 5: Bell/CHSH Yerel-Olmama, Tsirelson Öğrenimi ve GRW Çöküşü
- **Klasik LHV Maksimum** $`S`$: `2.0000` | **Öğrenilen Kuantum** $`S`$: `2.8284`
- **GRW Kritik Ölçek** ($`N_{\mathrm{Bell}}`$): `6.93`
- **Nedensel Çıkarım:** All 16 deterministic local hidden-variable strategies are capped at S=2.00 (P_win=0.75). Differentiable Adam agents discover Tsirelson angles achieving S=2.8284 (P_win=0.8536). Under GRW spontaneous collapse, S(N) decays as 2*sqrt(2)*exp(-lambda*N*tau) and crosses below the Bell bound S=2.0 at N_Bell=6.93 (first discrete crossing at N=7).

| Yorum | L (Yerellik) | S (Tekil Sonuç) | R (Gerçekçilik) | I (Ölçüm Bağımsızlığı) | $`S`$ Değeri | İhlal Edilen Aksiyom |
| :--- | :---: | :---: | :---: | :---: | ---: | :--- |
| `classical_lhv` | ✓ | ✓ | ✓ | ✓ | 2.0000 | `Yok (S <= 2.0)` |
| `bohm` | ✗ | ✓ | ✓ | ✓ | 2.8284 | `L` |
| `everett` | ✓ | ✗ | ✓ | ✓ | 2.8284 | `S` |
| `copenhagen` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `grw` | ✗ | ✓ | ✓ | ✓ | 1.7155 | `L` |

## Faz 6: Everett Born Kuralı Stres Testi (Saldırı Testleri)
- **İrrasyonel Envariance Yakınsama Eğimi:** `-0.96` (M=64 maks. hata: `0.0071`)
- **Fayda Değişmezliği:** Kelly Log MSE = `0.00010` | CRRA (Everett vs Kopenhag) MSE = `0.00018`
- **Açığa Çıkan Bağımlılık (Maximin):** Envariance açıkken bile `maximin_worst_case` **`1/2` tuzağına çöker** (MSE_half=`0.00224`, MSE_Born=`0.09194`)
- **Kısmi Dekoherans Kararlılığı:** $`\epsilon = 0.0`$ arbitraj = `1.83e-17` | $`\epsilon = 0.1`$ arbitraj = `0.0299`
- **Qutrit** ($`d=3`$, Gleason Rejimi): Naif MSE = `0.04297` | Zurek Envariance MSE = `0.00000` | Deutsch–Wallace MSE = `0.00000`
- **Nedensel Çıkarım:** Everett passes 3/4 adversarial stress tests: irrational probs converge as O(1/M) (slope=-0.96, M=64 max_err=0.0071); Kelly log-utility recovers Born (MSE=0.00010) and CRRA matches Copenhagen (MSE=0.00018); partial decoherence degrades smoothly (eps=0.1 arbitrage=0.0299); qutrit (d=3) recovers Born under Envariance (MSE=0.00000) and DW (MSE=0.00000). EXPOSED DEPENDENCY: Switching to non-additive maximin utility collapses bets back to 1/2 (MSE_half=0.00224) even with full M=16 Envariance.

## Faz 7: 7-Yorum Tam Matrisi ve Bayesçi/Occam Model Kıyaslaması
- **Dengeli Bilimsel Önsel (Balanced Scientific):** 1. `everett` (`0.8200`), 2. `grw` (`0.7865`), 3. `bohm` (`0.7438`)
- **Katı Yanlışlanabilirlik (Popperian):** 1. `grw` (`0.8995`), 2. `bohm` (`0.6788`)
- **Tek-Dünya Gerçekçiliği (Single-World Realism):** 1. `grw` (`0.8125`), 2. `bohm` (`0.7577`)
- **Yanlışlanabilirlik Geçiş Eşiği (Crossover):** $`w_f^* = 0.2342`$ (altında Everett, üstünde GRW öne geçer)
- **Süperdeterminizm** ($`I`$ İhlali): Tsirelson $`S = 2\sqrt{2}`$ için ölçüm bağımlılığı $`M = 0.4142`$ ($`0.77`$ bit ince ayar)
- **Nedensel Çıkarım:** Under balanced_scientific priors (falsifiability=0.20), everett leads (0.8200). Intervening on epistemic prior to increase falsifiability weight above 0.2342 flips the winner to grw (0.8995 under Popperian 0.55). Intervening with single_world_realism selects grw (0.8125). Superdeterminism matches Tsirelson S=2.8284 only by violating Measurement Independence (I) with M=0.4142 (0.77 fine-tuning bits).

## Faz 8: Leggett–Garg Zamansal Makrogerçekçilik ve Gerçek GRW Deney Sınırları
- **Öğrenilen Leggett–Garg** ($`K_3^*$): `1.5000` (Lüders Sınırı: `1.5000`, Klasik Sınır: `1.0000`, $`\tau = 1.0470`$)
- **GRW Zamansal Çöküş Eşiği** ($`N_{\mathrm{LG}}`$): `5.96` (ilk ayrık geçiş: `N = 6`)
- **Gerçek GRW/CSL Parametre Uzayı:** Hayatta kalan bölge = `44.85%` | Elenen bölge = `55.15%`
- **Literatür Kriterleri:** Adler 2007 (`survived=False` — ELENDİ) | GRW 1986 (`survived=True` — YAŞIYOR)
- **Faz 8 Sonrası Bayesçi Geçiş Eşiği:** $`w_f^*`$: `0.2342` → `0.2615`
- **Nedensel Çıkarım:** Differentiable Adam agent discovers Luders bound K3=1.5000 at tau=1.0470 (classical macrorealism <= 1.0). Under GRW collapse (lambda=0.05), K3 drops below 1.0 at N_LG=5.96 (discrete N=6). Real-world CSL/GRW exclusion bounds eliminate 55.1% of parameter space (Adler 2007 ruled out; GRW 1986 survives), shifting the Bayesian falsifiability crossover from 0.2342 to 0.2615.
