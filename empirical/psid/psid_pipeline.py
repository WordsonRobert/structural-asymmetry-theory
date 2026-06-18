"""
psid_pipeline_v3.py
-------------------
Fixes:
- parse_do_file now handles multiple vars per line (was missing ER30001 etc.)
- 2021 income var corrected to ER81471 (R2 LABOR INCOME 2019, RP)
- 2021 interview var ER78002 confirmed
"""

import os, re, argparse
import numpy as np
import pandas as pd
from pathlib import Path
from scipy import stats
from scipy.optimize import minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")

WAVE_VARS = {
    # (family_interview_id_var, income_var)
    1997: ("ER10002", "ER12069"),
    1999: ("ER13002", "ER16463"),
    2001: ("ER17002", "ER20456"),
    2003: ("ER21002", "ER24099"),
    2005: ("ER25002", "ER27931"),
    2007: ("ER36002", "ER40876"),
    2009: ("ER42002", "ER46935"),
    2011: ("ER47302", "ER52343"),
    2013: ("ER53002", "ER58152"),
    2015: ("ER60002", "ER65349"),
    2017: ("ER66002", "ER71426"),
    2019: ("ER72002", "ER77448"),
    2021: ("ER78002", "ER81471"),
}

CROSSYEAR_WAVE_IVARS = {
    1997: "ER33401",
    1999: "ER33501",
    2001: "ER33601",
    2003: "ER33701",
    2005: "ER33801",
    2007: "ER33901",
    2009: "ER34001",
    2011: "ER34101",
    2013: "ER34201",
    2015: "ER34301",
    2017: "ER34501",
    2019: "ER34701",
    2021: "ER34901",
}


def parse_do_file(do_path):
    """
    Parse PSID .do file. Handles multiple var definitions per line,
    'long' keyword prefix, and both infix/colspecs formats.
    """
    colspecs = {}
    with open(do_path, "r", errors="replace") as f:
        content = f.read()

    # Remove 'long' keyword which prefixes some variable definitions
    content = re.sub(r'\blong\b\s+(?=ER\d)', '', content)

    # Match all occurrences of: VARNAME   start - end
    # This handles multiple vars per line
    pattern = re.compile(r'\b((?:ER|V)\d+\w*)\s+(\d+)\s*-\s*(\d+)')
    for match in pattern.finditer(content):
        varname = match.group(1)
        start   = int(match.group(2)) - 1  # 0-indexed
        end     = int(match.group(3))
        colspecs[varname] = (start, end)

    return colspecs


def read_psid_file(year, psid_dir):
    fam_dir   = Path(psid_dir) / f"fam{year}"
    txt_files = list(fam_dir.glob("*.txt")) + list(fam_dir.glob("*.TXT"))
    do_files  = list(fam_dir.glob("*.do"))  + list(fam_dir.glob("*.DO"))

    if not txt_files or not do_files:
        print(f"  Warning: missing files in {fam_dir}")
        return None

    txt_path = txt_files[0]
    do_path  = do_files[0]
    print(f"  Reading {year}: {txt_path.name}")

    colspecs = parse_do_file(do_path)
    ivar, incvar = WAVE_VARS[year]

    if ivar not in colspecs:
        print(f"    Warning: interview var {ivar} not found in {year}")
        return None
    if incvar not in colspecs:
        print(f"    Warning: income var {incvar} not found in {year}")
        return None

    needed       = [ivar, incvar]
    colspec_list = [(colspecs[v][0], colspecs[v][1]) for v in needed]

    df = pd.read_fwf(txt_path, colspecs=colspec_list, header=None,
                     names=needed, dtype=str)
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.rename(columns={ivar: "interview_num", incvar: "labor_income"})
    df["year"] = year
    df["labor_income"] = df["labor_income"].where(df["labor_income"] > 0, np.nan)

    return df[["year", "interview_num", "labor_income"]]


def read_crossyear(psid_dir):
    cy_dir    = Path(psid_dir) / "crossyear"
    txt_files = list(cy_dir.glob("*.txt")) + list(cy_dir.glob("*.TXT"))
    do_files  = list(cy_dir.glob("*.do"))  + list(cy_dir.glob("*.DO"))

    txt_path = txt_files[0]
    do_path  = do_files[0]
    print(f"  Reading cross-year file: {txt_path.name}")

    colspecs = parse_do_file(do_path)
    print(f"  Parsed {len(colspecs)} variables from cross-year do file")

    id_vars   = ["ER30001", "ER30002"]
    wave_vars = list(CROSSYEAR_WAVE_IVARS.values())
    needed    = id_vars + wave_vars
    present   = [v for v in needed if v in colspecs]
    missing   = set(needed) - set(present)

    if missing:
        print(f"  Missing {len(missing)} vars: {sorted(missing)[:6]}")
    if not present:
        raise ValueError("No required variables found — check parse_do_file output")

    print(f"  Found {len(present)}/{len(needed)} required vars")

    colspec_list = [(colspecs[v][0], colspecs[v][1]) for v in present]
    df = pd.read_fwf(txt_path, colspecs=colspec_list, header=None,
                     names=present, dtype=str)
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "ER30001" in df.columns and "ER30002" in df.columns:
        df["person_id"] = (df["ER30001"].astype(str).str.zfill(4) + "_" +
                           df["ER30002"].astype(str).str.zfill(3))
    else:
        df["person_id"] = df.index.astype(str)

    print(f"  Cross-year: {len(df):,} individuals")
    return df


