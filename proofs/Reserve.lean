import Fibers

/-! Round 7. Opposite endpoints can be avoided together in a maximum
bipartite matching if each can be avoided separately. Then verify the
integer price table obtained from the four constrained ranks. -/
set_option autoImplicit false
noncomputable section
open Finset Coupled Fibers
open scoped Classical
namespace Reserve
variable {V : Bool → Type} {G M N : Finset (Pair V)}

def MaximalSize (G M : Finset (Pair V)) : Prop :=
  M ⊆ G ∧ Fibers.Matching M ∧ ∀ S ⊆ G, Fibers.Matching S → S.card ≤ M.card

/-- Reachable left endpoints by alternating N then M from a left vertex x. -/
inductive Reach (M N : Finset (Pair V)) (x : V false) : V false → Prop
  | start : Reach M N x x
  | step {u v : V false} {z : V true} :
      Reach M N x u → (u,z) ∈ N → (v,z) ∈ M → Reach M N x v

def cut (M N : Finset (Pair V)) (r : V false → Prop) :=
  M.filter (fun e => r e.1) ∪ N.filter (fun e => ¬r e.1)

theorem cut_sub {r : V false → Prop} (h : M ⊆ G) (g : N ⊆ G) : cut M N r ⊆ G := by
  exact union_subset ((filter_subset _ _).trans h) ((filter_subset _ _).trans g)

theorem cut_size (M N : Finset (Pair V)) (r : V false → Prop) :
    (cut M N r).card + (cut N M r).card = M.card + N.card := by
  have d (A B : Finset (Pair V)) : Disjoint (A.filter fun e => r e.1)
      (B.filter fun e => ¬r e.1) := by
    rw [disjoint_left]
    exact fun e h k => (mem_filter.mp k).2 (mem_filter.mp h).2
  unfold cut
  rw [card_union_of_disjoint (d M N),card_union_of_disjoint (d N M)]
  have h := filter_card_add_filter_neg_card_eq_card (s:=M) (fun e : Pair V => r e.1)
  have g := filter_card_add_filter_neg_card_eq_card (s:=N) (fun e : Pair V => r e.1)
  omega

theorem cut_match (m : Fibers.Matching M) (n : Fibers.Matching N) {r : V false → Prop}
    (h : ∀ a ∈ M, ∀ b ∈ N, a.2 = b.2 → r a.1 → r b.1) :
    Fibers.Matching (cut M N r) := by
  constructor
  · intro a ha b hb eq
    simp only [mem_coe,cut,mem_union,mem_filter] at ha hb
    rcases ha with ⟨da,ra⟩ | ⟨da,ra⟩ <;> rcases hb with ⟨db,rb⟩ | ⟨db,rb⟩
    · exact m.1 da db eq
    · exact (rb (eq ▸ ra)).elim
    · exact (ra (eq.symm ▸ rb)).elim
    · exact n.1 da db eq
  · intro a ha b hb eq
    simp only [mem_coe,cut,mem_union,mem_filter] at ha hb
    rcases ha with ⟨da,ra⟩ | ⟨da,ra⟩ <;> rcases hb with ⟨db,rb⟩ | ⟨db,rb⟩
    · exact m.2 da db eq
    · exact (rb (h a da b db eq ra)).elim
    · exact (ra (h b db a da eq.symm rb)).elim
    · exact n.2 da db eq

theorem avoid_both {x : V false} {y : V true}
    (m : MaximalSize G M) (n : MaximalSize G N)
    (hx : ∀ e ∈ M, e.1 ≠ x) (hy : ∀ e ∈ N, e.2 ≠ y) :
    ∃ S, MaximalSize G S ∧ (∀ e ∈ S, e.1 ≠ x) ∧ (∀ e ∈ S, e.2 ≠ y) := by
  let r := Reach M N x
  have prev (a : Pair V) (ha : a ∈ M) (u : V false) (hu : Reach M N x u)
      (eq : a.1 = u) : ∃ b ∈ N, a.2 = b.2 ∧ r b.1 := by
    cases hu with
    | start => exact (hx a ha eq).elim
    | @step v w z old g k =>
      have e : a = (u,z) := m.2.1.1 ha k eq
      exact ⟨(v,z),g,by rw [e],old⟩
  have h : Fibers.Matching (cut M N r) := by
    apply cut_match m.2.1 n.2.1
    intro a ha b hb eq ra
    obtain ⟨c,hc,ec,rc⟩ := prev a ha _ ra rfl
    have cg : c = b := n.2.1.2 hc hb (ec.symm.trans eq)
    exact cg ▸ rc
  have g : Fibers.Matching (cut N M r) := by
    apply cut_match n.2.1 m.2.1
    rintro ⟨i,j⟩ ha ⟨k,l⟩ hb eq ri
    change j = l at eq
    subst l
    exact Reach.step ri ha hb
  have sub : cut M N r ⊆ G := cut_sub m.1 n.1
  have opp : cut N M r ⊆ G := cut_sub n.1 m.1
  have big := cut_size M N r
  have small := n.2.2 _ opp g
  refine ⟨cut M N r,⟨sub,h,fun S s a => (m.2.2 S s a).trans (by omega)⟩,?_,?_⟩
  · intro e he
    simp only [cut,mem_union,mem_filter] at he
    rcases he with ⟨k,_⟩|⟨_,nr⟩
    · exact hx e k
    · exact fun eq => nr (eq.symm ▸ (Reach.start : Reach M N x x))
  · intro e he
    simp only [cut,mem_union,mem_filter] at he
    rcases he with ⟨k,hr⟩|⟨k,_⟩
    · obtain ⟨b,hb,eq,_⟩ := prev e k _ hr rfl
      exact fun bad => hy b hb (eq.symm.trans bad)
    · exact hy e k

/-- Natural subtraction implements clipping of rank minus one at zero.
a,b,c are the maximum remaining ranks after left, right or joint reservation.
The last assumption is obtained via avoid_both. -/
theorem losses (k a b c : ℕ) (rich : 2 ≤ k)
    (u : a ≤ k) (v : b ≤ k) (p : c ≤ a) (q : c ≤ b)
    (ha : k ≤ a+1) (hb : k ≤ b+1) (hc : k ≤ c+2)
    (both : a = k → b = k → c = k)
    (extraA : a ≤ c+1) (extraB : b ≤ c+1) :
    let l := (k-1)-(a-1)
    let t := (k-1)-(b-1)
    let z := (k-1)-(c-1)
    (l ≤ 1 ∧ t ≤ 1) ∧ (z = l+t ∨ (l = 1 ∧ t = 1 ∧ z = 1)) := by
  dsimp
  omega

end Reserve
end
#print axioms Reserve.cut_sub
#print axioms Reserve.cut_size
#print axioms Reserve.cut_match
#print axioms Reserve.avoid_both
#print axioms Reserve.losses
