-- The evaluator for each example is the kernel, not native_decide.
namespace LoebLiterals

theorem natAdd : Nat.add 18446744073709551631 4294967311 = 18446744078004518942 := rfl
theorem natSub : Nat.sub 18446744073709551631 4294967311 = 18446744069414584320 := rfl
theorem natSubZero : Nat.sub 4294967311 18446744073709551631 = 0 := rfl
theorem natMul : Nat.mul 18446744073709551631 4294967311 = 79228162790965498763611734241 := rfl
theorem natDiv : Nat.div 18446744073709551631 4294967311 = 4294967281 := rfl
theorem natMod : Nat.mod 18446744073709551631 4294967311 = 240 := rfl
theorem natDivZero : Nat.div 18446744073709551631 0 = 0 := rfl
theorem natModZero : Nat.mod 18446744073709551631 0 = 18446744073709551631 := rfl
theorem natGcd : Nat.gcd 55340232221128654848 92233720368547758080 = 18446744073709551616 := rfl
theorem natBeq : Nat.beq 18446744073709551631 18446744073709551630 = false := rfl
theorem natBle : Nat.ble 4294967311 18446744073709551631 = true := rfl
theorem natLand : Nat.land 18446744073709551631 4294967311 = 15 := rfl
theorem natLor : Nat.lor 18446744073709551631 4294967311 = 18446744078004518927 := rfl
theorem natXor : Nat.xor 18446744073709551631 4294967311 = 18446744078004518912 := rfl
theorem natShiftLeft : Nat.shiftLeft 18446744073709551631 35 = 633825300114114701263747678208 := rfl
theorem natShiftRight : Nat.shiftRight 18446744073709551631 35 = 536870912 := rfl
theorem natShiftLeftZero : Nat.shiftLeft 0 18446744073709551616 = 0 := rfl
theorem natShiftRightHuge : Nat.shiftRight 18446744073709551631 18446744073709551616 = 0 := rfl
theorem natPow : 2 ^ 64 * 3 = 55340232221128654848 := rfl
theorem natSucc : Nat.succ 18446744073709551615 = 18446744073709551616 := rfl
theorem natOffset (p : Nat → Prop) (h : p (Nat.succ 41)) : p 42 := h
theorem natOffsetOpen (p : Nat → Prop) (n : Nat) (h : p (Nat.succ (id n))) : p (Nat.succ n) := h
theorem natConstructor : Nat.rec (motive := fun _ => Nat) 0 (fun n _ => n) 18446744073709551616 = 18446744073709551615 := rfl
theorem decideLarge : 18446744073709551631 < 18446744073709551632 := by decide

theorem stringConstructor : "Aé🙂" = String.ofList [Char.ofNat 65, Char.ofNat 233, Char.ofNat 128578] := rfl
theorem stringEmpty : "" = String.ofList [] := rfl
theorem stringWithNull : "A\x00B" = String.ofList [Char.ofNat 65, Char.ofNat 0, Char.ofNat 66] := rfl

def rel (_ _ : Nat) : Prop := True

theorem quotLift : Quot.lift (r := rel) (fun _ => 435) (fun _ _ _ => rfl) (Quot.mk rel 12) = 435 := rfl
theorem quotLiftOverapplied : Quot.lift (r := rel) (fun _ (n : Nat) => n)
    (fun _ _ _ => rfl) (Quot.mk rel 12) 435 = 435 := rfl
theorem quotInd : True := Quot.ind (r := rel) (β := fun _ => True) (fun _ => True.intro) (Quot.mk rel 12)

theorem propExt (a b : Prop) (h : a ↔ b) : a = b := propext h
theorem choice (p : Prop) (h : Nonempty p) : p := Classical.choice h
theorem quotSound (i j : Nat) : Quot.mk rel i = Quot.mk rel j := Quot.sound True.intro

end LoebLiterals
