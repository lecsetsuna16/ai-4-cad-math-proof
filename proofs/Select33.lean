import Mathlib.Data.Real.Archimedean
import Mathlib.Order.CompleteLatticeIntervals
import Mathlib.Order.FixedPoints
import Mathlib.Tactic.Linarith

namespace Select33
set_option autoImplicit false
noncomputable section
instance unitfact : Fact ((0:ℝ) ≤ 1) := ⟨zero_le_one⟩
abbrev U := ↥(Set.Icc (0:ℝ) 1)
def one : U := ⟨1,zero_le_one,le_rfl⟩
def zero : U := ⟨0,le_rfl,zero_le_one⟩

def mid (a b : U) : U :=
  ⟨((a:ℝ)+b)/2,by constructor <;> linarith [a.2.1,a.2.2,b.2.1,b.2.2]⟩

theorem mid_mono {a b x y : U} (p : a ≤ x) (q : b ≤ y) :
    mid a b ≤ mid x y := by
  change (a:ℝ) ≤ x at p
  change (b:ℝ) ≤ y at q
  change ((a:ℝ)+b)/2 ≤ ((x:ℝ)+y)/2
  linarith

/-- A and B may have missing endpoints. No compactness of A or B is assumed. -/
theorem choose_open (A B : Set U)
    (up : ∀ x y : U, x ≤ y → x ∈ A → y ∈ A)
    (down : ∀ x y : U, x ≤ y → y ∈ B → x ∈ B)
    (w : ∃ x, x ∈ A ∧ x ∈ B) :
    mid (sInf A) (sSup B) ∈ A ∩ B := by
  obtain ⟨z,za,zb⟩ := w
  have h : sInf A ≤ sSup B := (sInf_le za).trans (le_sSup zb)
  rcases h.eq_or_lt with eq|lt
  · have u := le_antisymm (sInf_le za) ((le_sSup zb).trans eq.ge)
    have v := eq.symm.trans u
    have g : mid (sInf A) (sSup B) = z := by
      rw [u,v]
      apply Subtype.ext
      change ((z:ℝ)+z)/2 = z
      linarith
    rw [g]
    exact ⟨za,zb⟩
  · change ((sInf A : U).val) < ((sSup B : U).val) at lt
    constructor
    · by_contra no
      have c : mid (sInf A) (sSup B) ≤ sInf A := by
        apply le_sInf
        intro a ha
        exact le_of_not_gt fun v => no (up a _ v.le ha)
      change (((sInf A : U).val)+((sSup B : U).val))/2 ≤ ((sInf A : U).val) at c
      linarith
    · by_contra no
      have c : sSup B ≤ mid (sInf A) (sSup B) := by
        apply sSup_le
        intro a ha
        exact le_of_not_gt fun v => no (down _ a v.le ha)
      change ((sSup B : U).val) ≤ (((sInf A : U).val)+((sSup B : U).val))/2 at c
      linarith

variable {I : Type}
def Steps (L H : I → (I → U) → U → ℤ) :=
  ∀ i z k, L i z one ≤ k → k ≤ H i z zero → ∃ r, L i z r ≤ k ∧ k ≤ H i z r

/-- Diagonal antitone; off-diagonal isotone. Tarski is used for existence only. -/
theorem joint (L H : I → (I → U) → U → ℤ) (k : I → ℤ)
    (la : ∀ i z, Antitone (L i z)) (ha : ∀ i z, Antitone (H i z))
    (lm : ∀ i r, Monotone (fun z => L i z r))
    (hm : ∀ i r, Monotone (fun z => H i z r))
    (reach : Steps L H)
    (low : ∀ i z, L i z one ≤ k i) (high : ∀ i z, k i ≤ H i z zero) :
    ∃ x : I → U, ∀ i, L i x (x i) ≤ k i ∧ k i ≤ H i x (x i) := by
  let A := fun (x : I → U) (i : I) => {r | L i x r ≤ k i}
  let B := fun (x : I → U) (i : I) => {r | k i ≤ H i x r}
  let f : (I → U) →o (I → U) :=
    ⟨fun x i => mid (sInf (A x i)) (sSup (B x i)),by
      intro x y h i
      apply mid_mono
      · exact sInf_le_sInf fun r hr => (lm i r h).trans hr
      · exact sSup_le_sSup fun r hr => le_trans hr (hm i r h)⟩
  refine ⟨f.lfp,fun i => ?_⟩
  have good := choose_open (A f.lfp i) (B f.lfp i)
    (fun a b h hx => (la i f.lfp h).trans hx)
    (fun a b h hy => le_trans hy (ha i f.lfp h))
    (reach i f.lfp (k i) (low i _) (high i _))
  have e : mid (sInf (A f.lfp i)) (sSup (B f.lfp i)) = f.lfp i :=
    congrFun f.map_lfp i
  rw [e] at good
  exact good
end
end Select33
#print axioms Select33.mid_mono
#print axioms Select33.choose_open
#print axioms Select33.joint