def build_panel(psid_dir):
    print("\nReading family files...")
    fam_dfs = {}
    for year in sorted(WAVE_VARS.keys()):
        df = read_psid_file(year, psid_dir)
        if df is not None:
            fam_dfs[year] = df

    print(f"\n  Read {len(fam_dfs)} waves: {sorted(fam_dfs.keys())}")

    print("\nReading cross-year individual file...")
    cy_df = read_crossyear(psid_dir)

    print("\nBuilding panel...")
    records = []
    for year, fam_df in fam_dfs.items():
        wave_ivar = CROSSYEAR_WAVE_IVARS.get(year)
        if wave_ivar not in cy_df.columns:
            print(f"  Skipping {year}: {wave_ivar} not in cross-year")
            continue
        ind = cy_df[["person_id", wave_ivar]].rename(
                  columns={wave_ivar: "interview_num"})
        ind = ind[ind["interview_num"] > 0]
        merged = ind.merge(fam_df[["interview_num", "labor_income"]],
                           on="interview_num", how="left")
        merged["year"] = year
        records.append(merged[["person_id", "year", "labor_income"]])
        print(f"  {year}: {len(merged):,} person-wave records")

    panel = pd.concat(records, ignore_index=True)
    print(f"\n  Panel: {len(panel):,} records, "
          f"{panel['person_id'].nunique():,} unique individuals")
    return panel


def compute_mobility(panel, min_waves=6):
    wide  = panel.pivot_table(index="person_id", columns="year",
                               values="labor_income", aggfunc="first")
    n_obs = wide.notna().sum(axis=1)
    wide  = wide[n_obs >= min_waves]
    print(f"  Individuals >= {min_waves} waves: {len(wide):,}")

    theta = panel["labor_income"].dropna().median()
    print(f"  Theta (median income): ${theta:,.0f}")

    kappa = (wide >= theta).astype(float)
    kappa[wide.isna()] = np.nan

    def switches(row):
        obs = row.dropna().values
        return int((np.diff(obs) != 0).sum()) if len(obs) >= 2 else 0

    mob = kappa.apply(switches, axis=1)
    mob_df = pd.DataFrame({
        "person_id":   wide.index,
        "M":           mob.values,
        "n_waves":     n_obs[wide.index].values,
        "mean_income": wide.mean(axis=1).values,
        "theta":       theta,
    })
    return mob_df, theta, wide, kappa


def estimate_beta(kappa, theta):
    vals = kappa.values
    total = cross = 0
    for i in range(vals.shape[1] - 1):
        c1, c2 = vals[:, i], vals[:, i+1]
        mask    = ~(np.isnan(c1) | np.isnan(c2))
        total  += mask.sum()
        cross  += (c1[mask] != c2[mask]).sum()
    rate = cross / max(total, 1)
    beta = rate / (theta / 1e5)
    return beta, rate


def fit_zip(data):
    from scipy.special import gammaln
    def nll(p):
        pi_ = 1/(1+np.exp(-p[0])); lam_ = np.exp(p[1]); d = np.array(data)
        z   = (d==0)
        ll  = np.where(z, np.log(pi_+(1-pi_)*np.exp(-lam_)+1e-10),
                       np.log(1-pi_+1e-10)+d*np.log(lam_+1e-10)-lam_-gammaln(d+1))
        return -ll.sum()
    res = minimize(nll, [0., np.log(np.mean(data)+.1)], method="Nelder-Mead")
    pi_ = 1/(1+np.exp(-res.x[0])); lam_ = np.exp(res.x[1])
    return pi_, lam_, -res.fun

def fit_negbin(data):
    from scipy.special import gammaln
    d = np.array(data, dtype=float); mu0 = d.mean()
    r0 = max(mu0**2/max(d.var()-mu0,.1),.5)
    def nll(p):
        mu_ = np.exp(p[0]); r_ = np.exp(p[1])
        ll  = (gammaln(d+r_)-gammaln(r_)-gammaln(d+1)
               +r_*np.log(r_/(r_+mu_+1e-10))+d*np.log(mu_/(r_+mu_+1e-10)))
        return -ll.sum()
    res = minimize(nll, [np.log(mu0+.1), np.log(r0)], method="Nelder-Mead")
    return np.exp(res.x[0]), np.exp(res.x[1]), -res.fun


