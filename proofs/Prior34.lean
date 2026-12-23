import Group33

namespace Prior34
open Group33 Select33
set_option autoImplicit false
noncomputable section
open Classical
variable {I J : Type} (g : Signs I J) (T : (J → U) → Prop)

def Stable := ∀ x y, T x → T y → ∀ z, T (path g x y z)
def Ach (L H : I → U → (J → U) → ℤ) (k : I → ℤ) (a : U) :=
  ∃ t, T t ∧ ∀ i, L i a t ≤ k i ∧ k i ≤ H i a t

def Relative (F : I → U → (J → U) → ℤ) :=
  ∀ i a b x y, T x → T y → a ≤ b →
    (∀ j, g.pos i j → x j ≤ y j) → (∀ j, g.neg i j → y j ≤ x j) →
    F i a x ≤ F i b y
def OnLines (L H : I → U → (J → U) → ℤ) :=
  ∀ i s a b k, T a → T b → L i s b ≤ k → k ≤ H i s a →
    ∃ r, L i s (along a b r) ≤ k ∧ k ≤ H i s (along a b r)

theorem legal (cl : Stable g T) {p q : J → U} (hp : T p) (hq : T q)
    (i : I) (z : I → U) (r : U) : T (block g p q i z r) := by
  let w := fun k => if k = i then r else z k
  have eq : block g p q i z r = path g p q w := by
    funext j
    unfold block path
    congr 1
    by_cases a : ∃ k, loss g p q k j
    · simp only [drive,dif_pos a,w]
      split
      next e => rw [if_pos (unique_loss g p q (Classical.choose_spec a) e)]
      next e =>
        have ne : Classical.choose a ≠ i := by
          intro h
          exact e (h ▸ Classical.choose_spec a)
        rw [if_neg ne]
    · simp only [drive,dif_neg a,if_neg (show ¬loss g p q i j from
        fun h => a ⟨i,h⟩)]
  exact eq.symm ▸ cl p q hp hq w

variable {L H : I → U → (J → U) → ℤ}
theorem sandwichT (cl : Stable g T)
    (l : Relative g T L) (h : Relative g T H) (ok : OnLines T L H)
    {a b s : U} (e : a ≤ s) (f : s ≤ b) {k : I → ℤ}
    (u : ∃ p, T p ∧ ∀ i, k i ≤ H i a p) (v : ∃ q, T q ∧ ∀ i, L i b q ≤ k i) :
    Ach T L H k s := by
  obtain ⟨p,tp,hp⟩ := u
  obtain ⟨q,tq,hq⟩ := v
  have good := legal g T cl tp tq
  have jump : ∀ i z n,
      L i s (block g p q i z one) ≤ n → n ≤ H i s (block g p q i z zero) →
      ∃ r, L i s (block g p q i z r) ≤ n ∧ n ≤ H i s (block g p q i z r) := by
    intro i z n a0 b0
    obtain ⟨r,hr⟩ := ok i s _ _ n (good i z zero) (good i z one) a0 b0
    have eq : along (block g p q i z zero) (block g p q i z one) r = block g p q i z r := by
      funext j
      by_cases v0 : loss g p q i j
      · simp only [along,block,if_pos v0,(ends _ _).1,(ends _ _).2]
      · simp only [along,block,if_neg v0]
        apply Subtype.ext
        simp [mix]
    rw [eq] at hr
    exact ⟨r,hr⟩
  let A := fun (i : I) z r => L i s (block g p q i z r)
  let B := fun (i : I) z r => H i s (block g p q i z r)
  have ord (i : I) {z w : I → U} {r t : U} (x0 : z ≤ w) (x1 : t ≤ r) :
      A i z r ≤ A i w t ∧ B i z r ≤ B i w t := by
    obtain ⟨j,m⟩ := box_order g p q i x0 x1
    exact ⟨l i s s _ _ (good i z r) (good i w t) le_rfl j m,h i s s _ _ (good i z r) (good i w t) le_rfl j m⟩
  have bl (i : I) z : A i z one ≤ k i := by
    obtain ⟨_,_,j,m⟩ := bracket g p q i z
    exact (l i s b _ _ (good i z one) tq f j m).trans (hq i)
  have bh (i : I) z : k i ≤ B i z zero := by
    obtain ⟨j,m,_⟩ := bracket g p q i z
    exact (hp i).trans (h i a s _ _ tp (good i z zero) e j m)
  obtain ⟨z,hz⟩ := joint A B k
    (fun i u _ _ m => (ord i (le_refl u) m).1)
    (fun i u _ _ m => (ord i (le_refl u) m).2)
    (fun i r _ _ m => (ord i m (le_refl r)).1)
    (fun i r _ _ m => (ord i m (le_refl r)).2)
    jump bl bh
  refine ⟨path g p q z,cl p q tp tq z,fun i => ?_⟩
  simpa only [A,B,diagonal] using hz i


theorem interval (cl : Stable g T)
    (l : Relative g T L) (h : Relative g T H) (ok : OnLines T L H)
    {a b s : U} (e : a ≤ s) (f : s ≤ b) {k : I → ℤ}
    (u : Ach T L H k a) (v : Ach T L H k b) : Ach T L H k s := by
  obtain ⟨p,tp,hp⟩ := u
  obtain ⟨q,tq,hq⟩ := v
  exact sandwichT g T cl l h ok e f ⟨p,tp,fun i => (hp i).2⟩ ⟨q,tq,fun i => (hq i).1⟩

theorem endpointsT (cl : Stable g T)
    (l : Relative g T L) (h : Relative g T H) (ok : OnLines T L H) (k : I → ℤ)
    (a b : U) (ab : a ≤ b) :
    (∃ x y, x ≤ a ∧ b ≤ y ∧ Ach T L H k x ∧ Ach T L H k y) ↔
      Ach T L H k a ∧ Ach T L H k b := by
  constructor
  · rintro ⟨u,v,m,n,p,q⟩
    exact ⟨interval g T cl l h ok m (ab.trans n) p q,
      interval g T cl l h ok (m.trans ab) n p q⟩
  · exact fun z => ⟨a,b,le_rfl,le_rfl,z⟩
end
end Prior34
#print axioms Prior34.legal
#print axioms Prior34.sandwichT
#print axioms Prior34.interval
#print axioms Prior34.endpointsT
