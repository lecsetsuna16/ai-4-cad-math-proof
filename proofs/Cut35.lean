import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Cut35
noncomputable section
set_option autoImplicit false
def Band (strict : Prop) (x c : ℝ) := x ≤ c ∧ (strict → x < c)
def Conv (I : ℝ → Prop) :=
  ∀ ⦃x z y : ℝ⦄, x ≤ z → z ≤ y → I x → I y → I z
def q (a b s : ℝ) := a*s^2+b*s
def gap (P : ℝ → Prop) := ∃ x z y, x < z ∧ z < y ∧ P x ∧ ¬ P z ∧ P y

theorem collision {x y c : ℝ} {strict : Prop}
    (hx : Band strict x c) (hy : ¬Band strict y c) : x < y := by
  by_contra! h
  exact hy ⟨h.trans hx.1,fun t => lt_of_le_of_lt h (hx.2 t)⟩

theorem peak {a b x z y : ℝ} (xz : x < z) (zy : z < y)
    (l : q a b x < q a b z) (r : q a b y < q a b z) :
    a < 0 ∧ ∃ v, x < v ∧ v < y ∧ 2*a*v+b=0 ∧ q a b z ≤ q a b v := by
  unfold q at *
  have A : 0 < a*(x+z)+b := by
    by_contra! h
    nlinarith [mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr xz.le) h]
  have B : a*(z+y)+b < 0 := by
    by_contra! h
    nlinarith [mul_nonneg (sub_nonneg.mpr zy.le) h]
  have C : a < 0 := by
    by_contra! h
    nlinarith [mul_nonneg h (sub_nonneg.mpr (xz.trans zy).le)]
  let v := -b/(2*a)
  have D : 2*a*v+b=0 := by
    have ne : 2*a ≠ 0 := ne_of_lt (by linarith)
    rw [show 2*a*v = -b from mul_div_cancel₀ (-b) ne]
    ring
  refine ⟨C,v,?_,?_,D,?_⟩
  · by_contra! k
    nlinarith [mul_nonpos_of_nonpos_of_nonneg C.le (sub_nonneg.mpr k),
      mul_nonpos_of_nonpos_of_nonneg C.le (sub_nonneg.mpr xz.le)]
  · by_contra! k
    nlinarith [mul_nonpos_of_nonpos_of_nonneg C.le (sub_nonneg.mpr k),
      mul_nonpos_of_nonpos_of_nonneg C.le (sub_nonneg.mpr zy.le)]
  · nlinarith [mul_nonpos_of_nonpos_of_nonneg C.le (sq_nonneg (z-v)),
      congrArg (fun t : ℝ => t*(z-v)) D]

variable {J : Type} {I P : ℝ → Prop} {a b c : J → ℝ} {op : J → Prop}
theorem vertex_iff (con : Conv I)
    (desc : ∀ s, P s ↔ I s ∧ ∀ j, Band (op j) (q (a j) (b j) s) (c j)) :
    gap P ↔ ∃ j v x y, a j < 0 ∧ 2*a j*v+b j=0 ∧
      x < v ∧ v < y ∧ P x ∧ P y ∧ ¬Band (op j) (q (a j) (b j) v) (c j) := by
  constructor
  · rintro ⟨x,z,y,l,r,X,Z,Y⟩
    have xx := (desc x).mp X
    have yy := (desc y).mp Y
    have h : ¬∀ j, Band (op j) (q (a j) (b j) z) (c j) :=
      fun t => Z ((desc z).mpr ⟨con l.le r.le xx.1 yy.1,t⟩)
    obtain ⟨j,t⟩ := not_forall.mp h
    obtain ⟨d,v,e,f,g,w⟩ := peak l r (collision (xx.2 j) t) (collision (yy.2 j) t)
    exact ⟨j,v,x,y,d,g,e,f,X,Y,fun k => not_lt.mpr w (collision k t)⟩
  · rintro ⟨j,v,x,y,_,_,l,r,X,Y,k⟩
    exact ⟨x,v,y,l,r,X,fun t => k (((desc v).mp t).2 j),Y⟩

theorem of_nogap (h : ¬gap P) : Conv P := by
  intro x z y l r X Y
  rcases l.eq_or_lt with e|e
  · exact e ▸ X
  rcases r.eq_or_lt with f|f
  · exact f.symm ▸ Y
  exact Classical.byContradiction fun k => h ⟨x,z,y,e,f,X,k,Y⟩

theorem endpoints (h : Conv P) {r t : ℝ} (rt : r ≤ t) :
    (∃ x y, x ≤ r ∧ t ≤ y ∧ P x ∧ P y) ↔ (P r ∧ P t) := by
  constructor
  · rintro ⟨x,y,l,m,X,Y⟩
    exact ⟨h l (rt.trans m) X Y,h (l.trans rt) m X Y⟩
  · exact fun z => ⟨r,t,le_rfl,le_rfl,z⟩

theorem strict_add {x y c d : ℝ} {s t : Prop}
    (hx : Band s x c) (hy : Band t y d) : Band (s ∨ t) (x+y) (c+d) := by
  refine ⟨add_le_add hx.1 hy.1,?_⟩
  rintro (a|a)
  · exact add_lt_add_of_lt_of_le (hx.2 a) hy.1
  · exact add_lt_add_of_le_of_lt hx.1 (hy.2 a)

theorem strict_scale {x c r : ℝ} {s : Prop}
    (hx : Band s x c) (p : 0 < r) : Band s (r*x) (r*c) :=
  ⟨mul_le_mul_of_nonneg_left hx.1 p.le,fun h => mul_lt_mul_of_pos_left (hx.2 h) p⟩
end
end Cut35
#print axioms Cut35.collision
#print axioms Cut35.peak
#print axioms Cut35.vertex_iff
#print axioms Cut35.of_nogap
#print axioms Cut35.endpoints
#print axioms Cut35.strict_add
#print axioms Cut35.strict_scale
