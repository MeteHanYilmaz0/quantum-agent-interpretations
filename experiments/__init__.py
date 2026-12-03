from experiments.phase1_born_betting import (
    run_phase1_suite,
    run_phase1a_arm,
    run_phase1b_blind_memory,
)
from experiments.phase2_pointer_darwinism import run_phase2_experiment, run_phase2_suite
from experiments.phase3_wigners_friend import (
    run_phase3_suite,
    run_phase3a_single_lab,
    run_phase3b_frauchiger_renner,
)
from experiments.phase4_double_slit_eraser import run_phase4_custom, run_phase4_suite
from experiments.phase5_bell_chsh import run_phase5_custom, run_phase5_suite
from experiments.phase6_everett_stress_test import run_phase6_custom, run_phase6_suite
from experiments.phase7_bayesian_occam import run_phase7_custom, run_phase7_suite
from experiments.phase8_leggett_garg_grw_bounds import run_phase8_custom, run_phase8_suite
from experiments.stats_benchmark import run_multiseed_benchmark

__all__ = [
    "run_multiseed_benchmark",
    "run_phase1_suite",
    "run_phase1a_arm",
    "run_phase1b_blind_memory",
    "run_phase2_experiment",
    "run_phase2_suite",
    "run_phase3_suite",
    "run_phase3a_single_lab",
    "run_phase3b_frauchiger_renner",
    "run_phase4_custom",
    "run_phase4_suite",
    "run_phase5_custom",
    "run_phase5_suite",
    "run_phase6_custom",
    "run_phase6_suite",
    "run_phase7_custom",
    "run_phase7_suite",
    "run_phase8_custom",
    "run_phase8_suite",
]
