-- lean: accept
module
@[expose] public section
def add2 (f g : Nat → Nat) : Nat → Nat := fun x => f x * g x
theorem add2_def (f g : Nat → Nat) : add2 f g = fun x => f x * g x := rfl
theorem and_ok (p q : Prop) (hp : p) (hq : q) : p ∧ q := ⟨hp, hq⟩
-- a proof first: its lemma is private, and the data block after it makes a public one
theorem a1 (f g : Nat → Nat) : (fun x => f x * g x) = add2 f g := by simp [← add2_def]
def a2 (f g : Nat → Nat) : { k : Nat → Nat // k = add2 f g } := by
  refine ⟨fun x => f x * g x, ?_⟩
  simp [← add2_def]
theorem a3 (f g : Nat → Nat) : (fun x => f x * g x) = add2 f g := by simp [← add2_def]
-- a proof block inside of data, and a data block inside of a proof
def a4 (p q : Prop) (hp : p) (hq : q) : { n : Nat // p ∧ q } := ⟨0, by simp [and_ok, hp, hq]⟩
theorem a5 (f g : Nat → Nat) : Nonempty { k : Nat → Nat // k = add2 f g } :=
  ⟨by refine ⟨fun x => f x * g x, ?_⟩; simp [← add2_def]⟩
-- a proof nested in a data block
def a6 (f g : Nat → Nat) : { k : Nat → Nat // k = add2 f g } := by
  exact ⟨fun x => f x * g x, by simp [← add2_def]⟩
private def a7 (f g : Nat → Nat) : { k : Nat → Nat // k = add2 f g } := by
  refine ⟨fun x => f x * g x, ?_⟩
  simp [← add2_def]
end
section
def b1 (f g : Nat → Nat) : { k : Nat → Nat // k = add2 f g } := by
  refine ⟨fun x => f x * g x, ?_⟩
  simp [← add2_def]
public def b2 (f g : Nat → Nat) : { k : Nat → Nat // k = add2 f g } := by
  refine ⟨fun x => f x * g x, ?_⟩
  simp [← add2_def]
end
