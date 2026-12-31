/-
Small, deliberately different interpretations for the audit suite. Export
one theorem at a time: the local instances are part of the stored terms.
-/
namespace AuditDemo

theorem keep (P : Prop) (h : P) : P := h
theorem via (P : Prop) (h : P) : P := keep P h
theorem zero : Nat.zero = Nat.zero := rfl

def count : Nat := Nat.zero
theorem recorded : count = count := rfl

theorem ordinary : (7 : Nat) = 7 := rfl

section
local instance shifted : OfNat Nat 7 := ⟨Nat.zero⟩
theorem numeral : (7 : Nat) = 0 := rfl
end

section
local instance unchanged : OfNat Nat 1 := ⟨Nat.succ Nat.zero⟩
theorem transparent : (1 : Nat) = Nat.succ Nat.zero := rfl
end

section
opaque hidden : Nat := 1
local instance unresolved : OfNat Nat 1 := ⟨hidden⟩
theorem covered : (1 : Nat) = hidden := rfl
end

section
local instance leftOnly : HAdd Nat Nat Nat := ⟨fun a _ => a⟩
theorem addition : (2 : Nat) + 3 = 2 := rfl
end

section
local instance always : LT Nat := ⟨fun _ _ => True⟩
theorem order : (4 : Nat) < 2 := True.intro
end

theorem sum : (2 : Nat) + 3 = 5 := rfl
theorem increasing : (2 : Nat) ≤ 3 := Nat.le.step Nat.le.refl

abbrev reset : Coe Nat Nat := ⟨fun _ => Nat.zero⟩
theorem cast : @Coe.coe Nat Nat reset 2 = 0 := rfl

abbrev bit : Coe Bool Nat := ⟨fun b => if b then 1 else 0⟩
theorem explicit : @Coe.coe Bool Nat bit true = 1 := rfl

structure Box where
  value : Nat

section
local instance unpack : Coe Box Nat := ⟨fun b => b.value⟩
theorem conversion : (↑(Box.mk 3) : Nat) = 3 := rfl
end

axiom premise : True
theorem intermediate : True := premise
theorem indirect : True := intermediate

end AuditDemo
