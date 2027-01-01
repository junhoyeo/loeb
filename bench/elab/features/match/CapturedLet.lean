/-! A `let` variable that a local helper uses is a parameter of the helper, unless its value is needed
for the types: then it stays a `let`, after the binders of the helper. -/

theorem parameter (w : ∀ p : Prop, p) (l : List Nat) : l.length = l.length := by
  let f := fun (a b : Nat) => a + b
  let rec go : ∀ l : List Nat, l.foldr f 0 = l.sum
    | [] => w _
    | _ :: as => by have := go as; exact w _
  rfl
theorem needed (w : ∀ p : Prop, p) (l : List Nat) : l.length = l.length := by
  let f := fun (a b : Nat) => a + b
  let rec go : ∀ (l : List Nat) (i : Nat), l.foldr f i = i + l.sum
    | [], _ => rfl
    | a :: as, i => by
      have := go as i
      simp only [List.foldr, f]
      exact w _
  rfl
theorem closed (w : ∀ p : Prop, p) (l : List Nat) : l.length = l.length := by
  have f := fun (a b : Nat) => a + b
  let rec go : ∀ l : List Nat, l.foldr f 0 = l.sum
    | [] => w _
    | _ :: as => by have := go as; exact w _
  rfl
def value (n : Nat) : Nat :=
  let k := n + 1
  let rec go : Nat → Nat
    | 0 => k
    | m + 1 => go m
  go n
theorem plain (l : List Nat) : l.length = l.length := by
  let k := l.length
  let rec go (m : Nat) : m + 0 = m := by
    have : k = l.length := rfl
    rfl
  rfl
