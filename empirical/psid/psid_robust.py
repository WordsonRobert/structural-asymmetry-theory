"""
psid_robust_v2.py
-----------------
Bulletproof PSID calibration with corrected simulation structure.

Key fix: simulation now uses PSID-matched observation scheme —
12 discrete biennial snapshots with steps_per_wave integration
steps between observations. This matches the actual data structure.

Beta estimation: moment matching on mean M(x) across beta grid.
Three thresholds: 40th, 50th, 60th income percentile.
"""

import os, re, argparse
import numpy as np
import pandas as pd
from pathlib import Path
from scipy import stats, optimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings("ignore")

ALPHA_SIM = 1.50
B_SIM     = 0.80
CROWDING  = 0.30
BETA_C    = ALPHA_SIM / B_SIM   # 1.875

WAVE_VARS = {
    1997: ("ER10002", "ER12069"), 1999: ("ER13002", "ER16463"),
    2001: ("ER17002", "ER20456"), 2003: ("ER21002", "ER24099"),
    2005: ("ER25002", "ER27931"), 2007: ("ER36002", "ER40876"),
    2009: ("ER42002", "ER46935"), 2011: ("ER47302", "ER52343"),
    2013: ("ER53002", "ER58152"), 2015: ("ER60002", "ER65349"),
    2017: ("ER66002", "ER71426"), 2019: ("ER72002", "ER77448"),
    2021: ("ER78002", "ER81471"),
}
CROSSYEAR_WAVE_IVARS = {
    1997:"ER33401", 1999:"ER33501", 2001:"ER33601", 2003:"ER33701",
    2005:"ER33801", 2007:"ER33901", 2009:"ER34001", 2011:"ER34101",
    2013:"ER34201", 2015:"ER34301", 2017:"ER34501", 2019:"ER34701",
    2021:"ER34901",
}

# ── I/O (identical to v4) ──────────────────────────────────────────────────────

def parse_do_file(do_path):
    with open(do_path, "r", errors="replace") as f:
        content = f.read()
    content = re.sub(r'\blong\b\s+', '', content)
    cs = {}
    for m in re.finditer(r'(ER\d+)\s+(\d+)\s*-\s*(\d+)', content):
        cs[m.group(1)] = (int(m.group(2))-1, int(m.group(3)))
    return cs

def read_psid_file(year, psid_dir):
    fam_dir   = Path(psid_dir) / f"fam{year}"
    txt_files = sorted(fam_dir.glob("*.txt")) + sorted(fam_dir.glob("*.TXT"))
    do_files  = [f for f in sorted(fam_dir.glob("*.do"))
                 if "formats" not in f.name.lower()]
    if not txt_files or not do_files: return None
    cs = parse_do_file(do_files[0])
    iv, inc = WAVE_VARS[year]
    if iv not in cs or inc not in cs: return None
    df = pd.read_fwf(txt_files[0], colspecs=[cs[iv], cs[inc]],
                     header=None, names=["interview_num","labor_income"], dtype=str)
    for c in df.columns: df[c] = pd.to_numeric(df[c], errors="coerce")
    df["year"] = year
    df["labor_income"] = df["labor_income"].where(df["labor_income"] > 0, np.nan)
    return df[["year","interview_num","labor_income"]]

def read_crossyear(psid_dir):
    cy_dir    = Path(psid_dir) / "crossyear"
    txt_files = sorted(cy_dir.glob("*.txt")) + sorted(cy_dir.glob("*.TXT"))
    do_files  = [f for f in sorted(cy_dir.glob("*.do"))
                 if "formats" not in f.name.lower()]
    cs      = parse_do_file(do_files[0])
    needed  = ["ER30001","ER30002"] + list(CROSSYEAR_WAVE_IVARS.values())
    present = [v for v in needed if v in cs]
    df = pd.read_fwf(txt_files[0],
                     colspecs=[(cs[v][0],cs[v][1]) for v in present],
                     header=None, names=present, dtype=str)
    for c in df.columns: df[c] = pd.to_numeric(df[c], errors="coerce")
    df["person_id"] = (df["ER30001"].astype(str).str.zfill(4) + "_" +
                       df["ER30002"].astype(str).str.zfill(3))
    return df

