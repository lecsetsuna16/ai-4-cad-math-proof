import Std

/- Deterministic trees. The list predicate may charge prefix commitments.
   A batch may be linearized in its committed order, ignoring partial replies. -/
namespace First37
set_option autoImplicit false
variable {X Q R : Type}

inductive Tree (Q R : Type) where
  | answer (y : Bool)
  | ask (q : Q) (k : R → Tree Q R)

variable (readout : X → Q → R) (label : X → Bool)
def walk (x : X) : Tree Q R → List Q × Bool
  | .answer y => ([],y)
  | .ask q k => let u := walk x (k (readout x q)); (q :: u.1,u.2)
def agree (x y : X) (s : List Q) : Prop :=
  ∀ q ∈ s, readout x q = readout y q
def proofAt (x : X) (s : List Q) : Prop :=
  ∀ y, agree readout x y s → label y = label x

theorem replay (x y : X) (t : Tree Q R)
    (h : agree readout x y (walk readout x t).1) :
    walk readout x t = walk readout y t := by
  induction t with
  | answer _ => rfl
  | ask q k ih =>
    have hq : readout x q = readout y q := h q (by simp [walk])
    have hh : agree readout x y (walk readout x (k (readout x q))).1 :=
      fun a ha => h a (by simp [walk,ha])
    simp only [walk, ← hq, ih (readout x q) hh]

theorem leafProof (t : Tree Q R) (ok : ∀ x, (walk readout x t).2 = label x) (x : X) :
    proofAt readout label x (walk readout x t).1 := by
  intro y h
  rw [← ok y, ← ok x, replay readout x y t h]

theorem fork (x y : X) (t : Tree Q R) :
    agree readout x y (walk readout x t).1 ∨
    ∃ q, q ∈ (walk readout x t).1 ∧ q ∈ (walk readout y t).1 ∧ readout x q ≠ readout y q := by
  induction t with
  | answer _ => left; simp [agree,walk]
  | ask q k ih =>
    by_cases h : readout x q = readout y q
    · rcases ih (readout x q) with g | ⟨a,b,c,d⟩
      · left
        intro v hv
        simp only [walk,List.mem_cons] at hv
        rcases hv with rfl | s
        · exact h
        · exact g v s
      · right
        exact ⟨a,by simp [walk,b], by simp [walk,← h,c],d⟩
    · right; exact ⟨q,by simp [walk],by simp [walk],h⟩

variable (cheap : List Q → Prop)
def possible (x : X) (a : Q) : Prop :=
  ∃ s, cheap s ∧ proofAt readout label x s ∧ a ∈ s

/-- A pair may have the SAME label. Neither common cheap proof nor affordable
    first diverging query implies no correct tree within the path budget. -/
theorem obstruction (x y : X)
    (joint : ∀ s, cheap s → proofAt readout label x s → ¬ agree readout x y s)
    (split : ∀ a, readout x a ≠ readout y a →
      possible readout label cheap x a → ¬ possible readout label cheap y a)
    (t : Tree Q R) (ok : ∀ z, (walk readout z t).2 = label z) :
    ¬ ∀ z, cheap (walk readout z t).1 := by
  intro all
  have hx := leafProof readout label t ok x
  have hy := leafProof readout label t ok y
  rcases fork readout x y t with h|⟨a,b,c,d⟩
  · exact joint _ (all x) hx h
  · exact split a d ⟨_,all x,hx,b⟩ ⟨_,all y,hy,c⟩

end First37
#print axioms First37.replay
#print axioms First37.leafProof
#print axioms First37.fork
#print axioms First37.obstruction
