import EditMemory

/-!
Round 4. An independent minimum-rank proof of the forward direction of B.
Inspired by Kupferman–Mosheiff (Prop. 7.3 & Thm. 7.4) and
Jecker–Mazzocchi–Wolf (Lemmas 4 & 5).
We keep the old machine's co-reachability relation on the minimum image.
Only the memory has a Fintype instance. No maximal-block lemma is needed.
-/
set_option autoImplicit false
noncomputable section
open Finset EditMemory EditMemory.Reversible
namespace ReviewB

variable {X Y U Q M : Type} (r : System X Y U Q)
variable (a : Machine Y U Q M)

theorem undo_word (rev : Invertible r) (v : List U) :
    ∃ b : List U, ∀ x, b.foldl r.act (v.foldl r.act x) = x := by
  induction v with
  | nil => exact ⟨[],fun _ => rfl⟩
  | cons u v ih =>
    obtain ⟨t,ht⟩ := ih
    obtain ⟨b,hb,_⟩ := rev u
    exact ⟨t++b,fun x => by rw [List.foldl_append,List.foldl_cons,ht,hb]⟩

variable [Fintype M] [DecidableEq M]

def im (w : List U) : Finset M := univ.image (fun s => w.foldl a.tick s)

theorem im_append (w v : List U) :
    im a (w++v) = (im a w).image (fun s => v.foldl a.tick s) := by
  simp [im,image_image,List.foldl_append,Function.comp_def]

