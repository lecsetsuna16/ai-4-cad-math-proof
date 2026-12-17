import CutShell
/-! Regression with four level corners and one required peak.
Distances are infima over the closed solids, not just the top surfaces.
The planar classification into these three triangulations is separate. -/
set_option autoImplicit false
set_option maxHeartbeats 1100000
noncomputable section
open CutShell
namespace FiveTerrain
abbrev Body := Point → Prop
def baseBox (p : Point) := -1 ≤ p.x ∧ p.x ≤ 1 ∧ -1 ≤ p.y ∧ p.y ≤ 1 ∧ 0 ≤ p.z
def fan (p : Point) : Prop := baseBox p ∧
    (p.z ≤ 10 ∨ (3*(p.z-10) ≤ 2*(1+p.x) ∧ p.z-10 ≤ 2*(1-p.x) ∧
      p.z-10 ≤ 1+p.y ∧ p.z-10 ≤ 1-p.y))
def cut (s : ℝ) (p : Point) : Prop := baseBox p ∧
    (p.z ≤ 10 ∨ (p.z-10 ≤ 2*(p.x-s*p.y) ∧ p.z-10 ≤ 1+s*p.y ∧
      p.z-10 ≤ 2*(1-p.x)))
def common (p : Point) := fan p ∧ cut 1 p ∧ cut (-1) p
def record (B : Body) := B = fan ∨ B = cut 1 ∨ B = cut (-1)
def Q : Point := ⟨0,0,10+6/25⟩
def W : Point := ⟨-1/7,3/7,10+4/7⟩
def vals (B : Body) (q : Point) := {r | ∃ p, B p ∧ CutShell.dist q p = r}
def D (B : Body) (q : Point) := sInf (vals B q)
def answerable (q : Point) (e : ℝ) :=
  ∃ y, ∀ B, record B → |y-D B q| ≤ e

theorem atBody {B : Body} {p q : Point} (hp : B p) :
    D B q ≤ CutShell.dist q p := by
  apply csInf_le _ (show CutShell.dist q p ∈ vals B q from ⟨p,hp,rfl⟩)
  refine ⟨0,?_⟩
  rintro _ ⟨x,_,rfl⟩
  exact Real.sqrt_nonneg _

theorem far {B : Body} {q : Point} {r : ℝ} (ex : ∃ p, B p)
    (bound : ∀ p, B p → r ≤ CutShell.dist q p) : r ≤ D B q := by
  obtain ⟨p,hp⟩ := ex
  apply le_csInf (show (vals B q).Nonempty from ⟨_,p,hp,rfl⟩)
  rintro _ ⟨x,k,rfl⟩
  exact bound x k

theorem zero {B : Body} {p : Point} (h : B p) : D B p = 0 := by
  apply le_antisymm
  · exact (atBody (q:=p) h).trans (by simp [CutShell.dist])
  · exact far ⟨p,h⟩ (fun _ _ => Real.sqrt_nonneg _)

theorem distSq (p q : Point) :
    CutShell.dist p q ^ 2 = (p.x-q.x)^2+(p.y-q.y)^2+(p.z-q.z)^2 :=
  Real.sq_sqrt (by positivity)

theorem plane (p q : Point) (a b : ℝ) {k : ℝ} (nn : 0 ≤ k)
    (h : a^2+b^2+1=k^2) :
    a*(p.x-q.x)+b*(p.y-q.y)+(p.z-q.z) ≤ k*CutShell.dist p q := by
  let x := p.x-q.x
  let y := p.y-q.y
  let z := p.z-q.z
  have v : (a*x+b*y+z)^2 ≤ (k*CutShell.dist p q)^2 := by
    rw [mul_pow,← h,distSq]
    change _ ≤ (a^2+b^2+1)*(x^2+y^2+z^2)
    linarith only [sq_nonneg (a*y-b*x),sq_nonneg (a*z-x),sq_nonneg (b*z-y)]
  have s := mul_nonneg nn (show 0 ≤ CutShell.dist p q from Real.sqrt_nonneg _)
  change a*x+b*y+z ≤ _
  nlinarith only [v,s]

