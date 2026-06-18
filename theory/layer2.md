# Layer 2 — Dynamical Closure

Layer 2 introduces a drift evolution law, feedback conditions, and the bounded influence assumption needed to derive mean-field closure. All theorems here hold under Layer 1 axioms plus the Layer 2 axioms stated below.

The theorem dependency chain is:

```
Bounded Influence (E4★) → Mean-Field Closure (Theorem 4) → Reduced Dynamics (Lemma 4) → Spectral Phase Transition (Theorem 3)
```

---

## V. Layer 2 Axioms

**B1 — Drift-Driven Activity Evolution.** There exists a smooth Lipschitz functional F such that for every agent x:

```
ṙ(x,t) = F(r(x,t), φ(x,t), Λ(t))
```

where:
```
φ(x,t) := Σ_{y∈C₂(t)} w(x,y,t) − Σ_{y∈C₁(t)} w(x,y,t)
Λ(t)   := (1/|X_live(t)|) Σ_{x∈X_live(t)} r(x,t)
```

> φ(x,t)>0 means agent x has more weighted interaction with the dominant class, driving upward drift. Λ(t) couples each agent's evolution to the global mean.

**B2 — Monotone Feedback.**
```
∂F/∂φ > 0   and   ∂F/∂Λ > 0
```

> More cross-class advantage reinforces activity asymmetry. Higher global activity amplifies differences.

**B3 — Decoupling under Finite Interaction.** If |I_τ(Cᵢ,Cⱼ)| < ∞ then φ(x,t) → 0 as t→∞ for all x∈Cᵢ(t).

> B3 is proved as Lemma 1 below. It is stated as an axiom for clarity of theorem statements but follows from the construction of w in Definition 8.

**B4 — Control Parameter.**
```
β := (long-run average cross-class interaction rate) / θ
```

**E1 — Probabilistic Rate Process.** The activity rate r(x,t) is a real-valued stochastic process on a common probability space (Ω_prob, ℱ, ℙ) for all x∈X.

**E2 — Uniform Boundedness.** ∃ R_max < ∞ such that r(x,t) ∈ [0, R_max] almost surely for all x, t. (Strengthens A11 to the stochastic setting.)

**E3 — Within-Class Symmetry.** For each class Cᵢ and any two agents x,y∈Cᵢ(t) with the same initial condition, 𝔼[r(x,t)] = 𝔼[r(y,t)]. The expected rate depends only on class membership and time, not on agent identity.

**E4★ — Bounded Influence (key assumption).** There exist constants c>0 and γ>0 such that for any two agents x,y∈X and any time t:

```
|∂r(x,t)/∂ξ_y| ≤ c · e^{−γ(t−t_p(y))}
```

where ξ_y denotes the interaction noise of agent y. The influence of any single agent on another's trajectory decays exponentially in time.

> This is a causal propagation-of-chaos condition. It is strictly stronger than covariance decay but is standard in McKean–Vlasov systems. E4★ is an additional dynamical assumption — it is not derived from the Layer 1 primitives.

**E5 — Subexponential Class Growth.** |Cᵢ(t)| → ∞ as t→∞, and |Cᵢ(t)| = o(e^{ct}) for the constant c appearing in E4★.

> The thermodynamic limit condition. Without it, mean-field concentration cannot be established and Theorem 4 fails.

---

## VI. Layer 2 Definitions

**Definition 19 — Class Mean Rate.**
```
r̄ᵢ(t) := (1/|Cᵢ(t)|) Σ_{x∈Cᵢ(t)} r(x,t)
```

**Definition 20 — Reduced Mean-Field System.** The dynamics reduce to a k-dimensional ODE on (r̄₁,...,r̄ₖ):
```
d r̄ᵢ/dt = Gᵢ(r̄₁,...,r̄ₖ, β)
```
where Gᵢ is derived from F by averaging over class Cᵢ.

**Definition 21 — Fixed Point.** A vector r̄* = (r̄₁*,...,r̄ₖ*) is a fixed point of the reduced system if Gᵢ(r̄*)=0 for all i.

