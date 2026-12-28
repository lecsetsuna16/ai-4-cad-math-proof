import Mathlib.Data.Real.Basic
import Mathlib.LinearAlgebra.Span.Basic
import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Basis48
set_option autoImplicit false

noncomputable def bit (s : ℝ) : Bool := decide (1/2 ≤ s)

/-- Any first bit of an affine field is constant on the midpoint of
    same-answer endpoints. Includes a cut on an endpoint. -/
theorem midpoint (a b : ℝ) (h : bit a = bit b) : bit ((a+b)/2) = bit a := by
  by_cases ha : 1/2 ≤ a
  · have hb : 1/2 ≤ b := by by_contra hn; simp only [bit,decide_eq_true ha,decide_eq_false hn] at h; contradiction
    have hm : 1/2 ≤ (a+b)/2 := by linarith
    simp only [bit,decide_eq_true hm,decide_eq_true ha]
  · have hb : ¬ 1/2 ≤ b := by by_contra hn; simp only [bit,decide_eq_false ha,decide_eq_true hn] at h; contradiction
    have hm : ¬ 1/2 ≤ (a+b)/2 := by linarith
    simp only [bit,decide_eq_false hm,decide_eq_false ha]

theorem oneImpossible (a b : ℝ) (act : Bool → Bool)
    (ha : act (bit a) = true) (hb : act (bit b) = true)
    (hc : act (bit ((a+b)/2)) = false) : False := by
  by_cases h : bit a = bit b
  · rw [midpoint a b h, ha] at hc
    contradiction
  · have hall : ∀ v, act v = true := by
      generalize bit a = r at ha h
      generalize bit b = s at hb h
      intro v
      cases r <;> cases s <;> cases v <;> first | exact ha | exact hb | contradiction
    rw [hall] at hc
    contradiction

theorem reverseTwo (A B : ℝ) :
    (bit (1 - (1/12+A/4)) = true ∧ bit (1 - (1/12+B/4)) = true) ↔
       max A B ≤ 5/3 := by
  simp only [bit, decide_eq_true_eq, max_le_iff]
  constructor <;> rintro ⟨ha,hb⟩ <;> constructor <;> linarith

theorem noise (A v e : ℝ) (h : |v - (1/12+A/4)| ≤ e)
    (g : 4*e < |A-5/3|) : bit v = true ↔ 5/3 < A := by
  simp only [bit, decide_eq_true_eq]
  rcases abs_le.mp h with ⟨h₁,h₂⟩
  rcases lt_abs.mp g with g | g <;> constructor <;> intro hx <;> linarith

section Replacement
open Submodule
variable {E : Type} [AddCommGroup E] [Module ℝ E]

theorem exchange (T : Set E) (x y : E)
    (h : span ℝ (insert x T) = ⊤) (hy : y ∉ span ℝ T) :
    span ℝ (insert y T) = ⊤ := by
  have hmem : y ∈ span ℝ (insert x T) := by rw [h]; trivial
  obtain ⟨a,z,hz,ha⟩ := mem_span_insert.mp hmem
  have ne : a ≠ 0 := by
    intro he
    apply hy
    rw [ha,he,zero_smul,zero_add]
    exact hz
  have inc : span ℝ T ≤ span ℝ (insert y T) := span_mono (Set.subset_insert y T)
  have hx : x ∈ span ℝ (insert y T) := by
    have ht : y - z ∈ span ℝ (insert y T) :=
      Submodule.sub_mem _ (subset_span (by simp)) (inc hz)
    have hn := Submodule.smul_mem (span ℝ (insert y T)) a⁻¹ ht
    rw [show y-z=a • x by rw [ha,add_sub_cancel_right], inv_smul_smul₀ ne] at hn
    exact hn
  apply top_unique
  rw [← h]
  exact span_le.mpr (Set.insert_subset_iff.mpr ⟨hx, fun _ ht => inc (subset_span ht)⟩)

