"""
phase_transition.py
-------------------
Generates Panel C: long-run variance of |C_Rich(t)| as a function of beta/beta_c.

Can be run standalone to produce a single panel figure, or imported by
generate_figures.py.

Usage:
  python phase_transition.py
  python phase_transition.py --n_beta 80 --output outputs/panel_c.png
"""

import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Parameters (match manuscript) ─────────────────────────────────────────────

N        = 400
THETA    = 0.5
A        = 1.5
B        = 0.8
CROWDING = 0.3
BETA_C   = A / B
T_MAX    = 500.0
DT       = 0.025
N_STEPS  = int(T_MAX / DT)


def simulate_variance(beta, warmup_frac=0.5, seed=99):
    """Return long-run variance of |C_Rich| for a given beta."""
    rng     = np.random.default_rng(seed)
    r       = rng.uniform(0.0, 1.0, size=N)
    warmup  = int(N_STEPS * warmup_frac)
    rich_ts = []

    for step in range(N_STEPS):
        rich     = r >= THETA
        n_rich   = rich.sum()
        mean_r   = r[rich].mean()  if n_rich > 0     else 0.0
        mean_p   = r[~rich].mean() if N - n_rich > 0 else 0.0
        Lambda   = r.mean()

        phi = np.where(rich,
                       beta * mean_p - beta * mean_r,
                       beta * mean_r - beta * mean_p)

        dr = -A * r + B * phi + CROWDING * Lambda
        r  = np.clip(r + dr * DT + rng.normal(0, 0.01, N), 0.0, None)

        if step >= warmup:
            rich_ts.append(rich.sum())

    return np.var(rich_ts)


def run(n_beta=50, output="outputs/panel_c.png"):
    betas     = np.linspace(0.1, 3.1 * BETA_C, n_beta)
    variances = np.array([simulate_variance(b) for b in betas])
    beta_norm = betas / BETA_C

    fig, ax = plt.subplots(figsize=(6, 4))
    vmax    = variances.max()
    ax.fill_betweenx([0, vmax * 1.15], 0, 1,   color="#c6dbef", alpha=0.5)
    ax.fill_betweenx([0, vmax * 1.15], 1, beta_norm.max(), color="#fdd0a2", alpha=0.5)
    ax.axvline(1.0, color="#d6a800", ls="--", lw=1.5,
               label=f"β_c = α/b = {BETA_C:.3f}")
    ax.plot(beta_norm, variances, color="black", lw=1.5)
    ax.text(0.3, vmax * 0.85, "Phase I\n(stable)",   color="#1a5276", fontsize=9, ha="center")
    ax.text(2.2, vmax * 0.85, "Phase III\n(unstable)", color="#7b241c", fontsize=9, ha="center")
    ax.set_xlabel("$\\beta / \\beta_c$")
    ax.set_ylabel("Long-run $\\mathrm{Var}(|C_{\\mathrm{Rich}}|)$")
    ax.set_title("Phase diagram: class-size variance vs. $\\beta/\\beta_c$")
    ax.legend(fontsize=8)
    ax.set_ylim(0, vmax * 1.15)
    fig.tight_layout()

    import os
    os.makedirs(os.path.dirname(output) if os.path.dirname(output) else ".", exist_ok=True)
    fig.savefig(output, dpi=150, bbox_inches="tight")
    print(f"Saved to {output}")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n_beta",  type=int, default=50)
    parser.add_argument("--output",  default="outputs/panel_c.png")
    args = parser.parse_args()
    run(n_beta=args.n_beta, output=args.output)
