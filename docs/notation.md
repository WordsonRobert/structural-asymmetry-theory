# Notation Reference

## Sets and Collections

| Symbol | Meaning |
|--------|---------|
| X | Collection of all agents (countable, monotone growing) |
| A | Collection of all actions |
| ℒ | Finite set of class labels |
| X≤t | Agents born by time t |
| X_live(t) | Agents alive at time t |
| Cᵢ(t) | Class i at time t |
| A(x) | Actions performed by agent x |
| Ā(Cᵢ, t) | Cumulative action set of class i up to time t |
| A_int | Interaction actions |
| A_non-int | Non-interaction actions |

## Relations and Functions

| Symbol | Meaning |
|--------|---------|
| P ⊆ X×A | Performs relation |
| ⊛ : X×X → X×X | Interaction operation |
| t_p : X → ℝ₊ | Agent birth time |
| t_a : A → ℝ₊ | Action time |
| Ω : X → ℝ₊∪{∞} | Death time |
| κ₀ : X×ℝ₊ → ℒ | Exogenous classification |
| κ : X×ℝ₊ → {Rich, Poor} | Observed classification (Definition 7) |
| d : X → ℕ | Depth (Definition 1) |
| r : X×ℝ₊ → ℝ₊ | Local activity rate (Primitive 9) |
| r∞(x) | Limit of r(x,t) as t→∞ (exists by A11–A12) |

## Interaction and Drift

| Symbol | Meaning |
|--------|---------|
| σ : A_int → 𝒯 | Interaction type assignment |
| I_τ(Cᵢ,Cⱼ) | Set of τ-type interactions between Cᵢ and Cⱼ after T₀ |
| w(x,y,t) | Interaction weight kernel (Definition 8) |
| φ : ℕ×ℕ → ℝ₊ | Weight function over depths |
| φ(x,t) | Agent-level imbalance field (B1) |
| Λ(t) | Global mean activity rate (B1) |
| Δ(Cᵢ→Cⱼ,t) | Weighted interaction flow from Cᵢ to Cⱼ (Definition 9) |
| Λᵢⱼ(t) | Net drift between classes i and j |
| λ(t) | Endogenous order parameter (Definition 10) |
| λ̄ | Cesàro mean of λ(t) |

## Power and Mobility

| Symbol | Meaning |
|--------|---------|
| ⪰_t | Power preorder at time t (Definition 11) |
| ≻_t | Strict power at time t |
| ⪰_∞ | Asymptotic power preorder (Definition 12) |
| M(x) | Mobility: number of class switches of agent x (Definition 14) |
| Fᵢⱼ(t₁,t₂) | Class flow from i to j between t₁ and t₂ (Definition 15) |

## Observables

| Symbol | Meaning |
|--------|---------|
| R₁(C,t) | Sum of asymptotic activity rates over class C (Definition 24) |
| R₂ | Interaction asymmetry observable (Layer 3 program) |
| R₃ | Expressive capacity observable (Layer 3 program) |

## Dynamical and Spectral

| Symbol | Meaning |
|--------|---------|
| F | Lipschitz drift functional (B1) |
| Gᵢ | Reduced drift for class i (Definition 20) |
| r̄ᵢ(t) | Class mean activity rate (Definition 19) |
| r̄* | Fixed point of reduced system (Definition 21) |
| J(β) | Jacobian of reduced system at r̄* (Definition 22) |
| α(J) | Spectral abscissa of J (Definition 23) |
| K̃ | Interaction kernel matrix (Definition 25) |
| ρ(K̃) | Spectral radius of K̃ |
| β | Control parameter (B4) |
| β_c | Critical control parameter = −a/(b·ρ(K̃)) |
| θ | Classification threshold (Definition 7) |
| Δt | Activity rate window (Primitive 9) |
| a | Autonomous damping coefficient (Theorem 3 conditions) |
| b | Cross-class amplification coefficient (Theorem 3 conditions) |

## Stochastic

| Symbol | Meaning |
|--------|---------|
| (Ω_prob, ℱ, ℙ) | Probability space (E1; Ω_prob ≠ death time Ω) |
| ξ_y | Interaction noise of agent y (E4★) |
| c, γ | Constants in E4★ exponential decay bound |
| σ² | Cumulative squared sensitivity (Theorem 4 proof) |
