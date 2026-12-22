import Cut22

/- Independent supplement to commit 0951ffc. This covers well-founded, deterministic
query trees and a fixed accepting path. It does not verify the physical geometry. -/
namespace R22Bridge
set_option autoImplicit false

theorem review_upper {x y t a : ℝ} (hx : x ≤ t) (hy : t+a ≤ y)
    (small : y-x < a) : False := by
  linarith

theorem review_both {x y t a : ℝ} (small : y-x < a) :
    (x ≤ t-a → y ≤ t) ∧ (t+a ≤ y → t < x) := by
  constructor
  · intro hx
    exact Cut22.review_zone hx small.le
  · intro hy
    exact lt_of_not_ge (fun hx => review_upper hx hy small)

inductive Tree (Q Y R : Type) : Type
| leaf (out : R)
| ask (q : Q) (next : Y → Tree Q Y R)

variable {Q Y R X : Type} [DecidableEq Q]

def run (s : Q → Y) : Tree Q Y R → R
| .leaf x => x
| .ask q k => run s (k (s q))

def path (s : Q → Y) : Tree Q Y R → Finset Q
| .leaf _ => ∅
| .ask q k => insert q (path s (k (s q)))

theorem separate (s t : Q → Y) (d : Tree Q Y R)
    (h : run s d ≠ run t d) : ∃ q ∈ path s d, s q ≠ t q := by
  induction d with
  | leaf x => exact (h rfl).elim
  | ask q k ih =>
    by_cases e : s q = t q
    · rw [run, run, ← e] at h
      obtain ⟨z, hz, ne⟩ := ih (s q) h
      exact ⟨z, Finset.mem_insert_of_mem hz, ne⟩
    · exact ⟨q, Finset.mem_insert_self _ _, e⟩

theorem path_groups {G J : Type} [Fintype G] [Nonempty J]
    (d : Tree Q Y R) (read : X → Q → Y) (a : X)
    (g : Q → G) (j : Q → J) (bad : X → Prop)
    (avoid : ∀ i k, ∃ x, bad x ∧ ∀ q, read a q ≠ read x q → g q = i ∧ j q ≠ k)
    (correct : ∀ x, bad x → run (read a) d ≠ run (read x) d) :
    Fintype.card G * 2 ≤ (path (read a) d).card := by
  let T := path (read a) d
  have hb : Fintype.card G * 2 ≤ Fintype.card (↥T) := by
    apply Cut22.two_per_group (fun q : ↥T => g q.val) (fun q => j q.val)
      bad (fun x q => read a q.val ≠ read x q.val)
    · intro i k
      obtain ⟨x,hx,w⟩ := avoid i k
      exact ⟨x,hx,fun q => w q.val⟩
    · intro x hx
      obtain ⟨q,hq,ne⟩ := separate _ _ d (correct x hx)
      exact ⟨⟨q,hq⟩,ne⟩
  simpa [T] using hb

theorem path_cut {I : Type} [LinearOrder I]
    (d : Tree Q Y R) (r : Q → I → Y) (b : I) (both : ∃ y, b < y)
    (iv : ∀ q x y z, x ≤ y → y ≤ z → r q x = r q z → r q y = r q z)
    (correct : ∀ y, b < y → run (fun q => r q b) d ≠ run (fun q => r q y) d) :
    ∃ q ∈ path (fun i => r i b) d, ∀ y, b < y → r q b ≠ r q y := by
  apply (Cut22.sharp_cut _ r b both iv).mp
  intro x y hx hy
  obtain ⟨q,hq,ne⟩ := separate _ _ d (correct y hy)
  exact ⟨q,hq,fun he => ne (iv q x b y hx hy.le he)⟩

end R22Bridge
#print axioms R22Bridge.review_upper
#print axioms R22Bridge.review_both
#print axioms R22Bridge.separate
#print axioms R22Bridge.path_groups
#print axioms R22Bridge.path_cut
