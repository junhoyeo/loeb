-- lean: accept
structure LC where
  const : Int
  coeffs : List Int
theorem p1 (a b : LC) : a.const + b.const = b.const + a.const := by
  simp only [Int.add_comm]
theorem p2 (a b : LC) (x : Int) : a.const + (x + b.const) = b.const + a.const + x := by
  simp only [Int.add_assoc, Int.add_left_comm, Int.add_comm]
theorem p3 (p q : Nat × Nat) (h : Nat → Nat) : h p.1 + q.2 * p.2 = p.2 * q.2 + h p.1 := by
  simp only [Nat.add_comm, Nat.mul_comm]
theorem p4 (n m : Nat) (f : Nat → Nat) : f (n.rec 0 fun _ i => i + 1) + m = m + f (n.rec 0 fun _ i => i + 1) := by
  simp only [Nat.add_comm]
theorem p5 (o : Option Nat) (m : Nat) : (match o with | some a => a | none => 0) + m = m + (match o with | some a => a | none => 0) := by
  simp only [Nat.add_comm]
theorem p6 (p q : Prop) (a : { x : Nat // x > 0 }) (b : Nat) : (a.val = b ∧ q ∧ p) = (p ∧ q ∧ a.val = b) := by
  simp only [and_comm, and_left_comm, and_assoc]
abbrev dbl (n : Nat) := n + n
theorem p7 (a b : Nat) : dbl a + b = b + dbl a := by
  simp only [Nat.add_comm]
theorem p8 (a b : Nat) : (fun x => x + a) b + a = a + (b + a) := by
  simp only [Nat.add_comm]
theorem p9 (a b : Nat) : (let c := a; c + b) + a = a + (a + b) := by
  simp only [Nat.add_comm]
theorem p10 (f : Nat → Nat × Nat) (g : Nat × Nat → Nat → Nat) (a b : Nat) : g (f a) b + (f b).2 = (f b).2 + g (f a) b := by
  simp only [Nat.add_comm]
