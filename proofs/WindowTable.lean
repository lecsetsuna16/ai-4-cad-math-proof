import Recovery
import Mathlib.Data.Fintype.Pigeonhole

/-! Lower bound for a common scalar readout table after one edit.
x is the lower end of a required nominal output interval, [x,x+d].
Outputs are represented by intervals of the same length E.
The prefix proof compares a cumulative cover of observation-window starts
with the first readout gap whose right endpoint reaches the uniform grid. -/
set_option autoImplicit false
noncomputable section
open Finset
open scoped Classical
namespace WindowTable

/-- A later code is essential, so the gap between consecutive codes cannot
exceed the spare width E-d. The two outer alternatives include ties. -/
theorem gap (z w d E U : ℝ) (zero : 0 ≤ z) (nonneg : 0 ≤ U)
    (cover : ∀ x : ℝ, 0 ≤ x → x ≤ U →
      ∃ c : ℝ, (c ≤ z ∨ w ≤ c) ∧ c ≤ x ∧ x+d ≤ c+E)
    (last : z+E < U+d) : d ≤ E-(w-z) := by
  obtain ⟨c,_,cl,cr⟩ := cover 0 le_rfl nonneg
  by_contra! bad
  have a : 0 ≤ z+E-d := by linarith
  have b : z+E-d < min U w := lt_min (by linarith) (by linarith)
  let x := ((z+E-d)+min U w)/2
  have lo : z+E-d < x := by unfold x; linarith
  have hi : x < min U w := by unfold x; linarith
  obtain ⟨u,h,l,r⟩ := cover x (a.trans lo.le) (hi.le.trans (min_le_left _ _))
  rcases h with h|h
  · linarith
  · linarith [min_le_right U w]

/-- Shift from physical widths and a sliding window to the prefix inequality.
c is a cell width in the start-coordinate, v the prefix length gained by this cell.
K is the number of cells (real-valued here only to simplify the algebra). -/
theorem shift (E d h s A delta K j z w c r v : ℝ)
    (ed : E = d+s) (dh : d = h+delta) (hs : h ≤ s)
    (sum : K*s = A+(K-1)*h) (idx : j+1 ≤ K)
    (gain : v ≤ c)
    (data : ∀ _ : z+E < A+r+delta, c+delta ≤ E-(w-z))
    (test : (j+1)*h - (j*s-z) < r) :
    v ≤ h - (j*s-z) + ((j+1)*s-w) := by
  have rem := mul_nonneg (sub_nonneg.mpr idx) (sub_nonneg.mpr hs)
  have crit : z+E < A+r+delta := by nlinarith
  linarith [data crit]

/-- R i is the right end covered by the first i cells, in relative
start-coordinates. D j is the signed displacement j*s - code[j].
We use no assumptions of equal length or equal spacing on the candidate. -/
def WindowLaw (n : ℕ) (h : ℝ) (R D : ℕ → ℝ) : Prop :=
  ∀ i j : ℕ, i < n → j+1 < n →
    ((j:ℝ)+1)*h-D j < R (i+1) →
      R (i+1) - R i ≤ h-D j+D (j+1)

variable {n : ℕ} {h : ℝ} {R D : ℕ → ℝ}

theorem prefix_bound (law : WindowLaw n h R D) (r0 : R 0 = 0) (d0 : D 0 = 0)
    (p : ℕ) (pn : p < n) (pos : ∀ i, i ≤ p → 0 ≤ D i) :
    R p ≤ p*h+D p := by
  induction p with
  | zero => simp [d0,r0]
  | succ p ih =>
    have old := ih (by omega) (fun i t => pos i (by omega))
    have u := pos p (by omega)
    have v := pos (p+1) le_rfl
    rw [Nat.cast_succ]
    by_cases done : ((p:ℝ)+1)*h-D p < R (p+1)
    · linarith [law p p (by omega) pn done]
    · linarith