theorem choose (T C : Set E) (x : E) (h : span ℝ (insert x T) = ⊤)
    (hc : x ∈ span ℝ C) (ne : C.Nonempty) :
    ∃ y ∈ C, span ℝ (insert y T) = ⊤ := by
  by_cases ht : span ℝ T = ⊤
  · obtain ⟨y,hy⟩ := ne
    exact ⟨y,hy,top_unique (ht ▸ (span_mono (R := ℝ) (Set.subset_insert y T)))⟩
  have he : ∃ y ∈ C, y ∉ span ℝ T := by
    by_contra! hf
    have inc : span ℝ C ≤ span ℝ T := span_le.mpr hf
    exact ht ((span_insert_eq_span (inc hc)).symm.trans h)
  obtain ⟨y,hy,hn⟩ := he
  exact ⟨y,hy,exchange T x y h hn⟩

variable {I : Type}

omit [AddCommGroup E] [Module ℝ E] in
theorem decomp (v : I → E) (i : I) :
    Set.range v = insert (v i) (v '' {j | j ≠ i}) := by
  ext x
  constructor
  · rintro ⟨j,rfl⟩
    by_cases h : j = i
    · exact Or.inl (congrArg v h)
    · exact Or.inr ⟨j,h,rfl⟩
  · rintro (h | ⟨j,_,rfl⟩)
    · exact ⟨i,h.symm⟩
    · exact ⟨j,rfl⟩

/-- Simultaneous selection for a spanning family with per-column pools. -/
theorem replaceAll [Fintype I] (v : I → E) (G : I → Set E)
    (hv : span ℝ (Set.range v) = ⊤) (hG : ∀ i, v i ∈ span ℝ (G i))
    (hn : ∀ i, (G i).Nonempty) :
    ∃ w : I → E, span ℝ (Set.range w) = ⊤ ∧ ∀ i, w i ∈ G i := by
  classical
  have aux (s : Finset I) : ∃ w : I → E, span ℝ (Set.range w) = ⊤ ∧
      (∀ i ∈ s, w i ∈ G i) ∧ (∀ i ∉ s, w i = v i) := by
    induction s using Finset.induction_on with
    | empty => exact ⟨v,hv,by simp,by simp⟩
    | @insert i s hi ih =>
      obtain ⟨w,hw,ha,hb⟩ := ih
      rw [decomp w i] at hw
      obtain ⟨y,hy,ok⟩ := choose _ (G i) (w i) hw (by rw [hb i hi]; exact hG i) (hn i)
      let u := Function.update w i y
      refine ⟨u,?_,?_,?_⟩
      · have hset : u '' {j | j ≠ i} = w '' {j | j ≠ i} := by
          apply Set.EqOn.image_eq
          intro j hj
          exact Function.update_of_ne (show j ≠ i from hj) _ _
        rw [decomp u i,hset,show u i = y by simp [u]]
        exact ok
      · intro j hj
        rcases Finset.mem_insert.mp hj with hj|hj
        · subst j; simpa [u] using hy
        · have ne : j ≠ i := fun e => hi (e ▸ hj)
          simpa [u,ne] using ha j hj
      · intro j hj
        simp only [Finset.mem_insert,not_or] at hj
        simpa [u,hj.1] using hb j hj.2
  obtain ⟨w,h,a,_⟩ := aux Finset.univ
  exact ⟨w,h,fun i => a i (Finset.mem_univ i)⟩

theorem kernelPool [Fintype I] {J : Type} (v : I → E) (G : I → Set E)
    (K : J → Submodule ℝ E) (hv : span ℝ (Set.range v) = ⊤)
    (hG : ∀ i, v i ∈ span ℝ (G i)) (hn : ∀ i, (G i).Nonempty)
    (hk : ∀ i j, v i ∈ K j → ∀ y ∈ G i, y ∈ K j) :
    ∃ w : I → E, span ℝ (Set.range w) = ⊤ ∧ ∀ i j, w i ∉ K j → v i ∉ K j := by
  obtain ⟨w,h,a⟩ := replaceAll v G hv hG hn
  exact ⟨w,h,fun i j b c => b (hk i j c _ (a i))⟩
end Replacement
end Basis48
#print axioms Basis48.midpoint
#print axioms Basis48.oneImpossible
#print axioms Basis48.reverseTwo
#print axioms Basis48.noise
#print axioms Basis48.exchange
#print axioms Basis48.choose
#print axioms Basis48.decomp
#print axioms Basis48.replaceAll
#print axioms Basis48.kernelPool
