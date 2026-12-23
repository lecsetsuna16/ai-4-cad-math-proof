import Joint32
namespace Opposed32
set_option autoImplicit false

/-- Integer endpoint envelopes. A code is possible if both inequalities hold. -/
def Feasible (L H : ℝ → ℝ → ℤ) (k : ℤ) (s t : ℝ) :=
  L s t ≤ k ∧ k ≤ H s t

def Up (f : ℝ → ℝ → ℤ) := ∀ s t v w, s ≤ v → t ≤ w → f s t ≤ f v w
def Down (f : ℝ → ℝ → ℤ) := ∀ s t v w, s ≤ v → w ≤ t → f s t ≤ f v w
/-- A single physical channel cannot skip an intermediate code on a connected
    nuisance path. This local hypothesis is about one fixed s, not the joint projection. -/
def NoSkip (L H : ℝ → ℝ → ℤ) :=
  ∀ s x y k, L s x ≤ k → k ≤ H s y →
    ∃ t, min x y ≤ t ∧ t ≤ max x y ∧ Feasible L H k s t

/-- The scalar unrounded image covers the interval between attainable extrema
    along a connected path in t and the physical disturbance variables. -/
theorem noSkip_of_image (u v : ℝ → ℝ → ℝ)
    (ord : ∀ s t, u s t ≤ v s t)
    (fill : ∀ s x y z, u s x < z → z < v s y →
        ∃ t, min x y ≤ t ∧ t ≤ max x y ∧ u s t ≤ z ∧ z ≤ v s t) :
    NoSkip (fun s t => Even31.rnd (u s t)) (fun s t => Even31.rnd (v s t)) := by
  intro s x y k a b
  change Even31.rnd (u s x) ≤ k at a
  change k ≤ Even31.rnd (v s y) at b
  rcases a.eq_or_lt with a|a
  · exact ⟨x,min_le_left _ _,le_max_left _ _,a.le,a.ge.trans (Even31.mono (ord _ _))⟩
  rcases b.eq_or_lt with b|b
  · exact ⟨y,min_le_right _ _,le_max_right _ _,(Even31.mono (ord _ _)).trans b.ge,b.le⟩
  have kk : Even31.Cell k k := by
    left
    constructor <;> linarith
  obtain ⟨t,h,g,l,r⟩ := fill s x y k
    (Even31.ordered (Even31.in_cell _) kk a)
    (Even31.ordered kk (Even31.in_cell _) b)
  have e := Even31.eval_cell kk
  exact ⟨t,h,g,(Even31.mono l).trans e.le,e.ge.trans (Even31.mono r)⟩

theorem interpolate {L H M N : ℝ → ℝ → ℤ}
    (l : Up L) (h : Up H) (m : Down M) (n : Down N)
    (iv : NoSkip L H) (jv : NoSkip M N)
    {a b s x y : ℝ} {p q : ℤ} (u : a ≤ s) (v : s ≤ b)
    (p₀ : Feasible L H p a x) (p₁ : Feasible L H p b y)
    (q₀ : Feasible M N q a x) (q₁ : Feasible M N q b y) :
    ∃ t, min x y ≤ t ∧ t ≤ max x y ∧
      Feasible L H p s t ∧ Feasible M N q s t := by
  rcases le_total x y with w | w
  · obtain ⟨t,e,f,g⟩ := jv s y x q
      ((m s y b y v le_rfl).trans q₁.1) (q₀.2.trans (n a x s x u le_rfl))
    rw [min_eq_right w] at e
    rw [max_eq_left w] at f
    exact ⟨t,(min_le_left x y).trans e,f.trans (le_max_right x y),
      ⟨(l s t b y v f).trans p₁.1,p₀.2.trans (h a x s t u e)⟩,g⟩
  · obtain ⟨t,e,f,g⟩ := iv s y x p
      ((l s y b y v le_rfl).trans p₁.1) (p₀.2.trans (h a x s x u le_rfl))
    rw [min_eq_left w] at e
    rw [max_eq_right w] at f
    exact ⟨t,(min_le_right x y).trans e,f.trans (le_max_left x y),g,
      ⟨(m s t b y v e).trans q₁.1,q₀.2.trans (n a x s t u f)⟩⟩

/-- Thus a conflict spanning a and b also occurs exactly at a and b.
    The two nuisance values may differ between objects, never within one. -/
theorem endpoints {L H M N : ℝ → ℝ → ℤ}
    (l : Up L) (h : Up H) (m : Down M) (n : Down N)
    (iv : NoSkip L H) (jv : NoSkip M N)
    (p q : ℤ) (a b : ℝ) (ab : a ≤ b) (U V : ℝ) :
    let ok := fun s => ∃ t, U ≤ t ∧ t ≤ V ∧ Feasible L H p s t ∧ Feasible M N q s t
    (∃ i j, i ≤ a ∧ b ≤ j ∧ ok i ∧ ok j) ↔ ok a ∧ ok b := by
  dsimp
  constructor
  · rintro ⟨i,j,x,y,⟨r,r0,r1,p0,q0⟩,⟨t,t0,t1,p1,q1⟩⟩
    obtain ⟨z,e,f,g⟩ := interpolate l h m n iv jv x (ab.trans y) p0 p1 q0 q1
    obtain ⟨w,k,o,d⟩ := interpolate l h m n iv jv (x.trans ab) y p0 p1 q0 q1
    exact ⟨⟨z,(le_min r0 t0).trans e,f.trans (max_le r1 t1),g⟩,
      ⟨w,(le_min r0 t0).trans k,o.trans (max_le r1 t1),d⟩⟩
  · exact fun g => ⟨a,b,le_rfl,le_rfl,g⟩
end Opposed32
#print axioms Opposed32.noSkip_of_image
#print axioms Opposed32.interpolate
#print axioms Opposed32.endpoints
