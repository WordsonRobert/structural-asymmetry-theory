"""
mobility_analysis.py
--------------------
Generates Panel B: mobility distribution M(x) per phase.
M(x) = number of class switches per agent (Definition 14 of the framework).

Usage:
  python mobility_analysis.py
  python mobility_analysis.py --output outputs/panel_b.png
"""

import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Parameters ─────────────────────────────────────────────────────────────────

N        = 400
THETA    = 0.5
A        = 1.5
B        = 0.8
CROWDING = 0.3
BETA_C   = A / B
T_MAX    = 500.0
DT       = 0.025
N_STEPS  = int(T_MAX / DT)

PHASE_BETAS = {
    "Phase I":   0.4 * BETA_C,
    "Phase II":  BETA_C,
    "Phase III": 2.2 * BETA_C,
}

COLORS = {
    "Phase I":   "#2166ac",
    "Phase II":  "#d6a800",
    "Phase III": "#b2182b",
}


def simulate_mobility(beta, seed=0):
    """Return per-agent mobility M(x) array."""
    rng    = np.random.default_rng(seed)
    r      = rng.uniform(0.0, 1.0, size=N)
    kappa  = np.empty((N_STEPS, N), dtype=bool)

    for step in range(N_STEPS):
        rich   = r >= THETA
        kappa[step] = rich

        mean_r = r[rich].mean()  if rich.sum()  > 0 else 0.0
        mean_p = r[~rich].mean() if (~rich).sum() > 0 else 0.0
        Lambda = r.mean()

        phi = np.where(rich,
                       beta * mean_p - beta * mean_r,
                       beta * mean_r - beta * mean_p)

        dr = -A * r + B * phi + CROWDING * Lambda
        r  = np.clip(r + dr * DT + rng.normal(0, 0.01, N), 0.0, None)

    switches = np.diff(kappa.astype(int), axis=0)
    return (switches != 0).sum(axis=0)


def run(output="outputs/panel_b.png"):
    fig, ax = plt.subplots(figsize=(6, 4))

    max_m = 0
    mob_data = {}
    for label, beta in PHASE_BETAS.items():
        mob          = simulate_mobility(beta)
        mob_data[label] = mob
        max_m        = max(max_m, int(mob.max()))

    bins = np.arange(0, min(max_m + 2, 40))
    for label, mob in mob_data.items():
        ax.hist(mob, bins=bins, density=True, alpha=0.6,
                color=COLORS[label], label=label, edgecolor="none")

    ax.set_xlabel("$M(x)$ — class switches per agent")
    ax.set_ylabel("Density")
    ax.set_title("Mobility distribution $M(x)$ by phase")
    ax.legend(fontsize=9)
    fig.tight_layout()

    import os
    os.makedirs(os.path.dirname(output) if os.path.dirname(output) else ".", exist_ok=True)
    fig.savefig(output, dpi=150, bbox_inches="tight")
    print(f"Saved to {output}")
    plt.close(fig)

    # Print summary statistics
    print("\nMobility statistics:")
    for label, mob in mob_data.items():
        print(f"  {label}: mean={mob.mean():.2f}, median={np.median(mob):.0f}, "
              f"max={mob.max()}, fraction with M=0: {(mob==0).mean():.2%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="outputs/panel_b.png")
    args = parser.parse_args()
    run(output=args.output)
