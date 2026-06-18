"""
generate_figures.py
-------------------
Master script. Runs all simulations and produces Figure 1 (3-panel layout).

Parameters match those reported in the manuscript:
  N=400, theta=0.5, a=1.5, b=0.8, crowding=0.3, beta_c=a/b=1.875, T=500, dt=0.025

Usage:
  python generate_figures.py
  python generate_figures.py --output outputs/figure1.png --dpi 300
"""

import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

# ── Simulation parameters ──────────────────────────────────────────────────────

N         = 400      # number of agents
THETA     = 0.5      # classification threshold
A         = 1.5      # autonomous damping |a|
B         = 0.8      # cross-class amplification b
CROWDING  = 0.3      # global mean coupling c
BETA_C    = A / B    # critical control parameter (≈ 1.875)
T_MAX     = 500.0    # simulation horizon
DT        = 0.025    # time step
N_STEPS   = int(T_MAX / DT)
N_REAL    = 10       # realisations for Panel A

BETA_VALUES = {
    "Phase I":   0.4 * BETA_C,
    "Phase II":  BETA_C,
    "Phase III": 2.2 * BETA_C,
}

COLORS = {
    "Phase I":   "#2166ac",   # blue
    "Phase II":  "#d6a800",   # gold
    "Phase III": "#b2182b",   # red
}

RNG = np.random.default_rng(42)

# ── Core simulation ────────────────────────────────────────────────────────────

def simulate(beta, n_agents=N, seed=None):
    """
    Simulate the linear McKean-Vlasov drift:
        dr/dt = -a*r + b*phi(r, class) + c*Lambda(r)
    
    Returns
    -------
    r_hist  : (n_steps, n_agents) array of activity rates
    kappa   : (n_steps, n_agents) bool array — True iff agent is Rich
    """
    rng = np.random.default_rng(seed)
    
    # Initialise rates uniformly in [0, 1]
    r = rng.uniform(0.0, 1.0, size=n_agents)
    
    r_hist  = np.empty((N_STEPS, n_agents))
    kappa   = np.empty((N_STEPS, n_agents), dtype=bool)

    for step in range(N_STEPS):
        r_hist[step] = r
        rich = r >= THETA
        kappa[step]  = rich

        r_rich = r[rich]
        r_poor = r[~rich]

        mean_rich = r_rich.mean() if r_rich.size > 0 else 0.0
        mean_poor = r_poor.mean() if r_poor.size > 0 else 0.0
        Lambda    = r.mean()

        # Cross-class imbalance field per agent
        phi = np.where(rich,
                       beta * mean_poor - beta * mean_rich,   # Rich feels Poor
                       beta * mean_rich - beta * mean_poor)   # Poor feels Rich

        dr = -A * r + B * phi + CROWDING * Lambda
        r  = np.clip(r + dr * DT + rng.normal(0, 0.01, n_agents), 0.0, None)

    return r_hist, kappa


def count_rich(kappa):
    """Return |C_Rich(t)| at each time step."""
    return kappa.sum(axis=1)


def mobility(kappa):
    """Return number of class switches per agent (Definition 14)."""
    switches = np.diff(kappa.astype(int), axis=0)
    return (switches != 0).sum(axis=0)


# ── Panel A — trajectories ─────────────────────────────────────────────────────

def panel_a_data():
    data = {}
    for label, beta in BETA_VALUES.items():
        runs = []
        for k in range(N_REAL):
            _, kappa = simulate(beta, seed=k)
            runs.append(count_rich(kappa))
        data[label] = np.array(runs)
    return data


# ── Panel B — mobility distribution ───────────────────────────────────────────

def panel_b_data():
    data = {}
    for label, beta in BETA_VALUES.items():
        _, kappa = simulate(beta, seed=0)
        data[label] = mobility(kappa)
    return data


# ── Panel C — phase diagram ────────────────────────────────────────────────────

def panel_c_data(n_beta=50, warmup_frac=0.5):
    betas      = np.linspace(0.1, 3.1 * BETA_C, n_beta)
    variances  = []
    warmup     = int(N_STEPS * warmup_frac)
    for beta in betas:
        _, kappa = simulate(beta, seed=99)
        rich_ts  = count_rich(kappa)[warmup:]
        variances.append(np.var(rich_ts))
    return betas, np.array(variances)


# ── Plotting ───────────────────────────────────────────────────────────────────