**Definition 22 — Jacobian.** At a fixed point r̄*:
```
J(β) := DG|_{r̄*}   with entries   Jᵢⱼ = ∂Gᵢ/∂r̄ⱼ|_{r̄*}
```

**Definition 23 — Spectral Abscissa.**
```
α(J) := max_{i} Re(λᵢ(J))
```
The fixed point r̄* is locally asymptotically stable iff α(J) < 0 and unstable iff α(J) > 0.

> The spectral abscissa α(J), not the spectral radius ρ(J)=max|λᵢ|, determines stability.

**Definition 24 — R₁ Observable.**
```
R₁(C,t) := Σ_{x∈C} r∞(x)
```
where r∞(x) = lim_{t→∞} r(x,t), guaranteed to exist by A11–A12.

**Definition 25 — Interaction Kernel Matrix.** K̃ is the k×k matrix with entries:
```
K̃ᵢⱼ := lim_{t→∞} (1/t) ∫₀ᵗ Δ(Cᵢ→Cⱼ, s) ds
```

**Definition 26 — Phase Regimes.**
```
Phase I   (stable):   β < β_c
Phase II  (critical): β = β_c
Phase III (unstable): β > β_c
```

---

## VII. Lemmas

**Lemma 1 — Finite Interaction Implies Vanishing Imbalance Field.**

*Statement.* If |I_τ(Cᵢ,Cⱼ)| < ∞ then φ(x,t) → 0 as t→∞ for all x∈Cᵢ(t).

*Proof.* By Definition 8, w(x,y,t) = 𝟏_{interaction at t} · φ(d(x),d(y)). Since |I_τ(Cᵢ,Cⱼ)| < ∞, there exists a last interaction time t_k < ∞ after which no τ-type interaction between Cᵢ and Cⱼ occurs. For all t > t_k, the indicator is zero for all y∈Cⱼ(t). Therefore φ_cross(x,t) = 0 for all t > t_k. □

> The cross-class forcing vanishes at t_k exactly, not merely in the limit. This proves B3 from Definition 8 directly.

---

**Lemma 2 — Convergence of R₁ under Membership Stability.**

*Statement.* Suppose M(x) < ∞ for all x with r∞(x)>0, and ∃T₀ such that Cᵢ(t) = Cᵢ(T₀) for all t≥T₀. Additionally assume:
```
Σ_{x∈Cᵢ(T₀)} sup_t r(x,t) < ∞
```
Then R₁(Cᵢ, t) → Σ_{x∈Cᵢ(T₀)} r∞(x) as t→∞.

*Proof.* The agent set is fixed after T₀. For each x∈Cᵢ(T₀), r(x,t)→r∞(x) pointwise by A11–A12. Define g(x) := sup_t r(x,t). Then r(x,t) ≤ g(x) and by assumption Σ_x g(x) < ∞. This is a summable dominating function over the fixed countable set Cᵢ(T₀). By dominated convergence for sums, the limit exchanges with the sum. □

---

**Lemma 3 — Decoupled Classes Evolve Autonomously.**

*Statement.* After T₁ := t_k (the last cross-class interaction time from Lemma 1):
```
ṙ(x,t) = F(r(x,t), 0, Λ(t))   for all t > T₁
```

*Proof.* By Lemma 1, φ(x,t) = 0 for all t > T₁. Substituting into B1 gives the result directly. □

---

**Lemma 4 — Mean-Field Reduction (from Theorem 4).**

*Statement.* Under E1–E5 and E4★ (as established by Theorem 4 below), the system {r(x,t)}_{x∈X} reduces to the k-dimensional reduced system of Definition 20.

*Proof.* Theorem 4 establishes:
```
sup_{x∈Cᵢ} |r(x,t) − r̄ᵢ(t)| → 0   almost surely as |Cᵢ| → ∞
```
Substituting r(x,t) ≈ r̄ᵢ(t) into B1 and averaging over Cᵢ:
```
d r̄ᵢ/dt ≈ F(r̄ᵢ(t), φ̄ᵢ(t), Λ(t)) =: Gᵢ(r̄₁,...,r̄ₖ, β)
```
The approximation is exact in the thermodynamic limit under E5. □

