-- lean: accept
/-! A function by alternatives takes the types of its variables without `autoParam` and `optParam`. -/
namespace DefaultArgument
structure W where
  ds : Array Nat
def W.size (w : W) := w.ds.size
def g1 : (ds : W) → (i : Nat) → (h : i < ds.size := by decide) → Nat
  | ⟨ds⟩, i, h => ds[i]'h
def g2 : (i : Nat) → (h : i < 3 := by decide) → (k : Nat := 4) → Nat
  | 0, _, k => k
  | n+1, h, _ => n
theorem g3 : (i : Nat) → (h : i < 3 := by decide) → i < 4
  | 0, _ => by decide
  | n+1, h => by omega
def g4 (i : Nat) : (h : i < 3 := by decide) → Nat := fun h => match i, h with
  | 0, _ => 0
  | n+1, h => n
def g5 : (i : Nat) → (h : i < 3 := by decide) → Nat := fun i h => i
def g6 (i : Nat) (h : i < 3 := by decide) : Nat := match i, h with
  | 0, _ => 0
  | n+1, h => n
def g7 : (i : Nat) → (h : i < 3 := by decide) → Nat := by
  intro i h
  exact match i, h with
  | 0, _ => 0
  | n+1, h => n
def g8 : List Nat → (k : Nat := 4) → Nat
  | [], k => k
  | _ :: l, k => g8 l k
end DefaultArgument
