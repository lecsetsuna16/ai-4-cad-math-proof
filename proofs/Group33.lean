import Select33

namespace Group33
open Select33
set_option autoImplicit false
noncomputable section
open Classical
variable {I J : Type}

/-- A source box, normalized independently in each nuisance coordinate. -/
def mix (x y a : U) : U :=
  ⟨x.val + a.val*(y.val-x.val),by
    constructor
    · nlinarith [mul_nonneg a.2.1 y.2.1, mul_nonneg (sub_nonneg.mpr a.2.2) x.2.1]
    · nlinarith [mul_nonneg a.2.1 (sub_nonneg.mpr y.2.2),
        mul_nonneg (sub_nonneg.mpr a.2.2) (sub_nonneg.mpr x.2.2)]⟩
theorem ends (x y : U) : mix x y zero = x ∧ mix x y one = y := by
  constructor <;> apply Subtype.ext <;> simp [mix,zero,one]

structure Signs (I J : Type) where
  pos : I → J → Prop
  neg : I → J → Prop
  ep : ∀ i h j, pos i j → pos h j → i = h
  en : ∀ i h j, neg i j → neg h j → i = h
  excl : ∀ i j, pos i j → ¬neg i j

def Ordered (g : Signs I J) (F : I → U → (J → U) → ℤ) :=
  ∀ i a b x y, a ≤ b →
    (∀ j, g.pos i j → x j ≤ y j) → (∀ j, g.neg i j → y j ≤ x j) →
    F i a x ≤ F i b y
def loss (g : Signs I J) (x y : J → U) (i : I) (j : J) :=
  (g.pos i j ∧ y j < x j) ∨ (g.neg i j ∧ x j < y j)
variable (g : Signs I J) (x y : J → U)

theorem unique_loss {i h : I} {j : J} (p : loss g x y i j) (q : loss g x y h j) : i=h := by
  rcases p with ⟨e,d⟩|⟨e,d⟩ <;> rcases q with ⟨m,n⟩|⟨m,n⟩
  · exact g.ep _ _ _ e m
  · exact (not_lt.mpr d.le n).elim
  · exact (not_lt.mpr d.le n).elim
  · exact g.en _ _ _ e m

def drive (z : I → U) (j : J) : U :=
  if h : ∃ i, loss g x y i j then z (Classical.choose h) else zero
def path (z : I → U) (j : J) := mix (x j) (y j) (drive g x y z j)
def block (i : I) (z : I → U) (r : U) (j : J) :=
  mix (x j) (y j) (if loss g x y i j then r else drive g x y z j)

theorem diagonal (i : I) (z : I → U) : block g x y i z (z i) = path g x y z := by
  funext j
  unfold block path
  split
  next h =>
    have e : ∃ k, loss g x y k j := ⟨i,h⟩
    simp only [drive,dif_pos e,unique_loss g x y (Classical.choose_spec e) h]
  next => rfl

theorem path_order {a b r t : U}
    (up : a ≤ b → r ≤ t) (dn : b < a → t ≤ r) : mix a b r ≤ mix a b t := by
  change a.val + r.val*(b.val-a.val) ≤ a.val + t.val*(b.val-a.val)
  rcases le_or_gt a b with e|e
  · have v : r.val ≤ t.val := up e
    have w : a.val ≤ b.val := e
    linarith only [mul_le_mul_of_nonneg_right v (sub_nonneg.mpr w)]
  · have v : t.val ≤ r.val := dn e
    have w : b.val ≤ a.val := e.le
    linarith only [mul_le_mul_of_nonpos_right v (sub_nonpos.mpr w)]

theorem box_order {z w : I → U} {r t : U} (i : I) (off : z ≤ w) (own : t ≤ r) :
    (∀ j, g.pos i j → block g x y i z r j ≤ block g x y i w t j) ∧
    (∀ j, g.neg i j → block g x y i w t j ≤ block g x y i z r j) := by
  have d (j : J) : drive g x y z j ≤ drive g x y w j := by
    unfold drive
    split
    · exact off _
    · exact le_rfl
  constructor
  · intro j h
    have eq : loss g x y i j ↔ y j < x j := by simp [loss,h,g.excl i j h]
    simp only [block,eq]
    apply path_order
    · intro e
      simpa only [if_neg (not_lt.mpr e)] using d j
    · intro e
      simp only [if_pos e]
      exact own
  · intro j h
    have no : ¬g.pos i j := fun v => g.excl i j v h
    have eq : loss g x y i j ↔ x j < y j := by simp [loss,h,no]
    simp only [block,eq]
    rcases lt_trichotomy (x j) (y j) with e|e|e
    · simp only [if_pos e]
      exact path_order (fun _ => own) (fun m => (not_lt.mpr e.le m).elim)
    · rw [e]
      apply le_of_eq
      apply Subtype.ext
      simp [mix]
    · simp only [if_neg (not_lt.mpr e.le)]
      exact path_order (fun m => (not_lt.mpr m e).elim) (fun _ => d j)

