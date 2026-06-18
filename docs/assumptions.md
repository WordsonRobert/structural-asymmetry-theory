# Assumptions — Plain-Language Guide

This document explains every axiom and assumption in plain language,
alongside its formal role in the framework.

---

## Layer 1 Axioms (A1–A15)

### Structural axioms (A1–A9)

| Axiom | Plain meaning | Formal role |
|-------|--------------|-------------|
| A1 | Every action has a performer | Well-foundedness of P |
| A2 | Every agent acts at least once before dying | Prevents trivial agents |
| A3 | Interactions are a subset of actions, not all of them | A = A_int ∪ A_non-int |
| A4 | You must exist before you can act | t_a(a) > t_p(x) |
| A5 | Children are born after both parents | Causal ordering of interaction tree |
| A6 | Every agent belongs to exactly one class at every time | κ₀ is a partition |
| A7 | Dead agents cannot act | Actions precede death |
| A8 | Every agent eventually dies | Ω(x) < ∞ |
| A9 | Interactions happen in a countable scheduled sequence | Replaces ill-defined simultaneous closure; keeps X countable |

### Regularity axioms (A10–A15)

| Axiom | Plain meaning | Formal role |
|-------|--------------|-------------|
| A10 | When an agent is replaced by an event, the successor starts with no actions | Severs biological from social identity |
| A11 | Activity rates are bounded above | r(x,t) ∈ [0, R_max] |
| A12 | Each agent's activity rate doesn't oscillate wildly forever | Finite total variation → pointwise convergence |
| A13 | No agent's long-run rate sits exactly on the threshold | Prevents infinite threshold crossings |
| A14 | The order parameter has a well-defined long-run average | Cesàro convergence of λ(t) |
| A15 | Classification paths are right-continuous with left limits | Minimal regularity for mobility definition |

---

## Layer 2 Axioms (B1–B4, E1–E5)

### Drift axioms

| Axiom | Plain meaning | Formal role |
|-------|--------------|-------------|
| B1 | Each agent's activity rate evolves according to a Lipschitz ODE driven by class imbalance and global mean | Establishes drift law; Lipschitz → existence/uniqueness |
| B2 | More cross-class contact and higher global activity both push rates up (not down) | Monotone feedback → sharp phase transition |
| B3 | When cross-class interaction ceases, so does the imbalance field | Proved by Lemma 1 from Definition 8 |
| B4 | The control parameter β is the ratio of cross-class interaction rate to threshold | Defines the bifurcation parameter |

### Stochastic axioms

| Axiom | Plain meaning | Formal role |
|-------|--------------|-------------|
| E1 | Rates are stochastic processes on a common probability space | Required for concentration inequalities |
| E2 | Rates are almost surely bounded | Stochastic version of A11 |
| E3 | Within a class, agents with the same initial condition are statistically identical | Enables class mean to serve as representative |
| E4★ | Each agent's influence on any other's trajectory decays exponentially with time | **Key assumption.** Enables McDiarmid concentration → mean-field closure |
| E5 | Classes grow, but subexponentially | Ensures union bound in Theorem 4 is summable; Borel–Cantelli applies |

---

## What Would Break Without Each Key Assumption

| If this were dropped... | ...then this would fail |
|------------------------|------------------------|
| A12 (finite total variation) | r(x,t) need not converge; Theorem 1 fails |
| A13 (margin condition) | Agents with r∞=θ could oscillate forever; Theorem 1 fails |
| A9 (scheduled interactions) | X could be uncountable; measurability issues throughout |
| E4★ (bounded influence) | No McDiarmid bound; Theorem 4 fails; Theorem 3 is not derivable |
| E5 (subexponential growth) | Union bound unsummable; Borel–Cantelli does not apply |
| B2 (monotone feedback) | Phase transition need not be sharp; β_c need not exist |
| Assumption 5 of Theorem 2 (strict rate separation) | R₁ ordering can be reversed by slow-rich / fast-poor agents |

---

## Assumptions Explicitly Not Derived

The following are imposed rather than derived. They represent the honest boundary
of the current framework:

1. **E4★** — Bounded Influence. Not derived from interaction schedule structure.
   (Open Problem 3.)

2. **Global fixed-point existence of κ** under full feedback κ→r→A→κ.
   (Open Problem 1.)

3. **Condition (iii) of Theorem 3** (dominant eigenvalue of K̃ is real).
   When violated, a Hopf bifurcation occurs rather than a saddle-node.
   (Open Problem 2.)
