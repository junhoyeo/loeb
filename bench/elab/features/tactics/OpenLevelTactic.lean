-- lean: accept
import Mathlib.Algebra.Category.ModuleCat.ChangeOfRings

open CategoryTheory ModuleCat

universe u₁ u₂

variable {R : Type u₁} {S : Type u₂} [CommRing R] [CommRing S] (f : R →+* S)

set_option backward.isDefEq.respectTransparency false in
noncomputable def openLevel {X : ModuleCat R} {Y : ModuleCat S}
    (_ : (extendScalars f).obj X ⟶ Y) : Type _ := by
  letI m : Module R Y := Module.compHom Y f
  exact X →ₗ[R] Y