def make_figure3(mob_df, theta, beta_est, beta_c, output_dir):
    M     = mob_df["M"].values
    max_M = min(int(np.percentile(M, 99))+1, 30)
    bins  = np.arange(-.5, max_M+1.5, 1)

    print("  Fitting ZIP..."); pi_z, lam_z, ll_z = fit_zip(M)
    print(f"    pi={pi_z:.3f}, lambda={lam_z:.3f}, LL={ll_z:.1f}")
    print("  Fitting NegBin..."); mu_n, r_n, ll_n = fit_negbin(M)
    print(f"    mu={mu_n:.3f}, r={r_n:.3f}, LL={ll_n:.1f}")

    from scipy.special import gammaln as gl
    x       = np.arange(0, max_M+1)
    zip_pmf = np.where(x==0, pi_z+(1-pi_z)*np.exp(-lam_z),
                       (1-pi_z)*np.exp(-lam_z)*lam_z**x/np.exp(gl(x+1)))
    nb_pmf  = stats.nbinom.pmf(x, r_n, r_n/(r_n+mu_n))
    phase   = "I (stable)" if beta_est < beta_c else "III (unstable)"
    better  = "ZIP" if ll_z > ll_n else "NegBin"

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("white")
    ax.hist(M, bins=bins, density=True, alpha=0.55, color="#5dade2",
            edgecolor="white", lw=0.5, label="Empirical M(x)")
    ax.plot(x, zip_pmf, "r-o", ms=4, lw=1.8,
            label=f"ZIP (π={pi_z:.2f}, λ={lam_z:.2f}, LL={ll_z:.0f})")
    ax.plot(x, nb_pmf,  "g-s", ms=4, lw=1.8,
            label=f"NegBin (μ={mu_n:.2f}, r={r_n:.2f}, LL={ll_n:.0f})")
    ax.set_xlabel("$M(x)$ — class boundary crossings per individual", fontsize=12)
    ax.set_ylabel("Density", fontsize=12)
    ax.set_title(
        f"Figure 3 — PSID Mobility Distribution (1997–2021)\n"
        f"β_est={beta_est:.3f}, β_c={beta_c:.3f} → Phase {phase}  |  Better fit: {better}",
        fontsize=11, fontweight="bold")
    ax.legend(fontsize=9)
    ax.set_xlim(-.5, max_M+.5)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.text(0.5, -0.02,
             f"N={len(M):,}, θ=${theta:,.0f} (median income), min 6 waves.",
             ha="center", fontsize=8, style="italic", color="#555")

    os.makedirs(output_dir, exist_ok=True)
    out = os.path.join(output_dir, "figure3_psid_mobility.png")
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  Saved: {out}")
    plt.close(fig)
    return ll_z, ll_n, better


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--psid_dir",
        default=os.path.expanduser("~/projects/lacan_sociology1/psid_data"))
    parser.add_argument("--output_dir",
        default=os.path.expanduser("~/projects/lacan_sociology1/psid_output"))
    parser.add_argument("--min_waves", type=int,   default=6)
    parser.add_argument("--beta_c",    type=float, default=1.875)
    args = parser.parse_args()

    print(f"PSID dir:   {args.psid_dir}")
    print(f"Output dir: {args.output_dir}")

    panel  = build_panel(args.psid_dir)

    print("\nComputing M(x)...")
    mob_df, theta, wide, kappa = compute_mobility(panel, args.min_waves)

    print("\nEstimating beta...")
    beta_est, rate = estimate_beta(kappa, theta)
    print(f"  Cross-class rate: {rate:.4f}")
    print(f"  Beta estimate:    {beta_est:.4f}")
    print(f"  Beta_c (theory):  {args.beta_c:.4f}")
    print(f"  Phase: {'I (stable)' if beta_est < args.beta_c else 'III (unstable)'}")

    print("\nGenerating Figure 3...")
    ll_z, ll_n, better = make_figure3(
        mob_df, theta, beta_est, args.beta_c, args.output_dir)

    mob_path = os.path.join(args.output_dir, "psid_mobility.csv")
    mob_df.to_csv(mob_path, index=False)

    print("\n" + "="*50)
    print("RESULTS")
    print("="*50)
    print(f"N:             {len(mob_df):,}")
    print(f"Theta:         ${theta:,.0f}")
    print(f"Beta:          {beta_est:.4f}")
    print(f"Beta_c:        {args.beta_c:.4f}")
    print(f"Mean M(x):     {mob_df['M'].mean():.2f}")
    print(f"Frac M=0:      {(mob_df['M']==0).mean():.1%}")
    print(f"Frac M>=5:     {(mob_df['M']>=5).mean():.1%}")
    print(f"Better fit:    {better}")
    print("="*50)

if __name__ == "__main__":
    main()
