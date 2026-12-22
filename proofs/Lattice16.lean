import History16
/-! Reconditioning with interval data from distance and ray probes.
Their physical min identity is an assumption here, proved in the text. -/
noncomputable section
set_option autoImplicit false
namespace Lattice16
open History16
variable {I : Type} (f : I → Profile → ℝ) (a b : I → ℝ)
def data (x : Profile) := ∀ i, a i ≤ f i x ∧ f i x ≤ b i

theorem meet (law : ∀ i x y, f i (fun t => min (x t) (y t)) = min (f i x) (f i y))
    {x y : Profile} (hx : data f a b x) (hy : data f a b y) :
    data f a b (fun t => min (x t) (y t)) := by
  intro i
  rw [law]
  exact ⟨le_min (hx i).1 (hy i).1,(min_le_left _ _).trans (hx i).2⟩

theorem between (mono : ∀ i x y, (∀ t, x t ≤ y t) → f i x ≤ f i y)
    {x y z : Profile} (hx : data f a b x) (hz : data f a b z)
    (h : ∀ t, x t ≤ y t) (k : ∀ t, y t ≤ z t) :
    data f a b y := fun i =>
  ⟨(hx i).1.trans (mono i _ _ h),(mono i _ _ k).trans (hz i).2⟩

theorem rebuilt (mono : ∀ i x y, (∀ t, x t ≤ y t) → f i x ≤ f i y)
    {B r L t : ℝ} {l z : Profile}
    (hl : data f a b l) (hz : data f a b z)
    (low : ∀ v, l v ≤ z v) (pass : ∀ v, B ≤ z v)
    (sl : slope L l) (tip : l t ≤ r) :
    data f a b (ref B l) ∧ data f a b (alt B L r t l) := by
  have hr : data f a b (ref B l) :=
    between f a b mono hl hz (fun v => le_max_right _ _) (fun v => max_le (pass v) (low v))
  exact ⟨hr,between f a b mono hl hr
    (fun v => le_min (le_max_right _ _) ((sl v t).trans (add_le_add_right tip _)))
    (fun v => min_le_left _ _)⟩

/-- The capped upper profile is sufficient to check all lower-band
inequalities when a profile value has been fixed at a direction. -/
theorem cap (mono : ∀ i x y, (∀ t, x t ≤ y t) → f i x ≤ f i y)
    {u x : Profile} {L t c : ℝ} (sl : slope L x)
    (up : ∀ v, x v ≤ u v) (at_t : x t ≤ c)
    (ok : ∀ i, a i ≤ f i x) :
    ∀ i, a i ≤ f i (fun v => min (u v) (cone L c t v)) := by
  intro i
  exact (ok i).trans (mono i _ _ (fun v =>
    le_min (up v) ((sl v t).trans (add_le_add_right at_t _))))

end Lattice16
end

#print axioms Lattice16.meet
#print axioms Lattice16.between
#print axioms Lattice16.rebuilt
#print axioms Lattice16.cap