---

**Lemma 5 — Local Stability via Spectral Abscissa.**

*Statement.* A fixed point r̄* of the reduced system is locally asymptotically stable iff α(J(β)) < 0, and unstable iff α(J(β)) > 0.

*Proof.* Write r̄(t) = r̄* + ε(t). The linearized system is ε̇(t) = J(β)ε(t) with solutions e^{λᵢt} for eigenvalues λᵢ of J. All perturbations decay iff Re(λᵢ) < 0 for all i, i.e. iff α(J(β)) < 0. □

> A Hopf bifurcation occurs when a complex conjugate pair crosses the imaginary axis at α(J)=0, producing oscillatory class cycling (Open Problem 2).

---

## VIII. Theorems

**Theorem 2 — R₁ Ordering Stability under Classification Events.**

*Assumptions:*
1. C₂(T) ≻_T C₁(T) — strict power at T
2. M(x) < ∞ for all x with r∞(x)>0 — finite mobility
3. ∃T₀≥T: no agent with r∞(x)>0 switches between C₁ and C₂ after T₀ — non-leakage
4. |I_τ(C₁,C₂)| < ∞ — finite cross-class interaction
5. inf_{x∈C₂(T₀)} r∞(x) > sup_{x∈C₁(T₀)} r∞(x) — strict rate separation
6. B1, B2, B3 hold

*Conclusion.* ∃T*≥T such that ∀t≥T*: R₁(C₂,t) > R₁(C₁,t).

*Proof.*

**Step 1 — Membership stabilization.** By (2) and Theorem 1, every active agent eventually stops switching classes. By (3), after T₀ no active agent migrates between C₁ and C₂. Class composition is fixed after T₀.

**Step 2 — Drift decoupling.** By Lemma 1, φ(x,t)→0 as t→∞. By Lemma 3, after T₁ each class evolves autonomously under ṙ(x,t) = F(r(x,t), 0, Λ(t)).

**Step 3 — Rate ordering preserved.** By (5), inf_{x∈C₂} r∞(x) > sup_{x∈C₁} r∞(x). After T₁, no agent in C₁ receives upward drift from C₂ and no agent in C₂ receives downward drag from C₁. By B2, φ=0 is the neutral state and no reversal is possible without renewed cross-class interaction, which has ceased.

**Step 4 — Convergence of R₁.** By Lemma 2, R₁(Cᵢ,t) → Σ_{x∈Cᵢ(T₀)} r∞(x) as t→∞. By Step 3, the C₂ sum dominates. Therefore ∃T* such that ∀t≥T*, R₁(C₂,t) > R₁(C₁,t). □

> Assumption (5) (strict rate separation) is the key condition. Without it, slow agents in C₂ could have r∞ below fast agents in C₁, breaking the ordering.

---

**Theorem 4 — Mean-Field Closure under Bounded Influence.**

*Assumptions:* E1, E2, E3, E4★, E5, B1.

*Conclusion.* For each class Cᵢ:
```
sup_{x∈Cᵢ} |r(x,t) − r̄ᵢ(t)| → 0   almost surely as |Cᵢ| → ∞
```

*Proof.*

**Step 1 — Sensitivity representation.** By B1 (Lipschitz drift), each trajectory r(x,t) can be written as a functional of the interaction history: r(x,t) = Ψ_x(ξ₁, ξ₂, ...) where ξ_y denotes the interaction contribution of agent y.

**Step 2 — McDiarmid condition.** By E4★, changing the interaction contribution of any single agent y changes r(x,t) by at most c·e^{−γ(t−t_p(y))}. The cumulative squared sensitivity is:
```
Σ_y (c · e^{−γ(t−t_p(y))})² ≤ c² / (1 − e^{−2γ}) =: σ²
```
which is finite and independent of t.

