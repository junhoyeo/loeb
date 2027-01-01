import Mathlib.CategoryTheory.Functor.Category
import Mathlib.Util.TermReduce
open CategoryTheory

/-! Term elaborators of an import that run in the VM. `Category*` adds a universe name in the middle
of the list, and the type of `beta%` can differ from the expected one. -/

theorem coerced (b : Bool) (h : b = true) : (beta% b : Prop) := h
def argument (f : Int → Nat) (n : Nat) : Nat := f (beta% n)

theorem two {C D : Type*} [Category* C] [Category* D] (F : C ⥤ D) : F = F := rfl
theorem swapped {C D : Type*} [Category* D] [Category* C] (F : C ⥤ D) : F = F := rfl

section
variable (E : Type*) [Category* E]
theorem own.{w} (K : Type w) [Category* K] (F : E ⥤ K) : F = F := rfl
variable {C D : Type*}
variable [Category* D] [Category* C]
universe v_1
theorem renamed (F : C ⥤ D) (G : D ⥤ E) (_ : Type v_1) : F ⋙ G = F ⋙ G := rfl
def functor {K : Type*} [Category* K] (F : E ⥤ K) (_ : Type v_1) : E ⥤ K := F
end

section
variable (E : Type*)
universe u_1
theorem afterSection.{w} (K : Type w) (F : Type*) (x : E × K × F) : x = x := rfl
end

section
universe u w
variable (A : Type u) [Category* A] (B : Type (max u w)) [Category* B]
def before (F : A ⥤ B) : A ⥤ B := F
def own'.{z} (F : A ⥤ B) (_ : Type z) : A ⥤ B := F
universe q
theorem later (F : A ⥤ B) (_ : Type q) : F = F := rfl
variable (K : Type*) [Category* K]
theorem mixed (F : A ⥤ K) (_ : Type q) : F = F := rfl
end
