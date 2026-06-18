"""
nlsy97_pipeline.py
------------------
NLSY97 calibration pipeline for the structural asymmetry paper.

NLSY97 follows ~8,984 individuals born 1980-84, surveyed annually
1997-2011 then biennially through 2023. 21 rounds total.

Framework mapping:
  agent x      = NLSY97 respondent
  r(x,t)       = total wage/salary income in survey round t
  θ            = median income across all respondents and rounds
  κ(x,t)       = Rich (r≥θ) vs Poor (r<θ)
  M(x)         = number of class boundary crossings across rounds

Key difference from PSID: NLSY97 is a cohort study (born 1980-84),
so everyone enters the labor market during the observation window.
Early rounds (1997-2001) have many zeroes — respondents are 16-20.
We use rounds from 2002 onward when most are working age.
"""

import os, re, argparse
import numpy as np
import pandas as pd
from scipy import stats, optimize
from scipy.special import gammaln
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings("ignore")

ALPHA_SIM = 1.50
B_SIM     = 0.80
CROWDING  = 0.30
BETA_C    = ALPHA_SIM / B_SIM  # 1.875


# ── Parse NLSY97 CSV ──────────────────────────────────────────────────────────

def parse_nlsy97_csv(csv_path, cdb_path):
    """
    Parse NLSY97 CSV and codebook.
    Returns long-format panel: (person_id, year, income)
    """
    print(f"Reading {csv_path}...")
    df = pd.read_csv(csv_path, header=0)
    print(f"  Shape: {df.shape}")

    # Parse codebook to get variable → (name, year) mapping
    var_map = parse_codebook(cdb_path)
    print(f"  Parsed {len(var_map)} variables from codebook")

    # Rename columns using codebook
    rename = {}
    for col in df.columns:
        # Convert column name format: R0000100 → R00001.00
        col_key = col[0] + col[1:6] + '.' + col[6:8] if len(col) == 8 else col
        if col_key in var_map:
            rename[col] = var_map[col_key]

    # Find PUBID column
    pubid_col = df.columns[0]  # Always first column

    # Find income columns: YINC-1700 across all years
    income_cols = {}
    for col in df.columns:
        col_key = col[0] + col[1:6] + '.' + col[6:8] if len(col) == 8 else col
        if col_key in var_map:
            name, year = var_map[col_key]
            if "YINC-1700" in name or "YINC-1800" in name or \
               "CV_INCOME_FAMILY" in name or "CV_INCOME_GROSS" in name:
                if year not in income_cols:
                    income_cols[year] = []
                income_cols[year].append(col)

    print(f"  Income variables found for years: {sorted(income_cols.keys())}")

    # Build long panel
    records = []
    for year, cols in sorted(income_cols.items()):
        # Prefer YINC-1700 (actual) over YINC-1800 (estimated)
        # Use first available income col for this year
        inc_col = cols[0]
        wave_df = df[[pubid_col, inc_col]].copy()
        wave_df.columns = ["person_id", "income"]
        wave_df["year"] = year
        # Recode negative values as missing
        # -1=Refusal, -2=DontKnow, -3=Invalid, -4=ValidSkip, -5=NonInterview
        wave_df["income"] = wave_df["income"].where(wave_df["income"] >= 0, np.nan)
        records.append(wave_df)

    panel = pd.concat(records, ignore_index=True)
    print(f"  Panel: {len(panel):,} records, "
          f"{panel['person_id'].nunique():,} individuals, "
          f"{panel['year'].nunique()} waves")
    return panel


def parse_codebook(cdb_path):
    """
    Parse .cdb file to extract R-number → (variable_name, survey_year).
    """
    var_map = {}
    with open(cdb_path, "r", errors="replace") as f:
        content = f.read()

    # Pattern: R04902.00    [YINC-1700]    Survey Year: 1997
    pattern = re.compile(
        r'((?:R|S|T|U)\d+\.\d+)\s+\[([^\]]+)\].*?Survey Year:\s*(\d{4})',
        re.DOTALL)
    for m in pattern.finditer(content):
        rnum = m.group(1)
        name = m.group(2).strip()
        year = int(m.group(3))
        var_map[rnum] = (name, year)

    return var_map


# ── Mobility computation ──────────────────────────────────────────────────────

