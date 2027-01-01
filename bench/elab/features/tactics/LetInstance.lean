-- lean: accept

-- simp finds the instance for a local definition, which it does not unfold itself.
class Good (n : Nat) : Prop where
  ok : True

def dbl (n : Nat) : Nat := n + n

instance (n : Nat) : Good (dbl n) := ⟨trivial⟩

def f (n : Nat) : Nat := n

theorem f_eq (n : Nat) [Good n] : f n = n := rfl

theorem one (k : Nat) : f (dbl k) = dbl k := by
  let m := dbl k
  show f m = m
  simp only [f_eq]

theorem two (k : Nat) : f (f (dbl k)) = dbl k := by
  let m := dbl k
  have : f (f m) = m := by simp only [f_eq]
  exact this

theorem three (k : Nat) : f (dbl k) = dbl k := by
  let j := k
  let m := dbl j
  have : f m = m := by simp only [f_eq]
  exact this

theorem four (k : Nat) : f (dbl k) = dbl k := by
  let j := k
  show f (dbl j) = dbl j
  simp only [f_eq]
