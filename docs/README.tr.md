[English](../README.md) | **Türkçe** | [Deutsch](./README.de.md) | [Español](./README.es.md) | [中文](./README.zh.md)

# Kuantum Yorumlarını Ajanlarla Test Etme (Quantum Interpretations Agent Lab)

[![PyTorch complex128](https://img.shields.io/badge/PyTorch-complex128-EE4C2C?logo=pytorch&logoColor=white)](../core/quantum_kernel.py)
[![Tests 38/38](https://img.shields.io/badge/pytest-38%2F38%20passed-2ea44f)](../tests/)
[![AST Zero-Circularity](https://img.shields.io/badge/AST%20Audit-Zero--Circularity%20PASSED-0ea5e9)](../core/epistemic_boundary.py)
[![7 Interpretations](https://img.shields.io/badge/Interpretations-7%20Backends-8b5cf6)](../backends/)
[![Three.js 3D](https://img.shields.io/badge/3D%20Visualization-Three.js%20%2B%20MP4-f59e0b)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4)

**Everett (Çoklu Dünyalar)**, **Kopenhag**, **Bohm Mekaniği (Pilot Dalga)**, **GRW Spontan Çöküş**, **QBism**, **İlişkisel Kuantum Mekaniği (RQM)** ve **Süperdeterminizm** yorumlarını; döngüsellikten arındırılmış (*non-circular*), şeffaf (*glass-box*) bir PyTorch `complex128` tensör çekirdeği üzerinde **Faz 0–8** boyunca öğrenen ajanlar, sembolik regresyon, spektral pointer-baz hizalaması, Kripke/Bell mantık doğrulayıcıları, Bayesçi/Occam model seçimi ve karşı-olgusal nedensellik motoruyla karşılaştıran deneysel araştırma platformu.

> **Hızlı Erişim:**
> - [Basitleştirilmiş Anlatım (README_SIMPLE.tr.md)](./README_SIMPLE.tr.md) — Herkes için sadeleştirilmiş Türkçe özet
> - [İnteraktif Sunum Slaytları — Türkçe (slides/index_tr.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) | [English (slides/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/)
> - [İnteraktif Laboratuvar Arayüzü (lab_ui/index.html)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) — Tarayıcıda çevrimdışı veya `lab_server.py` ile canlı deneyler
> - [3B Deney Videosu (quantum_experiments_3d.mp4)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) — Three.js + SwiftShader ile üretilmiş 3B anlatım
> - [Otomatik Bilimsel Özet Raporu (summary_report.md)](../reports/summary_report.md) — Doğrudan deney çıktılarından derlenen ham rapor

---

## 3B Deney Videosu Önizlemesi (Otomatik Oynatma)

<p align="center">
  <a href="https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4">
    <img src="../video_3d/output/preview.gif" alt="Kuantum Yorumları 3B Video Önizleme" width="720" />
  </a>
</p>

> **İzle & Etkileşime Geç:** [Full-HD 1280×720 MP4](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) · [Canlı 3B Three.js Oynatıcı (EN/TR)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/) · [Canlı 18 Slayt (EN)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/) · [Canlı 18 Slayt (TR)](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) · [Slayt PDF (GitHub Görüntüleyici)](../slides/Quantum_Interpretations_Slides_EN.pdf)

---

## Görsel Galeri (3B Anahtar Kareler)

| Faz 1: Everett 16-Dallı Born Ağacı | Faz 4: 24 Kesişmeyen Bohm Çift-Yarık Yörüngesi |
| :---: | :---: |
| ![Everett 16-branch Born tree](../video_3d/output/keyframes/ch1.png) | ![24 non-crossing Bohmian double-slit trajectories](../video_3d/output/keyframes/ch4.png) |
| Üniter $`M=16`$ envariance mikro-dallanması ve Born olasılıklarının ($`\cos^2(\theta/2)`$) öğrenimi | Pilot-dalga hız alanı altında kesişmeyen 24 Bohm yörüngesi ve $`V^2 + D^2 = 1`$ tamamlayıcılığı |

---

## Sistem Mimarisi

Platform, ajanların fiziksel çekirdekteki gizli genliklere veya Born formüllerine sızmasını engelleyen dört katmanlı bir **cam kutu (glass-box)** mimarisi üzerine kuruludur:

```mermaid
flowchart LR
    A["Glass-Box Tensor Core<br/>(PyTorch complex128, Unitary/Kraus)"] --> B["Leak-Proof Epistemic Wall<br/>(ObservationFilter & AST Auditor)"]
    B --> C["Learning Agents<br/>(Betting Policy, Autoencoder, Adam/LHV)"]
    C --> D["Formal & Counterfactual Explainers<br/>(Symbolic Regression, Spectral, Kripke, Causal)"]
```

1. **Glass-Box Tensor Core ([core/quantum_kernel.py](../core/quantum_kernel.py)):** Saf `complex128` üniter evrim, kısmi iz (*partial trace*), Kraus kanalları ve 5 yorum arka ucu ([backends/](../backends/)).
2. **Leak-Proof Epistemic Wall ([core/epistemic_boundary.py](../core/epistemic_boundary.py)):** Ajanlara yalnızca gözlemlenebilir alt sistem/kayıt bilgisini veren sızıntısız filtre ve çekirdek/Everett kodunda `Born`/olasılık kestirmesi yasaklayan AST denetçisi.
3. **Learning Agents ([experiments/](../experiments/)):** Dallanan bahis ajanları, öz-kodlayıcı (*autoencoder*) temsil öğrenicileri, aktif çıkarım (*active inference*) ajanları ve Bell/CHSH açı optimize edicileri.
4. **Formal & Counterfactual Explainers ([explain/](../explain/)):** Sembolik regresyon, spektral hizalama, Kripke/Bell aksiyom doğrulayıcıları ve karşı-olgusal müdahale (*do-intervention*) motoru.

---

## Faz 0 – Faz 5 Bilimsel Bulgular ve Doğrulanmış Metrikler

### Faz 0: Sıfır-Döngüsellik (Zero-Circularity) Denetimi
- **AST Denetim Durumu:** `PASSED`
- **Denetlenen Modüller:** [`quantum_kernel.py`](../core/quantum_kernel.py), [`everett.py`](../backends/everett.py)
- **Doğrulama:** Çekirdek ve Everett dallanma mantığında Born kuralını önceden kodlayan (*hard-coded*) hiçbir olasılık kestirmesi bulunmadığı statik AST analiziyle kanıtlanmıştır.

---

### Faz 1: Dallanan Bahis ve Born Kuralı Keşfi (Sembolik Regresyon)
Ajanlar yalnızca dal etiketleri ve ödül geri bildirimi görerek bahis politikası öğrenir; sembolik regresyon bu politikanın analitik yasasını çıkarır:

$$
P(\text{up} \mid \theta) = \cos^2\!\left(\frac{\theta}{2}\right)
$$

| Deney Kolu | Keşfedilen Formül | MSE (Born) | MSE (0.5 İç Bölge) | $`R^2`$ |
| :--- | :--- | ---: | ---: | ---: |
| `naive_branch_counting` | `1/2` | 0.09563 | 0.00520 | -0.0013 |
| `zurek_envariance` | `cos(theta/2)**2` | 0.00006 | 0.10882 | 0.9997 |
| `deutsch_wallace` | `cos(theta/2)**2` | 0.00008 | 0.11311 | 0.9993 |
| `deutsch_wallace_no_diachronic` | `1/2` | 0.09063 | 0.00771 | -0.0000 |
| `deutsch_wallace_no_symmetry` | `1 - sin(theta/2)**6.9051` | 0.06481 | 0.15812 | 0.9998 |
| `copenhagen_baseline` | `cos(theta/2)**2` | 0.00016 | 0.10490 | 0.9986 |

**Karşı-Olgusal Bulgular:**
- **Zurek Envariance** ($`M=16`$ eş-normlu mikro-dal): Simetri/envariance olmadan ağırlıksız dal sayımı `1/2` sabit politikasına yakınsar ($`\mathrm{MSE}_{0.5} = 0.00520`$). Üniter $`M=16`$ mikro-dallanma açıldığında keşfedilen yasa $`\cos^2(\theta/2)`$ olur ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00006`$).
- **Deutsch–Wallace Artzamanlı Tutarlılık Ablasyonu (`use_diachronic=False`):** Tam Deutsch–Wallace ajanları $`\cos^2(\theta/2)`$ formülünü bulurken ($`\mathrm{MSE}_{\mathrm{Born}} = 0.00008`$), artzamanlı tutarlılık kapatıldığında politika `1/2` değerine çöker ($`\mathrm{MSE}_{0.5} = 0.00771`$).
- **Deutsch–Wallace Değiş-Tokuş Simetrisi Ablasyonu (`use_symmetry=False`):** Simetri kaldırıldığında ajan Born-dışı asimetrik yasalara (`1 - sin(theta/2)**6.9051`, $`\mathrm{MSE}_{\mathrm{Born}} = 0.06481`$) kayar.

**Çoklu-Tohum İstatistiksel Karşılaştırma (5 Tohum: `[11, 22, 33, 42, 55]`, %95 Güven Aralığı):**
- **Welch t-testi (Naive vs Zurek Envariance):** $`p = 3.943 \times 10^{-8}`$
- **Welch t-testi (Naive vs Deutsch–Wallace):** $`p = 3.923 \times 10^{-8}`$

| Faz 1A Kolu | Ortalama MSE | Std | %95 Güven Aralığı |
| :--- | ---: | ---: | :---: |
| `naive_branch_counting` | 0.09234 | 0.00186 | `[0.09003, 0.09465]` |
| `zurek_envariance` | 0.00007 | 0.00002 | `[0.00005, 0.00009]` |
| `deutsch_wallace` | 0.00008 | 0.00003 | `[0.00004, 0.00012]` |
| `deutsch_wallace_no_diachronic` | 0.09025 | 0.00285 | `[0.08670, 0.09379]` |
| `copenhagen_baseline` | 0.00020 | 0.00010 | `[0.00009, 0.00032]` |

---

### Faz 2: Kuantum Darwinizmi ve Pointer Bazı Keşfi
Çevre parçacıklarından (*environment fragments*) sistemi yeniden kurmaya çalışan ajanlar, dekoherans eşiği geçildiğinde pointer bazını kendiliğinden keşfeder:

- **Eşik Çiftlenim** ($`g_c`$): `0.050` (`0.05`) — $`0.90`$ pointer-hizalanma eşiğinin geçildiği nokta.
- $`g = 0`$ **(Dekoherans Yok):** Çevre parçacıkları sıfır sistem bilgisi taşır ($`\mathrm{latent}\ R^2 = 0.0000`$).
- $`g = \pi/4`$ **Pointer Ekseni Hizalanması:** `1.0000` (Fidelity: `1.0000`).
- **Döndürülmüş Eksen Testi Hizalanması:** `1.0000`.

| Faz 2 Koşulu (5 Tohum) | Ortalama Hizalanma | Std | %95 Güven Aralığı |
| :--- | ---: | ---: | :---: |
| `g_0.0` | 0.0000 | 0.0000 | `[0.0000, 0.0000]` |
| `g_pi_4` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |
| `rotated_axis` | 1.0000 | 0.0000 | `[1.0000, 1.0000]` |

---

### Faz 3: Wigner'in Arkadaşı, Frauchiger–Renner Kripke Doğrulaması ve QBism
- **Üniter** $`P(W_1 = \mathrm{ok}, W_2 = \mathrm{ok})`$: `0.083333` (Teorik: $`1/12 = 0.083333`$).
- **Strateji Geçişi:** Everett, Bohm ve QBism için Wigner'in optimal stratejisi $`\gamma_c = 0.5`$ gürültü eşiğinde `interference_test` → `record_read` yönüne döner.
- **GRW Kritik Ölçeği:** $`\gamma = 0`$ olsa bile spontan çöküş ($`\lambda = 0.05`$) $`N_c = 13.86`$ parçacık üstünde girişimi yok eder.
- **Kopenhag Kesim Kayması:** Heisenberg kesimini Wigner'den Arkadaş'a kaydırmak $`P(\Phi^+)`$ değerini `1.0` → `0.5` seviyesine düşürür.

**Frauchiger–Renner Kripke Aksiyom Matrisi (`Q / S / C / M`):**

| Yorum | Q (Üniterlik) | S (Tekil Sonuç) | C (Ajan Tutarlılığı) | M (Hafıza Kararlılığı) | İhlal Edilen Aksiyom |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `everett` | ✓ | ✗ | ✓ | ✓ | `S` |
| `grw` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_friend_cut` | ✗ | ✓ | ✓ | ✓ | `Q` |
| `copenhagen_wigner_cut` | ✓ | ✓ | ✓ | ✓ | `Yok (Kesim-bağımlı)` |
| `bohm_equilibrium` | ✓ | ✓ | ✓ | ✗ | `M` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | `C` |

**QBism SIC-POVM Aktif Çıkarım ve *Urgleichung*:**
- **Başlangıç Entropisi:** `3.2581` → **Son Entropi:** `1.9309`
- ***Urgleichung* Maksimum Hatası:** `2.78e-16`
- **Dutch-Book Kâr Marjı (*Urgleichung* / İhlal):** `0.000000` / `0.2500`

---

### Faz 4: Çift Yarık, Gecikmeli Seçim Silgisi ve Bohm Yörüngeleri

$$
V^2 + D^2 = 1
$$

- **Englert Tamamlayıcılık Bağıntısı:** $`V^2 + D^2 = 1.0000`$ — tüm dedektör örtüşmelerinde maksimum sapma $`\lvert V^2 + D^2 - 1 \rvert = 4.44 \times 10^{-16}`$.
- **Gecikmeli Seçim Kuantum Silgisi:** Alt-topluluklarda (+ / −) görünürlük $`V_{\mathrm{erased}} = 1.000`$ olarak geri kazanılırken toplam desende görünürlük `0.000` kalır (**geriye-nedensel sinyal sıfırlığı:** `True`, İz Uzaklığı / *Trace Distance*: `1.67e-16`).
- **Yorum Farklılaşması:** Kopenhag kesimini dedektöre yerleştirmek $`V_{\mathrm{erased}}`$ değerini `1.0` → `0.0` yapar; GRW ise $`N=80`$ değerinde $`V_{\mathrm{erased}}`$ görünürlüğünü üstel olarak `0.0183` seviyesine bastırır.
- **Bohm Pilot-Dalga Yörüngeleri:** `24` yörünge simüle edilmiş ve **kesişmeme doğrulaması** `True` çıkmıştır.

---

### Faz 5: Bell/CHSH Yerel-Olmama, Tsirelson Öğrenimi ve GRW Çöküşü

$$
S(N) = 2\sqrt{2}\,\exp(-\lambda N \tau)
$$

- **Klasik Yerel Gizli Değişken (LHV):** 16 deterministik stratejinin tamamı $`S = 2.0000`$ ($`P_{\mathrm{win}} = 0.75`$ / %75) sınırında kalır.
- **Öğrenilen Kuantum Stratejisi:** Türevlenebilir Adam ajanları Tsirelson sınırını keşfeder: $`S = 2.8284`$ ($`P_{\mathrm{win}} = 0.8536`$ / %85.4).
- **GRW Spontan Çöküşü:** $`S(N) = 2\sqrt{2}\exp(-\lambda N \tau)`$ şeklinde azalır ve $`N_{\mathrm{Bell}} = 6.93`$ kritik ölçeğinde Bell sınırının ($`S=2.0`$) altına iner (ilk ayrık geçiş $`N=7`$, rapordaki GRW değeri $`S = 1.7155`$).

**Bell/CHSH Aksiyom Matrisi (`L / S / R / I`):**

| Yorum | L (Yerellik) | S (Tekil Sonuç) | R (Gerçekçilik) | I (Ölçüm Bağımsızlığı) | $`S`$ Değeri | İhlal Edilen Aksiyom |
| :--- | :---: | :---: | :---: | :---: | ---: | :--- |
| `classical_lhv` | ✓ | ✓ | ✓ | ✓ | 2.0000 | `Yok (S <= 2.0)` |
| `bohm` | ✗ | ✓ | ✓ | ✓ | 2.8284 | `L` |
| `everett` | ✓ | ✗ | ✓ | ✓ | 2.8284 | `S` |
| `copenhagen` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `qbism` | ✓ | ✓ | ✗ | ✓ | 2.8284 | `R` |
| `grw` | ✗ | ✓ | ✓ | ✓ | 1.7155 | `L` |

---

## Terminoloji Sözlüğü

| Terim | Açıklama |
| :--- | :--- |
| **Zero-Circularity (Sıfır-Döngüsellik)** | Ajanların Born kuralını veya ölçüm olasılıklarını çekirdek koddan kopyalamadan, yalnızca ödül ve gözlem yoluyla keşfetmesi ilkesi (`epistemic_boundary.py` AST denetimi). |
| **Envariance (Doluluk-Varyans Değişmezliği)** | Zurek'in, sistem-çevre dolanık durumunun yerel üniter dönüşümler altında değişmez kalmasından yararlanarak Born ağırlıklarını türettiği simetri ilkesi. |
| **Deutsch–Wallace Teoremi** | Çoklu dünyalarda rasyonel karar kuramı aksiyomlarının (değiş-tokuş simetrisi + artzamanlı tutarlılık) zorunlu olarak Born kuralına yol açtığını gösteren teorem. |
| **Kuantum Darwinizmi & Pointer Bazı** | Çevrenin, sistemin yalnızca belirli kararlı (*pointer*) durumlarını çoğaltarak klasik nesnelliği ortaya çıkarması. |
| **Frauchiger–Renner & Kripke Modeli** | Gözlemci-içinde-gözlemci senaryolarında Üniterlik (`Q`), Tekil Sonuç (`S`), Tutarlılık (`C`) ve Hafıza (`M`) aksiyomlarının aynı anda sağlanamayacağını gösteren kipli mantık çerçevesi. |
| **SIC-POVM & *Urgleichung*** | QBism'de tekil-olmayan bilgi-tam ölçümler (*Symmetric Informationally Complete POVM*) ve bunların olasılık tutarlılık denklemi; ihlali **Dutch-Book** (garanti zarar) açığına yol açar. |
| **Englert Tamamlayıcılığı** ($`V^2 + D^2 = 1`$) | Çift yarıkta girişim görünürlüğü (`V`, *visibility*) ile hangi-yol ayırt edilebilirliğinin (`D`, *distinguishability*) toplam karesel sınırı. |
| **Bell / CHSH ve Tsirelson Sınırı** | Klasik yerel gerçekçi kuramların $`S \le 2.0`$ sınırına karşılık kuantum mekaniğinin ulaştığı $`S = 2\sqrt{2} \approx 2.8284`$ maksimum korelasyon sınırı. |
| **GRW Spontan Çöküşü** | Dalga fonksiyonunun parçacık sayısı (`N`) ve $`\lambda`$ hızıyla kendiliğinden yerelleştiğini varsayan doğrusal olmayan çöküş modeli ($`N_c = 13.86`$, $`N_{\mathrm{Bell}} = 6.93`$). |
| **Sembolik Regresyon & Karşı-Olgusal Motor** | Eğitilmiş ajan politikalarından kapalı-form matematiksel denklemler çıkaran (`symbolic_regression.py`) ve `do(...)` müdahaleleriyle nedensel yargı üreten (`counterfactual.py`) açıklanabilirlik katmanı. |

---

## Faz 6 – Faz 8 Genişletilmiş Deneyler (Stres Testleri, Bayesçi/Occam & Gerçek Deney Sınırları)

### Faz 6: Everett Born Kuralı Saldırı Testleri (3/4 Geçti)
- **İrrasyonel Envariance Yakınsaması:** $`O(1/M)`$ hızında yakınsar (log-log eğim `-0.96`, $`M=64`$ maks. hata `0.0071`).
- **Fayda Değişmezliği ve Açığa Çıkan Bağımlılık:** Kelly log-fayda (`MSE = 0.00010`) ve CRRA (`MSE = 0.00018`) Born kuralını kurtarırken, toplamsal olmayan `maximin_worst_case` tam $`M=16`$ Envariance açıkken bile `1/2` tuzağına çöker (`MSE_half = 0.00224`).
- **Kısmi Dekoherans & Qutrit** ($`d=3`$, Gleason Rejimi): Pürüzsüz kararlılık ($`\epsilon = 0.1`$ arbitraj `0.0299`); naif `1/3` başarısız olurken (`0.04297`), Zurek Envariance ve Deutsch–Wallace `0.00000` MSE değerine ulaşır.

### Faz 7: 7-Yorum Bell Matrisi ve Bayesçi / Occam Model Seçimi
- **Tam Bell Aksiyom Matrisi (`L, S, R, I`):** **RQM** (`R` ihlali, gözlemciler arası olgu yapıştırmayı yasaklar) ve **Süperdeterminizm** (`I` ihlali, Tsirelson $`S = 2.8284`$ için $`M = 0.4142`$ / `0.77` bit ince ayar gerektirir) eklendi.
- **Epistemik Önsel Duyarlılığı:** `balanced_scientific` ($`w_f = 0.20`$) profilinde **Everett** (`0.8200`) öndeyken, `strict_falsifiability_popper` ($`w_f = 0.55`$) profilinde **GRW** (`0.8995`) öne geçer. Analitik geçiş eşiği $`w_f^* = 0.2342`$ olarak bulundu.

### Faz 8: Leggett–Garg Zamansal Makrogerçekçilik ($`K_3`$) ve Gerçek GRW Deney Sınırları
- **Leggett–Garg** ($`K_3`$): `complex128` üzerindeki türevlenebilir Adam ajanı $`\tau = \pi/3`$ noktasında Lüders sınırı $`K_3^* = 1.5000`$ değerini keşfeder (klasik sınır $`\le 1.0`$). GRW zamansal çöküşü $`N_{\mathrm{LG}} = 5.96`$ (ayrık `N = 6`) eşiğinde `1.0` altına düşer.
- **Gerçek GRW/CSL Dışlama Haritası:** Majorana X-ray, Vinante Cantilever, LISA Pathfinder ve Fein madde-dalgası sınırlarına göre **Adler 2007** `ELENDİ`, **GRW 1986** `YAŞIYOR` (parametre uzayının `44.85%` bölümü hayatta). Bu güncelleme Bayesçi geçiş eşiğini `0.2342` değerinden `0.2615` düzeyine kaydırır.

---

## Hızlı Başlangıç (Tekrarlanabilir Çalıştırma)

```bash
# 1. Tüm birim ve fiziksel derinlik testlerini çalıştır (38/38)
pytest -v

# 2. Faz 0-8 deneylerini, çoklu-tohum istatistiklerini ve summary_report.md çıktısını üret
python run_all.py

# 3. İnteraktif laboratuvar sunucusunu başlat (http://127.0.0.1:8765)
python lab_server.py

# 4. 3B Three.js videosunu ve anahtar kareleri yeniden oluştur (opsiyonel ses için audio_synth.py)
python video_3d/audio_synth.py
python video_3d/render_video.py
```

- **Çevrimdışı Laboratuvar:** Sunucu başlatmadan [`lab_ui/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) dosyasını doğrudan tarayıcıda açabilirsiniz (`lab_ui/data/results_bundle.js` üzerinden çalışır).
- **Sunum Slaytları:** Türkçe slaytlar için [`slides/index_tr.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) (veya İngilizce için [`slides/index.html`](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/)) dosyasını tarayıcıda açarak tüm fazların özet sunumunu inceleyebilirsiniz.

---

## Modül Ağacı

```text
quantum-agent-interpretations/
├── core/
│   ├── quantum_kernel.py        # PyTorch complex128 üniter/Kraus tensör çekirdeği
│   └── epistemic_boundary.py    # Sızıntısız gözlem filtresi & AST sıfır-döngüsellik denetçisi
├── backends/
│   ├── base.py                  # Ortak yorum arayüzü
│   ├── everett.py               # Çoklu Dünyalar (M=16 envariance mikro-dallanma)
│   ├── copenhagen.py            # Heisenberg kesimi & projektif çöküş
│   ├── bohm.py                  # Pilot-dalga hız alanı & 24 kesişmeyen yörünge
│   ├── grw.py                   # Spontan çöküş (N_c=13.86, N_Bell=6.93)
│   └── qbism.py                 # SIC-POVM aktif çıkarım & Urgleichung / Dutch-Book
├── experiments/
│   ├── phase1_born_betting.py   # Faz 1: Born kuralı keşfi & Deutsch-Wallace ablasyonları
│   ├── phase2_pointer_darwinism.py # Faz 2: Kuantum Darwinizmi & pointer ekseni
│   ├── phase3_wigners_friend.py # Faz 3: Wigner'in Arkadaşı & Frauchiger-Renner
│   ├── phase4_double_slit_eraser.py # Faz 4: Çift yarık, silgi & Bohm yörüngeleri
│   ├── phase5_bell_chsh.py      # Faz 5: Bell/CHSH, Tsirelson & GRW çöküşü
│   └── stats_benchmark.py       # 5-tohum istatistiksel kıyaslama & Welch t-testi
├── explain/
│   ├── symbolic_regression.py   # Politikalardan kapalı-form formül keşfi
│   ├── spectral_alignment.py    # Pointer baz hizalama & fidelity analizi
│   ├── epistemic_logic.py       # Kripke (Q/S/C/M) & Bell (L/S/R/I) doğrulayıcıları
│   └── counterfactual.py        # Karşı-olgusal nedensellik (do-intervention) motoru
├── docs/                        # Çok dilli README ve sadeleştirilmiş rehberler
├── lab_ui/                      # İnteraktif HTML5/Canvas/SVG laboratuvarı & JSON/JS veri paketi
├── slides/                      # Etkileşimli sunum slaytları (index.html, index_tr.html)
├── video_3d/                    # Three.js + Playwright 3B video & anahtar kare üreticisi
├── reports/
│   └── summary_report.md        # Otomatik üretilen bilimsel özet raporu
├── tests/                       # Faz 0-5 ve fiziksel derinlik test paketi (23/23 pytest)
├── lab_server.py                # Sıfır-bağımlılıklı canlı deney HTTP sunucusu
├── run_all.py                   # Ana deney ve raporlama orkestratörü
├── pyproject.toml               # Proje bağımlılıkları ve pytest yapılandırması
├── README.md                    # İngilizce ana dokümantasyon
├── README_SIMPLE.md             # İngilizce sadeleştirilmiş genel okur özeti
└── .gitignore                   # Önbellekler ve yeniden üretilebilir ambient_score.wav hariç
```
