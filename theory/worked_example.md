# Example 1 — Linear McKean–Vlasov Reduction

This example instantiates the abstract framework with the simplest admissible drift
consistent with B1–B2 and derives the phase transition in closed form.

---

## Setup

Take the linear drift:

```
ṙ(x,t) = −a · r(x,t) + b · φ(x,t) + c · Λ(t)
```

with a, b, c > 0. Verification against axioms:

- **B1 (Lipschitz):** F is linear in all arguments. ✓
- **B2 (Monotone feedback):** ∂F/∂φ = b > 0, ∂F/∂Λ = c > 0. ✓

---

## Two-Class Reduction

Let class C₁ (Poor) and C₂ (Rich) with mean rates r̄₁(t), r̄₂(t).

The imbalance fields at the class level are:

```
φ̄₁(t) = K̃₁₂ · r̄₂(t)   (Poor agents feel Rich interaction)
φ̄₂(t) = K̃₂₁ · r̄₁(t)   (Rich agents feel Poor interaction)
```

and the global mean:

```
Λ(t) = (n₁ r̄₁ + n₂ r̄₂) / (n₁ + n₂)
```

where nᵢ = |Cᵢ|.

---

## Step 1 — Symmetric Fixed Point

Set r̄₁ = r̄₂ = r*. Then φ̄₁ = φ̄₂ = 0 and Λ = r*. The fixed-point condition is:

```
0 = −a · r* + c · r*   ⟹   r* = 0   (if a ≠ c)
```

If a = c (global reinforcement exactly balances autonomous decay), the fixed point is
degenerate and any r* satisfies the equation. The non-trivial structure lives in the
antisymmetric mode (Step 3).

---

## Step 2 — Linearized System

Write r = (r̄₁, r̄₂)ᵀ. The reduced ODE is:

```
d/dt [r̄₁]   =   J(β) · [r̄₁]
     [r̄₂]              [r̄₂]
```

where (for equal class sizes n₁ = n₂):

```
J(β) = (−a + c/2) · I  +  β · b · K̃
```

with interaction kernel:

```
K̃ = [ 0      K̃₁₂ ]
    [ K̃₂₁    0    ]
```

For the symmetric case K̃₁₂ = K̃₂₁ = κ, the Jacobian is:

```
J(β) = [ −a + c/2      βbκ   ]
       [   βbκ      −a + c/2 ]
```

---

## Step 3 — Eigenstructure

The two eigenmodes are:

**Symmetric mode** (v₊ = (1,1)ᵀ):

```
λ₊ = (−a + c/2) + βbκ
```

Interpretation: global drift of the mean activity level.

**Antisymmetric mode** (v₋ = (1,−1)ᵀ):

```
λ₋ = (−a + c/2) − βbκ
```

Interpretation: inequality amplification — the gap r̄₂ − r̄₁.

These modes are orthogonal. The inequality channel is decoupled from the global mean.

---

## Step 4 — Phase Transition

Stability is controlled by α(J) = max(Re(λ₊), Re(λ₋)).

For the antisymmetric mode, stability fails when:

```
λ₋ = 0   ⟺   β = (a − c/2) / (bκ) =: β_c
```

This is positive provided a > c/2 (autonomous damping dominates crowding correction).

Matching to Theorem 3: β_c = −ã / (b · ρ(K̃)) with ã = a − c/2 and ρ(K̃) = κ.

---

## Step 5 — Three Regimes

### Phase I — Stable partition (β < β_c)

Both eigenvalues negative. Perturbations decay. Classes converge to equal activity rates.

Interpretation: cross-class interaction exists but cannot sustain asymmetry against
autonomous damping.

### Phase II — Critical regime (β = β_c)

Antisymmetric eigenvalue hits zero: λ₋ = 0.

- Symmetric mode still decays (if λ₊ < 0)
- Antisymmetric perturbations grow algebraically (not exponentially)
- Long memory, slow divergence, metastability
- Long transients before eventual stabilization

This is where "class crystallization onset" lives in the model.

### Phase III — Unstable regime (β > β_c)

Antisymmetric mode dominates: λ₋ > 0.

- Small fluctuations in r̄₂ − r̄₁ amplify exponentially
- Persistent inequality gradient emerges
- Global partition C(t) never reaches a fixed state (new agents arrive by A9)

---

## Connection to Figure 1

| Panel | Observable | Theoretical quantity |
|-------|-----------|---------------------|
| A | |C_Rich(t)| trajectories | Class size under three β values |
| B | M(x) distribution | Mobility (Definition 14) by phase |
| C | Long-run Var(|C_Rich|) vs β/β_c | Empirical detection of phase transition |

Panel C directly estimates α(J(β)) via variance: near-zero variance in Phase I, diverging
variance in Phase III, with the transition at β/β_c = 1 matching β_c = a/b = 1.875.

---

## Closed-Form Summary

For the linear two-class system with K̃₁₂ = K̃₂₁ = κ:

```
β_c  =  (a − c/2) / (bκ)

λ₋(β) =  (−a + c/2) + βbκ   [antisymmetric / inequality mode]
λ₊(β) =  (−a + c/2) − βbκ   [symmetric / mean-field mode]

β < β_c  ⟹  both modes stable
β = β_c  ⟹  inequality mode neutrally stable
β > β_c  ⟹  inequality mode unstable → persistent class asymmetry
```
