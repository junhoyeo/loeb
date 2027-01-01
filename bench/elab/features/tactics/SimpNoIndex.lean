-- lean: accept

-- `no_index (OfNat.ofNat n)` in an imported theorem is a star in the index, so a literal matches.
theorem root (f : Int → Nat) : f (3 : Rat).num = f 3 := by simp only [Rat.num_ofNat]
theorem below (a : Nat) : (3 : Rat).den + a = 1 + a := by simp only [Rat.den_ofNat]
theorem sides (h : (3 : Rat) = 4) : (3 : Nat) = 4 := by
  simp only [Rat.ofNat_eq_ofNat] at h
  exact h

-- The attribute makes the same entry.
attribute [simp] Lean.Omega.Int.natCast_ofNat
set_option simprocs false in
theorem tagged (f : Int → Nat) : f ((7 : Nat) : Int) = f 7 := by simp [-Int.cast_ofNat_Int]
