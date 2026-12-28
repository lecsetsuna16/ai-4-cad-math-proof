import Mathlib.Data.Real.Basic
import Mathlib.Data.Fintype.Card
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Exchange47
set_option autoImplicit false
universe u v w

/-- A state may be an empty (unreachable) record. In this case Stop should hold.
    The public shape omits all private answers. -/
structure Protocol (X : Type u) (I : Type v) (D : Type w) where
  shape : X → D
  inc : D → I → D
  pick : D → I
  ask : X → I → Bool → X
  Stop : X → Prop
  update : ∀ x j c, shape (ask x j c) = inc (shape x) j
  keep : ∀ d j, j ≠ pick d → pick (inc d j) = pick d
  commute : ∀ x i j a b, i ≠ j → ask (ask x i a) j b = ask (ask x j b) i a
  closed : ∀ x i a, Stop x → Stop (ask x i a)

variable {X : Type u} {I : Type v} {D : Type w} (P : Protocol X I D)
def top (x : X) : I := P.pick (P.shape x)
def Local : Prop :=
  ∀ x j, (∀ b, P.Stop (P.ask x j b)) → ∀ a, P.Stop (P.ask x (top P x) a)
def Win : Nat → X → Prop
  | 0, x => P.Stop x
  | n+1, x => P.Stop x ∨ ∃ j, ∀ b, Win n (P.ask x j b)
def Run : Nat → X → Prop
  | 0, x => P.Stop x
  | n+1, x => ∀ a, Run n (P.ask x (top P x) a)
def schedule : Nat → D → List I
  | 0, _ => []
  | n+1, d => P.pick d :: schedule n (P.inc d (P.pick d))
def Covers : List I → X → Prop
  | [], x => P.Stop x
  | i::t, x => ∀ a, Covers t (P.ask x i a)

theorem fixed (n : Nat) (x : X) :
    Run P n x ↔ Covers P (schedule P n (P.shape x)) x := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih =>
    rw [Run, schedule, Covers]
    apply forall_congr'
    intro a
    rw [ih, P.update]
    rfl

theorem pad (n : Nat) (x : X) (h : P.Stop x) : Run P n x := by
  induction n generalizing x with
  | zero => exact h
  | succ n ih =>
    intro a
    exact ih _ (P.closed _ _ _ h)

/-- Only one step of local dominance is needed. The priority bit survives a
    different first query, so the first two queries can be interchanged. -/
theorem exchange (h : Local P) (n : Nat) (x : X) (j : I)
    (w : ∀ b, Run P n (P.ask x j b)) : Run P (n+1) x := by
  induction n generalizing x with
  | zero => exact h x j w
  | succ n ih =>
    by_cases e : j = top P x
    · subst j
      exact w
    · intro a
      apply ih (P.ask x (top P x) a)
      intro b
      rw [P.commute _ _ _ _ _ (Ne.symm e)]
      have k : top P (P.ask x j b) = top P x := by
        unfold top
        rw [P.update, P.keep _ _ e]
      have y := w b
      rw [Run, k] at y
      exact y a

theorem adaptiveToFixed (h : Local P) (n : Nat) (x : X) (w : Win P n x) :
    Run P n x := by
  induction n generalizing x with
  | zero => exact w
  | succ n ih =>
    rw [Win] at w
    rcases w with t | ⟨j,t⟩
    · exact pad P _ _ t
    · exact exchange P h n x j (fun b => ih _ (t b))

theorem fixedToAdaptive (n : Nat) (x : X) (g : Run P n x) : Win P n x := by
  induction n generalizing x with
  | zero => exact g
  | succ n ih =>
    rw [Win]
    exact Or.inr ⟨top P x,fun a => ih _ (g a)⟩

theorem allBudgets :
    Local P ↔ ∀ n x, Win P n x ↔ Covers P (schedule P n (P.shape x)) x := by
  constructor
  · intro h n x
    rw [← fixed]
    exact ⟨adaptiveToFixed P h n x, fixedToAdaptive P n x⟩
  · intro h x j z
    have t : Win P 1 x := by
      rw [Win]
      exact Or.inr ⟨j,z⟩
    exact (fixed P 1 x).mpr ((h 1 x).mp t)

