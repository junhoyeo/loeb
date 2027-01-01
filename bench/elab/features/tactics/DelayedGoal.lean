-- lean: accept
def glue (S : Nat → Nat) (f : ∀ n, Fin (S n + 1)) (_ : ∀ n, (f n).val = 0) : Nat := S 0

def target (n : Nat) : Nat := by
  refine glue (fun i => i + n) ?_ ?_
  · intro i
    exact ⟨0, Nat.succ_pos _⟩
  · intro i
    simp only

theorem rewritten (f : Nat → Nat) (h : ∀ n, f n = n) (P : (Nat → Nat) → Prop)
    (use : ∀ g : Nat → Nat, (∀ n, g n = n) → P g) : ∃ g, P g := by
  refine ⟨_, use ?g ?_⟩
  case g => intro n; exact f n
  intro n
  rw [h]

theorem hypothesis (Q : Nat → Prop) (make : ∀ g : Nat → Nat, (Q (g 0) → Q 0) → True) (f : Nat → Nat)
    (h : ∀ n, f n = n) : True := by
  refine make ?g ?_
  case g => intro n; exact f n
  intro q
  rw [h] at q
  exact q

theorem noBullet (Q : Nat → Prop) (make : ∀ g : Nat → Nat, (Q (g 0) → Q 0) → True) (f : Nat → Nat)
    (h : ∀ n, f n = n) : True := by
  apply make ?g ?_
  intro n
  exact f n
  rw [h]
  exact id

theorem letGoal (make : ∀ g : Nat, g = 2 → True) : True := by
  refine make ?g ?_
  · let k := 1
    exact k + 1
  · simp
