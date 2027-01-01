-- lean: accept

-- A registered eliminator counts for the type as it is written, before it is unfolded.
def Wrap (α : Type) := Option α

def Wrap.zero {α : Type} : Wrap α := none

def Wrap.coe {α : Type} (a : α) : Wrap α := some a

@[elab_as_elim, induction_eliminator, cases_eliminator]
def Wrap.recZeroCoe {α : Type} {motive : Wrap α → Sort u} (zero : motive Wrap.zero)
    (coe : ∀ a, motive (Wrap.coe a)) : ∀ n, motive n
  | none => zero
  | some a => coe a

def Plain (α : Type) := Option α

theorem named {α : Type} (p : Wrap α → Prop) (h : p Wrap.zero) (g : ∀ a, p (Wrap.coe a)) (x : Wrap α) : p x := by
  cases x with
  | zero => exact h
  | coe a => exact g a

theorem rewritten {α : Type} (p : Wrap α → Prop) (h : p Wrap.zero = True) (g : ∀ a, p (Wrap.coe a)) (x : Wrap α) : p x := by
  cases x
  · simp only [h]
  · exact g _

theorem reverted {α : Type} (p : Wrap α → Prop) (x : Wrap α) (q : p x) :
    p Wrap.zero ∨ ∃ a, p (Wrap.coe a) := by
  cases x
  · exact Or.inl q
  · exact Or.inr ⟨_, q⟩

theorem expression {α : Type} (p : Wrap α → Prop) (h : p Wrap.zero) (g : ∀ a, p (Wrap.coe a)) (f : Nat → Wrap α) : p (f 0) := by
  cases f 0 with
  | zero => exact h
  | coe a => exact g a

theorem inductive_step {α : Type} (p : Wrap α → Prop) (h : p Wrap.zero) (g : ∀ a, p (Wrap.coe a)) (x : Wrap α) : p x := by
  induction x with
  | zero => exact h
  | coe a => exact g a

theorem unfolded {α : Type} (x : Plain α) : x = none ∨ ∃ a, x = some a := by
  cases x with
  | none => exact Or.inl rfl
  | some a => exact Or.inr ⟨a, rfl⟩