theorem cut_lower (s : ℝ) (hs : s=1 ∨ s= -1) (q : Point) {r : ℝ}
    (height : r ≤ q.z-10) (face : 3*r ≤ q.z-10-2*(q.x-s*q.y)) :
    r ≤ D (cut s) q := by
  apply far ⟨⟨0,0,0⟩,by norm_num [cut,baseBox]⟩
  intro p h
  rcases h.2 with l|l
  · linarith [(coord q p).2,le_abs_self (q.z-p.z)]
  · have e := plane q p (-2) (2*s) (k:=3) (by norm_num)
      (by rcases hs with rfl|rfl <;> norm_num)
    linarith [l.1]

theorem sample (s : ℝ) (hs : s=1 ∨ s= -1) : D (cut s) Q = 2/25 := by
  apply le_antisymm
  · let p : Point := ⟨4/75,-s*4/75,10+16/75⟩
    have inside : cut s p := by
      rcases hs with rfl|rfl <;> norm_num [p,cut,baseBox]
    apply (atBody inside).trans
    unfold CutShell.dist
    rw [Real.sqrt_le_iff]
    rcases hs with rfl|rfl <;> norm_num [p,Q]
  · apply cut_lower _ hs <;> norm_num [Q]

theorem fan_Q : D fan Q = 0 := zero (by norm_num [fan,baseBox,Q])

theorem trueRadius (e : ℝ) : answerable Q e ↔ 1/25 ≤ e := by
  constructor
  · rintro ⟨z,h⟩
    have u := abs_le.mp (h fan (Or.inl rfl))
    have v := abs_le.mp (h (cut 1) (Or.inr (Or.inl rfl)))
    rw [fan_Q] at u
    rw [sample 1 (Or.inl rfl)] at v
    linarith
  · intro good
    refine ⟨1/25,?_⟩
    rintro B (rfl|rfl|rfl)
    · rw [fan_Q,abs_le];constructor <;> linarith
    · rw [sample 1 (Or.inl rfl),abs_le];constructor <;> linarith
    · rw [sample (-1) (Or.inr rfl),abs_le];constructor <;> linarith

theorem intersection : D common Q = Real.sqrt (36/3125) := by
  let q : Point := ⟨12/125,0,10+24/125⟩
  have hit : common q := by norm_num [common,fan,cut,baseBox,q]
  apply le_antisymm
  · apply (atBody hit).trans
    unfold CutShell.dist
    apply Real.sqrt_le_sqrt
    norm_num [Q,q]
  · apply far ⟨q,hit⟩
    intro p hp
    have sq := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 36/3125)
    have root : 0 ≤ Real.sqrt (36/3125) := Real.sqrt_nonneg _
    by_cases low : p.z ≤ 10
    · have l := (le_abs_self _).trans (coord Q p).2
      change 10+6/25-p.z ≤ _ at l
      nlinarith
    · have a := hp.2.1.2.resolve_left low
      have b := hp.2.2.2.resolve_left low
      have v : 6/25 ≤ Real.sqrt 5 * CutShell.dist Q p := by
        have k := plane Q p (-2) 0 (k:=Real.sqrt 5) (Real.sqrt_nonneg _)
          (by rw [Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 5)];norm_num)
        change -2*(0-p.x)+0*(0-p.y)+(10+6/25-p.z) ≤ _ at k
        linarith [a.1,b.1]
      have n := pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 6/25) v 2
      rw [mul_pow,Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 5)] at n
      nlinarith only [n,sq,root,show 0 ≤ CutShell.dist Q p from Real.sqrt_nonneg _]

theorem falseRejection : answerable Q (1/20) ∧ 2*(1/20) < D common Q := by
  rw [trueRadius,intersection]
  have sq := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 36/3125)
  constructor
  · norm_num
  · nlinarith [Real.sqrt_nonneg (36/3125)]

end FiveTerrain
end

#print axioms FiveTerrain.atBody
#print axioms FiveTerrain.far
#print axioms FiveTerrain.zero
#print axioms FiveTerrain.distSq
#print axioms FiveTerrain.plane
#print axioms FiveTerrain.cut_lower
#print axioms FiveTerrain.sample
#print axioms FiveTerrain.fan_Q
#print axioms FiveTerrain.trueRadius
#print axioms FiveTerrain.intersection
#print axioms FiveTerrain.falseRejection
