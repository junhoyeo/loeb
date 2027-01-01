# Which declaration a name in an import means

A term in a compiled module refers to constants by name. Several modules below one file can declare
the same name, so Löb has to find out which declaration a module `M` means. `index_find` in
`module_view.blood` decides it for the kernel, for `--deep` and for the axiom report.

**The candidates of a name in `M`** are all modules at or below `M`, by any chain of imports, that
declare the name in any of their parts. `public`, `all` and `meta` make no difference.

**The constant that `M` was compiled with is always a candidate.** Lean fills the environment of `M`
from `M` itself and from modules that a chain of imports reaches (`importModulesCore`,
`finalizeImport`). Modifiers only take modules or parts away. So each constant that `M` can name is
declared in some part of a module at or below `M`.

**A candidate is removed in two cases only:**

1. `M` declares the name. An environment has one constant for a name, so `M` means its own.
2. All candidates are the same theorem: each is a theorem, with the same universe parameters in the
   same order and the same type, and each name in that type is declared by one module only. The last
   condition is needed because otherwise one text can be two propositions. Any of the proofs will do.
   The report follows all of them.

One candidate is taken. Several that are not the same theorem give exit 3, and so does a name that
the kernel needs and that has no candidate: Löb does not guess. `bridge_const_id` has a short way for
a name that only one module declares. It asks the same question, whether that module is at or below `M`.

For a declaration of the checked file, the elaborator has already found the constant among the
modules that it loaded. The same comparison applies when several of these modules declare the name.

**Inductive blocks and quotients belong to one module.** Every member of an inductive block (all
mutual types, their constructors and their recursors, including nested recursors) and all four
`Quot` declarations (`Quot`, `Quot.mk`, `Quot.lift`, `Quot.ind`) must come from the same module as
the declaration being admitted. Otherwise admission fails with exit 3.
