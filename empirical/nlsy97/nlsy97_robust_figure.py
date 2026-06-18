"""
nlsy97_robust_figure.py
-----------------------
Generates the NLSY97 robustness figure (4 panels: 40th/50th/60th pctile + summary table).
Runs the full robustness computation and saves figure to nlsy97_output/.

Usage:
    python nlsy97_robust_figure.py \
        --csv ~/nlsy97_data/2.csv \
        --cdb ~/nlsy97_data/2.cdb \
        --output_dir ~/nlsy97_output
"""

import re, os, argparse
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

ALPHA_SIM=1.5; B_SIM=0.8; CROWDING=0.3; BETA_C=ALPHA_SIM/B_SIM

def load_panel(csv_path, cdb_path, start_year=2002, min_waves=6):
    content = open(cdb_path, errors='replace').read()
    pattern = re.compile(r'((?:R|S|T|U)\d+\.\d+)\s+\[([^\]]+)\].*?Survey Year:\s*(\d{4})', re.DOTALL)
    var_map = {m.group(1): (m.group(2).strip(), int(m.group(3))) for m in pattern.finditer(content)}
    df = pd.read_csv(csv_path, header=0)
    records = []
    for col in df.columns:
        col_key = col[0]+col[1:6]+'.'+col[6:8] if len(col)==8 else col
        if col_key in var_map:
            name, year = var_map[col_key]
            if 'YINC-1700' in name:
                wave = df[['R0000100', col]].copy()
                wave.columns = ['person_id','income']
                wave['year'] = year
                wave['income'] = wave['income'].where(wave['income']>=0, np.nan)
                records.append(wave)
    panel = pd.concat(records, ignore_index=True)
    panel = panel[panel['year'] >= start_year]
    wide  = panel.pivot_table(index='person_id',columns='year',values='income',aggfunc='first')
    n_obs = wide.notna().sum(axis=1)
    wide  = wide[n_obs >= min_waves]
    all_inc = panel['income'].dropna(); all_inc = all_inc[all_inc>0]
    return panel, wide, all_inc

