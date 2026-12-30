BLOOD ?= blood
LEAN ?= elan run leanprover/lean4:v4.35.0 lean

.PHONY: build test verify

build:
	mkdir -p .build
	$(BLOOD) build blean.cli.main -o .build/blean

test: build
	$(BLOOD) check
	$(BLOOD) lint
	$(BLOOD) test --engine vm
	$(BLOOD) test --engine native
	$(BLOOD) run blean.demo.main
	.build/blean check examples/Term.lean
	.build/blean check examples/Tactic.lean
	.build/blean check examples/Apply.lean
	.build/blean import reference/identity.blean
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