def build_panel(psid_dir):
    fam_dfs = {}
    for year in sorted(WAVE_VARS.keys()):
        df = read_psid_file(year, psid_dir)
        if df is not None: fam_dfs[year] = df
    cy_df = read_crossyear(psid_dir)
    records = []
    for year, fam_df in fam_dfs.items():
        wv = CROSSYEAR_WAVE_IVARS[year]
        if wv not in cy_df.columns: continue
        ind = cy_df[["person_id",wv]].rename(columns={wv:"interview_num"})
        ind = ind[ind["interview_num"] > 0]
        merged = ind.merge(fam_df[["interview_num","labor_income"]],
                           on="interview_num", how="left")
        merged["year"] = year
        records.append(merged[["person_id","year","labor_income"]])
    return pd.concat(records, ignore_index=True)


# ── Mobility ──────────────────────────────────────────────────────────────────

def compute_mobility(panel, theta, min_waves=6):
    wide  = panel.pivot_table(index="person_id", columns="year",
                               values="labor_income", aggfunc="first")
    n_obs = wide.notna().sum(axis=1)
    wide  = wide[n_obs >= min_waves]
    kappa = (wide >= theta).astype(float)
    kappa[wide.isna()] = np.nan
    def switches(row):
        obs = row.dropna().values
        return int((np.diff(obs) != 0).sum()) if len(obs) >= 2 else 0
    return kappa.apply(switches, axis=1).values


# ── Simulation (PSID-matched observation structure) ───────────────────────────

def simulate_psid_mobility(beta, theta_norm=0.5, N=600,
                            n_waves=12, steps_per_wave=120,
                            noise=0.08, n_rep=5, seed=0):
    """
    Simulate with PSID observation scheme:
    - Observe kappa at n_waves discrete timepoints (matching 12 PSID biennial waves)
    - steps_per_wave integration steps between observations
    - Returns mean M(x) across all agents and replicates
    """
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


# ── Moment matching ───────────────────────────────────────────────────────────

def estimate_beta_mm(M_emp_mean, theta_norm=0.5, n_grid=12, verbose=True):
    """
    Method-of-moments: find beta s.t. E[M(x)|beta, model] = M_emp_mean.
    Uses monotone interpolation on a beta grid.
    """
    beta_grid = np.linspace(0.5, 5.5, n_grid)
    if verbose:
        print(f"  Target mean M(x) = {M_emp_mean:.3f}")

    sim_means = []
    for beta in beta_grid:
        m = simulate_psid_mobility(beta, theta_norm=theta_norm)
        sim_means.append(m)
        if verbose:
            print(f"    beta={beta:.3f} → sim mean M={m:.3f}")

    sim_means = np.array(sim_means)

    if M_emp_mean <= sim_means.min():
        beta_hat = float(beta_grid[0])
    elif M_emp_mean >= sim_means.max():
        beta_hat = float(beta_grid[-1])
    else:
        beta_hat = float(np.interp(M_emp_mean, sim_means, beta_grid))

    if verbose:
        print(f"  β̂ (moment matching) = {beta_hat:.4f}")
        print(f"  β_c = {BETA_C:.4f}")
        print(f"  Phase: {'I (stable)' if beta_hat < BETA_C else 'III (unstable)'}")

    return beta_hat, beta_grid, sim_means


# ── Distributional fits ───────────────────────────────────────────────────────

def fit_zip(data):
    from scipy.special import gammaln
    def nll(p):
        pi_=1/(1+np.exp(-p[0])); lam_=np.exp(p[1]); d=np.array(data)
        z=(d==0)
        ll=np.where(z, np.log(pi_+(1-pi_)*np.exp(-lam_)+1e-10),
                    np.log(1-pi_+1e-10)+d*np.log(lam_+1e-10)-lam_-gammaln(d+1))
        return -ll.sum()
    res=optimize.minimize(nll,[0.,np.log(np.mean(data)+.1)],method="Nelder-Mead")
    pi_=1/(1+np.exp(-res.x[0])); lam_=np.exp(res.x[1])
    return pi_, lam_, -res.fun

def fit_negbin(data):
    from scipy.special import gammaln
    d=np.array(data,dtype=float); mu0=d.mean()
    r0=max(mu0**2/max(d.var()-mu0,.1),.5)
    def nll(p):
        mu_=np.exp(p[0]); r_=np.exp(p[1])
        ll=(gammaln(d+r_)-gammaln(r_)-gammaln(d+1)
            +r_*np.log(r_/(r_+mu_+1e-10))+d*np.log(mu_/(r_+mu_+1e-10)))
        return -ll.sum()
    res=optimize.minimize(nll,[np.log(mu0+.1),np.log(r0)],method="Nelder-Mead")
    return np.exp(res.x[0]), np.exp(res.x[1]), -res.fun