def compute_mobility(panel, min_waves=6, start_year=2002):
    """
    Compute M(x). Use rounds from start_year onward (working-age sample).
    """
    panel = panel[panel["year"] >= start_year].copy()
    print(f"  Using rounds {start_year}+: {panel['year'].nunique()} waves")

    wide  = panel.pivot_table(index="person_id", columns="year",
                               values="income", aggfunc="first")
    n_obs = wide.notna().sum(axis=1)
    wide  = wide[n_obs >= min_waves]
    print(f"  Individuals with ≥{min_waves} waves (income observed): {len(wide):,}")

    # Threshold: median of all positive income observations
    all_inc = panel["income"].dropna()
    all_inc = all_inc[all_inc > 0]
    theta   = float(all_inc.median())
    print(f"  Threshold θ (median income): ${theta:,.0f}")

    kappa = (wide >= theta).astype(float)
    kappa[wide.isna()] = np.nan

    def switches(row):
        obs = row.dropna().values
        return int((np.diff(obs) != 0).sum()) if len(obs) >= 2 else 0

    M = kappa.apply(switches, axis=1).values
    print(f"  Mean M(x) = {M.mean():.3f}, "
          f"frac M=0: {(M==0).mean():.1%}, "
          f"frac M≥5: {(M>=5).mean():.1%}")

    return M, theta, wide, kappa


# ── Simulation + moment matching (identical to PSID pipeline) ─────────────────

