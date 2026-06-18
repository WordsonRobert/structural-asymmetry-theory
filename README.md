# A Formal Theory of Structural Asymmetry

This repository contains the complete theoretical framework, proofs, empirical
calibration pipelines, and simulation code accompanying:

> **"A Formal Theory of Structural Asymmetry"**
> Layers 1 and 2 — Complete Framework with Empirical Validation

---

## Core Contributions

**Theory**
- Power preorder based on cumulative action containment (Definition 11)
- Class stabilization theorem under bounded variation and margin condition (Theorem 1)
- Mean-field closure theorem derived from Bounded Influence (Theorem 4)
- Spectral phase transition with explicit critical value β_c (Theorem 3)
- **Influence Decay theorem** deriving E4★ from verifiable drift conditions (Theorem 5 — resolves OP3)

**Empirical**
- PSID calibration (1997–2021, N=36,584): β̂ = 0.704–1.321, Phase I, ZIP preferred
- NLSY97 calibration (2002–2023, N=6,541): β̂ = 0.578–1.071, Phase I, NegBin preferred
- Identification diagnostics with calibration curves for all threshold choices
- Robustness checks at 40th/50th/60th income percentile for both datasets

**Simulations**
- Figure 1: Phase transition (3 panels — trajectories, mobility, phase diagram)
- Figure 2: Robustness (4 panels — heatmap, noise, finite-size, comparison table)
- Figure 3: NLSY97 robustness (4 panels — three thresholds + summary)

---

## Repository Structure

```
structural-asymmetry-theory/
│
├── README.md
├── CHANGELOG.md
├── LICENSE
│
├── manuscript/
│   ├── README.md               ← instructions for adding paper.tex
│   └── figures/
│       ├── figure1_phase_transition.png
│       ├── figure2_robustness.png
│       └── figure3_nlsy97_robustness.png
│
├── theory/
│   ├── layer1.md                      ← Primitives, Axioms A1–A15, Definitions, Theorem 1
│   ├── layer2.md                      ← Axioms B1–B4, E1–E5, Lemmas 1–5, Theorems 2–4
│   ├── theorem5_influence_decay.md    ← NEW: derives E4★, resolves OP3
│   ├── theorem_dependency_graph.md    ← Full logical dependency chain (updated)
│   └── worked_example.md              ← Linear McKean–Vlasov reduction (Example 1)
│
├── simulations/
│   ├── generate_figures.py       ← Figure 1: phase transition (3 panels)
│   ├── robustness_figures.py     ← Figure 2: robustness (4 panels)
│   ├── phase_transition.py       ← Panel C standalone
│   ├── mobility_analysis.py      ← Panel B standalone
│   └── outputs/                  ← Generated figures (gitignored)
│
├── empirical/
│   ├── psid/
│   │   ├── psid_pipeline_v4.py          ← Main PSID pipeline (confirmed working)
│   │   ├── psid_robust_v2.py            ← Robustness: 40th/50th/60th pctile
│   │   ├── psid_calibration_curves.py   ← Identification diagnostic figure
│   │   └── README.md                    ← Data access instructions
│   └── nlsy97/
│       ├── nlsy97_pipeline.py           ← Main NLSY97 pipeline (confirmed working)
│       ├── nlsy97_robust_figure.py      ← Robustness figure generation
│       └── README.md                    ← Data access instructions
│
├── notebooks/
│   ├── Example1_Derivation.ipynb
│   └── PhaseDiagram.ipynb
│
└── docs/
    ├── assumptions.md    ← Plain-language guide to all axioms
    ├── notation.md       ← Full symbol reference table
    └── roadmap.md        ← Open problems and Layer 3 program (updated)
```

---

## Theorem Dependency Chain (Updated — v0.7)

```
H1–H3 (verifiable from B1 + Theorem 3 condition i)
    ↓
Theorem 5  (Influence Decay — NEW, resolves OP3)
    ↓
E4★        (derived, not assumed)
    ↓
Theorem 4  (Mean-Field Closure)
    ↓
Lemma 4    (Reduced Dynamics)
    ↓
Theorem 3  (Spectral Phase Transition)

A11–A13
    ↓
Theorem 1  (Class Stabilization — all phases)
```

---

## Empirical Results Summary

### PSID (Panel Study of Income Dynamics, 1997–2021)

| θ | θ ($) | N | β̂ | Phase | Status | Better fit |
|---|-------|---|---|-------|--------|-----------|
| 40th pctile | $31,044 | 36,584 | n/a | — | Not identified | — |
| 50th pctile | $40,050 | 36,584 | 0.704 | **I** | Identified (IQ=0.871) | ZIP |
| 60th pctile | $51,632 | 36,584 | 1.321 | **I** | Identified (IQ=0.576) | ZIP |

β_c = 1.875. Both identified estimates satisfy β̂ < β_c → Phase I (stable stratification).
ZIP preferred → zero-inflated mobility consistent with frozen class positions (mid-to-late career).

### NLSY97 (National Longitudinal Survey of Youth 1997, cohort born 1980–84, 2002–2023)

| θ | θ ($) | N | β̂ | Phase | Status | Better fit |
|---|-------|---|---|-------|--------|-----------|
| 40th pctile | $20,000 | 6,541 | n/a | — | Not identified | — |
| 50th pctile | $26,000 | 6,541 | 0.578 | **I** | Identified | NegBin |
| 60th pctile | $32,000 | 6,541 | 1.071 | **I** | Identified | NegBin |

NegBin preferred → overdispersed mobility consistent with heterogeneous early-career
trajectories. Both cohorts in Phase I; distributional difference across cohorts is
consistent with Theorem 1 (stabilization guaranteed but timescale varies).

---

## Simulation Parameters (Figure 1)

| Parameter | Value |
|-----------|-------|
| N (agents) | 400 |
| θ (threshold) | 0.5 |
| α (damping) | 1.5 |
| b (amplification) | 0.8 |
| crowding | 0.3 |
| β_c = α/b | 1.875 |
| T | 500 |
| Δt | 0.025 |

---

## Version History

| Tag | Contents |
|-----|----------|
| v0.1-framework-freeze | Layer 1 + Layer 2 complete |
| v0.2-robustness | Figure 2 (robustness panels) |
| v0.3-psid-calibration | PSID pipeline, β̂ confirmed |
| v0.4-identification-complete | Calibration curves, identification diagnostic |
| v0.5-nlsy97-calibration | NLSY97 pipeline, replication confirmed |
| v0.6-theorem5-op3-resolved | Theorem 5: Influence Decay, E4★ derived |
| v0.7-complete | Full repo with all empirical + theory |

---

## Key References

- Schelling, T. C. (1971). Dynamic models of segregation. *Journal of Mathematical Sociology*, 1(2), 143–186.
- Hegselmann, R., & Krause, U. (2002). Opinion dynamics and bounded confidence. *JASSS*, 5(3).
- McKean, H. P. (1966). A class of Markov processes associated with nonlinear parabolic equations. *PNAS*, 56(6).
- Sznitman, A.-S. (1991). Topics in propagation of chaos. *Lecture Notes in Mathematics*, 1464.
- Lasry, J.-M., & Lions, P.-L. (2007). Mean field games. *Japanese Journal of Mathematics*, 2(1).
- PSID (2023). Panel Study of Income Dynamics, public use dataset. University of Michigan.
- NLSY97 (2024). National Longitudinal Survey of Youth 1997. Bureau of Labor Statistics.
