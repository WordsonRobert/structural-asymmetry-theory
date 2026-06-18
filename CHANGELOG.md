# Changelog

---

## [v0.7-complete] — 2026

### Added
- `theory/theorem5_influence_decay.md` — Theorem 5: Influence Decay
  - Derives E4★ from H1 (Global Lipschitz), H2 (Decaying kernel), H3 (Local contraction)
  - Resolves Open Problem 3 completely
  - Shows Phase I stability and mean-field closure are the same structural condition
  - Explicit decay rate δ = α − W·Lᵍ·N
- `empirical/nlsy97/nlsy97_pipeline.py` — NLSY97 calibration pipeline
- `empirical/nlsy97/nlsy97_robust_figure.py` — NLSY97 robustness figure
- `manuscript/figures/figure3_nlsy97_robustness.png` — NLSY97 robustness (4 panels)

### Updated
- `theory/theorem_dependency_graph.md` — updated with Theorem 5 at top of chain
- `docs/roadmap.md` — OP3 marked resolved; weakened form stated

### NLSY97 Results
- N=6,541 (born 1980–84, waves 2002–2023)
- θ=50th: β̂=0.578, Phase I, Identified, NegBin preferred
- θ=60th: β̂=1.071, Phase I, Identified, NegBin preferred
- NegBin preference (vs PSID's ZIP) consistent with early-career heterogeneity

---

## [v0.6-theorem5-op3-resolved] — 2026

### Added
- Theorem 5 (Influence Decay) written up formally
- Open Problem 3 resolved under conditions H1–H3

---

## [v0.5-nlsy97-calibration] — 2026

### Added
- NLSY97 pipeline: reads NLS Investigator CSV + CDB format
- Correct column key mapping: R0490200 → R04902.00
- NLSY97 main result: β̂=0.838, Phase I, ZIP preferred, N=7,596

---

## [v0.4-identification-complete] — 2026

### Added
- `empirical/psid/psid_calibration_curves.py` — calibration curve figure
- Identification quality scores: 50th IQ=0.871, 60th IQ=0.576
- 40th percentile flagged as not identified (sim curve above empirical target)
- Methods text: moment matching description, identification protocol

---

## [v0.3-psid-calibration] — 2026

### Added
- `empirical/psid/psid_pipeline_v4.py` — confirmed working PSID pipeline
- `empirical/psid/psid_robust_v2.py` — robustness across three thresholds
- Correct variable codes confirmed from do files: ER10002 (1997 interview ID), etc.
- Beta estimated via moment matching (PSID-matched observation structure, 12 biennial waves)
- Main results: 50th β̂=0.704, 60th β̂=1.321, both Phase I, ZIP preferred

### Fixed
- Interview variable: ER10001 (release number) → ER10002 (family interview ID)
- formats.do files excluded from parse (were overriding main do files)
- theta_norm normalization: raw income max → robust p5/p95 range

---

## [v0.2-robustness] — 2026

### Added
- `simulations/robustness_figures.py` — Figure 2 (4 panels)
- Panel A: β_tr/β_c heatmap over (θ, crowding)
- Panel B: noise robustness σ ∈ {0.01, 0.025, 0.05, 0.10}
- Panel C: finite-size scaling Var/N, N ∈ {100,200,400,800}
- Panel D: comparison table (Schelling, HK, this work)
- Panel C caption: "consistent with sharpening" (not "sharpens")

---

## [v0.1-framework-freeze] — 2026

### Added
- Layer 1: P1–P9, A1–A15, D1–D18, Propositions 1–3, Theorem 1
- Layer 2: B1–B4, E1–E5, D19–D26, Lemmas 1–5, Theorems 2–4
- Example 1: linear McKean–Vlasov reduction, closed-form eigenstructure
- Figure 1: phase transition (3 panels)
- Simulation scripts: generate_figures.py, phase_transition.py, mobility_analysis.py
- docs: assumptions.md, notation.md, roadmap.md
