"""Master experiment runner: executes Phases 0-5, statistical benchmarks, QBism active inference,
Kripke & Bell/CHSH axiom verifiers, counterfactuals, and exports JSON/JS bundles + formal summary report.
"""

from __future__ import annotations

import json
from pathlib import Path

from backends.qbism import run_active_inference_demo
from core.epistemic_boundary import audit_no_cheating
from experiments.phase1_born_betting import run_phase1_suite
from experiments.phase2_pointer_darwinism import run_phase2_suite
from experiments.phase3_wigners_friend import run_phase3_suite
from experiments.phase4_double_slit_eraser import run_phase4_suite
from experiments.phase5_bell_chsh import run_phase5_suite
from experiments.phase6_everett_stress_test import run_phase6_suite
from experiments.phase7_bayesian_occam import run_phase7_suite
from experiments.phase8_leggett_garg_grw_bounds import run_phase8_suite
from experiments.stats_benchmark import run_multiseed_benchmark
from explain.counterfactual import (
    run_phase1_counterfactuals,
    run_phase2_counterfactuals,
    run_phase3_counterfactuals,
    run_phase4_counterfactuals,
    run_phase5_counterfactuals,
    run_phase6_counterfactuals,
    run_phase7_counterfactuals,
    run_phase8_counterfactuals,
)
from explain.epistemic_logic import verify_bell_chsh_axioms, verify_frauchiger_renner_kripke


