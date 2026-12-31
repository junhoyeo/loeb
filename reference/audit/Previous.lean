/- An independently built reference. Never import this together with Samples. -/
namespace AuditDemo

theorem keep (Q : Prop) (p : Q) : Q := (fun h => h) p
def count : Nat := Nat.succ Nat.zero
theorem recorded : count = count := rfl
theorem numeral : (7 : Nat) = 7 := rfl

end AuditDemo
