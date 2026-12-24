import Cover40

namespace Surface42
set_option autoImplicit false

variable {Q R X : Type}

/-- Distinct threats require distinct queries even when the transcript contains repeats. -/
theorem manySites (s : List X) (p : List Q) (covers : X → Q → Prop)
    (distinct : s.Nodup)
    (hit : ∀ x ∈ s, ∃ a ∈ p, covers x a)
    (separate : ∀ x ∈ s, ∀ y ∈ s, ∀ a, covers x a → covers y a → x = y) :
    s.length ≤ p.length := by
  classical
  induction s generalizing p with
  | nil => simp
  | cons x l ih =>
    obtain ⟨out, tail⟩ := List.nodup_cons.mp distinct
    obtain ⟨a, ha, c⟩ := hit x (by simp)
    have h : ∀ y ∈ l, ∃ b ∈ p.erase a, covers y b := by
      intro y hy
      obtain ⟨b, hb, d⟩ := hit y (List.mem_cons_of_mem _ hy)
      have ne : b ≠ a := by
        intro e
        subst b
        have same := separate x (by simp) y (List.mem_cons_of_mem _ hy) a c d
        apply out
        rw [same]
        exact hy
      exact ⟨b,(List.mem_erase_of_ne ne).mpr hb,d⟩
    have g := ih (p.erase a) tail h (fun u hu v hv =>
      separate u (List.mem_cons_of_mem _ hu) v (List.mem_cons_of_mem _ hv))
    rw [List.length_erase_of_mem ha] at g
    have hpos : 0 < p.length := List.length_pos_of_mem ha
    rw [List.length_cons]
    omega

/-- One fixed legal good transcript and one complete bad model per threat. -/
theorem adaptiveLower (s : List X) (t : Cover40.Tree Q R)
    (g : Q → R) (bad : X → Q → R) (covers : X → Q → Prop)
    (distinct : s.Nodup)
    (safe : (Cover40.run g t).2 = false)
    (reject : ∀ x, (Cover40.run (bad x) t).2 = true)
    (miss : ∀ x a, ¬covers x a → g a = bad x a)
    (separate : ∀ x ∈ s, ∀ y ∈ s, ∀ a, covers x a → covers y a → x = y) :
    s.length ≤ (Cover40.run g t).1.length := by
  exact manySites s _ covers distinct (fun x _ => Cover40.forced g covers bad t safe reject miss x)
    separate

/-- A bad source may depend on the whole good path, as for the interpolation kernel. -/
theorem invisibleSubspace (t : Cover40.Tree Q R) (g : Q → R) (n : ℕ)
    (safe : (Cover40.run g t).2 = false)
    (existsBad : ∀ p : List Q, p.length < n →
      ∃ b : Q → R, (Cover40.run b t).2 = true ∧ ∀ a ∈ p, b a = g a) :
    n ≤ (Cover40.run g t).1.length := by
  by_contra! h
  obtain ⟨b,hb,hc⟩ := existsBad _ h
  have same := Cover40.replay g b t (fun a ha => (hc a ha).symm)
  rw [same,hb] at safe
  contradiction

/-- A common real report on the samples plus a norming inequality excludes
    two opposite peak labels. C is a bound on the *restricted* space. -/
theorem normingExcludes (p : X) (points : List X) (f b r : X → ℝ)
    (A B C e : ℝ) (small : C*(2*e) < B-A)
    (good : f p ≤ A) (bad : B ≤ b p)
    (norming : (∀ i ∈ points, |b i - f i| ≤ 2*e) → |b p-f p| ≤ C*(2*e))
    (h1 : ∀ i ∈ points, |b i - r i| ≤ e)
    (h2 : ∀ i ∈ points, |f i - r i| ≤ e) : False := by
  have h := norming (by
    intro i hi
    rw [abs_le]
    have u := abs_le.mp (h1 i hi)
    have v := abs_le.mp (h2 i hi)
    constructor <;> linarith)
  have high := (abs_le.mp h).2
  linarith

/-- Code 23 has an open expanded cell. The actual measurement error is chosen
    AFTER fixing a complete source but can differ at successive reads. -/
theorem sameBin (x : ℝ) (l : 44 / 10 < x) (u : x < 48 / 10) :
    ∃ e : ℝ, |e| ≤ 1 / 10 ∧ 45 / 10 < x+e ∧ x+e < 47 / 10 := by
  refine ⟨(46 / 10 - x)/2, ?_, ?_, ?_⟩
  · rw [abs_le]
    constructor <;> linarith
  · linarith
  · linarith

theorem goodCode (x e : ℝ) (g : x ≤ 45 / 10) (he : |e| ≤ 1 / 10) :
    x+e < 47 / 10 := by
  have := abs_le.mp he
  linarith

theorem coverCode (x peak e r2 : ℝ) (hp : 55 / 10 ≤ peak)
    (loss : peak - x ≤ 8 * r2) (hr : r2 ≤ 7/80) (he : |e| ≤ 1/10) :
    47 / 10 ≤ x+e := by
  have := abs_le.mp he
  linarith

/-- A useful algebraic induction step for the radial Bernstein construction. -/
theorem radialStep (i a b : ℝ) (hi : 0 ≤ i) (ha : -8 ≤ a)
    (up : a ≤ b) (cap : (2+4*i)*b ≤ 16+4*i*a) :
    |2*b+4*i*(b-a)| ≤ 16 := by
  rw [abs_le]
  have h := mul_nonneg hi (sub_nonneg.mpr up)
  constructor <;> linarith

end Surface42
#print axioms Surface42.manySites
#print axioms Surface42.adaptiveLower
#print axioms Surface42.invisibleSubspace
#print axioms Surface42.normingExcludes
#print axioms Surface42.sameBin
#print axioms Surface42.goodCode
#print axioms Surface42.coverCode
#print axioms Surface42.radialStep
