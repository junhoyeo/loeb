module
prelude
public import Init.Tactics
public import Init.Classical
public import Init.Grind.Lemmas
public import Init.Grind.Tactics
import Init.Data.Nat.Bitwise.Basic
theorem early (h : False) : False := by omega
-- `Nat.land` is made of a theorem with this name, which this file does not see.
public theorem Nat.div_le_self : True := True.intro
theorem own : True := Nat.div_le_self
theorem byOmega (h : False) : False := by omega
theorem byGrind (p q : Prop) (h : And p q) : q := by grind