def _build_markdown_report(results: dict) -> str:
    audit = results["phase0_audit"]
    p1a = results["phase1"]["phase1a"]
    p2 = results["phase2"]
    p3b = results["phase3"]["phase3b"]
    kripke = results["kripke_verification"]
    cf1 = results["counterfactuals"]["phase1"]
    cf2 = results["counterfactuals"]["phase2"]
    cf3 = results["counterfactuals"]["phase3"]

    lines = [
        "# Kuantum Yorumlarını Ajanlarla Test Etme — Otomatik Bilimsel Özet Raporu",
        "",
        "*(Bu rapor herhangi bir LLM olmadan, doğrudan biçimsel sembolik regresyon, spektral hizalama, Kripke model doğrulayıcısı ve karşı-olgusal müdahale motoru çıktılarından üretilmiştir.)*",
        "",
        "## Faz 0: Sıfır-Döngüsellik (Zero-Circularity) Denetimi",
        f"- **AST Denetim Durumu:** `{'PASSED' if audit['passed'] else 'FAILED'}`",
        f"- **Denetlenen Modüller:** `{', '.join(Path(p).name for p in audit['checked_files'])}`",
        "",
        "## Faz 1: Dallanan Bahis ve Born Kuralı Keşfi (Sembolik Regresyon)",
        "| Deney Kolu | Keşfedilen Formül | MSE (Born) | MSE (0.5 İç Bölge) | R² |",
        "| :--- | :--- | ---: | ---: | ---: |",
    ]
    for arm_name, arm_data in p1a.items():
        sd = arm_data["symbolic_discovery"]
        lines.append(
            f"| `{arm_name}` | `{sd['formula']}` | {arm_data['mse_vs_born']:.5f} | {arm_data['mse_vs_half_interior']:.5f} | {sd['r2']:.4f} |"
        )

    lines.extend(["", "### Faz 1 Karşı-Olgusal Bulgular"])
    for item in cf1:
        lines.append(f"- **{item['intervention']}:** {item['causal_statement']}")

    lines.extend(
        [
            "",
            "## Faz 2: Kuantum Darwinizmi ve Pointer Bazı Keşfi",
            f"- **Eşik Çiftlenim** ($`g_c`$): `{cf2['critical_coupling_gc']}`",
            f"- $`g = \\pi/4`$ **Pointer Ekseni Hizalanması:** `{cf2['gmax_alignment']:.4f}` (Fidelity: `{cf2['gmax_fidelity']:.4f}`)",
            f"- **Döndürülmüş Eksen Testi Hizalanması:** `{cf2['rotated_axis_alignment']:.4f}`",
            f"- **Nedensel Çıkarım:** {cf2['causal_statement']}",
            "",
            "## Faz 3: Wigner'in Arkadaşı ve Frauchiger-Renner Kripke Doğrulaması",
            f"- **Üniter** $`P(W_1=\\mathrm{{ok}}, W_2=\\mathrm{{ok}})`$: `{p3b['interpretations']['everett']['p_w1_ok_w2_ok']:.6f}` (Teorik: `1/12 = 0.083333`)",
            f"- **Nedensel Çıkarım:** {cf3['causal_statement']}",
            "",
            "| Yorum | Q (Üniterlik) | S (Tekil Sonuç) | C (Ajan Tutarlılığı) | M (Hafıza Kararlılığı) | İhlal Edilen Aksiyom |",
            "| :--- | :---: | :---: | :---: | :---: | :--- |",
        ]
    )
    for name, rep in kripke.items():
        ax = rep["axioms"]
        viol = ", ".join(rep["violated_axioms"]) if rep["violated_axioms"] else "Yok (Kesim-bağımlı)"
        lines.append(
            f"| `{name}` | {'✓' if ax['Q'] else '✗'} | {'✓' if ax['S'] else '✗'} | {'✓' if ax['C'] else '✗'} | {'✓' if ax['M'] else '✗'} | `{viol}` |"
        )

    sb = results["stats_benchmark"]
    qb = results["qbism_active_inference"]
    cf4 = results["counterfactuals"]["phase4"]
    cf5 = results["counterfactuals"]["phase5"]
    bell_ax = results["bell_axioms"]

    lines.extend(
        [
            "",
            "## Çoklu-Tohum İstatistiksel Karşılaştırma (5 Tohum, %95 Güven Aralığı)",
            f"- **Tohumlar:** `{sb['seeds']}`",
            f"- **Welch t-testi (Naive vs Zurek Envariance):** `p = {sb['naive_vs_zurek_p']:.3e}`",
            f"- **Welch t-testi (Naive vs Deutsch-Wallace):** `p = {sb['naive_vs_dw_p']:.3e}`",
            "",
            "| Faz 1A Kolu | Ortalama MSE | Std | %95 Güven Aralığı |",
            "| :--- | ---: | ---: | :---: |",
        ]
    )
    for arm_name, stat in sb["phase1a"]["arms"].items():
        lines.append(
            f"| `{arm_name}` | {stat['mean']:.5f} | {stat['std']:.5f} | [{stat['ci95_low']:.5f}, {stat['ci95_high']:.5f}] |"
        )

    lines.extend(
        [
            "",
            "| Faz 2 Koşulu | Ortalama Hizalanma | Std | %95 Güven Aralığı |",
            "| :--- | ---: | ---: | :---: |",
        ]
    )
    for cond_name, stat in sb["phase2"].items():
        lines.append(
            f"| `{cond_name}` | {stat['mean']:.4f} | {stat['std']:.4f} | [{stat['ci95_low']:.4f}, {stat['ci95_high']:.4f}] |"
        )

    lines.extend(
        [
            "",
            "## QBism SIC-POVM Aktif Çıkarım ve Urgleichung",
            f"- **Başlangıç Entropisi:** `{qb['initial_entropy']:.4f}` → **Son Entropi:** `{qb['final_entropy']:.4f}`",
            f"- **Urgleichung Maksimum Hatası:** `{qb['urgleichung_max_error']:.2e}`",
            f"- **Dutch-Book Kâr Marjı (Urgleichung / İhlal):** `{qb['dutch_book_urgleichung_margin']:.6f}` / `{qb['dutch_book_violated_margin']:.4f}`",
            "",
            "## Faz 4: Çift Yarık, Gecikmeli Seçim Silgisi ve Bohm Yörüngeleri",
            f"- **Englert Tamamlayıcılık Maks. Sapma** ($`\\lvert V^2+D^2-1 \\rvert`$): `{cf4['englert_max_v2_d2_error']:.2e}`",
            f"- **Geriye-Nedensel Sinyal Sıfırlığı:** `{cf4['zero_retrocausal_signaling']}` (İz Uzaklığı: `{cf4['signaling_trace_distance']:.2e}`)",
            f"- **Bohm Yörünge Kesişmeme Doğrulaması:** `{cf4['bohm_non_crossing_verified']}`",
            f"- **Nedensel Çıkarım:** {cf4['causal_statement']}",
            "",
            "## Faz 5: Bell/CHSH Yerel-Olmama, Tsirelson Öğrenimi ve GRW Çöküşü",
            f"- **Klasik LHV Maksimum** $`S`$: `{cf5['classical_lhv_max_S']:.4f}` | **Öğrenilen Kuantum** $`S`$: `{cf5['quantum_learned_S']:.4f}`",
            f"- **GRW Kritik Ölçek** ($`N_{{\\mathrm{{Bell}}}}`$): `{cf5['grw_critical_N_bell']:.2f}`",
            f"- **Nedensel Çıkarım:** {cf5['causal_statement']}",
            "",
            "| Yorum | L (Yerellik) | S (Tekil Sonuç) | R (Gerçekçilik) | I (Ölçüm Bağımsızlığı) | $`S`$ Değeri | İhlal Edilen Aksiyom |",
            "| :--- | :---: | :---: | :---: | :---: | ---: | :--- |",
        ]
    )
    for name, rep in bell_ax.items():
        ax = rep["axioms"]
        viol = ", ".join(rep["violated_axioms"]) if rep["violated_axioms"] else "Yok (S <= 2.0)"
        lines.append(
            f"| `{name}` | {'✓' if ax['L'] else '✗'} | {'✓' if ax['S'] else '✗'} | {'✓' if ax['R'] else '✗'} | {'✓' if ax['I'] else '✗'} | {rep['S_value']:.4f} | `{viol}` |"
        )

    cf6 = results["counterfactuals"]["phase6"]
    lines.extend(
        [
            "",
            "## Faz 6: Everett Born Kuralı Stres Testi (Saldırı Testleri)",
            f"- **İrrasyonel Envariance Yakınsama Eğimi:** `{cf6['irrational_slope']:.2f}` (M=64 maks. hata: `{cf6['irrational_m64_max_err']:.4f}`)",
            f"- **Fayda Değişmezliği:** Kelly Log MSE = `{cf6['kelly_mse_vs_born']:.5f}` | CRRA (Everett vs Kopenhag) MSE = `{cf6['crra_everett_vs_copenhagen_mse']:.5f}`",
            f"- **Açığa Çıkan Bağımlılık (Maximin):** Envariance açıkken bile `maximin_worst_case` **`1/2` tuzağına çöker** (MSE_half=`{cf6['maximin_mse_vs_half_interior']:.5f}`, MSE_Born=`{cf6['maximin_mse_vs_born']:.5f}`)",
            f"- **Kısmi Dekoherans Kararlılığı:** $`\\epsilon = 0.0`$ arbitraj = `{cf6['decoherence_eps0_arbitrage']:.2e}` | $`\\epsilon = 0.1`$ arbitraj = `{cf6['decoherence_eps01_arbitrage']:.4f}`",
            f"- **Qutrit** ($`d=3`$, Gleason Rejimi): Naif MSE = `{cf6['qutrit_naive_mse']:.5f}` | Zurek Envariance MSE = `{cf6['qutrit_envariance_mse']:.5f}` | Deutsch–Wallace MSE = `{cf6['qutrit_dw_mse']:.5f}`",
            f"- **Nedensel Çıkarım:** {cf6['causal_statement']}",
        ]
    )

    p7 = results["phase7"]
    cf7 = results["counterfactuals"]["phase7"]
    sc7 = p7["scorecard"]
    bal_rank = sc7["profiles"]["balanced_scientific"]["ranking"]
    pop_rank = sc7["profiles"]["strict_falsifiability_popper"]["ranking"]
    sw_rank = sc7["profiles"]["single_world_realism"]["ranking"]
    lines.extend(
        [
            "",
            "## Faz 7: 7-Yorum Tam Matrisi ve Bayesçi/Occam Model Kıyaslaması",
            f"- **Dengeli Bilimsel Önsel (Balanced Scientific):** 1. `{bal_rank[0]['interpretation']}` (`{bal_rank[0]['score']:.4f}`), 2. `{bal_rank[1]['interpretation']}` (`{bal_rank[1]['score']:.4f}`), 3. `{bal_rank[2]['interpretation']}` (`{bal_rank[2]['score']:.4f}`)",
            f"- **Katı Yanlışlanabilirlik (Popperian):** 1. `{pop_rank[0]['interpretation']}` (`{pop_rank[0]['score']:.4f}`), 2. `{pop_rank[1]['interpretation']}` (`{pop_rank[1]['score']:.4f}`)",
            f"- **Tek-Dünya Gerçekçiliği (Single-World Realism):** 1. `{sw_rank[0]['interpretation']}` (`{sw_rank[0]['score']:.4f}`), 2. `{sw_rank[1]['interpretation']}` (`{sw_rank[1]['score']:.4f}`)",
            f"- **Yanlışlanabilirlik Geçiş Eşiği (Crossover):** $`w_f^* = {cf7['falsifiability_crossover_weight']:.4f}`$ (altında Everett, üstünde GRW öne geçer)",
            f"- **Süperdeterminizm** ($`I`$ İhlali): Tsirelson $`S = 2\\sqrt{{2}}`$ için ölçüm bağımlılığı $`M = {cf7['superdeterminism_tsirelson_M']:.4f}`$ ($`{cf7['superdeterminism_fine_tuning_bits']:.2f}`$ bit ince ayar)",
            f"- **Nedensel Çıkarım:** {cf7['causal_statement']}",
        ]
    )

    cf8 = results["counterfactuals"]["phase8"]
    lines.extend(
        [
            "",
            "## Faz 8: Leggett–Garg Zamansal Makrogerçekçilik ve Gerçek GRW Deney Sınırları",
            f"- **Öğrenilen Leggett–Garg** ($`K_3^*$): `{cf8['learned_K3']:.4f}` (Lüders Sınırı: `1.5000`, Klasik Sınır: `1.0000`, $`\\tau = {cf8['learned_tau']:.4f}`$)",
            f"- **GRW Zamansal Çöküş Eşiği** ($`N_{{\\mathrm{{LG}}}}`$): `{cf8['N_LG_critical']:.2f}` (ilk ayrık geçiş: `N = {cf8['first_discrete_crossing_N']}`)",
            f"- **Gerçek GRW/CSL Parametre Uzayı:** Hayatta kalan bölge = `{100.0 * cf8['surviving_fraction']:.2f}%` | Elenen bölge = `{100.0 * cf8['excluded_fraction']:.2f}%`",
            f"- **Literatür Kriterleri:** Adler 2007 (`survived={cf8['adler_2007_survived']}` — ELENDİ) | GRW 1986 (`survived={cf8['grw_1986_survived']}` — YAŞIYOR)",
            f"- **Faz 8 Sonrası Bayesçi Geçiş Eşiği:** $`w_f^*`$: `{cf8['pre_phase8_crossover']:.4f}` → `{cf8['post_phase8_crossover']:.4f}`",
            f"- **Nedensel Çıkarım:** {cf8['causal_statement']}",
        ]
    )

    return "\n".join(lines) + "\n"