def make_figure(output_path="outputs/figure1.png", dpi=150):
    print("Simulating Panel A ...")
    a_data = panel_a_data()

    print("Simulating Panel B ...")
    b_data = panel_b_data()

    print("Simulating Panel C ...")
    betas, variances = panel_c_data()

    t_axis = np.arange(N_STEPS) * DT

    fig = plt.figure(figsize=(14, 9))
    gs  = GridSpec(2, 2, figure=fig, hspace=0.42, wspace=0.35,
                   left=0.07, right=0.97, top=0.92, bottom=0.10)

    ax_a = fig.add_subplot(gs[0, :])   # spans both columns
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])

    # ── Panel A ──
    initial_rich = N // 2
    ax_a.axhline(initial_rich, color="grey", ls="--", lw=0.8, label="Initial |C_Rich|")

    for label, runs in a_data.items():
        col  = COLORS[label]
        beta = BETA_VALUES[label]
        for run in runs:
            ax_a.plot(t_axis, run, color=col, alpha=0.25, lw=0.6)
        ax_a.plot(t_axis, runs.mean(axis=0), color=col, lw=2.0,
                  label=f"{label} (β = {beta/BETA_C:.1f}β_c) (mean)")

    ax_a.set_xlabel("Time $t$")
    ax_a.set_ylabel("$|C_{\\mathrm{Rich}}(t)|$")
    ax_a.set_title(r"Panel A — $|C_{\mathrm{Rich}}(t)|$: ten trajectories (thin) and mean (bold) per phase",
                   fontsize=10)
    ax_a.legend(fontsize=7.5, loc="upper right")
    ax_a.set_xlim(0, T_MAX)
    ax_a.set_ylim(0, N * 1.1)

    # ── Panel B ──
    max_m = max(m.max() for m in b_data.values())
    bins  = np.arange(0, min(max_m + 2, 40))

    for label, mob in b_data.items():
        ax_b.hist(mob, bins=bins, density=True, alpha=0.6,
                  color=COLORS[label], label=label, edgecolor="none")

    ax_b.set_xlabel("$M(x)$ — class switches per agent")
    ax_b.set_ylabel("Density")
    ax_b.set_title("Panel B — Mobility distribution $M(x)$", fontsize=10)
    ax_b.legend(fontsize=8)

    # ── Panel C ──
    beta_norm = betas / BETA_C
    ax_c.axvline(1.0, color=COLORS["Phase II"], ls="--", lw=1.5,
                 label=f"β_c = α/b = {BETA_C:.3f}")
    ax_c.fill_betweenx([0, variances.max() * 1.15], 0, 1,
                       color="#c6dbef", alpha=0.5)
    ax_c.fill_betweenx([0, variances.max() * 1.15], 1, beta_norm.max(),
                       color="#fdd0a2", alpha=0.5)
    ax_c.plot(beta_norm, variances, color="black", lw=1.5)
    ax_c.text(0.25, variances.max() * 0.85, "Phase I\n(stable)",
              color="#1a5276", fontsize=9, ha="center")
    ax_c.text(2.2, variances.max() * 0.85, "Phase III\n(unstable)",
              color="#7b241c", fontsize=9, ha="center")
    ax_c.set_xlabel("$\\beta / \\beta_c$")
    ax_c.set_ylabel("Long-run $\\mathrm{Var}(|C_{\\mathrm{Rich}}|)$")
    ax_c.set_title("Panel C — Phase diagram:\nclass-size variance vs. $\\beta/\\beta_c$",
                   fontsize=10)
    ax_c.legend(fontsize=8)
    ax_c.set_ylim(0, variances.max() * 1.15)

    # ── Caption ──
    caption = (
        f"$N={N}$ agents, $\\theta={THETA}$, $\\alpha={A}$, $b={B}$, "
        f"crowding$={CROWDING}$, $\\beta_c = \\alpha/b = {BETA_C}$, "
        f"$T={int(T_MAX)}$, $\\Delta t={DT}$. "
        "Panel A: 10 independent realisations (thin lines) with mean (bold)."
    )
    fig.text(0.5, 0.01, caption, ha="center", fontsize=7, style="italic")

    import os
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    fig.savefig(output_path, dpi=dpi, bbox_inches="tight")
    print(f"Figure saved to {output_path}")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="outputs/figure1.png")
    parser.add_argument("--dpi", type=int, default=150)
    args = parser.parse_args()
    make_figure(output_path=args.output, dpi=args.dpi)
