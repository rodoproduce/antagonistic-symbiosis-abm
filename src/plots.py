"""Generate publication-quality figures from simulation CSV outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"
FIGURES_DIR = REPO_ROOT / "paper" / "figures"

# Clean academic styling
plt.rcParams.update(
    {
        "font.family": "serif",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 300,
    }
)

PALETTE = {
    "M0_Baseline": "#6C757D",
    "M1_Symbiosis": "#D97706",
    "M2_Rationalization": "#2563EB",
    "M3_Full": "#B91C1C",
}

LABELS = {
    "M0_Baseline": "M0: Baseline (BC)",
    "M1_Symbiosis": "M1: Antagonistic Symbiosis",
    "M2_Rationalization": "M2: Distributed Rationalization",
    "M3_Full": "M3: Full Model (AS + DR)",
}


def save_fig(fig: plt.Figure, stem: str) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(FIGURES_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_fig1_ablation() -> None:
    df_traj = pd.read_csv(RESULTS_DIR / "exp1_ablation_trajectories.csv")
    df_end = pd.read_csv(RESULTS_DIR / "exp1_ablation_final.csv")

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.4))

    # Panel A: Polarization over time
    ax = axes[0]
    for regime in ["M0_Baseline", "M1_Symbiosis", "M2_Rationalization", "M3_Full"]:
        sub = df_traj[df_traj["regime"] == regime]
        ax.plot(
            sub["step"],
            sub["polarization_mean"],
            label=LABELS[regime],
            color=PALETTE[regime],
            linewidth=2.0,
        )
        ax.fill_between(
            sub["step"],
            sub["polarization_mean"] - sub["polarization_sd"],
            sub["polarization_mean"] + sub["polarization_sd"],
            color=PALETTE[regime],
            alpha=0.14,
        )
    ax.set_title("A. Opinion Polarization Over Time")
    ax.set_xlabel("Time step $t$")
    ax.set_ylabel("Polarization $\\mathrm{Var}(x)$")
    ax.set_ylim(0.0, 1.0)
    ax.grid(alpha=0.25, linestyle="--")

    # Panel B: Within-group opinion similarity over time
    ax = axes[1]
    for regime in ["M0_Baseline", "M1_Symbiosis", "M2_Rationalization", "M3_Full"]:
        sub = df_traj[df_traj["regime"] == regime]
        ax.plot(
            sub["step"],
            sub["cohesion_mean"],
            label=LABELS[regime],
            color=PALETTE[regime],
            linewidth=2.0,
        )
        ax.fill_between(
            sub["step"],
            sub["cohesion_mean"] - sub["cohesion_sd"],
            sub["cohesion_mean"] + sub["cohesion_sd"],
            color=PALETTE[regime],
            alpha=0.14,
        )
    ax.set_title("B. Within-Group Opinion Similarity")
    ax.set_xlabel("Time step $t$")
    ax.set_ylabel("Opinion similarity $C$")
    ax.set_ylim(0.0, 1.05)
    ax.grid(alpha=0.25, linestyle="--")

    # Panel C: Final polarization and within-group opinion similarity
    ax = axes[2]
    order = ["M0_Baseline", "M1_Symbiosis", "M2_Rationalization", "M3_Full"]
    short_labels = ["M0\nBase", "M1\nSymb.", "M2\nRat.", "M3\nFull"]
    x_pos = np.arange(len(order))
    width = 0.36

    pol_means = [df_end[df_end["regime"] == r]["polarization"].mean() for r in order]
    pol_sds = [df_end[df_end["regime"] == r]["polarization"].std() for r in order]
    coh_means = [df_end[df_end["regime"] == r]["tribe_cohesion"].mean() for r in order]
    coh_sds = [df_end[df_end["regime"] == r]["tribe_cohesion"].std() for r in order]

    ax.bar(
        x_pos - width / 2,
        pol_means,
        width,
        yerr=pol_sds,
        capsize=3,
        color="#B91C1C",
        alpha=0.85,
        label="Polarization",
    )
    ax.bar(
        x_pos + width / 2,
        coh_means,
        width,
        yerr=coh_sds,
        capsize=3,
        color="#1E3A8A",
        alpha=0.85,
        label="Similarity $C$",
    )
    ax.set_title("C. Final State ($t=300$, $n=40$)")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(short_labels)
    # Reserve a single row above all error bars for the two metrics.
    ax.set_ylim(0.0, 1.18)
    ax.grid(axis="y", alpha=0.25, linestyle="--")
    ax.legend(frameon=False, loc="upper center", ncol=2, columnspacing=1.2)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=4,
        frameon=False,
        bbox_to_anchor=(0.5, -0.06),
    )
    fig.tight_layout()
    save_fig(fig, "fig1_ablation_trajectories")


def plot_fig2_phase_diagram() -> None:
    df = pd.read_csv(RESULTS_DIR / "exp2_phase_summary.csv")
    piv_pol = df.pivot(index="beta", columns="alpha", values="polarization_mean")
    piv_coh = df.pivot(index="beta", columns="alpha", values="cohesion_mean")

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8))

    for ax, piv, title, cmap in [
        (axes[0], piv_pol, "A. Final Polarization $\\mathrm{Var}(x)$", "YlOrRd"),
        (axes[1], piv_coh, "B. Within-Group Opinion Similarity $C$", "YlGnBu"),
    ]:
        im = ax.imshow(
            piv.values,
            origin="lower",
            aspect="auto",
            cmap=cmap,
            vmin=0.0,
            vmax=1.0,
        )
        ax.set_xticks(np.arange(len(piv.columns)))
        ax.set_xticklabels([f"{v:.2f}" for v in piv.columns])
        ax.set_yticks(np.arange(len(piv.index)))
        ax.set_yticklabels([f"{v:.1f}" for v in piv.index])
        ax.set_xlabel("Antagonistic symbiosis coupling $\\alpha$")
        ax.set_ylabel("Algorithmic amplification $\\beta$")
        ax.set_title(title)

        for i in range(piv.shape[0]):
            for j in range(piv.shape[1]):
                val = piv.values[i, j]
                txt_color = "white" if val > 0.62 else "black"
                ax.text(
                    j,
                    i,
                    f"{val:.2f}",
                    ha="center",
                    va="center",
                    color=txt_color,
                    fontsize=7.5,
                )
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.ax.tick_params(labelsize=8)

    fig.tight_layout()
    save_fig(fig, "fig2_phase_diagram")


def plot_fig3_hysteresis() -> None:
    df_traj = pd.read_csv(RESULTS_DIR / "exp3_hysteresis_trajectories.csv")
    df_end = pd.read_csv(RESULTS_DIR / "exp3_hysteresis_endpoints.csv")

    fig, axes = plt.subplots(1, 2, figsize=(9.8, 3.6))

    # Panel A: Polarization trajectory before and after algorithmic shutdown
    ax = axes[0]
    styles = {
        "M1_Symbiosis_Only": ("#D97706", "M1: Symbiosis Only ($\\gamma=0$)"),
        "M3_Full_With_Rationalization": (
            "#B91C1C",
            "M3: Symbiosis + Rationalization ($\\gamma=0.12$)",
        ),
    }
    for regime, (color, label) in styles.items():
        sub = df_traj[df_traj["regime"] == regime]
        ax.plot(
            sub["step"],
            sub["polarization_mean"],
            color=color,
            linewidth=2.2,
            label=label,
        )
        ax.fill_between(
            sub["step"],
            sub["polarization_mean"] - sub["polarization_sd"],
            sub["polarization_mean"] + sub["polarization_sd"],
            color=color,
            alpha=0.16,
        )
    ax.axvline(250, color="#111827", linestyle="--", linewidth=1.2)
    ax.text(262, 0.76, "Intervention:\n$\\beta: 0.45 \\rightarrow 0$", fontsize=8.5)
    ax.set_title("A. Polarization Trajectory Under De-escalation")
    ax.set_xlabel("Time step $t$")
    ax.set_ylabel("Polarization $\\mathrm{Var}(x)$")
    ax.set_ylim(0.0, 1.0)
    ax.grid(alpha=0.25, linestyle="--")
    fig.legend(
        *ax.get_legend_handles_labels(),
        loc="upper center", bbox_to_anchor=(0.5, 0.0), frameon=False, ncol=2,
    )

    # Panel B: Retention percentage boxplot
    ax = axes[1]
    m1_ret = df_end[df_end["regime"] == "M1_Symbiosis_Only"]["pol_retention_pct"]
    m3_ret = df_end[df_end["regime"] == "M3_Full_With_Rationalization"][
        "pol_retention_pct"
    ]
    bp = ax.boxplot(
        [m1_ret, m3_ret],
        tick_labels=["M1: Symbiosis\nOnly", "M3: Symbiosis +\nRationalization"],
        patch_artist=True,
        widths=0.45,
        medianprops={"color": "black", "linewidth": 1.6},
    )
    bp["boxes"][0].set_facecolor("#FDE68A")
    bp["boxes"][1].set_facecolor("#FECACA")
    ax.axhline(100.0, color="#6B7280", linestyle=":", linewidth=1.0)
    ax.set_title("B. Post-Intervention Polarization Retention ($t=500 / t=250$)")
    ax.set_ylabel("Polarization Retained (%)")
    ax.grid(axis="y", alpha=0.25, linestyle="--")

    fig.tight_layout()
    save_fig(fig, "fig3_hysteresis_shock")


def plot_fig4_robustness() -> None:
    df = pd.read_csv(RESULTS_DIR / "exp4_robustness.csv")
    conditions = ["WS_N200", "SBM_N200", "ER_N200", "WS_N500"]
    cond_labels = ["Watts-Strogatz\n($N=200$)", "Stochastic Block\n($N=200$)", "Erd\\H{o}s-R\\'enyi\n($N=200$)", "Watts-Strogatz\n($N=500$)"]
    cond_labels = [
        "Watts-Strogatz\n(N=200)",
        "Stochastic Block\n(N=200)",
        "Erdos-Renyi\n(N=200)",
        "Watts-Strogatz\n(N=500)",
    ]

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.5))
    x = np.arange(len(conditions))
    width = 0.35

    for ax, metric, title, ylabel in [
        (axes[0], "polarization", "A. Polarization Across Topologies & Scale", "Polarization $\\mathrm{Var}(x)$"),
        (axes[1], "tribe_cohesion", "B. Within-Group Opinion Similarity", "Opinion similarity $C$"),
    ]:
        m0_means = [
            df[(df["condition"] == c) & (df["regime"] == "M0_Baseline")][metric].mean()
            for c in conditions
        ]
        m0_sds = [
            df[(df["condition"] == c) & (df["regime"] == "M0_Baseline")][metric].std()
            for c in conditions
        ]
        m3_means = [
            df[(df["condition"] == c) & (df["regime"] == "M3_Full")][metric].mean()
            for c in conditions
        ]
        m3_sds = [
            df[(df["condition"] == c) & (df["regime"] == "M3_Full")][metric].std()
            for c in conditions
        ]
        ax.bar(
            x - width / 2,
            m0_means,
            width,
            yerr=m0_sds,
            capsize=3,
            color="#6C757D",
            label="M0: Baseline",
        )
        ax.bar(
            x + width / 2,
            m3_means,
            width,
            yerr=m3_sds,
            capsize=3,
            color="#B91C1C",
            label="M3: Full Model",
        )
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(cond_labels, fontsize=8.5)
        ax.set_ylabel(ylabel)
        ax.set_ylim(0.0, 1.1)
        ax.grid(axis="y", alpha=0.25, linestyle="--")

    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="upper center", bbox_to_anchor=(0.5, 0.0), frameon=False, ncol=2,
    )
    fig.tight_layout()
    save_fig(fig, "fig4_robustness_topologies")


def main() -> None:
    plot_fig1_ablation()
    plot_fig2_phase_diagram()
    plot_fig3_hysteresis()
    plot_fig4_robustness()
    print(f"Generated 4 figures in {FIGURES_DIR}")


if __name__ == "__main__":
    main()