**Step 3 — Concentration for each agent.** By McDiarmid's theorem:
```
ℙ(|r(x,t) − 𝔼[r(x,t)]| > ε) ≤ 2 exp(−2ε²/σ²)
```

**Step 4 — Upgrade to supremum via union bound.** By E4★, agent x is meaningfully influenced only by agents born within a window of size O(1/γ) before time t. For n = |Cᵢ(t)| agents with bounded dependency structure:
```
ℙ(sup_{x∈Cᵢ} |r(x,t) − 𝔼[r(x,t)]| > ε) ≤ 2n · exp(−2ε²/σ²) · D
```
Under E5 (|Cᵢ(t)| = o(e^{ct})), this is summable in t. By Borel–Cantelli, the sup converges to 0 almost surely.

**Step 5 — Replace expectation with class mean.** By E3, 𝔼[r(x,t)] = r̄ᵢ(t) for all x∈Cᵢ(t) in the thermodynamic limit. Combining with Step 4 gives the result. □

> E4★ is a strong structural assumption, standard in McKean–Vlasov systems. The system is mean-field not because agents are exchangeable but because no single agent can maintain long-range influence on another's trajectory.

---

**Theorem 3 — Phase Transition of Class Structure.**

*Assumptions:* A11–A14, B1, B2, B4, E1–E5, E4★. Additionally at the symmetric fixed point r̄*:
- (i) a < 0: autonomous damping is negative
- (ii) b > 0: cross-class amplification is positive
- (iii) dominant eigenvalue of K̃ is real (saddle-node rather than Hopf)

Write the Jacobian as: J(β) = aI + βb K̃

*Conclusion.* The critical value is:
```
β_c = −a / (b · ρ(K̃))
```

**(Phase I — Stable partition)** β < β_c: α(J(β)) < 0. Every agent stabilizes, class membership converges to a fixed partition C(T*), and M(x) < ∞ for all x.

**(Phase II — Critical regime)** β = β_c: α(J(β)) = 0. Individual agents still stabilize by Theorem 1 but the class partition is neutrally stable: perturbations produce long transient oscillations.

**(Phase III — Unstable regime)** β > β_c: α(J(β)) > 0. Every existing agent still stabilizes individually by Theorem 1. However A9 continually produces new agents at times tₙ→∞. When β > β_c, newly born agents are systematically initialized on the unstable side of θ. Since new agents arrive without bound, the global partition C(t) never reaches a fixed state.

*Proof.*

**Step 1 — Mean-field reduction.** By Theorem 4 (under E1–E5 and E4★), B5 holds. By Lemma 4, the system reduces to the k-dimensional ODE d r̄/dt = G(r̄, β).

**Step 2 — Linearization.** At r̄*, J(β) = aI + βbK̃.

**Step 3 — Spectral condition.** Eigenvalues of J(β) are λᵢ(β) = a + βb·μᵢ where μᵢ are eigenvalues of K̃. The spectral abscissa is:
```
α(J(β)) = a + βb·ρ(K̃)
```

**Step 4 — Critical value.** α(J(β)) = 0 iff β = −a/(b·ρ(K̃)) =: β_c. Since a<0 and b,ρ(K̃)>0, β_c > 0.

**Step 5 — Phase I.** β < β_c ⟹ α(J(β)) < 0. By Lemma 5, r̄* is locally stable.

**Step 6 — Phase III.** β > β_c ⟹ α(J(β)) > 0. By Lemma 5, r̄* is unstable. Under B2, amplification is self-reinforcing. New agents arrive by A9 without bound. No fixed T* exists. □

> *Remark 1.* This resolves the apparent contradiction with Theorem 1. Theorem 1 gives pointwise convergence of individual trajectories; Phase III gives failure of uniform convergence of the partition. The distinction mirrors a sequence of functions each converging pointwise but failing to converge uniformly.

> *Remark 2.* The formula β_c = −a/(b·ρ(K̃)) is the explicit connection between interaction kernel geometry (K̃), autonomous stabilization rate (a), and amplification strength (b). Larger ρ(K̃) means a more strongly connected interaction network, which lowers β_c and makes instability easier to achieve.
