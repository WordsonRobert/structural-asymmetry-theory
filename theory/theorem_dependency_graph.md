# Theorem Dependency Chain (v0.7 — complete)

## Full Chain

```
H1 (Global Lipschitz)
H2 (Decaying interaction kernel)     ──→  Theorem 5  (Influence Decay)
H3 (Local contraction)                         ↓
                                         E4★ holds (derived)
                                               ↓
E1 (Probabilistic rate process)
E2 (Uniform boundedness)             ──→  Theorem 4  (Mean-Field Closure)
E3 (Within-class symmetry)                     ↓
E5 (Subexponential class growth)         Lemma 4    (Reduced Dynamics)
B1 (Lipschitz drift)                           ↓
                                         Theorem 3  (Spectral Phase Transition)
                                         ├─ Phase I:   α(J) < 0 → stable partition
                                         ├─ Phase II:  α(J) = 0 → neutral stability
                                         └─ Phase III: α(J) > 0 → persistent instability

A11 (Bounded activity)
A12 (Finite total variation)         ──→  Theorem 1  (Class Stabilization)
A13 (Margin condition)                    (holds in all phases, pointwise)
```

---

## Status of Each Open Problem

| OP | Description | Status |
|----|-------------|--------|
| OP1 | Global fixed-point of κ under full feedback | Open |
| OP2 | Hopf bifurcation at β_c when condition (iii) fails | Open |
| OP3 | Derive E4★ from interaction schedule | **Resolved by Theorem 5** |
| OP3 (weak) | Weaken to average influence condition | Open |
| OP4 | Layer 3: R₂, R₃ as derivable observables | Open |
| OP5 | Theorem 2 without strict rate separation | Open |
| OP6 | Empirical calibration of β_c | **Partially resolved: PSID + NLSY97** |
| OP7 | McKean–Vlasov bifurcation derivation | Open |

---

## Theorem 5 — Key Insight

The condition α > W·Lᵍ·N (H3 dominating H2) that gives influence decay
is exactly the condition that places the system in Phase I.

**Phase I stability and mean-field closure are the same structural condition.**

A society stable enough to be in Phase I automatically satisfies E4★ with
decay rate δ = α − W·Lᵍ·N. This is not a coincidence — it is the structural
content of the theory.

---

## Supporting Lemmas

```
Definition 8 (Interaction Weight Kernel)
    ──→  Lemma 1  (Vanishing Imbalance Field)  ← proves B3
    ──→  Lemma 3  (Autonomous Evolution post-T₁)

A11, A12, Lemma 3
    ──→  Lemma 2  (Convergence of R₁)

Definitions 22–23 (Jacobian, Spectral Abscissa)
    ──→  Lemma 5  (Local Stability Criterion)  ← used inside Theorem 3
```

---

## What a Referee Can Verify in One Pass

1. Check H1–H3 against B1 → Theorem 5 gives E4★
2. E4★ + E1–E5 + B1 → Theorem 4 gives mean-field closure
3. Theorem 4 + Lemma 4 → Reduced k-dimensional ODE
4. Spectral analysis of ODE → Theorem 3 gives β_c and three phases
5. A11–A13 → Theorem 1 gives individual stabilization (all phases)
6. Theorem 2 + Lemma 2 → R₁ ordering persistent under finite cross-class interaction