def Narrow (g : Signs I J) (L H : I → U → (J → U) → ℤ) :=
  ∀ a x y i z k,
    L i a (block g x y i z one) ≤ k → k ≤ H i a (block g x y i z zero) →
    ∃ r, L i a (block g x y i z r) ≤ k ∧ k ≤ H i a (block g x y i z r)

theorem bracket (i : I) (z : I → U) :
    (∀ j, g.pos i j → x j ≤ block g x y i z zero j) ∧
    (∀ j, g.neg i j → block g x y i z zero j ≤ x j) ∧
    (∀ j, g.pos i j → block g x y i z one j ≤ y j) ∧
    (∀ j, g.neg i j → y j ≤ block g x y i z one j) := by
  have range (r : U) : zero ≤ r ∧ r ≤ one := ⟨r.2.1,r.2.2⟩
  refine ⟨?_,?_,?_,?_⟩
  · intro j h
    unfold block
    split
    · exact (ends _ _).1.symm.le
    next u =>
      have p : x j ≤ y j := le_of_not_gt fun e => u (.inl ⟨h,e⟩)
      exact (ends _ (y j)).1.symm.le.trans (path_order (fun _ => (range _).1) (fun e => (not_lt.mpr p e).elim))
  · intro j h
    unfold block
    split
    · exact (ends _ _).1.le
    next u =>
      have p : y j ≤ x j := le_of_not_gt fun e => u (.inr ⟨h,e⟩)
      rcases p.eq_or_lt with e|e
      · rw [e]
        apply le_of_eq
        apply Subtype.ext
        simp [mix]
      · exact (path_order (fun c => (not_lt.mpr c e).elim) (fun _ => (range _).1)).trans (ends _ _).1.le
  · intro j h
    unfold block
    split
    · exact (ends _ _).2.le
    next u =>
      have p : x j ≤ y j := le_of_not_gt fun e => u (.inl ⟨h,e⟩)
      exact (path_order (fun _ => (range _).2) (fun e => (not_lt.mpr p e).elim)).trans (ends _ _).2.le
  · intro j h
    unfold block
    split
    · exact (ends _ _).2.symm.le
    next u =>
      have p : y j ≤ x j := le_of_not_gt fun e => u (.inr ⟨h,e⟩)
      rcases p.eq_or_lt with e|e
      · rw [e]
        apply le_of_eq
        apply Subtype.ext
        simp [mix]
      · exact (ends (x j) _).2.symm.le.trans (path_order (fun c => (not_lt.mpr c e).elim) (fun _ => (range _).2))
def can (L H : I → U → (J → U) → ℤ) (k : I → ℤ) (a : U) :=
  ∃ t, ∀ i, L i a t ≤ k i ∧ k i ≤ H i a t

def along (x y : J → U) (r : U) : J → U := fun j => mix (x j) (y j) r
def NoSkip (L H : I → U → (J → U) → ℤ) :=
  ∀ i s a b k, L i s b ≤ k → k ≤ H i s a →
    ∃ r, L i s (along a b r) ≤ k ∧ k ≤ H i s (along a b r)

theorem to_blocks {L H : I → U → (J → U) → ℤ} (ok : NoSkip L H) : Narrow g L H := by
  intro a v w i z k e f
  obtain ⟨r,h⟩ := ok i a _ _ k e f
  have eq : along (block g v w i z zero) (block g v w i z one) r = block g v w i z r := by
    funext j
    by_cases p : loss g v w i j
    · simp only [along,block,if_pos p,(ends _ _).1,(ends _ _).2]
    · simp only [along,block,if_neg p]
      apply Subtype.ext
      simp [mix]
  rw [eq] at h
  exact ⟨r,h⟩

