BLOOD ?= blood
LEAN ?= elan run leanprover/lean4:v4.35.0 lean

MATHLIB_REV := 56a005855ea17e0b0958f73ec801ae140b0a1679
MATHLIB_PROOFS := reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.proof \
                  reference/mathlib/BAll.imp_left.proof reference/mathlib/BAll.imp_right.proof

.PHONY: build test verify verify-mathlib check-fixtures

build:
	mkdir -p .build
	$(BLOOD) build loeb.cli.main -o .build/loeb

test: check-fixtures
	$(BLOOD) check
	$(BLOOD) lint
	$(BLOOD) test --engine vm
	$(BLOOD) test --engine native
	$(BLOOD) run loeb.demo.main
	.build/loeb check examples/Term.lean
	.build/loeb check examples/Tactic.lean
	.build/loeb check examples/Apply.lean
	.build/loeb import reference/identity.proof

check-fixtures: build
	.build/loeb import reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.proof
	.build/loeb import reference/mathlib/BAll.imp_left.proof
	.build/loeb import reference/mathlib/BAll.imp_right.proof

verify: test
	$(LEAN) reference/Kernel.lean
	$(LEAN) examples/Term.lean
	$(LEAN) examples/Tactic.lean
	$(LEAN) examples/Apply.lean
	cat reference/Export.lean reference/Examples.lean > .build/ExportIdentity.lean
	$(LEAN) .build/ExportIdentity.lean > .build/identity.proof
	cmp reference/identity.proof .build/identity.proof
	.build/loeb import .build/identity.proof

verify-mathlib: check-fixtures
	test -n "$(MATHLIB)"
	test "$$(git -C "$(MATHLIB)" rev-parse HEAD)" = "$(MATHLIB_REV)"
	python3 reference/mathlib_source.py "$(MATHLIB)" .build/CheckMathlib.lean > .build/lean-path
	LEAN_PATH="$$(cat .build/lean-path)" $(LEAN) .build/CheckMathlib.lean > .build/mathlib.proof
	cat $(MATHLIB_PROOFS) | cmp - .build/mathlib.proof
