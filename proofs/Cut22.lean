import Ray21
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Prod

/- Scope: connected quantization fibers on one parameter line; lower bounds on
an accepting transcript with independently realizable omitted-coordinate witnesses. -/
namespace Cut22
set_option autoImplicit false

variable {I Q Y : Type} [LinearOrder I]

-- I itself is the parameter interval, so no outside tests appear.
theorem sharp_cut (S : Finset Q) (r : Q → I → Y) (b : I)
    (both : ∃ y, b < y)
    (iv : ∀ q x y z, x ≤ y → y ≤ z → r q x = r q z → r q y = r q z) :
    (∀ x y, x ≤ b → b < y → ∃ q ∈ S, r q x ≠ r q y) ↔
    (∃ q ∈ S, ∀ y, b < y → r q b ≠ r q y) := by
  let E : Q → I → Prop := fun i y => r i b = r i y
  have down : ∀ q x y, b < x → x ≤ y → E q y → E q x := by
    intro q x y hx h e
    exact e.trans (iv q b x y hx.le h e).symm
  constructor
  · intro sep
    have e : ¬ ∃ t, b < t ∧ ∀ i ∈ S, E i t := by
      rintro ⟨t,ht,u⟩
      obtain ⟨i,hi,ne⟩ := sep b t le_rfl ht
      exact ne (u i hi)
    obtain ⟨i,hi,h⟩ := (Ray21.ray_criterion S E (fun t => b < t) both down).mp e
    exact ⟨i,hi,fun y hy v => h ⟨y,hy,v⟩⟩
  · rintro ⟨q,hq,h⟩ x y hx hy
    exact ⟨q,hq,fun e => h y hy (iv q x b y hx hy.le e)⟩

-- There is no rounding convention in this abstraction. It is the right-hand
-- behavior at the included passing endpoint that decides separation.
theorem no_right_jump (S : Finset Q) (r : Q → I → Y) (b : I)
    (both : ∃ y, b < y)
    (iv : ∀ q x y z, x ≤ y → y ≤ z → r q x = r q z → r q y = r q z)
    (flat : ∀ q ∈ S, ∃ y, b < y ∧ r q b = r q y) :
    ∃ y, b < y ∧ ∀ q ∈ S, r q b = r q y := by
  exact Ray21.common_escape S (fun q y => r q b = r q y) (fun y => b < y)
    both (fun q x y hx h e => e.trans (iv q b x y hx.le h e).symm) flat

theorem indistinguishable {X T : Type} (read : X → Q → Y) (good : X → Prop)
    (a b : X) (ha : good a) (hb : ¬ good b) (same : ∀ q, read a q = read b q)
    (f : (Q → Y) → T) (test : T → Prop)
    (works : ∀ x, test (f (read x)) ↔ good x) : False := by
  have w := (works a).mpr ha
  rw [show read a = read b from funext same] at w
  exact hb ((works b).mp w)

-- Each index i must be probed at least twice at distinct local coordinates.
-- T is the finite type of queries on ONE fixed accepting path.
theorem two_per_group {X T G J : Type} [Fintype G] [Fintype T] [Nonempty J]
    (g : T → G) (j : T → J) (bad : X → Prop) (diff : X → T → Prop)
    (avoid : ∀ i k, ∃ x, bad x ∧ ∀ t, diff x t → g t = i ∧ j t ≠ k)
    (detect : ∀ x, bad x → ∃ t, diff x t) :
    Fintype.card G * 2 ≤ Fintype.card T := by
  classical
  obtain ⟨k₀⟩ := ‹Nonempty J›
  have pair : ∀ i, ∃ p : T × T, g p.1 = i ∧ g p.2 = i ∧ p.1 ≠ p.2 := by
    intro i
    obtain ⟨x,hx,u⟩ := avoid i k₀
    obtain ⟨a,ha⟩ := detect x hx
    obtain ⟨y,hy,v⟩ := avoid i (j a)
    obtain ⟨b,hb⟩ := detect y hy
    exact ⟨(a,b),(u a ha).1,(v b hb).1,fun h => (v b hb).2 (congrArg j h.symm)⟩
  let p := fun i => Classical.choose (pair i)
  have hp (i : G) : g (p i).1 = i ∧ g (p i).2 = i ∧ (p i).1 ≠ (p i).2 :=
    Classical.choose_spec (pair i)
  let u : G × Bool → T := fun z => if z.2 then (p z.1).2 else (p z.1).1
  have hu (z : G × Bool) : g (u z) = z.1 := by
    rcases z with ⟨i,b⟩
    cases b
    · exact (hp i).1
    · exact (hp i).2.1
  have inj : Function.Injective u := by
    rintro ⟨i,a⟩ ⟨l,b⟩ h
    have e : i = l := (hu (i,a)).symm.trans ((congrArg g h).trans (hu (l,b)))
    subst l
    cases a <;> cases b
    · rfl
    · exact False.elim ((hp i).2.2 h)
    · exact False.elim ((hp i).2.2 h.symm)
    · rfl
  simpa using Fintype.card_le_of_injective u inj

-- An interval of possible answers shorter than 2*gamma cannot reach both
-- promised classes; with no promise the sufficient width is gamma.
theorem promised {x y t a : ℝ} (hx : x ≤ t-a) (hy : t+a ≤ y)
    (small : y-x < 2*a) : False := by linarith

theorem review_zone {x y t a : ℝ} (hx : x ≤ t-a) (h : y-x ≤ a) :
    y ≤ t := by linarith

end Cut22

#print axioms Cut22.sharp_cut
#print axioms Cut22.no_right_jump
#print axioms Cut22.indistinguishable
#print axioms Cut22.two_per_group
#print axioms Cut22.promised
#print axioms Cut22.review_zone
