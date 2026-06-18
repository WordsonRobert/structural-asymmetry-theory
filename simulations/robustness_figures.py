"""
robustness_figures.py
---------------------
Generates Figure 2 (4-panel robustness figure).

Panels:
  A — Transition point beta_tr/beta_c across (theta, crowding) parameter space
  B — Noise robustness: phase transition persists across an order of magnitude in sigma
  C — Finite-size scaling: Var/N (intensive) converges to thermodynamic limit
  D — Comparison table: Schelling / Hegselmann-Krause / This work

Parameters (manuscript values):
  alpha = 1.5, b = 0.8, beta_c = alpha/b = 1.875

Usage:
  python robustness_figures.py
  python robustness_figures.py --output outputs/figure2.png --dpi 300
"""

import argparse
import warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import LinearSegmentedColormap
warnings.filterwarnings("ignore")

# ── Reference parameters ───────────────────────────────────────────────────────

ALPHA_REF = 1.50
B_REF     = 0.80
BETA_C    = ALPHA_REF / B_REF   # 1.875

# ── Core simulation ────────────────────────────────────────────────────────────

def run_var(beta, N, theta, crowding, noise, T=250.0, dt=0.03, seed=42):
    """
    Simulate and return long-run variance of |C_Rich|.

    Drift law (linear McKean-Vlasov, two classes):
        dr = alpha*(r_target - r) + b*phi + noise*dW
    where r_target encodes crowding within each class.

    Parameters
    ----------
    beta     : control parameter
    N        : number of agents
    theta    : classification threshold
    crowding : coefficient reducing r_target as class fills up
    noise    : diffusion coefficient sigma
    T, dt    : simulation horizon and time step
    seed     : random seed
    """
    r_low = 0.25
    r_max = 0.85

    rng   = np.random.default_rng(seed)
    r     = np.concatenate([
                rng.uniform(0.05, theta - 0.04, N // 2),
                rng.uniform(theta + 0.04, 0.95,  N // 2),
            ])
    kappa = np.where(r >= theta, 1, 0)

    steps  = int(T / dt)
    warmup = steps // 2
    rec    = []

    for s in range(steps):
        rich = (kappa == 1)
        poor = ~rich
        n_r  = rich.sum()
        n_p  = N - n_r

        rb_r = r[rich].mean() if n_r > 0 else r_max
        rb_p = r[poor].mean() if n_p > 0 else r_low

        phi   = np.where(rich, beta * (rb_p - rb_r), beta * (rb_r - rb_p))
        r_tgt = np.where(rich,
                         r_max - crowding * (n_r / N),
                         r_low)
        drift = ALPHA_REF * (r_tgt - r) + B_REF * phi

        r     = np.clip(r + dt * drift + noise * rng.standard_normal(N) * np.sqrt(dt), 0.0, 1.0)
        kappa = np.where(r >= theta, 1, 0)

        if s >= warmup:
            rec.append(kappa.sum())

    return np.var(rec)


# ── Panel A data ───────────────────────────────────────────────────────────────

def panel_a_data(verbose=True):
    """Return 2D array of beta_tr/beta_c over (crowding, theta) grid."""
    thetas   = np.array([0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65])
    crowds   = np.array([0.10, 0.20, 0.30, 0.40, 0.50])
    beta_scan = np.linspace(0.3 * BETA_C, 2.8 * BETA_C, 8)
    VAR_THRESH = 4.0

    tmap = np.full((len(crowds), len(thetas)), np.nan)
    for ci, cr in enumerate(crowds):
        for ti, th in enumerate(thetas):
            for beta in beta_scan:
                v = run_var(beta, 200, th, cr, 0.025, T=200, seed=17)
                if v > VAR_THRESH:
                    tmap[ci, ti] = beta / BETA_C
                    break
        if verbose:
            print(f"  Panel A: crowding={cr:.2f}")
    return thetas, crowds, tmap


# ── Panel B data ───────────────────────────────────────────────────────────────

def panel_b_data(verbose=True):
    """Return dict noise -> variance array over beta sweep."""
    noise_levels = [0.01, 0.025, 0.05, 0.10]
    beta_arr     = np.linspace(0.1 * BETA_C, 3.2 * BETA_C, 20)
    var_noise    = {}
    for sig in noise_levels:
        var_noise[sig] = np.array([
            run_var(b, 300, 0.5, 0.3, sig, T=200, seed=99) for b in beta_arr
        ])
        if verbose:
            print(f"  Panel B: sigma={sig}")
    return beta_arr, var_noise


# ── Panel C data ───────────────────────────────────────────────────────────────

def panel_c_data(beta_arr, verbose=True):
    """Return dict N -> intensive variance array over beta sweep."""
    sizes    = [100, 200, 400, 800]
    var_size = {}
    for N_fs in sizes:
        var_size[N_fs] = np.array([
            run_var(b, N_fs, 0.5, 0.3, 0.025, T=200, seed=55) / N_fs
            for b in beta_arr
        ])
        if verbose:
            print(f"  Panel C: N={N_fs}")
    return var_size


# ── Plotting ───────────────────────────────────────────────────────────────────

BLUE   = "#1a6faf"
AMBER  = "#d4880a"
RED    = "#c0392b"
DARK   = "#1c2833"
PURPLE = "#8e44ad"


def make_figure(output_path="outputs/figure2.png", dpi=150, verbose=True):
    if verbose:
        print("Simulating Panel A (heatmap)...")
    thetas, crowds, tmap = panel_a_data(verbose)

    if verbose:
        print("Simulating Panel B (noise)...")
    beta_arr, var_noise = panel_b_data(verbose)

    if verbose:
        print("Simulating Panel C (finite-size)...")
    var_size = panel_c_data(beta_arr, verbose)

    x_b = beta_arr / BETA_C

    fig = plt.figure(figsize=(15, 11))
    fig.patch.set_facecolor("white")
    gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.44, wspace=0.36)

    # ── Panel A ──
    ax1 = fig.add_subplot(gs[0, 0])
    masked  = np.ma.masked_invalid(tmap)
    cmap_c  = LinearSegmentedColormap.from_list("bwr_soft",
                  ["#2e86c1", "#f9e79f", "#c0392b"], N=256)
    im = ax1.imshow(masked, origin="lower", aspect="auto", cmap=cmap_c,
                    vmin=0.8, vmax=2.4,
                    extent=[thetas.min() - 0.03, thetas.max() + 0.03,
                            crowds.min() - 0.03, crowds.max() + 0.03])
    cbar = fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)
    cbar.set_label(r"$\beta_{\rm tr}/\beta_c$", fontsize=10)
    ax1.set_xlabel(r"Threshold $\theta$", fontsize=11)
    ax1.set_ylabel("Crowding coefficient", fontsize=11)
    ax1.set_title(r"Panel A — Transition point $\beta_{\rm tr}/\beta_c$"
                  "\nacross " + r"$(\theta,\ {\rm crowding})$",
                  fontsize=11, fontweight="bold", pad=6)
    ax1.tick_params(labelsize=9)

    # ── Panel B ──
    ax2 = fig.add_subplot(gs[0, 1])
    for sig, col in zip([0.01, 0.025, 0.05, 0.10], [BLUE, AMBER, RED, PURPLE]):
        ax2.plot(x_b, var_noise[sig], color=col, lw=1.8, label=f"$\\sigma={sig}$")
    ax2.axvline(1.0, color="#888", lw=1.2, ls="--", alpha=0.7)
    ax2.set_xlabel(r"$\beta/\beta_c$", fontsize=11)
    ax2.set_ylabel(r"Var$(|C_{\rm Rich}|)$", fontsize=10)
    ax2.set_title("Panel B — Noise robustness\n"
                  r"(transition persists across $\sigma$)",
                  fontsize=11, fontweight="bold", pad=6)
    ax2.legend(fontsize=9, framealpha=0.9)
    ax2.set_xlim(x_b.min(), x_b.max())
    ax2.tick_params(labelsize=9)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # ── Panel C ──
    ax3 = fig.add_subplot(gs[1, 0])
    sc_cols = ["#aed6f1", "#5dade2", "#1a6faf", "#1a3a5c"]
    for N_fs, col in zip([100, 200, 400, 800], sc_cols):
        ax3.plot(x_b, var_size[N_fs], color=col, lw=1.8, label=f"$N={N_fs}$")
    ax3.axvline(1.0, color="#888", lw=1.2, ls="--", alpha=0.7, label=r"$\beta_c$")
    ax3.set_xlabel(r"$\beta/\beta_c$", fontsize=11)
    ax3.set_ylabel(r"Var$(|C_{\rm Rich}|)/N$", fontsize=10)
    ax3.set_title("Panel C — Finite-size scaling\n"
                  r"(consistent with sharpening as $N\to\infty$)",
                  fontsize=11, fontweight="bold", pad=6)
    ax3.legend(fontsize=9, framealpha=0.9, ncol=2)
    ax3.set_xlim(x_b.min(), x_b.max())
    ax3.tick_params(labelsize=9)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    # ── Panel D — comparison table ──
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.axis("off")
    rows = [
        ["Feature",                         "Schelling",   "Hegselmann-\nKrause", "This work"],
        ["Explicit power preorder",          "No",          "No",                  "Yes"],
        ["Explicit $\\beta_c$",              "No",          "Partial",             "Yes"],
        ["Mobility observable",              "Partial",     "No",                  "Yes"],
        ["Spectral phase-transition\nanalysis","No",        "Partial",             "Yes"],
        ["Segregation formalized",           "Qualitative", "No",                  "Yes"],
        ["Layer separation",                 "No",          "No",                  "Yes"],
        ["Phase transition proof",           "No",          "Partial",             "Yes"],
    ]
    x_starts = [0.02, 0.42, 0.61, 0.84]
    row_h    = 0.108
    y_top    = 0.97
    for ri, row in enumerate(rows):
        y  = y_top - ri * row_h
        bg = "#dde8f5" if ri == 0 else ("#f4f6f8" if ri % 2 == 0 else "white")
        ax4.add_patch(plt.Rectangle((0.01, y - row_h + 0.005), 0.98, row_h - 0.005,
                                    transform=ax4.transAxes, color=bg, zorder=0))
        for ci, (cell, xs) in enumerate(zip(row, x_starts)):
            w = "bold" if ri == 0 or ci == 0 else "normal"
            c = DARK
            if ri > 0 and ci > 0:
                c = "#1a7a3c" if cell == "Yes" else (
                    "#8b0000" if cell == "No" else "#7d4500")
            ax4.text(xs, y - row_h / 2 + 0.005, cell,
                     transform=ax4.transAxes,
                     fontsize=8.5, va="center", ha="left",
                     color=c, fontweight=w)
    ax4.set_title("Panel D — Comparison with related models",
                  fontsize=11, fontweight="bold", pad=6)
    ax4.set_xlim(0, 1)
    ax4.set_ylim(0, 1)

    # ── Caption ──
    caption = (
        f"Panels A–C: $\\alpha={ALPHA_REF}$, $b={B_REF}$, "
        f"$\\beta_c=\\alpha/b={BETA_C:.3f}$. "
        "Panel A: transition $\\beta$ (first point where Var$>4$), normalised by $\\beta_c$. "
        "Panel C: Var$/N$ (intensive), consistent with convergence to thermodynamic limit."
    )
    fig.text(0.5, 0.003, caption, ha="center", fontsize=8.5,
             color="#555555", style="italic")

    import os
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight", dpi=dpi)
    print(f"Figure saved to {output_path}")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="outputs/figure2.png")
    parser.add_argument("--dpi",    type=int, default=150)
    parser.add_argument("--quiet",  action="store_true")
    args = parser.parse_args()
    make_figure(output_path=args.output, dpi=args.dpi, verbose=not args.quiet)