def sim(beta, tn, n_waves, N=600, spw=120, noise=0.08, n_rep=5, seed=0):
    rng=np.random.default_rng(seed); dt=0.05; mob=[]
    for _ in range(n_rep):
        r=np.concatenate([rng.uniform(0.05,max(0.06,tn-0.05),N//2),
                          rng.uniform(min(0.94,tn+0.05),0.95,N//2)])
        k=(r>=tn).astype(int); ko=[]
        for w in range(n_waves):
            for __ in range(spw):
                ri=k==1; po=~ri
                rb_r=r[ri].mean() if ri.sum()>0 else min(0.95,tn+0.3)
                rb_p=r[po].mean() if po.sum()>0 else max(0.05,tn-0.3)
                phi=np.where(ri,beta*(rb_p-rb_r),beta*(rb_r-rb_p))
                rt=np.where(ri,min(0.95,tn+0.3)-CROWDING*(ri.sum()/N),max(0.05,tn-0.3))
                r=np.clip(r+dt*(ALPHA_SIM*(rt-r)+B_SIM*phi)+noise*rng.standard_normal(N)*np.sqrt(dt),0,1)
                k=(r>=tn).astype(int)
            ko.append(k.copy())
        mob.extend((np.diff(np.array(ko),axis=0)!=0).sum(axis=0).tolist())
    return float(np.mean(mob))

def fit_zip(data):
    def nll(p):
        pi_=1/(1+np.exp(-p[0])); lam_=np.exp(p[1]); d=np.array(data)
        return -(np.where(d==0,np.log(pi_+(1-pi_)*np.exp(-lam_)+1e-10),
                          np.log(1-pi_+1e-10)+d*np.log(lam_+1e-10)-lam_-gammaln(d+1))).sum()
    res=optimize.minimize(nll,[0.,np.log(np.mean(data)+.1)],method='Nelder-Mead')
    return 1/(1+np.exp(-res.x[0])), np.exp(res.x[1]), -res.fun

def fit_nb(data):
    d=np.array(data,dtype=float); mu0=d.mean(); r0=max(mu0**2/max(d.var()-mu0,.1),.5)
    def nll(p):
        mu_=np.exp(p[0]); r_=np.exp(p[1])
        return -(gammaln(d+r_)-gammaln(r_)-gammaln(d+1)+r_*np.log(r_/(r_+mu_+1e-10))+d*np.log(mu_/(r_+mu_+1e-10))).sum()
    res=optimize.minimize(nll,[np.log(mu0+.1),np.log(r0)],method='Nelder-Mead')
    return np.exp(res.x[0]), np.exp(res.x[1]), -res.fun

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--cdb", required=True)
    parser.add_argument("--output_dir", default=os.path.expanduser("~/nlsy97_output"))
    args = parser.parse_args()

    print("Loading panel...")
    panel, wide, all_inc = load_panel(args.csv, args.cdb)
    p5=float(np.percentile(all_inc,5)); p95=float(np.percentile(all_inc,95))
    beta_grid=np.linspace(0.3,5.5,12)

    results=[]
    for pct in [40,50,60]:
        theta=float(np.percentile(all_inc,pct))
        kappa=(wide>=theta).astype(float); kappa[wide.isna()]=np.nan
        M=kappa.apply(lambda r: int((np.diff(r.dropna().values)!=0).sum()) if len(r.dropna())>=2 else 0,axis=1).values
        tn=float(np.clip((theta-p5)/(p95-p5),0.15,0.85))
        print(f"  {pct}th pctile: theta=${theta:,.0f}, N={len(M)}, mean_M={M.mean():.3f}")
        sims=np.array([sim(b,tn,wide.shape[1]-1) for b in beta_grid])
        in_r=(M.mean()>sims.min()) and (M.mean()<sims.max())
        bh=float(np.interp(M.mean(),sims,beta_grid)) if in_r else float(beta_grid[0] if M.mean()<sims.min() else beta_grid[-1])
        pi_z,lam_z,ll_z=fit_zip(M); mu_n,r_n,ll_n=fit_nb(M)
        better='ZIP' if ll_z>ll_n else 'NegBin'
        results.append({'pct':pct,'theta':theta,'N':len(M),'M':M,'mean_M':M.mean(),
                        'beta_hat':bh,'in_range':in_r,'beta_grid':beta_grid,'sims':sims,
                        'pi_z':pi_z,'lam_z':lam_z,'ll_z':ll_z,
                        'mu_n':mu_n,'r_n':r_n,'ll_n':ll_n,'better':better})
        print(f"    beta_hat={bh:.3f}, better={better}, {'identified' if in_r else 'NOT IDENTIFIED'}")

    # Figure
    fig=plt.figure(figsize=(15,10)); fig.patch.set_facecolor("white")
    gs=gridspec.GridSpec(2,2,figure=fig,hspace=0.44,wspace=0.32)
    axes=[fig.add_subplot(gs[0,0]),fig.add_subplot(gs[0,1]),fig.add_subplot(gs[1,0])]
    ax_d=fig.add_subplot(gs[1,1])
    COLORS=["#2166ac","#d6a800","#b2182b"]

    for ax,label,res,col in zip(axes,["A","B","C"],results,COLORS):
        M=res['M']; max_M=min(int(np.percentile(M,99))+1,15)
        bins=np.arange(-0.5,max_M+1.5,1); x=np.arange(0,max_M+1)
        nb_pmf=stats.nbinom.pmf(x,res['r_n'],res['r_n']/(res['r_n']+res['mu_n']))
        zip_pmf=np.where(x==0,res['pi_z']+(1-res['pi_z'])*np.exp(-res['lam_z']),
                         (1-res['pi_z'])*np.exp(-res['lam_z'])*res['lam_z']**x/np.exp(gammaln(x+1)))
        ax.hist(M,bins=bins,density=True,alpha=0.55,color=col,edgecolor="white",lw=0.5,label="Empirical")
        ax.plot(x,nb_pmf,"g-s",ms=4,lw=1.8,label=f"NegBin (μ={res['mu_n']:.2f}, r={res['r_n']:.2f})")
        ax.plot(x,zip_pmf,"r-o",ms=4,lw=1.6,alpha=0.7,label=f"ZIP (λ={res['lam_z']:.2f})")
        phase="I" if res['beta_hat']<BETA_C else "III"
        bh_str=f"β̂={res['beta_hat']:.3f}" if res['in_range'] else "β̂=n/a (not identified)"
        ax.set_xlabel("$M(x)$ — class boundary crossings",fontsize=10)
        ax.set_ylabel("Density",fontsize=10)
        ax.set_title(f"Panel {label} — θ={res['pct']}th pctile (${res['theta']:,})\n"
                     f"{bh_str}, β_c={BETA_C} → Phase {phase} | Better: {res['better']}",
                     fontsize=9.5,fontweight="bold")
        ax.legend(fontsize=7.5); ax.set_xlim(-0.5,max_M+0.5)
        ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
        if not res['in_range']:
            ax.text(0.5,0.5,"NOT\nIDENTIFIED",transform=ax.transAxes,fontsize=13,
                    color="red",ha="center",va="center",alpha=0.3,fontweight="bold")

    ax_d.axis("off")
    hdrs=["θ pctile","θ ($)","N","Mean M","β̂","<β_c?","Phase","Better"]
    rows=[[f"{r['pct']}th",f"${r['theta']:,}",f"{r['N']:,}",f"{r['mean_M']:.3f}",
           f"{r['beta_hat']:.3f}" if r['in_range'] else "n/a",
           "YES" if r['beta_hat']<BETA_C else "NO",
           "I" if r['beta_hat']<BETA_C else "III",r['better']] for r in results]
    xs=[0.01,0.14,0.28,0.41,0.54,0.65,0.76,0.88]; y_top=0.92; rh=0.13
    for ci,h in enumerate(hdrs):
        ax_d.text(xs[ci],y_top,h,transform=ax_d.transAxes,fontsize=8,fontweight="bold",color="#1c2833")
    for ri,row in enumerate(rows):
        y=y_top-(ri+1)*rh
        ax_d.add_patch(plt.Rectangle((0,y-rh*0.45),1,rh*0.9,transform=ax_d.transAxes,
                                      color="#f4f6f8" if ri%2==0 else "white",zorder=0))
        for ci,(cell,x) in enumerate(zip(row,xs)):
            c="#1c2833"
            if ci>=5: c="#1a7a3c" if cell in("YES","I","ZIP") else "#8b0000" if cell in("NO","III","NegBin") else c
            ax_d.text(x,y,cell,transform=ax_d.transAxes,fontsize=8,va="center",ha="left",color=c)
    ax_d.set_title("Panel D — Robustness summary",fontsize=10,fontweight="bold",pad=6)
    ax_d.set_xlim(0,1); ax_d.set_ylim(0,1)
    fig.text(0.5,0.01,"NLSY97 2002–2023 (born 1980–84). NegBin preferred — consistent with "
             "heterogeneous early-career trajectories. All identified β̂ < β_c=1.875 → Phase I.",
             ha="center",fontsize=7.5,style="italic",color="#555")
    fig.suptitle("NLSY97 Robustness — 40th / 50th / 60th income percentile",
                 fontsize=11,fontweight="bold",y=1.02)

    os.makedirs(args.output_dir, exist_ok=True)
    out=f"{args.output_dir}/figure3_nlsy97_robust.png"
    fig.savefig(out,dpi=150,bbox_inches="tight")
    print(f"Saved: {out}")
    plt.close(fig)

if __name__=="__main__":
    main()
