# Roadmap and Open Problems

## Current Status

| Layer | Contents | Status |
|-------|----------|--------|
| Layer 1 | P1–P9, A1–A15, D1–D18, Props 1–3, Theorem 1 | Complete |
| Layer 2 | B1–B4, E1–E5, D19–D26, Lemmas 1–5, Theorems 2–4 | Complete |
| Theorem 5 | Influence Decay — derives E4★ from H1–H3 | **Complete (resolves OP3)** |
| Empirical | PSID (1997–2021) + NLSY97 (2002–2023) | Complete |
| Layer 3 | R₂, R₃ as derivable observables | Planned |

---

## Open Problems

### OP1 — Global Fixed-Point Existence under Full Feedback
**Status: Open**

Prove existence of a global fixed point of κ → r → A → κ. Approach: monotonicity
of the classification map + Tarski's fixed-point theorem.

### OP2 — Hopf Bifurcation at β_c
**Status: Open**

Characterize the Hopf bifurcation when condition (iii) of Theorem 3 fails.
Conjecture: stable limit cycle with period T = 2π/Im(λ*(β_c)).

### OP3 — Derivation of E4★
**Status: RESOLVED by Theorem 5**

Theorem 5 derives E4★ from:
- H1 (Global Lipschitz drift)
- H2 (Exponentially decaying interaction kernel)
- H3 (Local contraction: autonomous damping dominates)

Explicit decay rate: δ = α − W·Lᵍ·N.

**OP3 (weakened form) — Still Open:** Replace uniform bound in E4★ with
average condition 𝔼[|∂rᵢ/∂ξⱼ|] ≤ c·e^{−γt}. Would apply to sparse
interaction graphs where N_eff ≪ N.

### OP4 — Layer 3: R₂ and R₃
**Status: Open**

Write B1 in discrete-time stochastic form, show ergodicity under Phase I,
identify R₂ (interaction asymmetry) and R₃ (expressive capacity) as
functionals of the stationary measure.

### OP5 — Theorem 2 without Strict Rate Separation
**Status: Open**

Extension of Theorem 2 when assumption (5) (strict rate separation) is
violated. Characterize rate of R₁ ordering degradation.

### OP6 — Empirical Calibration of β_c
**Status: Partially resolved**

PSID and NLSY97 calibrations provide β̂ estimates placing both US datasets
in Phase I. Cross-national comparison (SOEP, pending data access) will
test whether β̂ varies across welfare state regimes.

Remaining: express β_c in terms of class size ratios, interaction frequency
distributions, and depth distributions for full empirical testability.

### OP7 — McKean–Vlasov Bifurcation
**Status: Open**

Derive Theorem 3 as a bifurcation of the McKean–Vlasov nonlinear evolution
equation ∂_t μ_t = −∇·(F[μ_t]·μ_t) rather than as a linearized Jacobian argument.

---

## Empirical Program

### Completed
- PSID 1997–2021: β̂ = 0.704–1.321, Phase I, ZIP preferred
- NLSY97 2002–2023: β̂ = 0.578–1.071, Phase I, NegBin preferred

### Pending
- SOEP (German panel): data access application submitted
  - Expected: cross-national comparison, test whether German β̂ < US β̂
  - Hypothesis: stronger institutional class boundaries → lower β̂

### Future
- ESS (European Social Survey): cross-national panel, 30+ countries
- BHPS/Understanding Society: UK replication
- IRS Statistics of Income: large-N administrative replication

---

## Layer 3 Construction Plan

1. Discrete-time stochastic version of B1
2. Ergodic decomposition of resulting Markov chain (Phase I guaranteed ergodic by Theorem 1 + Theorem 3)
3. Stationary measure in Phase I
4. R₂ = interaction asymmetry = function of stationary interaction rates
5. R₃ = expressive capacity = entropy/support of A(x) at stationarity
6. Ordering theorems for R₂ and R₃ analogous to Theorem 2
