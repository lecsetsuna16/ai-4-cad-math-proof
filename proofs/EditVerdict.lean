import Recovery
/-! Round 9. Hard feasibility verdict and a scalar interval conditional on
feasibility. One external command is received after the record is discarded.
The program must also discard the command before reading the final state.
All sets, including the command set, may be infinite. -/
set_option autoImplicit false
noncomputable section
open scoped Classical
namespace EditVerdict
variable {X Y U S T : Type}
variable (obs : X → Y → Prop) (promise : X → U → Prop)
variable (values : X → U → ℝ → Prop)
def possible (x : X) (u : U) := ∃ v, values x u v

def Live (start : Y → S) (s : S) (x : X) :=
  ∃ y, obs x y ∧ start y = s

def Accepts (x : X) (u : U) (eps : ℝ) (a : Option ℝ) : Prop :=
  match a with
  | none => ¬ possible values x u
  | some r => possible values x u ∧ ∀ v, values x u v → |r-v| ≤ eps

def Correct (eps : ℝ) (start : Y → S) (tick : S → U → T) (out : T → Option ℝ) :=
  ∀ x y u, obs x y → promise x u →
    Accepts values x u eps (out (tick (start y) u))

def Allows (s : S) (u : U) (start : Y → S) (eps : ℝ) (a : Option ℝ) :=
  ∀ x, Live obs start s x → promise x u → Accepts values x u eps a

theorem table_iff (eps : ℝ) (start : Y → S) (out : T → Option ℝ) :
    (∃ tick, Correct obs promise values eps start tick out) ↔
    ∀ s u, ∃ t, Allows obs promise values s u start eps (out t) := by
  constructor
  · rintro ⟨tick,h⟩ s u
    refine ⟨tick s u,?_⟩
    rintro x ⟨y,o,rfl⟩ p
    exact h x y u o p
  · intro h
    refine ⟨fun s u => (h s u).choose,?_⟩
    intro x y u o p
    exact (h (start y) u).choose_spec x ⟨y,o,rfl⟩ p

theorem impossible (eps : ℝ) (start : Y → S) (tick : S → U → T) (out : T → Option ℝ)
    (ok : Correct obs promise values eps start tick out) {x x' : X} {y y' : Y} {u : U}
    (o : obs x y) (o' : obs x' y') (p : promise x u) (p' : promise x' u)
    (yes : possible values x u) (no : ¬possible values x' u) : start y ≠ start y' := by
  intro same
  have h := ok x y u o p
  have g := ok x' y' u o' p'
  rw [same] at h
  cases eq : out (tick (start y') u) with
  | none =>
    rw [eq] at h
    exact h yes
  | some a =>
    rw [eq] at g
    exact no g.1

theorem common_answer (eps : ℝ) (start : Y → S) (s : S) (u : U) :
    (∃ a, Allows obs promise values s u start eps a) ↔
    (∀ x z, Live obs start s x → Live obs start s z →
      promise x u → promise z u → (possible values x u ↔ possible values z u)) ∧
    (∀ x z v w, Live obs start s x → Live obs start s z →
      promise x u → promise z u → values x u v → values z u w → |v-w| ≤ 2*eps) := by
  constructor
  · rintro ⟨a,h⟩
    refine ⟨?_,?_⟩
    · intro x z lx lz px pz
      cases a with
      | none => exact iff_of_false (h x lx px) (h z lz pz)
      | some r => exact iff_of_true (h x lx px).1 (h z lz pz).1
    · intro x z v w lx lz px pz vx wz
      cases a with
      | none => exact ((h x lx px) ⟨v,vx⟩).elim
      | some r =>
        have a := abs_le.mp ((h x lx px).2 v vx)
        have b := abs_le.mp ((h z lz pz).2 w wz)
        exact abs_le.mpr ⟨by linarith,by linarith⟩
  · rintro ⟨same,dist⟩
    let can (v : ℝ) (_ : Unit) := ∃ x, Live obs start s x ∧ promise x u ∧ values x u v
    by_cases yes : ∃ x, Live obs start s x ∧ promise x u ∧ possible values x u
    · obtain ⟨x,l,p,pos⟩ := yes
      have ok : Recovery.Achieves can (fun v => v) eps := by
        rw [Recovery.scalar_iff]
        rintro v w _ ⟨z,a,b,c⟩ ⟨t,e,f,g⟩
        exact dist z t v w a e b f c g
      obtain ⟨f,hf⟩ := ok
      refine ⟨some (f ()),?_⟩
      intro z a b
      exact ⟨(same x z l a p b).mp pos,fun v h => hf v () ⟨z,a,b,h⟩⟩
    · refine ⟨none,?_⟩
      intro x a b
      exact fun h => yes ⟨x,a,b,h⟩

theorem lock (theta u : ℝ) (enabled : Bool) :
    (∃ c p : ℝ, c = theta ∧ p = u ∧ p = (if enabled then u else 0) ∧ p ≤ c)
    ↔ (enabled = true ∨ u = 0) ∧ u ≤ theta := by
  cases enabled <;> simp

theorem all_solutions (w eps y r : ℝ) (nonneg : 0 ≤ w) :
    (∀ z : ℝ, |z| ≤ w → |r-(y+z)| ≤ eps) ↔ |r-y| + w ≤ eps := by
  constructor
  · intro h
    have plus := abs_le.mp (h w (abs_of_nonneg nonneg).le)
    have minus := abs_le.mp (h (-w) (by rw [abs_neg];exact (abs_of_nonneg nonneg).le))
    have z : |r-y| ≤ eps-w := abs_le.mpr ⟨by linarith,by linarith⟩
    linarith
  · intro h z hz
    have a := abs_le.mp (show |r-y| ≤ eps-w by linarith)
    rw [abs_le] at hz ⊢
    constructor <;> linarith

theorem no_margin (a b : ℝ) (gap : a < b) :
    ∃ u, a < u ∧ u ≤ b := ⟨b,gap,le_rfl⟩

theorem boundary (a b gamma : ℝ) :
    (∃ u, a + gamma ≤ u ∧ u ≤ b - gamma) ↔ 2*gamma ≤ b-a := by
  constructor
  · rintro ⟨u,h,k⟩
    linarith
  · intro h
    exact ⟨a+gamma,le_rfl,by linarith⟩

end EditVerdict
end

#print axioms EditVerdict.table_iff
#print axioms EditVerdict.impossible
#print axioms EditVerdict.common_answer
#print axioms EditVerdict.lock
#print axioms EditVerdict.all_solutions
#print axioms EditVerdict.no_margin
#print axioms EditVerdict.boundary
