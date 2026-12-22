import Recovery
/-! A complete profile, not a pointwise choice of independent surfaces.
The bands include fixed boundary values; extend them outside the hole. -/
noncomputable section
set_option autoImplicit false
namespace History16
abbrev Profile := ℝ → ℝ
def slope (L : ℝ) (f : Profile) : Prop :=
  ∀ x y, f x ≤ f y + L*|x-y|
def feasible (L : ℝ) (lo hi f : Profile) : Prop :=
  (∀ x, lo x ≤ f x ∧ f x ≤ hi x) ∧ slope L f
def ref (B : ℝ) (l : Profile) : Profile := fun x => max B (l x)
def cone (L r t : ℝ) : Profile := fun x => r + L*|x-t|
def alt (B L r t : ℝ) (l : Profile) : Profile :=
  fun x => min (ref B l x) (cone L r t x)
variable {B L r t : ℝ} {lo hi l : Profile}

theorem cone_slope (nn : 0 ≤ L) : slope L (cone L r t) := by
  intro x y
  unfold cone
  linarith [mul_le_mul_of_nonneg_left (abs_sub_le x y t) nn]

theorem min_slope {f g : Profile} (p : slope L f) (q : slope L g) :
    slope L (fun x => min (f x) (g x)) := by
  intro x y
  rw [show min (f y) (g y) + L * |x-y| = min (f y + L * |x-y|) (g y + L * |x-y|) by
    cases le_total (f y) (g y) with
    | inl lt => rw [min_eq_left lt,min_eq_left (by linarith)]
    | inr lt => rw [min_eq_right lt,min_eq_right (by linarith)]]
  exact le_min (le_trans (min_le_left _ _) (p x y)) (le_trans (min_le_right _ _) (q x y))

theorem reference (nn : 0 ≤ L) (ok : feasible L lo hi l) (allow : ∀ x, B ≤ hi x) :
    feasible L lo hi (ref B l) ∧ ∀ x, B ≤ ref B l x := by
  refine ⟨⟨fun x => ⟨(ok.1 x).1.trans (le_max_right _ _),
    max_le (allow x) (ok.1 x).2⟩,?_⟩,fun x => le_max_left _ _⟩
  intro x y
  apply max_le
  · exact (le_max_left _ _).trans (le_add_of_nonneg_right (mul_nonneg nn (abs_nonneg _)))
  · exact (ok.2 x y).trans (add_le_add_right (le_max_right _ _) _)

theorem witness (nn : 0 ≤ L) (ok : feasible L lo hi l) (allow : ∀ x, B ≤ hi x)
    (gap : r < B) (tip : l t ≤ r) :
    feasible L lo hi (alt B L r t l) ∧ alt B L r t l t = r ∧
    (∀ x, alt B L r t l x ≤ ref B l x) ∧
    (∀ x, B < ref B l x → alt B L r t l x = ref B l x) := by
  obtain ⟨fr,rf⟩ := reference nn ok allow
  have bot (x : ℝ) : l x ≤ cone L r t x :=
    (ok.2 x t).trans (add_le_add_right tip _)
  refine ⟨⟨fun x => ⟨le_min (fr.1 x).1 ((ok.1 x).1.trans (bot x)),
    (min_le_left _ _).trans (fr.1 x).2⟩,min_slope fr.2 (cone_slope nn)⟩,
    ?_,fun x => min_le_left _ _,?_⟩
  · unfold alt cone
    simp only [sub_self,abs_zero,mul_zero,add_zero]
    exact min_eq_right (gap.le.trans (rf t))
  · intro x hx
    have eq : ref B l x = l x := max_eq_right (by
      unfold ref at hx
      by_contra! h
      rw [max_eq_left h.le] at hx
      exact lt_irrefl _ hx)
    exact min_eq_left (eq.le.trans (bot x))

theorem compatible_tip (nn : 0 ≤ L) (ok : feasible L lo hi l)
    (allow : ∀ x, B ≤ hi x) (gap : r < B)
    (least : ∀ f, feasible L lo hi f → ∀ x, l x ≤ f x) :
    l t ≤ r ↔ ∃ f, feasible L lo hi f ∧ f t ≤ r := by
  constructor
  · intro h
    obtain ⟨hf,eq,_⟩ := witness nn ok allow gap h
    exact ⟨_,hf,eq.le⟩
  · rintro ⟨f,hf,ht⟩
    exact (least f hf t).trans ht

theorem inherited {f : Profile} (ok : feasible L lo hi f) (hit : f t ≤ r) (v : ℝ) :
    min (ref B l v) (f v) ≤ alt B L r t l v := by
  have bd : f v ≤ cone L r t v := (ok.2 v t).trans (add_le_add_right hit _)
  exact le_min (min_le_left _ _) ((min_le_right _ _).trans bd)

theorem material_union {f : Profile} (ok : feasible L lo hi f) (hit : f t ≤ r)
    (v a b : ℝ) (pa : 0 ≤ a)
    (m : B+a*(alt B L r t l v-B) ≤ b) :
    B+a*(ref B l v-B) ≤ b ∨ B+a*(f v-B) ≤ b := by
  have h := inherited (B:=B) (l:=l) ok hit v
  rcases le_total (ref B l v) (f v) with le|le
  · rw [min_eq_left le] at h
    left;linarith [mul_le_mul_of_nonneg_left h pa]
  · rw [min_eq_right le] at h
    right;linarith [mul_le_mul_of_nonneg_left h pa]

end History16
end

#print axioms History16.cone_slope
#print axioms History16.min_slope
#print axioms History16.reference
#print axioms History16.witness
#print axioms History16.compatible_tip
#print axioms History16.inherited
#print axioms History16.material_union
