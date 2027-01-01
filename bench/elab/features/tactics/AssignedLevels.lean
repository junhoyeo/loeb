-- lean: accept
import Mathlib.Algebra.Category.ModuleCat.Basic

open CategoryTheory

universe v u

def same {S : Type u} (i : Ring S) (X Y : ModuleCat S) : Prop := X = Y

theorem notation_assigns {S : Type u} [i : Ring S] (M : Type v) [AddCommGroup M] [Module S M] :
    same i (↧M) (ModuleCat.of S M) := rfl
