-- lean: accept
theorem s1 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices h : ∀ n : Nat, p n by
    intro n e
    exact h n
  exact k
theorem s2 (p : Nat → Prop) (k : ∀ n, p n) : ∀ (n : Nat) (_ : n = n), p n := by
  suffices h : ∀ n : Nat, p n by
    intro n e
    exact h n
  exact k
theorem s3 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices h : ∀ n : Nat, p n from by
    intro n e
    exact h n
  exact k
theorem s4 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices h : ∀ n : Nat, p n by
    intros
    apply h
  exact k
theorem c1 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  intro n e
  exact k n
theorem c2 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  have h : ∀ n : Nat, p n := k
  intro n e
  exact h n
theorem c3 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  refine ?_
  intro n e
  exact k n
theorem c6 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  refine no_implicit_lambda% (have h := k; by intro n e; exact h n)
theorem c7 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices h : True from by
    intro n e
    exact k n
  trivial
theorem c8 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices h : True by
    intro n
    intro e
    exact k n
  trivial
theorem b1 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices h : True from fun {n} _ => k n
  trivial
theorem b2 (p : Nat → Prop) (k : ∀ {n}, p n) : ∀ {n : Nat}, p n := by
  suffices h : True from @k
  trivial
theorem b3 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n := by
  suffices True by
    intro n e
    exact k n
  trivial
theorem b4 (p : Nat → Prop) (k : ∀ n, p n) : ∀ {n : Nat} (_ : n = n), p n :=
  suffices h : True from fun _ => k _
  trivial
