-- lean: accept
def f1 (n : Nat) : Nat := match h : n with | 0 => (fun _ => 0) h | k+1 => k
def f2 (n : Nat) : {m : Nat // m ≤ n} := match h : n with | 0 => ⟨0, Nat.le_refl 0⟩ | k+1 => ⟨k, Nat.le_succ k⟩
def f3 (a b : Nat) : Bool := match h : a, k : b with | 0, 0 => true | 0, m+1 => false | n+1, _ => true
theorem t2 (n : Nat) (y : Option Nat) (e : y = none) : (match h : y with | none => 0 | some z => z + n) = 0 := by
  subst e; simp
theorem t3 (o : Option Nat) (g : Nat → Nat) (hg : ∀ x, g x = 1) : (match h : o with | none => 1 | some z => g z) = 1 := by
  split
  · rfl
  · exact hg _
theorem t4 (u : Nat → Option Nat) (n : Nat) (g : Nat → Nat) (hg : ∀ x, g x = 1) : (match h : u n with | none => 1 | some z => g z) = 1 := by
  split
  · rfl
  · exact hg _
theorem t5 (u : Nat → Option Nat) (n : Nat) (g : (k : Nat) → u n = some k → Nat) (hg : ∀ x h, g x h = 1) : (match h : u n with | none => 1 | some z => g z h) = 1 := by
  split
  · rfl
  · rename_i z h; exact hg z h
theorem t6 (u : Nat → Option Nat) (n : Nat) (g : (k : Nat) → u n = some k → Nat) : (match h : u n with | none => 1 | some z => g z h) = (match h : u n with | none => 1 | some z => g z h) := by
  simp
def f4 (a b : Nat) : Nat := match h : a, b with | 0, 1 => 1 | 1, 0 => 2 | n, m => n + m
theorem t7 (a b : Nat) (h : a = 2) : f4 a b = a + b := by
  unfold f4
  split
  · cases h
  · cases h
  · rfl
theorem t8 (u : Nat → Nat) (a b : Nat) (h : u a = 2) : (match h : u a, b with | 0, 1 => 1 | 1, 0 => 2 | n, m => n + m) = u a + b := by
  split
  · omega
  · omega
  · rfl
theorem t9 (u : Nat → Option Nat) (n : Nat) (w : u n = none) : (match h : u n with | none => 1 | some z => z) = 1 := by
  split
  · rfl
  · rename_i z h; rw [w] at h; cases h
theorem v3 (a b : Nat) (h : a = 2) : (match a, b with | 0, 1 => 1 | 1, 0 => 2 | n, m => n + m) = a + b := by
  split
  · omega
  · omega
  · rfl
theorem v4 (u : Nat → Nat) (a b : Nat) : (match u a, b with | 0, 1 => u a + b | 1, 0 => u a + b | n, m => n + m) = u a + b := by
  split
  · rfl
  · rfl
  · rfl
theorem v5 (u : Nat → Nat) (a b : Nat) : (match h : u a, b with | 0, 1 => u a + b | 1, 0 => u a + b | n, m => n + m) = u a + b := by
  split
  · rfl
  · rfl
  · rfl
theorem v6 (u : Nat → Nat) (a b : Nat) : (match h : u a with | 0 => u a + b | 1 => u a + b | n => n + b) = u a + b := by
  split
  · rfl
  · rfl
  · rfl
theorem v7 (u : Nat → Option Nat) (a b : Nat) : (match h : u a, b with | none, 1 => 3 | some x, 0 => 3 | _, m => 3) = 3 := by
  split
  · rfl
  · rfl
  · rfl