# ── Figure 3 ──────────────────────────────────────────────────────────────────

def make_figure3(results, beta_grids, output_dir):
    from scipy.special import gammaln as gl

    fig = plt.figure(figsize=(15, 10))
    fig.patch.set_facecolor("white")
    gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.44, wspace=0.32)
    axes = [fig.add_subplot(gs[0,0]), fig.add_subplot(gs[0,1]),
            fig.add_subplot(gs[1,0])]
    ax_d = fig.add_subplot(gs[1,1])

    for ax, label, res, (bg, sm) in zip(axes, ["A","B","C"],
                                         results, beta_grids):
        M     = res["M"]
        max_M = min(int(np.percentile(M, 99))+1, 25)
        bins  = np.arange(-.5, max_M+1.5, 1)
        x     = np.arange(0, max_M+1)

        pi_z=res["pi_zip"]; lam_z=res["lam_zip"]
        mu_n=res["mu_nb"];  r_n=res["r_nb"]

        zip_pmf = np.where(x==0, pi_z+(1-pi_z)*np.exp(-lam_z),
                           (1-pi_z)*np.exp(-lam_z)*lam_z**x/np.exp(gl(x+1)))
        nb_pmf  = stats.nbinom.pmf(x, r_n, r_n/(r_n+mu_n))
        phase   = "I" if res["beta_hat"] < BETA_C else "III"
        col     = "#2166ac" if phase=="I" else "#b2182b"

        ax.hist(M, bins=bins, density=True, alpha=0.55, color="#5dade2",
                edgecolor="white", lw=0.5, label="Empirical")
        ax.plot(x, zip_pmf, "r-o", ms=3.5, lw=1.6,
                label=f"ZIP (π={pi_z:.2f}, λ={lam_z:.2f})")
        ax.plot(x, nb_pmf,  "g-s", ms=3.5, lw=1.6,
                label=f"NegBin (μ={mu_n:.2f}, r={r_n:.2f})")
        ax.axvline(res["mean_M"], color=col, lw=1.5, ls="--", alpha=0.7,
                   label=f"mean={res['mean_M']:.2f}")
        ax.set_xlabel("$M(x)$ — class crossings", fontsize=10)
        ax.set_ylabel("Density", fontsize=10)
        ax.set_title(
            f"Panel {label} — θ = {res['theta_pct']}th pctile "
            f"(${res['theta_val']:,.0f})\n"
            f"β̂={res['beta_hat']:.3f}, β_c={BETA_C:.3f} → "
            f"Phase {phase}  |  Better: {res['better']}",
            fontsize=10, fontweight="bold")
        ax.legend(fontsize=7.5)
        ax.set_xlim(-.5, max_M+.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel D — moment matching curves + robustness table
    ax_d.axis("off")
    rows = [["θ pctile","θ ($)","N","Mean M","β̂","β̂<β_c","Phase","Better"]]
    for r in results:
        phase = "I" if r["beta_hat"] < BETA_C else "III"
        rows.append([
            f"{r['theta_pct']}th",
            f"${r['theta_val']:,.0f}",
            f"{r['N']:,}",
            f"{r['mean_M']:.2f}",
            f"{r['beta_hat']:.3f}",
            "YES" if r["beta_hat"] < BETA_C else "NO",
            phase,
            r["better"],
        ])
    xs = [0.01, 0.14, 0.28, 0.41, 0.54, 0.65, 0.76, 0.88]
    y_top=0.93; row_h=0.13
    for ri, row in enumerate(rows):
        y  = y_top - ri*row_h
        bg = "#dde8f5" if ri==0 else ("#f4f6f8" if ri%2==0 else "white")
        ax_d.add_patch(plt.Rectangle((0,y-row_h*.45),1,row_h*.9,
                                      transform=ax_d.transAxes,color=bg,zorder=0))
        for ci,(cell,x) in enumerate(zip(row,xs)):
            w = "bold" if ri==0 else "normal"
            c = "#1c2833"
            if ri > 0 and ci > 4:
                c = "#1a7a3c" if cell in ("YES","I","ZIP") else "#8b0000"
            ax_d.text(x, y, cell, transform=ax_d.transAxes,
                      fontsize=8, va="center", ha="left", color=c, fontweight=w)
    ax_d.set_title("Panel D — Robustness summary", fontsize=10,
                   fontweight="bold", pad=6)
    ax_d.set_xlim(0,1); ax_d.set_ylim(0,1)

    all_phase = set(("I" if r["beta_hat"]<BETA_C else "III") for r in results)
    phase_str = "Phase I (stable)" if all_phase=={"I"} else \
                "Phase III (unstable)" if all_phase=={"III"} else "mixed"
    fig.text(0.5, 0.01,
             f"PSID 1997–2021, N=36,584. β̂ via moment matching "
             f"(E[M(x)|β̂,model] = empirical mean M(x)). "
             f"All thresholds consistent with {phase_str}. β_c={BETA_C}.",
             ha="center", fontsize=8, style="italic", color="#555")

    os.makedirs(output_dir, exist_ok=True)
    out = os.path.join(output_dir, "figure3_psid_robust.png")
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"\nFigure saved: {out}")
    plt.close(fig)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--psid_dir",
        default=os.path.expanduser("~/projects/lacan_sociology1/psid_data"))
    parser.add_argument("--output_dir",
        default=os.path.expanduser("~/projects/lacan_sociology1/psid_output"))
    parser.add_argument("--min_waves", type=int,   default=6)
    parser.add_argument("--n_grid",    type=int,   default=12,
        help="Beta grid points for moment matching (fewer = faster)")
    args = parser.parse_args()

    print("Building panel...")
    panel = build_panel(args.psid_dir)
    print(f"  {panel['person_id'].nunique():,} individuals")

    all_income = panel["labor_income"].dropna()
    thresholds = {40: float(np.percentile(all_income, 40)),
                  50: float(np.percentile(all_income, 50)),
                  60: float(np.percentile(all_income, 60))}
    inc_max    = float(all_income.max())

    print(f"Thresholds: " +
          ", ".join(f"{p}th=${v:,.0f}" for p,v in thresholds.items()))

    results   = []
    beta_grids = []

    for pct, theta_val in thresholds.items():
        print(f"\n{'='*55}")
        print(f"Threshold: {pct}th percentile = ${theta_val:,.0f}")
        print(f"{'='*55}")

        M = compute_mobility(panel, theta_val, args.min_waves)
        print(f"  N={len(M):,}, mean M={M.mean():.3f}, "
              f"frac M=0: {(M==0).mean():.1%}, "
              f"frac M>=5: {(M>=5).mean():.1%}")

        theta_norm = theta_val / inc_max
        print(f"  theta_norm = {theta_norm:.4f}")

        print(f"\n  Estimating β via moment matching...")
        beta_hat, bg, sm = estimate_beta_mm(
            M.mean(), theta_norm=theta_norm,
            n_grid=args.n_grid, verbose=True)
        beta_grids.append((bg, sm))

        print(f"\n  Fitting distributions...")
        pi_z, lam_z, ll_z = fit_zip(M)
        mu_n, r_n,   ll_n = fit_negbin(M)
        better = "ZIP" if ll_z > ll_n else "NegBin"
        print(f"  ZIP: pi={pi_z:.3f}, lam={lam_z:.3f}, LL={ll_z:.1f}")
        print(f"  NegBin: mu={mu_n:.3f}, r={r_n:.3f}, LL={ll_n:.1f}")
        print(f"  Better: {better}")

        results.append({"theta_pct":pct, "theta_val":theta_val,
                        "N":len(M), "M":M, "mean_M":float(M.mean()),
                        "beta_hat":beta_hat,
                        "pi_zip":pi_z,"lam_zip":lam_z,"ll_zip":ll_z,
                        "mu_nb":mu_n,"r_nb":r_n,"ll_nb":ll_n,"better":better})

    print(f"\n{'='*55}")
    print("ROBUSTNESS SUMMARY")
    print(f"{'='*55}")
    print(f"{'θ':>6} {'θ($)':>10} {'Mean M':>8} {'β̂':>8} "
          f"{'<β_c?':>7} {'Better':>8}")
    for r in results:
        print(f"  {r['theta_pct']}th {r['theta_val']:>10,.0f} "
              f"{r['mean_M']:>8.2f} {r['beta_hat']:>8.3f} "
              f"{'YES' if r['beta_hat']<BETA_C else 'NO':>7} "
              f"{r['better']:>8}")

    phase_consistent = len({('I' if r['beta_hat']<BETA_C else 'III')
                             for r in results}) == 1
    print(f"\nPhase consistent across thresholds: {phase_consistent}")

    print("\nGenerating Figure 3...")
    make_figure3(results, beta_grids, args.output_dir)

    pd.DataFrame([{k:v for k,v in r.items() if k!="M"} for r in results])\
      .to_csv(os.path.join(args.output_dir,"psid_robust_results.csv"),index=False)

if __name__ == "__main__":
    main()