theorem no_late_crossing (law : WindowLaw n h R D) (hpos : 0 < h)
    (r0 : R 0 = 0) (rn : R n = n*h) (d0 : D 0 = 0)
    (p : ℕ) (pn : p+1 < n) (pos : ∀ i, i ≤ p → 0 ≤ D i)
    (strict : 0 < D p) (turn : D (p+1) ≤ 0) : False := by
  have old := prefix_bound law r0 d0 p (by omega) pos
  have first : R (p+1) ≤ ((p:ℝ)+1)*h := by
    by_cases go : ((p:ℝ)+1)*h-D p < R (p+1)
    · linarith [law p p (by omega) pn go]
    · linarith
  have bounds (i : ℕ) (lo : p+1 ≤ i) (hi : i ≤ n) :
      R i ≤ i*h ∧ (p+1 < i → R i < i*h) := by
    induction i with
    | zero => omega
    | succ i ih =>
      rw [Nat.cast_succ]
      by_cases eq : p = i
      · subst i
        exact ⟨first,fun bad => (Nat.lt_irrefl _ bad).elim⟩
      have step := (ih (by omega) (by omega)).1
      have pi : (p:ℝ) ≤ i := by exact_mod_cast (show p ≤ i by omega)
      have big : R (i+1) < ((i:ℝ)+1)*h := by
        by_cases go : ((p:ℝ)+1)*h-D p < R (i+1)
        · linarith [law i p (by omega) pn go]
        · nlinarith [mul_le_mul_of_nonneg_right pi hpos.le]
      exact ⟨big.le,fun _ => big⟩
  exact (ne_of_lt ((bounds n pn.le le_rfl).2 pn)) rn

theorem first_gap (law : WindowLaw n h R D) (size : 2 ≤ n) (hpos : 0 < h)
    (r0 : R 0 = 0) (rn : R n = n*h) (d0 : D 0 = 0) (dn : D (n-1) ≤ 0) :
    D 1 ≤ 0 := by
  let pool := (range n).filter fun j => 0 < j ∧ D j ≤ 0
  have last : n-1 ∈ pool :=
    mem_filter.mpr ⟨mem_range.mpr (by omega),by omega,dn⟩
  obtain ⟨j,hj,mini⟩ := exists_min_image pool id ⟨_,last⟩
  obtain ⟨a,b,neg⟩ := mem_filter.mp hj
  have jn := mem_range.mp a
  have early (t : ℕ) (ht : 0 < t) (tj : t < j) : 0 < D t := by
    by_contra! no
    have inPool : t ∈ pool := mem_filter.mpr ⟨mem_range.mpr (by omega),ht,no⟩
    exact (not_le_of_gt tj) (mini t inPool)
  by_cases one : j = 1
  · exact one ▸ neg
  have pre (i : ℕ) (ih : i ≤ j-1) : 0 ≤ D i := by
    by_cases e : i = 0
    · rw [e,d0]
    · exact (early i (by omega) (by omega)).le
  have endD : D (j-1+1) ≤ 0 := by rwa [Nat.sub_add_cancel (by omega)]
  exact (no_late_crossing law hpos r0 rn d0 (j-1) (by omega) pre
    (early _ (by omega) (by omega)) endD).elim

