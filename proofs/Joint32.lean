import Robust31

namespace Joint32
open Even31
set_option autoImplicit false
variable {X Q Y : Type}

/-- A source includes any shared bias, old history constraints and trim.
    Allowed signatures use the product of the remaining disturbances. -/
def can (R : X → Q → Y → Prop) (z : X) (a : Q → Y) : Prop :=
  ∀ q, R z q (a q)

def decideAll (R : X → Q → Y → Prop) (l h : X → ℕ) : Prop :=
  ∃ dec : (Q → Y) → ℕ, ∀ z a, can R z a → l z ≤ dec a ∧ dec a ≤ h z

theorem same_history (R : X → Q → Y → Prop) (x y : X) :
    (∃ a, can R x a ∧ can R y a) ↔ ∀ q, ∃ v, R x q v ∧ R y q v := by
  constructor
  · rintro ⟨a,u,v⟩ q
    exact ⟨a q,u q,v q⟩
  · intro overlap
    let a := fun q => Classical.choose (overlap q)
    exact ⟨a,fun q => (Classical.choose_spec (overlap q)).1,
             fun q => (Classical.choose_spec (overlap q)).2⟩

/-- Pairwise intersection suffices even for an infinite family of nonempty integer action intervals. -/
theorem common_action (P : X → Prop) (l h : X → ℕ)
    (ordered : ∀ x y, P x → P y → l x ≤ h y) :
    ∃ n, ∀ x, P x → l x ≤ n ∧ n ≤ h x := by
  classical
  by_cases p : ∃ n, ∃ y, P y ∧ h y = n
  · obtain ⟨y,hy,eq⟩ := Nat.find_spec p
    exact ⟨Nat.find p,fun x hx =>
      ⟨(ordered x y hx hy).trans eq.le,Nat.find_min' p ⟨x,hx,rfl⟩⟩⟩
  · exact ⟨0,fun x hx => (p ⟨h x,x,hx,rfl⟩).elim⟩

/-- The ordered pair (x,y) represents an action obstruction h y < l x. -/
theorem certificates (R : X → Q → Y → Prop) (l h : X → ℕ) :
    decideAll R l h ↔
      ∀ x y, h y < l x → ∃ q, ∀ v, R x q v → ¬ R y q v := by
  classical
  constructor
  · rintro ⟨d,ok⟩ x y lt
    by_contra! miss
    obtain ⟨a,ax,ay⟩ := (same_history R x y).mpr miss
    exact (not_le.mpr lt) ((ok x a ax).1.trans (ok y a ay).2)
  · intro hit
    have good (a : Q → Y) : ∃ n, ∀ x, can R x a → l x ≤ n ∧ n ≤ h x := by
      apply common_action
      intro x y hx hy
      by_contra! lt
      obtain ⟨q,bad⟩ := hit x y lt
      exact bad (a q) (hx q) (hy q)
    exact ⟨fun a => Classical.choose (good a),fun z a => Classical.choose_spec (good a) z⟩

/-- A common nuisance is quantified outside the entire query list. -/
def full (f : Bool → ℝ) (k : Bool → ℤ) :=
  ∃ e : ℝ, |e| ≤ 2/5 ∧ ∀ q, rnd (f q + e) = k q

noncomputable def b : Bool → ℝ := fun q => if q then 13/5 else 7/5

theorem local_overlap (q : Bool) :
    ∃ e : ℝ, |e| ≤ 2/5 ∧ rnd (b q + e) = rnd 2 := by
  have h : rnd 2 = 2 := by apply eval_cell; norm_num [Cell]
  rw [h]
  cases q
  · refine ⟨1/5,by norm_num,?_⟩
    apply eval_cell
    norm_num [b,Cell]
  · refine ⟨-1/5,by norm_num,?_⟩
    apply eval_cell
    norm_num [b,Cell]

theorem shared_separates (k : Bool → ℤ) (left : full (fun _ => 2) k) :
    ¬ full b k := by
  obtain ⟨e,h,eq⟩ := left
  have both (q : Bool) : k q = 2 := by
    rw [← eq q]
    apply eval_cell
    left
    norm_num
    constructor <;> linarith [(abs_le.mp h).1,(abs_le.mp h).2]
  rintro ⟨a,_,ha⟩
  have m := (edges ((spec _ _).mp ((ha false).trans (both false)))).1
  have n := (edges ((spec _ _).mp ((ha true).trans (both true)))).2
  norm_num [b] at m n
  linarith

/-- R31's path obstruction reused for independent repeatable responses. -/
theorem arbitrary_depth (x y : Q → ℤ → Prop)
    (hx : ∀ q, ∃ n, x q n ∧ y q n) :
    ¬ ∃ π, Robust31.must π x true ∧ Robust31.must π y false :=
  Robust31.overlap_obstruction x y hx
end Joint32
#print axioms Joint32.same_history
#print axioms Joint32.common_action
#print axioms Joint32.certificates
#print axioms Joint32.local_overlap
#print axioms Joint32.shared_separates
#print axioms Joint32.arbitrary_depth