theorem min_pad (rev : Invertible r) :
    ∃ w : List U, (∀ x, w.foldl r.act x = x) ∧
      ∀ v : List U, (im a w).card ≤ (im a v).card := by
  classical
  have ex : ∃ n : ℕ, ∃ v, (im a v).card = n := ⟨_,[],rfl⟩
  obtain ⟨v,hv⟩ := Nat.find_spec ex
  obtain ⟨b,hb⟩ := undo_word r rev v
  refine ⟨v++b,fun x => by rw [List.foldl_append,hb],?_⟩
  intro t
  rw [im_append]
  exact card_image_le.trans (hv.le.trans (Nat.find_min' ex ⟨t,rfl⟩))

/-- Every word followed by the pad permutes the minimum image. -/
theorem perm_image (w : List U)
    (least : ∀ v : List U, (im a w).card ≤ (im a v).card) (v : List U) :
    (im a w).image (fun s => (v++w).foldl a.tick s) = im a w := by
  rw [← im_append]
  refine eq_of_subset_of_card_le ?_ (least _)
  rw [← List.append_assoc, im_append a (w++v)]
  intro s hs
  obtain ⟨t,_,rfl⟩ := mem_image.mp hs
  exact mem_image.mpr ⟨t,mem_univ _,rfl⟩

omit [Fintype M] in
/-- A forward-invariant subset of a finite permutation is backward invariant. -/
theorem reverse_test {S : Finset M} (f : M → M) (h : S.image f = S)
    (P : M → Prop) (push : ∀ t, P t → P (f t)) (s : M) (hs : s ∈ S) :
    P (f s) → P s := by
  classical
  have inj : Set.InjOn f (S : Set M) := card_image_iff.mp (congrArg Finset.card h)
  let T := S.filter P
  have sub : T.image f ⊆ T := by
    intro t ht
    obtain ⟨i,hi,rfl⟩ := mem_image.mp ht
    obtain ⟨si,pi⟩ := mem_filter.mp hi
    exact mem_filter.mpr ⟨h ▸ (mem_image_of_mem f si),push i pi⟩
  have inj' : Set.InjOn f (T : Set M) :=
    inj.mono (fun _ h => (mem_filter.mp h).1)
  have eq := eq_of_subset_of_card_le sub (card_image_of_injOn inj').ge
  intro p
  have e : f s ∈ T := mem_filter.mpr ⟨h ▸ (mem_image_of_mem f hs),p⟩
  rw [← eq] at e
  obtain ⟨i,hi,he⟩ := mem_image.mp e
  have same := inj (mem_filter.mp hi).1 hs he
  exact same ▸ (mem_filter.mp hi).2

/-- The paired round trip u w b w is the identity on X, and a permutation
on S. This replaces taking a common finite power of the two actions. -/
theorem exact_step (rev : Invertible r) (w : List U) (pad : ∀ x, w.foldl r.act x = x)
    (least : ∀ v : List U, (im a w).card ≤ (im a v).card)
    (s : M) (hs : s ∈ im a w) (u : U) :
    (fun x => r.act x u) '' block r a s = block r a (([u]++w).foldl a.tick s) := by
  obtain ⟨b,left,right⟩ := rev u
  let l := [u]++w
  let t := b++w
  have fx (x : X) : l.foldl r.act x = r.act x u := by simp [l,pad]
  have gx (x : X) : t.foldl r.act x = b.foldl r.act x := by simp [t,List.foldl_append,pad]
  have unit (x : X) : (l++t).foldl r.act x = x := by rw [List.foldl_append,fx,gx,left]
  have perm : (im a w).image (fun i => (l++t).foldl a.tick i) = im a w := by
    simpa only [t,List.append_assoc] using perm_image a w least (l++b)
  apply Set.Subset.antisymm
  · rintro _ ⟨x,hx,rfl⟩
    have h := moves r hx l
    rw [fx] at h
    exact h
  · intro z hz
    let P (i : M) := b.foldl r.act z ∈ block r a i
    have up (i) (h : P i) : P ((l++t).foldl a.tick i) := by
      have e := moves r h (l++t)
      rw [unit] at e
      exact e
    refine ⟨b.foldl r.act z,?_,right z⟩
    apply reverse_test _ perm P up s hs
    have m := moves r hz t
    rw [gx] at m
    unfold P
    rw [List.foldl_append]
    exact m

theorem rank_reduce (rev : Invertible r) (h : Tracks r a) :
    ∃ D, Closed r D ∧ D.card ≤ Fintype.card M := by
  classical
  obtain ⟨w,pad,least⟩ := min_pad r a rev
  let D := (im a w).image (block r a)
  refine ⟨D,⟨?_,?_,?_⟩,card_image_le.trans (card_le_univ _)⟩
  · intro y
    let s := w.foldl a.tick (a.start y)
    have hs : s ∈ im a w := mem_image.mpr ⟨_,mem_univ (a.start y),rfl⟩
    exact ⟨block r a s,mem_image_of_mem _ hs, fun x hx => ⟨y,x,w,hx,rfl,pad x⟩⟩
  · intro H hH
    obtain ⟨s,_,rfl⟩ := mem_image.mp hH
    exact block_small r h s
  · intro H hH u
    obtain ⟨s,hs,rfl⟩ := mem_image.mp hH
    rw [exact_step r a rev w pad least s hs u]
    apply mem_image_of_mem
    rw [← perm_image a w least [u]]
    exact mem_image_of_mem _ hs

/-- Uses the previous elementary decoder construction only for sufficiency. -/
theorem by_rank (rev : Invertible r) (n : ℕ) :
    Can r n ↔ ∃ D, Closed r D ∧ D.card ≤ n := by
  classical
  constructor
  · rintro ⟨M,i,a,h,hc⟩
    letI := i
    obtain ⟨D,cl,le⟩ := rank_reduce r a rev h
    exact ⟨D,cl,le.trans hc⟩
  · rintro ⟨D,hD,le⟩
    obtain ⟨a,h⟩ := build r hD
    exact ⟨D,inferInstance,a,h,by simpa using le⟩

end ReviewB
end
#print axioms ReviewB.undo_word
#print axioms ReviewB.im_append
#print axioms ReviewB.min_pad
#print axioms ReviewB.perm_image
#print axioms ReviewB.reverse_test
#print axioms ReviewB.exact_step
#print axioms ReviewB.rank_reduce
#print axioms ReviewB.by_rank