theorem rigidity (law : WindowLaw n h R D) (size : 2 ≤ n) (hpos : 0 < h)
    (r0 : R 0 = 0) (rn : R n = n*h) (d0 : D 0 = 0) (dn : D (n-1) ≤ 0) :
    ∀ j, j ≤ n → R j = j*h := by
  have start := first_gap law size hpos r0 rn d0 dn
  have bound (i : ℕ) (hi : i ≤ n) : R i ≤ i*h := by
    induction i with
    | zero => simp [r0]
    | succ i ih =>
      have prev := ih (by omega)
      rw [Nat.cast_succ]
      by_cases test : h < R (i+1)
      · have step := law i 0 (by omega) (by omega) (by simpa [d0] using test)
        linarith
      · nlinarith [mul_nonneg (Nat.cast_nonneg (α := ℝ) i) hpos.le]
  intro j hj
  have tail (i : ℕ) (hi : i ≤ n) : R (n-i) = ((n-i:ℕ):ℝ)*h := by
    induction i with
    | zero => simpa using rn
    | succ i ih =>
      let p := n-(i+1)
      have step : R (p+1) = ((p:ℝ)+1)*h := by
        rw [← Nat.cast_succ]
        change R (p+1) = ((p+1:ℕ):ℝ)*h
        rw [show p+1 = n-i by unfold p;omega]
        exact ih (by omega)
      change R p = (p:ℝ)*h
      by_cases zero : p = 0
      · simp [zero,r0]
      have pos : (0:ℝ) < p := by exact_mod_cast (show 0 < p by omega)
      have test : h < R (p+1) := by nlinarith
      have small := law p 0 (by unfold p;omega) (by omega) (by simpa [d0] using test)
      have prev := bound p (by unfold p;omega)
      linarith
  simpa [Nat.sub_sub_self hj] using tail (n-j) (by omega)

/-- A uniform grid of n+1 witnesses forces a repeated label. -/
theorem separated_grid (f : Fin (n+1) → Fin n) (s : ℝ) (pos : 0 ≤ s) :
    ∃ i j, f i = f j ∧ (i.val:ℝ)*s+s ≤ (j.val:ℝ)*s := by
  obtain ⟨i,j,ne,eq⟩ := Fintype.exists_ne_map_eq_of_card_lt f (by simp)
  have diff : i.val ≠ j.val := fun e => ne (Fin.ext e)
  rcases lt_or_gt_of_ne diff with h|h
  · have ij : (i.val:ℝ)+1 ≤ j.val := by exact_mod_cast (show i.val+1 ≤ j.val from h)
    exact ⟨i,j,eq,by nlinarith [mul_le_mul_of_nonneg_right ij pos]⟩
  · have ji : (j.val:ℝ)+1 ≤ i.val := by exact_mod_cast (show j.val+1 ≤ i.val from h)
    exact ⟨j,i,eq.symm,by nlinarith [mul_le_mul_of_nonneg_right ji pos]⟩

theorem strict_span (f : Fin (n+1) → Fin n) (h delta gamma : ℝ) (pos : 0 ≤ h)
    (ok : ∀ i j, f i = f j → (j.val:ℝ)*h+delta-(i.val:ℝ)*h < 2*gamma) :
    h+delta < 2*gamma := by
  obtain ⟨i,j,eq,b⟩ := separated_grid f h pos
  linarith [ok i j eq]

/-- n output codes covering all windows, including the two end windows. -/
theorem final_width (s d E : ℝ) (pos : 0 ≤ s) (c : Fin n → ℝ)
    (all : ∀ x : ℝ, 0 ≤ x → x ≤ n*s → ∃ k, c k ≤ x ∧ x+d ≤ c k+E) :
    d+s ≤ E := by
  have witness (i : Fin (n+1)) := all (i.val*s) (by positivity)
    (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (Nat.le_of_lt_succ i.isLt)) pos)
  obtain ⟨i,j,eq,b⟩ := separated_grid (fun i => (witness i).choose) s pos
  have l := (witness i).choose_spec.1
  have r := (witness j).choose_spec.2
  change (witness i).choose = (witness j).choose at eq
  rw [eq] at l
  linarith

end WindowTable
end

#print axioms WindowTable.gap
#print axioms WindowTable.shift
#print axioms WindowTable.prefix_bound
#print axioms WindowTable.no_late_crossing
#print axioms WindowTable.first_gap
#print axioms WindowTable.rigidity
#print axioms WindowTable.separated_grid
#print axioms WindowTable.strict_span
#print axioms WindowTable.final_width
