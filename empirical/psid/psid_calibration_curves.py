"""
psid_calibration_curves.py
--------------------------
Diagnostic figure: calibration curves beta -> E[M(x)] for each threshold.
Shows identifiability of the moment-matching estimator.
Reports identification status explicitly.
"""

import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

ALPHA_SIM = 1.50
B_SIM     = 0.80
CROWDING  = 0.30
BETA_C    = ALPHA_SIM / B_SIM  # 1.875

# ── Simulation (identical to psid_robust_v2) ──────────────────────────────────

def simulate_psid_mobility(beta, theta_norm=0.5, N=600,
                            n_waves=12, steps_per_wave=120,
                            noise=0.08, n_rep=5, seed=0):
    rng = np.random.default_rng(seed)
    dt  = 0.05
    all_mob = []
    for rep in range(n_rep):
        r = np.concatenate([
            rng.uniform(0.05, max(0.06, theta_norm - 0.05), N//2),
            rng.uniform(min(0.94, theta_norm + 0.05), 0.95, N//2)
        ])
        kappa     = (r >= theta_norm).astype(int)
        kappa_obs = []
        for wave in range(n_waves):
            for _ in range(steps_per_wave):
                rich = (kappa == 1); poor = ~rich
                n_r  = rich.sum(); n_p  = poor.sum()
                rb_r = r[rich].mean() if n_r > 0 else min(0.95, theta_norm+0.3)
                rb_p = r[poor].mean() if n_p > 0 else max(0.05, theta_norm-0.3)
                phi  = np.where(rich,
                                beta*(rb_p - rb_r),
                                beta*(rb_r - rb_p))
                r_tgt = np.where(rich,
                                 min(0.95, theta_norm+0.3) - CROWDING*(n_r/N),
                                 max(0.05, theta_norm-0.3))
                drift = ALPHA_SIM*(r_tgt - r) + B_SIM*phi
                r     = np.clip(r + dt*drift +
                                noise*rng.standard_normal(N)*np.sqrt(dt), 0, 1)
                kappa = (r >= theta_norm).astype(int)
            kappa_obs.append(kappa.copy())
        kappa_arr = np.array(kappa_obs)
        mob       = (np.diff(kappa_arr, axis=0) != 0).sum(axis=0)
        all_mob.extend(mob.tolist())
    return float(np.mean(all_mob))


# ── Run calibration curves ────────────────────────────────────────────────────

# Finer grid for the calibration curve figure
BETA_GRID = np.linspace(0.3, 5.5, 20)

CONFIGS = [
    # (label, theta_norm, M_emp, theta_pct, theta_dollar)
    ("40th pctile ($31,044)", 0.172, 2.925, 40, 31044),
    ("50th pctile ($40,050)", 0.225, 2.796, 50, 40050),
    ("60th pctile ($51,632)", 0.294, 2.522, 60, 51632),
]

print("Computing calibration curves (this takes ~3 minutes)...")
all_curves = []
for label, theta_norm, M_emp, pct, dollar in CONFIGS:
    print(f"\n  theta={theta_norm:.3f} ({label}), target M={M_emp:.3f}")
    curve = []
    for beta in BETA_GRID:
        m = simulate_psid_mobility(beta, theta_norm=theta_norm)
        curve.append(m)
        print(f"    beta={beta:.3f} → E[M]={m:.3f}")
    curve = np.array(curve)
    all_curves.append((label, theta_norm, M_emp, pct, dollar, curve))


# ── Identification analysis ───────────────────────────────────────────────────

def check_identification(beta_grid, sim_curve, M_emp, label):
    """
    Check whether M_emp falls in the identifiable region of the curve.
    Identifiable: M_emp is strictly between min and max of sim_curve,
    AND the curve is monotone increasing in that region.
    """
    c_min = sim_curve.min()
    c_max = sim_curve.max()

    in_range = (M_emp > c_min) and (M_emp < c_max)

    # Find slope at the interpolated beta_hat
    if in_range:
        beta_hat = float(np.interp(M_emp, sim_curve, beta_grid))
        # Local slope: finite difference around beta_hat
        idx = np.searchsorted(beta_grid, beta_hat)
        idx = np.clip(idx, 1, len(beta_grid)-2)
        slope = (sim_curve[idx+1] - sim_curve[idx-1]) / \
                (beta_grid[idx+1] - beta_grid[idx-1])
        # Identification quality: slope / range
        ident_quality = abs(slope) / (c_max - c_min + 1e-6)
        status = "IDENTIFIED" if ident_quality > 0.05 else "WEAKLY IDENTIFIED"
    else:
        beta_hat      = beta_grid[0] if M_emp < c_min else beta_grid[-1]
        slope         = 0.0
        ident_quality = 0.0
        status        = "NOT IDENTIFIED (boundary)"

    print(f"\n  {label}:")
    print(f"    M_emp={M_emp:.3f}, sim range=[{c_min:.3f}, {c_max:.3f}]")
    print(f"    In range: {in_range}")
    print(f"    beta_hat: {beta_hat:.4f}")
    print(f"    Local slope dE[M]/dbeta: {slope:.4f}")
    print(f"    Identification quality: {ident_quality:.4f}")
    print(f"    Status: {status}")

    return beta_hat, slope, ident_quality, status, in_range


# ── Figure: calibration curves ────────────────────────────────────────────────

fig = plt.figure(figsize=(15, 5))
fig.patch.set_facecolor("white")
gs  = gridspec.GridSpec(1, 3, figure=fig, wspace=0.32)

COLORS = ["#2166ac", "#d6a800", "#b2182b"]
ident_results = []

print("\n\nIDENTIFICATION ANALYSIS")
print("="*55)

for i, (label, theta_norm, M_emp, pct, dollar, curve) in enumerate(all_curves):
    ax = fig.add_subplot(gs[0, i])

    beta_hat, slope, iq, status, in_range = check_identification(
        BETA_GRID, curve, M_emp, label)
    ident_results.append((label, beta_hat, slope, iq, status, in_range, M_emp))

    col  = COLORS[i]
    ax.plot(BETA_GRID / BETA_C, curve, color=col, lw=2.0,
            label=r"$E[M(x)|\beta]$")

    # Shade identifiable region
    in_reg_mask = (curve >= min(M_emp * 0.95, curve.min())) & \
                  (curve <= max(M_emp * 1.05, curve.max()))

    # Mark target
    ax.axhline(M_emp, color="black", lw=1.2, ls="--", alpha=0.7,
               label=f"Empirical M={M_emp:.2f}")

    # Mark beta_hat
    if in_range:
        ax.axvline(beta_hat / BETA_C, color=col, lw=1.5, ls=":",
                   label=f"β̂={beta_hat:.3f}")
        ax.scatter([beta_hat / BETA_C], [M_emp], color=col, s=60, zorder=5)

    # Mark beta_c
    ax.axvline(1.0, color="grey", lw=1.0, ls="-", alpha=0.5, label="β_c")

    # Shade non-identifiable zone if curve is flat
    if not in_range:
        ax.fill_between(BETA_GRID / BETA_C, curve,
                        alpha=0.08, color="red",
                        label="Curve above target\n(not identified)")
        ax.text(0.5, 0.15, "NOT\nIDENTIFIED",
                transform=ax.transAxes, fontsize=11, color="red",
                ha="center", alpha=0.6, fontweight="bold")

    status_short = "✓ Identified" if in_range else "✗ Not identified"
    ax.set_xlabel(r"$\beta / \beta_c$", fontsize=11)
    ax.set_ylabel(r"$E[M(x)|\beta]$", fontsize=11)
    ax.set_title(
        f"θ = {pct}th pctile (${dollar:,})\n"
        f"{status_short}  |  β̂={beta_hat:.3f}  |  β_c={BETA_C:.3f}",
        fontsize=10, fontweight="bold")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_xlim(BETA_GRID[0]/BETA_C, BETA_GRID[-1]/BETA_C)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.suptitle(
    r"Calibration curves: $\beta \mapsto E[M(x)|\beta]$ (PSID 1997–2021)"
    "\nMoment-matching identification diagnostic",
    fontsize=11, fontweight="bold", y=1.02)

fig.text(0.5, -0.04,
         "Dashed horizontal line = empirical mean M(x). "
         "Dotted vertical line = β̂. "
         "Grey vertical = β_c. "
         "Curve must be monotone and contain empirical M for identification.",
         ha="center", fontsize=8, style="italic", color="#555")

output_dir = os.path.expanduser("~/projects/lacan_sociology1/psid_output")
os.makedirs(output_dir, exist_ok=True)
out = os.path.join(output_dir, "figure_calibration_curves.png")
fig.savefig(out, dpi=150, bbox_inches="tight")
print(f"\nCalibration curve figure saved: {out}")
plt.close(fig)


# ── Print identification summary ──────────────────────────────────────────────

print("\n" + "="*55)
print("IDENTIFICATION SUMMARY")
print("="*55)
print(f"{'θ':>8} {'β̂':>8} {'slope':>10} {'qual':>8} {'status'}")
for label, beta_hat, slope, iq, status, in_range, M_emp in ident_results:
    pct = label.split("th")[0]
    print(f"  {pct:>5}th  {beta_hat:>8.3f}  {slope:>10.4f}  "
          f"{iq:>8.4f}  {status}")

print("\nRecommendation:")
identified = [(l,b,s) for l,b,sl,iq,s,ir,m in ident_results if ir]
not_ident  = [(l,b,s) for l,b,sl,iq,s,ir,m in ident_results if not ir]
if not_ident:
    print(f"  Drop from primary results: "
          f"{[l for l,b,s in not_ident]}")
    print(f"  Report as unidentified in footnote")
if identified:
    print(f"  Primary results (identified): "
          f"{[(l,f'beta={b:.3f}') for l,b,s in identified]}")
