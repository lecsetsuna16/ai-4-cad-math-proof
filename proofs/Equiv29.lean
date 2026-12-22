import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Equiv29
set_option autoImplicit false

variable {X Y I J R S D Z W : Type}

def stop (allow : X → D → Prop) (live : X → Prop) : Prop :=
  ∃ d, ∀ x, live x → allow x d

def can (ask : X → I → R) (allow : X → D → Prop) : Nat → (X → Prop) → Prop
  | 0, live => stop allow live
  | n+1, live => stop allow live ∨
      ∃ i, ∀ r, can ask allow n (fun x => live x ∧ ask x i = r)

-- Each source on the left must have a SINGLE right source that explains its entire path.
theorem lift_stop {a : X → D → Prop} {b : Y → D → Prop} {live : X → Prop} {old : Y → Prop}
    (rel : X → Y → Prop) (covers : ∀ x, live x → ∃ y, old y ∧ rel x y)
    (valid : ∀ x y d, rel x y → b y d → a x d) (s : stop b old) : stop a live := by
  obtain ⟨d,h⟩ := s
  refine ⟨d, fun x hx => ?_⟩
  obtain ⟨y,hy,r⟩ := covers x hx
  exact valid x y d r (h y hy)

theorem simulate {a : X → D → Prop} {b : Y → D → Prop}
    (p : X → I → R) (q : Y → J → S) (rel : X → Y → Prop)
    (valid : ∀ x y d, rel x y → b y d → a x d)
    (query : J → I) (reply : J → R → S)
    (transport : ∀ x y j, rel x y → q y j = reply j (p x (query j))) :
    ∀ (n : Nat) (live : X → Prop) (old : Y → Prop),
      (∀ x, live x → ∃ y, old y ∧ rel x y) → can q b n old → can p a n live := by
  intro n
  induction n with
  | zero =>
    intro live old covers h
    exact lift_stop rel covers valid h
  | succ n ih =>
    intro live old covers h
    rw [can] at h ⊢
    rcases h with s|⟨j,hj⟩
    · exact Or.inl (lift_stop rel covers valid s)
    · right
      refine ⟨query j, fun r => ih _ _ ?_ (hj (reply j r))⟩
      intro x hx
      obtain ⟨y,hy,hr⟩ := covers x hx.1
      exact ⟨y,⟨hy,(transport x y j hr).trans (congrArg (reply j) hx.2)⟩,hr⟩

theorem same_budget {a : X → D → Prop} {b : Y → D → Prop}
    {p : X → I → R} {q : Y → J → S} {live : X → Prop} {old : Y → Prop}
    (toX : ∀ n, can q b n old → can p a n live)
    (toY : ∀ n, can p a n live → can q b n old) (n : Nat) :
    can p a n live ↔ can q b n old := ⟨toY n,toX n⟩

theorem coarse_action (f : X → Y) (g : Y → Z) (allow : X → D → Prop)
    (z : Z) (d : D) :
    (∀ x, g (f x) = z → allow x d) ↔
    (∀ y, g y = z → ∀ x, f x = y → allow x d) := by
  constructor
  · intro h y hy x hx
    exact h x ((congrArg g hx).trans hy)
  · intro h x hx
    exact h (f x) hx x rfl

theorem collision (f : X → Y) (g : Y → Z) (allow : X → D → Prop) (x y : X)
    (same : f x = f y) (opposite : ∀ d, allow x d → ¬ allow y d) :
    ¬ stop allow (fun z => g (f z) = g (f x)) := by
  rintro ⟨d,h⟩
  exact opposite d (h x rfl) (h y (congrArg g same.symm))

-- Equality of ALL upper bounds of the two support problems, no compactness required.
theorem same_support (P : Z → Prop) (M : Z → W) (a : Z → ℝ) (b : W → ℝ)
    (shift c : ℝ) (co : ∀ z, P z → b (M z) = a z + shift) :
    (∀ z, P z → a z ≤ c) ↔
    (∀ w, (∃ z, P z ∧ M z = w) → b w ≤ c + shift) := by
  constructor
  · intro h w hw
    obtain ⟨z,hz,rfl⟩ := hw
    rw [co z hz]
    linarith [h z hz]
  · intro h z hz
    have t := h (M z) ⟨z,hz,rfl⟩
    rw [co z hz] at t
    linarith

theorem shared_residual (z w p q a b r s m y e k : ℝ) :
    m-y+k*e+r*z+s*w = (1+a*z+b*w)*m-(y-p*z-q*w)+k*e+
    (r-p-a*m)*z+(s-q-b*m)*w := by ring

-- Extra drift is paid twice when the same guard must still certify both possible protocols.
theorem reuse_guard {w h err drift gain gamma : ℝ}
    (sep : err < h)
    (slack : 2*drift < gain*gamma-(w+h+err)) :
    err+drift < h+drift ∧ w+(h+drift)+(err+drift) < gain*gamma := by
  constructor <;> linarith

theorem normalize_noise {p e x r L d : ℝ}
    (res : |r| ≤ L*e) (noise : |x| ≤ L*d)
    (act : p = r+x) : |p| ≤ L*(e+d) := by
  rw [act,mul_add]
  exact le_trans (abs_add_le _ _) (add_le_add res noise)

theorem resolution {u v t b : ℝ} 
    (mapbound : |v-u| < 2*|t|) (loc : |t| ≤ b/4) :
    |v-u| < b/2 := by linarith

#print axioms Equiv29.lift_stop
#print axioms Equiv29.simulate
#print axioms Equiv29.same_budget
#print axioms Equiv29.coarse_action
#print axioms Equiv29.collision
#print axioms Equiv29.same_support
#print axioms Equiv29.shared_residual
#print axioms Equiv29.reuse_guard
#print axioms Equiv29.normalize_noise
#print axioms Equiv29.resolution
end Equiv29