/-- Membership is per label, with equality excluded at an unattained corner. -/
theorem childLabels {good bad : Bool → Bool → Prop}
    (hg : ∀ c, good true c → good false c)
    (hb : ∀ c, bad true c → bad false c)
    (h : ∀ c, ¬(good false c ∧ bad false c)) :
    ∀ c, ¬(good true c ∧ bad true c) := by
  intro c t
  exact h c ⟨hg c t.1,hb c t.2⟩

/-- R46 level function x + 16(47+y)/(m S) minus a constant 3.
    Identity after multiplying its secant by m S S'. -/
theorem chord (x y z X' Y Z m : ℝ) :
    m*(63+y-z)*(63+Y-Z)*(X'-x)
    +16*((47+Y)*(63+y-z)-(47+y)*(63+Y-Z)) =
    m*(63+y-z)*(63+Y-Z)*(X'-x)
    +16*(16-z)*(Y-y)+16*(47+y)*(Z-z) := by ring

theorem rises (u v A B C D t : ℝ) (hm : 0 < t)
    (h : (v-u)*t=A*B-C*D) (p : C*D<A*B) : u<v := by
  by_contra! k
  linarith only [h,p,mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr k) hm.le]

/-- If an axis is still too shallow, a common transcript has both labels. -/
theorem obstruction {A R : Type} (answer : A → R) (f : A → ℝ)
    (g t : ℝ) (x y : A) (eq : answer x=answer y)
    (lo : f x ≤ t-g) (hi : t+g ≤ f y) :
    ¬ ∃ d : R → Bool, (∀ a, f a ≤ t-g → d (answer a)=true) ∧
      (∀ a, t+g ≤ f a → d (answer a)=false) := by
  rintro ⟨d,l,h⟩
  have a := l x lo
  rw [eq,h y hi] at a
  cases a

/-- Exact bounds for the three components of the finite chord.
They imply the same ordering for side lengths that are powers of two. -/
theorem band (m y z Y Z : ℝ) (lm : 19 ≤ 4*m) (um : 4*m ≤ 21)
    (a : 0 ≤ y) (b : y ≤ 1) (c : 0 ≤ z) (d : z ≤ 1)
    (e : 0 ≤ Y) (f : Y ≤ 1) (g : 0 ≤ Z) (h : Z ≤ 1) :
    let p := m*(63+y-z)*(63+Y-Z)
    let q := 16*(16-z)
    let r := 16*(47+y)
    (64*q < p ∧ p < 128*q) ∧ (16*r < p ∧ p < 32*r) ∧ (r < 4*q ∧ 2*q < r) := by
  have A : 62 ≤ 63+y-z := by linarith
  have B : 63+y-z ≤ 64 := by linarith
  have C : 62 ≤ 63+Y-Z := by linarith
  have D : 63+Y-Z ≤ 64 := by linarith
  have aa : (0 : ℝ) ≤ 63+y-z := by linarith
  have cc : (0 : ℝ) ≤ 63+Y-Z := by linarith
  have p := mul_le_mul (mul_le_mul lm A (by linarith) (by linarith)) C (by linarith) (by
    exact mul_nonneg (by linarith) aa)
  have q := mul_le_mul (mul_le_mul um B aa (by linarith)) D cc (by norm_num)
  dsimp
  constructor
  · constructor <;> linarith
  · constructor <;> constructor <;> linarith

/-- After n levels of one unresolved factor, update the certified exponent
    for the remaining product. D = 2^n, B = 2^m. -/
theorem residualProduct (a b D B : ℝ) (ha : a*D ≤ 2)
    (hb : 0 ≤ b) (hd : 0 < D) (hB : 0 < B) (h : 1 ≤ (a*b)*B) :
    D ≤ b*(2*B) := by
  have i := mul_le_mul_of_nonneg_right h hd.le
  have j := mul_le_mul_of_nonneg_right ha (mul_nonneg hb hB.le)
  linarith only [i,j]

/-- A common high-end adversary in all but one pair forces wasted replies. -/
theorem blockBill (m r a t : Nat) (hm : 1 ≤ m) (hr : 1 ≤ r) (ht : t ≤ 1)
    (h : 2*(r-1)+t ≤ a) : 2*(m+r-1) ≤ a+(2*m-t) := by
  omega

/-- d axes can contaminate at most d of the d+1 separated offset bands. -/
theorem cleanBand (d : Nat) (hit : Fin (d+1) → Fin d → Prop)
    (sep : ∀ i k j, hit i j → hit k j → i=k) :
    ∃ i, ∀ j, ¬hit i j := by
  by_contra! h
  let g : Fin (d+1) → Fin d := fun i => Classical.choose (h i)
  have hg (i) : hit i (g i) := Classical.choose_spec (h i)
  have hi : Function.Injective g := by
    intro i k he
    have t := hg i
    rw [he] at t
    exact sep i k (g k) t (hg k)
  have c := Fintype.card_le_of_injective g hi
  simp only [Fintype.card_fin] at c
  omega

theorem rayBound (a L R m s base actual : ℝ) (s0 : 0 ≤ s)
    (sep : 2*L ≤ a*R) (ray : m+a*(R*s) ≤ base)
    (near : base-actual ≤ L*s) : m+a*(R*s)/2 ≤ actual := by
  have t := mul_le_mul_of_nonneg_right sep s0
  linarith only [t,ray,near]

inductive Reader (d : Nat) where
  | done (ok : Bool)
  | ask (j : Fin d) (next : Bool → Reader d)
variable {d : Nat}
abbrev Tape (d : Nat) := Fin d → Nat → Bool
def up (k : Fin d → Nat) (i : Fin d) (j : Fin d) := if j=i then k j+1 else k j
def verdict (b : Tape d) : Reader d → (Fin d → Nat) → Bool
  | .done c, _ => c
  | .ask j N, k => verdict b (N (b j (k j))) (up k j)
def reads (b : Tape d) : Reader d → (Fin d → Nat) → Fin d → Nat
  | .done _, k => k
  | .ask j N, k => reads b (N (b j (k j))) (up k j)

theorem readsGrow (b : Tape d) (T : Reader d) (k : Fin d → Nat) (i : Fin d) :
    k i ≤ reads b T k i := by
  induction T generalizing k with
  | done _ => exact le_rfl
  | ask j N ih =>
    rw [reads]
    exact le_trans (by unfold up; split <;> omega) (ih (b j (k j)) (up k j))

theorem sameTrace (a b : Tape d) (T : Reader d) (k : Fin d → Nat)
    (e : ∀ i n, n < reads a T k i → a i n = b i n) :
    verdict a T k = verdict b T k := by
  induction T generalizing k with
  | done _ => rfl
  | ask j N ih =>
    have p : k j < reads a (.ask j N) k j := by
      rw [reads]
      have h := readsGrow a (N (a j (k j))) (up k j) j
      simp [up] at h
      omega
    rw [verdict, verdict, ← e j (k j) p]
    exact ih _ _ e

/-- The one honest anchor, not a new instance after every reply, pays every required bit. -/
theorem pathLower (a : Tape d) (b : Fin d → Tape d) (T : Reader d) (m : Nat)
    (equal : ∀ i j n, j ≠ i ∨ n < m → a j n = b i j n)
    (flip : ∀ i, verdict a T (fun _ => 0) ≠ verdict (b i) T (fun _ => 0)) :
    d*m ≤ ∑ j, reads a T (fun _ => 0) j := by
  have h (i : Fin d) : m ≤ reads a T (fun _ => 0) i := by
    by_contra! k
    apply flip i
    apply sameTrace
    intro j n p
    apply equal i
    by_cases t : j = i
    · subst j
      exact Or.inr (lt_trans p k)
    · exact Or.inl t
  calc
    _ = ∑ _j : Fin d, m := by simp
    _ ≤ _ := Finset.sum_le_sum (fun i _ => h i)
end Exchange47
#print axioms Exchange47.fixed
#print axioms Exchange47.pad
#print axioms Exchange47.exchange
#print axioms Exchange47.adaptiveToFixed
#print axioms Exchange47.fixedToAdaptive
#print axioms Exchange47.allBudgets
#print axioms Exchange47.childLabels
#print axioms Exchange47.chord
#print axioms Exchange47.rises
#print axioms Exchange47.obstruction
#print axioms Exchange47.band
#print axioms Exchange47.residualProduct
#print axioms Exchange47.blockBill
#print axioms Exchange47.cleanBand
#print axioms Exchange47.rayBound
#print axioms Exchange47.readsGrow
#print axioms Exchange47.sameTrace
#print axioms Exchange47.pathLower
