import Bridge31

namespace Prices31
open Even31 Path31 Bridge31
set_option autoImplicit false
noncomputable section

/-- Relaxed oracle for lower bounds. Actual implementations must supply legal addresses. -/
inductive Action where
  | qual : (Bool → ℤ) → Action
  | height (k b : ℝ) (p : 0 < k) (m : k ≤ 24) (l : 0 ≤ b) (h : b ≤ 1/4)

def read : Action → Bool → ℝ → ℤ
  | .qual f, c, _ => f c
  | .height k b _ _ _ _, _, w => rnd (point k b w)

def target (c : Bool) (w : ℝ) := Truth (if c then 1 else 49/57) w
def Two (p q : Action) : Prop :=
  ∃ d : ℤ → ℤ → Bool, ∀ c w, Band (4/5) (8/5) w →
    d (read p c w) (read q c w) = target c w

theorem reverse_two {p q : Action} (ok : Two p q) : Two q p := by
  obtain ⟨d,h⟩ := ok
  exact ⟨fun a b => d b a, h⟩

theorem two_qual (f g : Bool → ℤ) : ¬ Two (.qual f) (.qual g) := by
  rintro ⟨d,h⟩
  have a := h true 1 (by norm_num [Band])
  have b := h true (3/2) (by norm_num [Band])
  norm_num [read,target,Truth] at a b
  simp [a] at b

theorem qual_height (f : Bool → ℤ) (K B : ℝ) (p : 0<K) (m : K≤24)
    (l : 0≤B) (h : B≤1/4) : ¬ Two (.qual f) (.height K B p m l h) := by
  rintro ⟨d,r⟩
  apply single_cannot_serve_both p m l h
  exact ⟨⟨(),d (f true),r true⟩,⟨(),d (f false),r false⟩⟩

theorem two_fixed_impossible (p q : Action) : ¬ Two p q := by
  cases p with
  | qual f =>
    cases q with
    | qual g => exact two_qual f g
    | height k b a m l h => exact qual_height f k b a m l h
  | height k b a m l h =>
    cases q with
    | qual g => exact fun r => qual_height g k b a m l h (reverse_two r)
    | height k' b' a' m' l' h' =>
      rintro ⟨d,j⟩
      have r := j true (19/20) (by norm_num [Band])
      have s := j false (19/20) (by norm_num [Band])
      norm_num [read,target,Truth] at r s
      simp [r] at s

theorem one_impossible (p : Action) :
    ¬ ∃ d : ℤ → Bool, ∀ c w, Band (4/5) (8/5) w → d (read p c w) = target c w := by
  rintro ⟨d,h⟩
  exact two_fixed_impossible p p ⟨fun a _ => d a,h⟩

def J : Action := .qual (fun c => if c then 1 else 0)
def Zc : Action := .height 24 (5/48) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
def Zs : Action := .height 24 (285/2392) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
def follow (code : ℤ) := if code=1 then Zc else Zs
def decode (code : ℤ) : Bool := if code ≤ 2 then true else false

theorem adaptive_two (c : Bool) (w : ℝ) (h : Band (4/5) (8/5) w) :
    decode (read (follow (read J c w)) c w) = target c w := by
  cases c <;> simp [read,J,follow,Zc,Zs,decode,target,Truth,manual_high w h,manual_low w h]

theorem fixed_three (c : Bool) (w : ℝ) (h : Band (4/5) (8/5) w) :
    decode (if read J c w = 1 then read Zc c w else read Zs c w) = target c w := by
  cases c <;> simp [read,J,Zc,Zs,decode,target,Truth,manual_high w h,manual_low w h]

end
end Prices31
#print axioms Prices31.reverse_two
#print axioms Prices31.two_qual
#print axioms Prices31.qual_height
#print axioms Prices31.two_fixed_impossible
#print axioms Prices31.one_impossible
#print axioms Prices31.adaptive_two
#print axioms Prices31.fixed_three
