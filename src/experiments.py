"""Run all Monte Carlo simulation experiments and export reproducible statistics.

Experiments:
  1. Four-regime ablation study (M0, M1, M2, M3) with 40 replicates per regime.
  2. 2D parameter phase sweep over (alpha, beta) on a 7x7 grid (15 replicates/cell).
  3. Algorithmic de-escalation / hysteresis shock experiment (M1 vs M3, 40 replicates).
  4. Topological & scale robustness check (Watts-Strogatz, SBM, Erdos-Renyi; N=200 & 500).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from scipy import stats

from .model import ModelParams, TribalSymbiosisABM

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"


def _cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = len(a), len(b)
    pooled_var = ((na - 1) * np.var(a, ddof=1) + (nb - 1) * np.var(b, ddof=1)) / (
        na + nb - 2
    )
    if pooled_var <= 1e-12:
        return 0.0
    return float((np.mean(a) - np.mean(b)) / np.sqrt(pooled_var))


def run_ablation_experiment(n_replicates: int = 40) -> Dict[str, object]:
    """Experiment 1: Compare M0 (Baseline), M1 (Symbiosis), M2 (Rationalization), M3 (Full)."""
    regimes = {
        "M0_Baseline": dict(alpha=0.0, gamma=0.0, lam=0.0, r_init=0.0),
        "M1_Symbiosis": dict(alpha=0.85, gamma=0.0, lam=0.0, r_init=0.0),
        "M2_Rationalization": dict(alpha=0.0, gamma=0.12, lam=0.55, r_init=0.10),
        "M3_Full": dict(alpha=0.85, gamma=0.12, lam=0.55, r_init=0.10),
    }

    rows: List[Dict[str, object]] = []
    traj_records: List[Dict[str, object]] = []

    for regime_name, overrides in regimes.items():
        for rep in range(n_replicates):
            params = ModelParams(
                n_agents=200,
                n_steps=300,
                beta=0.30,
                seed=1000 + rep,
                **overrides,
            )
            res = TribalSymbiosisABM(params).run(record_every=5)
            row = {"regime": regime_name, "replicate": rep, **res.final_metrics}
            rows.append(row)

            for idx, step in enumerate(res.history["step"]):
                traj_records.append(
                    {
                        "regime": regime_name,
                        "replicate": rep,
                        "step": int(step),
                        "polarization": float(res.history["polarization"][idx]),
                        "tribe_cohesion": float(res.history["tribe_cohesion"][idx]),
                        "mean_rationalization": float(
                            res.history["mean_rationalization"][idx]
                        ),
                        "moderate_share": float(res.history["moderate_share"][idx]),
                    }
                )

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "exp1_ablation_final.csv", index=False)

    df_traj = pd.DataFrame(traj_records)
    df_traj_summary = (
        df_traj.groupby(["regime", "step"])
        .agg(
            polarization_mean=("polarization", "mean"),
            polarization_sd=("polarization", "std"),
            cohesion_mean=("tribe_cohesion", "mean"),
            cohesion_sd=("tribe_cohesion", "std"),
            rationalization_mean=("mean_rationalization", "mean"),
            moderate_mean=("moderate_share", "mean"),
        )
        .reset_index()
    )
    df_traj_summary.to_csv(RESULTS_DIR / "exp1_ablation_trajectories.csv", index=False)

    # Summary statistics & pairwise comparisons vs M0 and M1
    summary: Dict[str, object] = {}
    metrics_to_report = [
        "polarization",
        "bimodality",
        "tribe_cohesion",
        "inter_tribe_gap",
        "extremity",
        "mean_rationalization",
        "moderate_share",
    ]
    for regime_name in regimes:
        sub = df[df["regime"] == regime_name]
        summary[regime_name] = {
            m: {
                "mean": round(float(sub[m].mean()), 4),
                "sd": round(float(sub[m].std(ddof=1)), 4),
                "ci95": round(float(1.96 * sub[m].std(ddof=1) / np.sqrt(len(sub))), 4),
            }
            for m in metrics_to_report
        }

    comparisons = {}
    for target, ref in [
        ("M3_Full", "M0_Baseline"),
        ("M3_Full", "M1_Symbiosis"),
        ("M1_Symbiosis", "M0_Baseline"),
        ("M2_Rationalization", "M0_Baseline"),
    ]:
        a_pol = df[df["regime"] == target]["polarization"].to_numpy()
        b_pol = df[df["regime"] == ref]["polarization"].to_numpy()
        u_pol, p_pol = stats.mannwhitneyu(a_pol, b_pol, alternative="two-sided")

        a_coh = df[df["regime"] == target]["tribe_cohesion"].to_numpy()
        b_coh = df[df["regime"] == ref]["tribe_cohesion"].to_numpy()
        u_coh, p_coh = stats.mannwhitneyu(a_coh, b_coh, alternative="two-sided")

        comparisons[f"{target}_vs_{ref}"] = {
            "polarization_d": round(_cohens_d(a_pol, b_pol), 3),
            "polarization_p": float(p_pol),
            "polarization_u": float(u_pol),
            "cohesion_d": round(_cohens_d(a_coh, b_coh), 3),
            "cohesion_p": float(p_coh),
            "cohesion_u": float(u_coh),
        }

    return {"regimes": summary, "comparisons": comparisons, "n_replicates": n_replicates}


def run_phase_sweep_experiment(n_replicates: int = 15) -> Dict[str, object]:
    """Experiment 2: 2D phase diagram over (alpha, beta) in the Full model."""
    alphas = np.round(np.linspace(0.0, 1.5, 7), 2)
    betas = np.round(np.linspace(0.0, 0.6, 7), 2)

    rows: List[Dict[str, object]] = []
    for alpha in alphas:
        for beta in betas:
            for rep in range(n_replicates):
                params = ModelParams(
                    n_agents=200,
                    n_steps=300,
                    alpha=float(alpha),
                    beta=float(beta),
                    gamma=0.12,
                    lam=0.55,
                    seed=2000 + rep,
                )
                res = TribalSymbiosisABM(params).run(record_every=300)
                rows.append(
                    {
                        "alpha": float(alpha),
                        "beta": float(beta),
                        "replicate": rep,
                        **res.final_metrics,
                    }
                )

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "exp2_phase_sweep.csv", index=False)

    grid_summary = (
        df.groupby(["alpha", "beta"])
        .agg(
            polarization_mean=("polarization", "mean"),
            cohesion_mean=("tribe_cohesion", "mean"),
            bimodality_mean=("bimodality", "mean"),
            moderate_mean=("moderate_share", "mean"),
        )
        .reset_index()
    )
    grid_summary.to_csv(RESULTS_DIR / "exp2_phase_summary.csv", index=False)

    low_corner = grid_summary[(grid_summary["alpha"] == 0.0) & (grid_summary["beta"] == 0.0)].iloc[0]
    high_corner = grid_summary[(grid_summary["alpha"] == 1.5) & (grid_summary["beta"] == 0.6)].iloc[0]
    mid_cell = grid_summary[(grid_summary["alpha"] == 0.75) & (grid_summary["beta"] == 0.3)].iloc[0]

    return {
        "n_grid_cells": len(alphas) * len(betas),
        "n_replicates_per_cell": n_replicates,
        "total_runs": len(df),
        "low_corner": {
            "alpha": 0.0,
            "beta": 0.0,
            "polarization": round(float(low_corner["polarization_mean"]), 4),
            "cohesion": round(float(low_corner["cohesion_mean"]), 4),
        },
        "mid_cell": {
            "alpha": 0.75,
            "beta": 0.3,
            "polarization": round(float(mid_cell["polarization_mean"]), 4),
            "cohesion": round(float(mid_cell["cohesion_mean"]), 4),
        },
        "high_corner": {
            "alpha": 1.5,
            "beta": 0.6,
            "polarization": round(float(high_corner["polarization_mean"]), 4),
            "cohesion": round(float(high_corner["cohesion_mean"]), 4),
        },
    }


def run_hysteresis_experiment(n_replicates: int = 40) -> Dict[str, object]:
    """Experiment 3: Algorithmic de-escalation shock at t=250 (beta: 0.45 -> 0.0)."""
    configs = {
        "M1_Symbiosis_Only": dict(alpha=0.85, gamma=0.0, lam=0.0, r_init=0.0),
        "M3_Full_With_Rationalization": dict(alpha=0.85, gamma=0.12, lam=0.55, r_init=0.10),
    }

    traj_rows: List[Dict[str, object]] = []
    endpoint_rows: List[Dict[str, object]] = []

    for label, overrides in configs.items():
        for rep in range(n_replicates):
            params = ModelParams(
                n_agents=200,
                n_steps=500,
                beta=0.45,
                shock_step=250,
                post_shock_beta=0.0,
                noise_std=0.012,  # Slightly stronger dissent to test recovery capacity
                seed=3000 + rep,
                **overrides,
            )
            res = TribalSymbiosisABM(params).run(record_every=5)
            steps = res.history["step"]
            idx_pre = int(np.where(steps == 250)[0][0])
            idx_end = len(steps) - 1

            pol_pre = float(res.history["polarization"][idx_pre])
            pol_end = float(res.history["polarization"][idx_end])
            coh_pre = float(res.history["tribe_cohesion"][idx_pre])
            coh_end = float(res.history["tribe_cohesion"][idx_end])
            mod_pre = float(res.history["moderate_share"][idx_pre])
            mod_end = float(res.history["moderate_share"][idx_end])

            endpoint_rows.append(
                {
                    "regime": label,
                    "replicate": rep,
                    "pol_pre": pol_pre,
                    "pol_end": pol_end,
                    "pol_delta": pol_end - pol_pre,
                    "pol_retention_pct": 100.0 * (pol_end / max(pol_pre, 1e-9)),
                    "coh_pre": coh_pre,
                    "coh_end": coh_end,
                    "mod_pre": mod_pre,
                    "mod_end": mod_end,
                }
            )

            for idx, step in enumerate(steps):
                traj_rows.append(
                    {
                        "regime": label,
                        "replicate": rep,
                        "step": int(step),
                        "polarization": float(res.history["polarization"][idx]),
                        "tribe_cohesion": float(res.history["tribe_cohesion"][idx]),
                        "mean_rationalization": float(
                            res.history["mean_rationalization"][idx]
                        ),
                        "mean_threat": float(res.history["mean_threat"][idx]),
                    }
                )

    df_end = pd.DataFrame(endpoint_rows)
    df_end.to_csv(RESULTS_DIR / "exp3_hysteresis_endpoints.csv", index=False)

    df_traj = pd.DataFrame(traj_rows)
    df_traj_sum = (
        df_traj.groupby(["regime", "step"])
        .agg(
            polarization_mean=("polarization", "mean"),
            polarization_sd=("polarization", "std"),
            cohesion_mean=("tribe_cohesion", "mean"),
            rationalization_mean=("mean_rationalization", "mean"),
            threat_mean=("mean_threat", "mean"),
        )
        .reset_index()
    )
    df_traj_sum.to_csv(RESULTS_DIR / "exp3_hysteresis_trajectories.csv", index=False)

    m1 = df_end[df_end["regime"] == "M1_Symbiosis_Only"]
    m3 = df_end[df_end["regime"] == "M3_Full_With_Rationalization"]
    u_stat, p_val = stats.mannwhitneyu(
        m3["pol_retention_pct"], m1["pol_retention_pct"], alternative="two-sided"
    )

    return {
        "n_replicates": n_replicates,
        "shock_step": 250,
        "M1_Symbiosis_Only": {
            "pol_pre_mean": round(float(m1["pol_pre"].mean()), 4),
            "pol_end_mean": round(float(m1["pol_end"].mean()), 4),
            "pol_retention_pct_mean": round(float(m1["pol_retention_pct"].mean()), 2),
            "pol_retention_pct_sd": round(float(m1["pol_retention_pct"].std(ddof=1)), 2),
            "coh_end_mean": round(float(m1["coh_end"].mean()), 4),
        },
        "M3_Full_With_Rationalization": {
            "pol_pre_mean": round(float(m3["pol_pre"].mean()), 4),
            "pol_end_mean": round(float(m3["pol_end"].mean()), 4),
            "pol_retention_pct_mean": round(float(m3["pol_retention_pct"].mean()), 2),
            "pol_retention_pct_sd": round(float(m3["pol_retention_pct"].std(ddof=1)), 2),
            "coh_end_mean": round(float(m3["coh_end"].mean()), 4),
        },
        "retention_comparison": {
            "cohens_d": round(
                _cohens_d(
                    m3["pol_retention_pct"].to_numpy(),
                    m1["pol_retention_pct"].to_numpy(),
                ),
                3,
            ),
            "mannwhitney_u": float(u_stat),
            "p_value": float(p_val),
        },
    }


def run_robustness_experiment(n_replicates: int = 20) -> Dict[str, object]:
    """Experiment 4: Robustness across network topologies and population size."""
    conditions = [
        ("WS_N200", "watts_strogatz", 200),
        ("SBM_N200", "sbm", 200),
        ("ER_N200", "erdos_renyi", 200),
        ("WS_N500", "watts_strogatz", 500),
    ]
    regimes = {
        "M0_Baseline": dict(alpha=0.0, gamma=0.0, lam=0.0, r_init=0.0),
        "M3_Full": dict(alpha=0.85, gamma=0.12, lam=0.55, r_init=0.10),
    }

    rows: List[Dict[str, object]] = []
    for cond_name, topo, n_agents in conditions:
        for regime_name, overrides in regimes.items():
            for rep in range(n_replicates):
                params = ModelParams(
                    n_agents=n_agents,
                    n_steps=300,
                    topology=topo,  # type: ignore[arg-type]
                    beta=0.30,
                    seed=4000 + rep,
                    **overrides,
                )
                res = TribalSymbiosisABM(params).run(record_every=300)
                rows.append(
                    {
                        "condition": cond_name,
                        "topology": topo,
                        "n_agents": n_agents,
                        "regime": regime_name,
                        "replicate": rep,
                        **res.final_metrics,
                    }
                )

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "exp4_robustness.csv", index=False)

    summary = {}
    for cond_name, _, _ in conditions:
        summary[cond_name] = {}
        for regime_name in regimes:
            sub = df[(df["condition"] == cond_name) & (df["regime"] == regime_name)]
            summary[cond_name][regime_name] = {
                "polarization_mean": round(float(sub["polarization"].mean()), 4),
                "polarization_sd": round(float(sub["polarization"].std(ddof=1)), 4),
                "cohesion_mean": round(float(sub["tribe_cohesion"].mean()), 4),
                "cohesion_sd": round(float(sub["tribe_cohesion"].std(ddof=1)), 4),
                "bimodality_mean": round(float(sub["bimodality"].mean()), 4),
            }

    return {"n_replicates": n_replicates, "conditions": summary}


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    print("Running Experiment 1 (Ablation, 160 runs)...")
    exp1 = run_ablation_experiment(n_replicates=40)
    print("Running Experiment 2 (Phase Sweep, 735 runs)...")
    exp2 = run_phase_sweep_experiment(n_replicates=15)
    print("Running Experiment 3 (Hysteresis Shock, 80 runs)...")
    exp3 = run_hysteresis_experiment(n_replicates=40)
    print("Running Experiment 4 (Topology & Scale Robustness, 160 runs)...")
    exp4 = run_robustness_experiment(n_replicates=20)

    total_runs = 160 + exp2["total_runs"] + 80 + 160
    summary = {
        "total_simulation_runs": total_runs,
        "exp1_ablation": exp1,
        "exp2_phase_sweep": exp2,
        "exp3_hysteresis": exp3,
        "exp4_robustness": exp4,
    }
    out_path = RESULTS_DIR / "summary_stats.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Done! Total simulation runs: {total_runs}. Saved to {out_path}")


if __name__ == "__main__":
    main()