def simulate_mobility(beta, theta_norm=0.5, N=600,
                       n_waves=12, steps_per_wave=120,
                       noise=0.08, n_rep=5, seed=0):
    rng = np.random.default_rng(seed)
    dt  = 0.05
    all_mob = []
    for rep in range(n_rep):
        r = np.concatenate([
            rng.uniform(0.05, max(0.06, theta_norm-0.05), N//2),
            rng.uniform(min(0.94, theta_norm+0.05), 0.95, N//2)
        ])
        kappa     = (r >= theta_norm).astype(int)
        kappa_obs = []
        for wave in range(n_waves):
            for _ in range(steps_per_wave):
                rich = (kappa==1); poor = ~rich
                rb_r = r[rich].mean() if rich.sum()>0 else min(0.95,theta_norm+0.3)
                rb_p = r[poor].mean() if poor.sum()>0 else max(0.05,theta_norm-0.3)
                phi  = np.where(rich, beta*(rb_p-rb_r), beta*(rb_r-rb_p))
                r_tgt= np.where(rich,
                                min(0.95,theta_norm+0.3)-CROWDING*(rich.sum()/N),
                                max(0.05,theta_norm-0.3))
                drift= ALPHA_SIM*(r_tgt-r)+B_SIM*phi
                r    = np.clip(r+dt*drift+noise*rng.standard_normal(N)*np.sqrt(dt),
                               0,1)
                kappa= (r>=theta_norm).astype(int)
            kappa_obs.append(kappa.copy())
        kappa_arr = np.array(kappa_obs)
        mob       = (np.diff(kappa_arr,axis=0)!=0).sum(axis=0)
        all_mob.extend(mob.tolist())
    return float(np.mean(all_mob))


def estimate_beta(M_emp, theta_norm, n_waves, n_grid=12, verbose=True):
    beta_grid = np.linspace(0.3, 5.5, n_grid)
    if verbose:
        print(f"  Target mean M(x) = {M_emp:.3f}, theta_norm={theta_norm:.4f}")

    sim_means = []
    for beta in beta_grid:
        m = simulate_mobility(beta, theta_norm=theta_norm, n_waves=n_waves)
        sim_means.append(m)
        if verbose:
            print(f"    beta={beta:.3f} → sim M={m:.3f}")

    sim_means = np.array(sim_means)
    in_range  = (M_emp > sim_means.min()) and (M_emp < sim_means.max())

    if not in_range:
        beta_hat = float(beta_grid[0] if M_emp < sim_means.min()
                         else beta_grid[-1])
        status   = "NOT IDENTIFIED"
    else:
        beta_hat = float(np.interp(M_emp, sim_means, beta_grid))
        idx   = np.clip(np.searchsorted(beta_grid, beta_hat), 1, len(beta_grid)-2)
        slope = (sim_means[idx+1]-sim_means[idx-1])/(beta_grid[idx+1]-beta_grid[idx-1])
        iq    = abs(slope)/(sim_means.max()-sim_means.min()+1e-6)
        status= "IDENTIFIED" if iq > 0.05 else "WEAKLY IDENTIFIED"

    phase = "I (stable)" if beta_hat < BETA_C else "III (unstable)"
    if verbose:
        print(f"  β̂={beta_hat:.4f}, β_c={BETA_C:.4f} → {phase} | {status}")

    return beta_hat, sim_means, beta_grid, status, in_range


# ── Distributional fits ───────────────────────────────────────────────────────

def fit_zip(data):
    def nll(p):
        pi_=1/(1+np.exp(-p[0])); lam_=np.exp(p[1]); d=np.array(data)
        z=(d==0)
        ll=np.where(z,np.log(pi_+(1-pi_)*np.exp(-lam_)+1e-10),
                    np.log(1-pi_+1e-10)+d*np.log(lam_+1e-10)-lam_-gammaln(d+1))
        return -ll.sum()
    res=optimize.minimize(nll,[0.,np.log(np.mean(data)+.1)],method="Nelder-Mead")
    pi_=1/(1+np.exp(-res.x[0])); lam_=np.exp(res.x[1])
    return pi_, lam_, -res.fun

def fit_negbin(data):
    d=np.array(data,dtype=float); mu0=d.mean()
    r0=max(mu0**2/max(d.var()-mu0,.1),.5)
    def nll(p):
        mu_=np.exp(p[0]); r_=np.exp(p[1])
        ll=(gammaln(d+r_)-gammaln(r_)-gammaln(d+1)
            +r_*np.log(r_/(r_+mu_+1e-10))+d*np.log(mu_/(r_+mu_+1e-10)))
        return -ll.sum()
    res=optimize.minimize(nll,[np.log(mu0+.1),np.log(r0)],method="Nelder-Mead")
    return np.exp(res.x[0]), np.exp(res.x[1]), -res.fun


# ── Figure ────────────────────────────────────────────────────────────────────

def make_figure(M, theta, beta_hat, beta_grid, sim_means,
                pi_z, lam_z, ll_z, mu_n, r_n, ll_n,
                better, status, output_dir):

    fig = plt.figure(figsize=(12, 5))
    fig.patch.set_facecolor("white")
    gs  = gridspec.GridSpec(1, 2, figure=fig, wspace=0.32)
    ax1 = fig.add_subplot(gs[0,0])
    ax2 = fig.add_subplot(gs[0,1])

    phase   = "I (stable)" if beta_hat < BETA_C else "III (unstable)"
    max_M   = min(int(np.percentile(M,99))+1, 25)
    bins    = np.arange(-.5, max_M+1.5, 1)
    x       = np.arange(0, max_M+1)
    zip_pmf = np.where(x==0, pi_z+(1-pi_z)*np.exp(-lam_z),
                       (1-pi_z)*np.exp(-lam_z)*lam_z**x/np.exp(gammaln(x+1)))
    nb_pmf  = stats.nbinom.pmf(x, r_n, r_n/(r_n+mu_n))

    # Panel A: M(x) distribution
    ax1.hist(M, bins=bins, density=True, alpha=0.55, color="#5dade2",
             edgecolor="white", lw=0.5, label="Empirical")
    ax1.plot(x, zip_pmf, "r-o", ms=3.5, lw=1.6,
             label=f"ZIP (π={pi_z:.2f}, λ={lam_z:.2f}, LL={ll_z:.0f})")
    ax1.plot(x, nb_pmf,  "g-s", ms=3.5, lw=1.6,
             label=f"NegBin (μ={mu_n:.2f}, r={r_n:.2f}, LL={ll_n:.0f})")
    ax1.set_xlabel("$M(x)$ — class boundary crossings", fontsize=11)
    ax1.set_ylabel("Density", fontsize=11)
    ax1.set_title(
        f"Panel A — NLSY97 Mobility Distribution\n"
        f"β̂={beta_hat:.3f}, β_c={BETA_C:.3f} → {phase}\n"
        f"N={len(M):,}, θ=${theta:,.0f}, Better fit: {better}",
        fontsize=10, fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.set_xlim(-.5, max_M+.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: calibration curve
    ax2.plot(beta_grid/BETA_C, sim_means, color="#5dade2", lw=2.0,
             label=r"$E[M(x)|\beta]$ (simulated)")
    ax2.axhline(np.mean(M), color="black", lw=1.2, ls="--", alpha=0.7,
                label=f"Empirical mean M={np.mean(M):.2f}")
    if status != "NOT IDENTIFIED":
        ax2.axvline(beta_hat/BETA_C, color="#2166ac", lw=1.5, ls=":",
                    label=f"β̂={beta_hat:.3f}")
        ax2.scatter([beta_hat/BETA_C], [np.mean(M)], color="#2166ac", s=60, zorder=5)
    ax2.axvline(1.0, color="grey", lw=1.0, ls="-", alpha=0.4, label="β_c")
    ax2.set_xlabel(r"$\beta/\beta_c$", fontsize=11)
    ax2.set_ylabel(r"$E[M(x)|\beta]$", fontsize=11)
    ax2.set_title(f"Panel B — Calibration curve\nStatus: {status}",
                  fontsize=10, fontweight="bold")
    ax2.legend(fontsize=8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("NLSY97 Calibration (born 1980–84, waves 2002–2023)",
                 fontsize=11, fontweight="bold", y=1.02)

    os.makedirs(output_dir, exist_ok=True)
    out = os.path.join(output_dir, "figure_nlsy97.png")
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"\nFigure saved: {out}")
    plt.close(fig)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv",  required=True, help="Path to NLSY97 CSV file")
    parser.add_argument("--cdb",  required=True, help="Path to NLSY97 .cdb file")
    parser.add_argument("--output_dir",
        default=os.path.expanduser("~/projects/lacan_sociology1/nlsy97_output"))
    parser.add_argument("--min_waves",  type=int,   default=6)
    parser.add_argument("--start_year", type=int,   default=2002)
    parser.add_argument("--n_grid",     type=int,   default=12)
    args = parser.parse_args()

    panel = parse_nlsy97_csv(args.csv, args.cdb)

    print("\nComputing mobility...")
    M, theta, wide, kappa = compute_mobility(
        panel, min_waves=args.min_waves, start_year=args.start_year)

    n_waves    = wide.shape[1]
    all_inc    = panel["income"].dropna()
    all_inc    = all_inc[all_inc > 0]
    p5         = float(np.percentile(all_inc, 5))
    p95        = float(np.percentile(all_inc, 95))
    theta_norm = float(np.clip((theta - p5)/(p95 - p5), 0.15, 0.85))
    print(f"  theta_norm = {theta_norm:.4f}")

    print("\nEstimating β via moment matching...")
    beta_hat, sim_means, beta_grid, status, in_range = estimate_beta(
        M.mean(), theta_norm, n_waves=n_waves-1,
        n_grid=args.n_grid, verbose=True)

    print("\nFitting distributions...")
    pi_z, lam_z, ll_z = fit_zip(M)
    mu_n, r_n,   ll_n = fit_negbin(M)
    better = "ZIP" if ll_z > ll_n else "NegBin"
    print(f"  ZIP: pi={pi_z:.3f}, lam={lam_z:.3f}, LL={ll_z:.1f}")
    print(f"  NegBin: mu={mu_n:.3f}, r={r_n:.3f}, LL={ll_n:.1f}")
    print(f"  Better: {better}")

    print("\nGenerating figure...")
    make_figure(M, theta, beta_hat, beta_grid, sim_means,
                pi_z, lam_z, ll_z, mu_n, r_n, ll_n,
                better, status, args.output_dir)

    # Save results
    os.makedirs(args.output_dir, exist_ok=True)
    pd.DataFrame({"M": M}).to_csv(
        os.path.join(args.output_dir, "nlsy97_mobility.csv"), index=False)

    print(f"\n{'='*50}")
    print("NLSY97 RESULTS")
    print(f"{'='*50}")
    print(f"N:          {len(M):,}")
    print(f"Theta:      ${theta:,.0f}")
    print(f"Beta_hat:   {beta_hat:.4f}")
    print(f"Beta_c:     {BETA_C:.4f}")
    print(f"Phase:      {'I (stable)' if beta_hat < BETA_C else 'III (unstable)'}")
    print(f"Status:     {status}")
    print(f"Mean M(x):  {M.mean():.3f}")
    print(f"Frac M=0:   {(M==0).mean():.1%}")
    print(f"Frac M≥5:   {(M>=5).mean():.1%}")
    print(f"Better fit: {better}")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
