/-! The numbers of auxiliary declarations count what the declaration realizes on its branch. -/

def upTo (n : Nat) (f : (i : Nat) → i < n → Bool) : (i : Nat) → i ≤ n → Bool
  | 0, _ => true
  | i + 1, h => f (n - (i + 1)) (by omega) && upTo n f i (by omega)

-- `upTo.eq_def` brings the splitter and the congruence theorem that its proof needs.
theorem equations (n m : Nat) (f : (i : Nat) → i < n → Bool) (h : m + 1 ≤ n) (all : ∀ i h, f i h = true)
    (ih : ∀ h, upTo n f m h = true) : upTo n f (m + 1) h = true ∧ m < n := by
  have first : m < n + 1 := by omega
  constructor
  · simp only [upTo, Bool.and_eq_true]
    exact ⟨all _ _, ih _⟩
  · omega

theorem unfolded (n m : Nat) (f : (i : Nat) → i < n → Bool) (h : m + 1 ≤ n) (all : ∀ i h, f i h = true)
    (ih : ∀ h, upTo n f m h = true) : upTo n f (m + 1) h = true := by
  unfold upTo
  simp only [all, ih, Bool.and_self]

def isZero : Nat → Bool
  | 0 => true
  | _ + 1 => false

-- The match takes the hypothesis of the `have` as a further discriminant.
theorem generalized (m : Nat) (all : ∀ p : Prop, p) : m < m + 1 := by
  have small : 1 < m + 2 := by omega
  have : (match m with | 0 => true | _ + 1 => false) = true := by split <;> exact all _
  omega
