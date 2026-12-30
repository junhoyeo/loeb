BLOOD ?= blood
LEAN ?= elan run leanprover/lean4:v4.35.0 lean

MATHLIB_REV := 56a005855ea17e0b0958f73ec801ae140b0a1679
MATHLIB_PROOFS := reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.blean \
                  reference/mathlib/BAll.imp_left.blean reference/mathlib/BAll.imp_right.blean

.PHONY: build test verify verify-mathlib check-fixtures

build:
	mkdir -p .build
	$(BLOOD) build blean.cli.main -o .build/blean

test: check-fixtures
	$(BLOOD) check
	$(BLOOD) lint
	$(BLOOD) test --engine vm
	$(BLOOD) test --engine native
	$(BLOOD) run blean.demo.main
	.build/blean check examples/Term.lean
	.build/blean check examples/Tactic.lean
	.build/blean check examples/Apply.lean
	.build/blean import reference/identity.blean

check-fixtures: build
	.build/blean import reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.blean
	.build/blean import reference/mathlib/BAll.imp_left.blean
	.build/blean import reference/mathlib/BAll.imp_right.blean

verify: test
	$(LEAN) reference/Kernel.lean
	$(LEAN) examples/Term.lean
	$(LEAN) examples/Tactic.lean
	$(LEAN) examples/Apply.lean
	cat reference/Export.lean reference/Examples.lean > .build/ExportIdentity.lean
	$(LEAN) .build/ExportIdentity.lean > .build/identity.blean
	cmp reference/identity.blean .build/identity.blean
	.build/blean import .build/identity.blean

verify-mathlib: check-fixtures
	test -n "$(MATHLIB)"
	test "$$(git -C "$(MATHLIB)" rev-parse HEAD)" = "$(MATHLIB_REV)"
	python3 reference/mathlib_source.py "$(MATHLIB)" .build/CheckMathlib.lean > .build/lean-path
	LEAN_PATH="$$(cat .build/lean-path)" $(LEAN) .build/CheckMathlib.lean > .build/mathlib.blean
	cat $(MATHLIB_PROOFS) | cmp - .build/mathlib.blean