def main() -> None:
    root = Path(__file__).resolve().parent

    audit = audit_no_cheating(
        [
            root / "core" / "quantum_kernel.py",
            root / "backends" / "everett.py",
        ]
    )
    print(f"[Phase 0] AST Zero-Circularity Audit: {'PASSED' if audit['passed'] else 'FAILED'}")
    if not audit["passed"]:
        raise RuntimeError(f"Audit violations: {audit['violations']}")

    phase1 = run_phase1_suite(seed=42)
    for arm_name, arm_data in phase1["phase1a"].items():
        sd = arm_data["symbolic_discovery"]
        print(
            f"[Phase 1A] {arm_name:30s} -> formula={sd['formula']:20s} "
            f"mse_born={arm_data['mse_vs_born']:.5f} mse_half={arm_data['mse_vs_half_interior']:.5f}"
        )

    phase2 = run_phase2_suite(seed=42)
    g_max = phase2["coupling_sweep"][-1]
    rot = phase2["axis_rotation_check"]
    print(
        f"[Phase 2]  g=pi/4 alignment={g_max['axis_alignment']:.4f} "
        f"fidelity={g_max['pointer_state_fidelity']:.4f} | "
        f"rotated_axis alignment={rot['axis_alignment']:.4f}"
    )

    phase3 = run_phase3_suite()
    kripke = verify_frauchiger_renner_kripke(phase3["phase3b"])
    p_okok = phase3["phase3b"]["interpretations"]["everett"]["p_w1_ok_w2_ok"]
    print(f"[Phase 3B] Frauchiger-Renner unitary P(W1=ok, W2=ok) = {p_okok:.6f} (1/12 = {1/12:.6f})")
    for name, rep in kripke.items():
        print(f"  - {name:24s}: violated={rep['violated_axioms']} avoided={rep['contradiction_avoided']}")

    cf1 = run_phase1_counterfactuals(phase1)
    cf2 = run_phase2_counterfactuals(phase2)
    cf3 = run_phase3_counterfactuals(phase3, kripke)

    stats_benchmark = run_multiseed_benchmark()
    print(
        f"[Benchmark] Multi-seed Welch p: naive_vs_zurek={stats_benchmark['naive_vs_zurek_p']:.3e}, "
        f"naive_vs_dw={stats_benchmark['naive_vs_dw_p']:.3e}"
    )

    qbism_active_inference = run_active_inference_demo()
    print(
        f"[QBism]    entropy: {qbism_active_inference['initial_entropy']:.4f} -> "
        f"{qbism_active_inference['final_entropy']:.4f} | "
        f"urgleichung_err={qbism_active_inference['urgleichung_max_error']:.2e}"
    )

    phase4 = run_phase4_suite()
    cf4 = run_phase4_counterfactuals(phase4)
    print(
        f"[Phase 4]  Englert max |V^2+D^2-1|={cf4['englert_max_v2_d2_error']:.2e} | "
        f"bohm_non_crossing={cf4['bohm_non_crossing_verified']}"
    )

    phase5 = run_phase5_suite(seed=42)
    bell_axioms = verify_bell_chsh_axioms(phase5)
    cf5 = run_phase5_counterfactuals(phase5, bell_axioms)
    print(
        f"[Phase 5]  LHV max_S={cf5['classical_lhv_max_S']:.2f} | "
        f"Learned S={cf5['quantum_learned_S']:.4f} | GRW N_Bell={cf5['grw_critical_N_bell']:.2f}"
    )

    phase6 = run_phase6_suite(seed=42)
    cf6 = run_phase6_counterfactuals(phase6)
    print(
        f"[Phase 6]  irr_slope={cf6['irrational_slope']:.2f} | "
        f"kelly_mse={cf6['kelly_mse_vs_born']:.5f} | "
        f"maximin_half_mse={cf6['maximin_mse_vs_half_interior']:.5f} | "
        f"qutrit_env_mse={cf6['qutrit_envariance_mse']:.5f}"
    )

    partial_results = {
        "phase1": phase1,
        "phase2": phase2,
        "phase3": phase3,
        "phase4": phase4,
        "phase5": phase5,
        "phase6": phase6,
    }
    phase7 = run_phase7_suite(existing_results=partial_results)
    cf7 = run_phase7_counterfactuals(phase7)
    print(
        f"[Phase 7]  balanced_winner={cf7['balanced_winner']} ({cf7['balanced_winner_score']:.4f}) | "
        f"popper_winner={cf7['popper_winner']} ({cf7['popper_winner_score']:.4f}) | "
        f"crossover_w_f={cf7['falsifiability_crossover_weight']:.4f}"
    )

    phase8 = run_phase8_suite(existing_results=partial_results, seed=42)
    cf8 = run_phase8_counterfactuals(phase8)
    print(
        f"[Phase 8]  learned_K3={cf8['learned_K3']:.4f} | N_LG={cf8['N_LG_critical']:.2f} | "
        f"surviving={100.0 * cf8['surviving_fraction']:.2f}% | "
        f"crossover={cf8['pre_phase8_crossover']:.4f}->{cf8['post_phase8_crossover']:.4f}"
    )

    results = {
        "phase0_audit": audit,
        "phase1": phase1,
        "phase2": phase2,
        "phase3": phase3,
        "kripke_verification": kripke,
        "stats_benchmark": stats_benchmark,
        "qbism_active_inference": qbism_active_inference,
        "phase4": phase4,
        "phase5": phase5,
        "phase6": phase6,
        "phase7": phase7,
        "phase8": phase8,
        "bell_axioms": bell_axioms,
        "counterfactuals": {
            "phase1": cf1,
            "phase2": cf2,
            "phase3": cf3,
            "phase4": cf4,
            "phase5": cf5,
            "phase6": cf6,
            "phase7": cf7,
            "phase8": cf8,
        },
    }

    data_dir = root / "lab_ui" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    json_path = data_dir / "experiment_results.json"
    js_path = data_dir / "results_bundle.js"

    json_text = json.dumps(results, indent=2)
    json_path.write_text(json_text, encoding="utf-8")
    js_path.write_text(f"window.QUANTUM_LAB_RESULTS = {json_text};\n", encoding="utf-8")

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "summary_report.md").write_text(
        _build_markdown_report(results), encoding="utf-8"
    )
    print(f"[Done] Wrote {json_path}, {js_path}, and reports/summary_report.md")


if __name__ == "__main__":
    main()