theorem sandwich {L H : I → U → (J → U) → ℤ}
    (l : Ordered g L) (h : Ordered g H) (ok : NoSkip L H)
    {a b s : U} (e : a ≤ s) (f : s ≤ b) {k : I → ℤ}
    (u : ∃ p, ∀ i, k i ≤ H i a p) (v : ∃ q, ∀ i, L i b q ≤ k i) : can L H k s := by
  obtain ⟨p,hp⟩ := u
  obtain ⟨q,hq⟩ := v
  let A := fun (i : I) z r => L i s (block g p q i z r)
  let B := fun (i : I) z r => H i s (block g p q i z r)
  have ord (i : I) {z w : I → U} {r t : U} (x0 : z ≤ w) (x1 : t ≤ r) :
      A i z r ≤ A i w t ∧ B i z r ≤ B i w t := by
    obtain ⟨j,m⟩ := box_order g p q i x0 x1
    exact ⟨l i s s _ _ le_rfl j m,h i s s _ _ le_rfl j m⟩
  have bl (i : I) z : A i z one ≤ k i := by
    obtain ⟨_,_,j,m⟩ := bracket g p q i z
    exact (l i s b _ _ f j m).trans (hq i)
  have bh (i : I) z : k i ≤ B i z zero := by
    obtain ⟨j,m,_⟩ := bracket g p q i z
    exact (hp i).trans (h i a s _ _ e j m)
  obtain ⟨z,hz⟩ := joint A B k
    (fun i u _ _ m => (ord i (le_refl u) m).1)
    (fun i u _ _ m => (ord i (le_refl u) m).2)
    (fun i r _ _ m => (ord i m (le_refl r)).1)
    (fun i r _ _ m => (ord i m (le_refl r)).2)
    (to_blocks g ok s p q) bl bh
  refine ⟨path g p q z,fun i => ?_⟩
  simpa only [A,B,diagonal] using hz i

theorem interpolate {L H : I → U → (J → U) → ℤ}
    (l : Ordered g L) (h : Ordered g H) (ok : NoSkip L H)
    {a b s : U} (e : a ≤ s) (f : s ≤ b) {k : I → ℤ}
    (u : can L H k a) (v : can L H k b) : can L H k s := by
  obtain ⟨p,hp⟩ := u
  obtain ⟨q,hq⟩ := v
  exact sandwich g l h ok e f ⟨p,fun i => (hp i).2⟩ ⟨q,fun i => (hq i).1⟩

theorem ordered_decoder {L H : I → U → (J → U) → ℤ}
    (l : Ordered g L) (h : Ordered g H) (ok : NoSkip L H)
    {a b : U} (ab : a ≤ b)
    (clean : ∀ k, can L H k a → ¬ can L H k b)
    {s : U} (k : I → ℤ) (w : can L H k s) (gap : s ≤ a ∨ b ≤ s) :
    (∃ p, ∀ i, k i ≤ H i a p) ↔ s ≤ a := by
  obtain ⟨q,hq⟩ := w
  constructor
  · intro low
    rcases gap with u|v
    · exact u
    have high : ∃ z, ∀ i, L i b z ≤ k i := by
      exact ⟨q,fun i => (l i b s q q v (fun _ _ => le_rfl) (fun _ _ => le_rfl)).trans (hq i).1⟩
    exact (clean k (sandwich g l h ok le_rfl ab low high)
      (sandwich g l h ok ab le_rfl low high)).elim
  · intro u
    exact ⟨q,fun i => (hq i).2.trans (h i s a q q u (fun _ _ => le_rfl) (fun _ _ => le_rfl))⟩

theorem endpoints {L H : I → U → (J → U) → ℤ}
    (l : Ordered g L) (h : Ordered g H) (ok : NoSkip L H) (k : I → ℤ)
    (a b : U) (ab : a ≤ b) :
    (∃ x y, x ≤ a ∧ b ≤ y ∧ can L H k x ∧ can L H k y) ↔ can L H k a ∧ can L H k b := by
  constructor
  · rintro ⟨u,v,m,n,p,q⟩
    exact ⟨interpolate g l h ok m (ab.trans n) p q,interpolate g l h ok (m.trans ab) n p q⟩
  · exact fun z => ⟨a,b,le_rfl,le_rfl,z⟩
end
end Group33
#print axioms Group33.ends
#print axioms Group33.unique_loss
#print axioms Group33.diagonal
#print axioms Group33.path_order
#print axioms Group33.box_order
#print axioms Group33.bracket
#print axioms Group33.to_blocks
#print axioms Group33.sandwich
#print axioms Group33.ordered_decoder
#print axioms Group33.interpolate
#print axioms Group33.endpoints
