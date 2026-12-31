BLOOD ?= blood
LEAN ?= elan run leanprover/lean4:v4.35.0 lean

MATHLIB_REV := 56a005855ea17e0b0958f73ec801ae140b0a1679
MATHLIB_PROOFS := reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.proof \
                  reference/mathlib/BAll.imp_left.proof reference/mathlib/BAll.imp_right.proof

.PHONY: build test verify verify-audit verify-mathlib check-fixtures benchmark differential differential-lean

build:
	mkdir -p .build
	$(BLOOD) build loeb.main -o .build/loeb

test: check-fixtures
	$(BLOOD) check
	$(BLOOD) lint
	$(BLOOD) test --engine vm
	$(BLOOD) test --engine native
	$(BLOOD) run loeb.demo.main
	.build/loeb check examples/Term.lean
	.build/loeb check examples/Tactic.lean
	.build/loeb check examples/Apply.lean
	.build/loeb check examples/Implicit.lean
	.build/loeb check examples/ImplicitBinder.lean
	.build/loeb check examples/Explicit.lean
	.build/loeb check examples/Let.lean
	.build/loeb import reference/identity.proof
	.build/loeb import reference/dependencies.proof

check-fixtures: build
	.build/loeb import reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.proof
	.build/loeb import reference/mathlib/BAll.imp_left.proof
	.build/loeb import reference/mathlib/BAll.imp_right.proof

verify-audit: build
	python3 reference/audit/verify.py

verify: test verify-audit
	python3 bench/mathlib/benchmark.py --self-test
	$(LEAN) reference/Kernel.lean
	$(LEAN) examples/Term.lean
	$(LEAN) examples/Tactic.lean
	$(LEAN) examples/Apply.lean
	$(LEAN) examples/Implicit.lean
	$(LEAN) examples/ImplicitBinder.lean
	$(LEAN) examples/Explicit.lean
	$(LEAN) examples/Let.lean
	cat reference/Export.lean reference/Examples.lean > .build/ExportIdentity.lean
	$(LEAN) .build/ExportIdentity.lean > .build/identity.proof
	cmp reference/identity.proof .build/identity.proof
	.build/loeb import .build/identity.proof
	cat reference/Bundle.lean examples/Dependencies.lean > .build/Dependencies.lean
	printf '\n#loeb_bundle LoebSample.prepend\n' >> .build/Dependencies.lean
	$(LEAN) .build/Dependencies.lean > .build/dependencies.proof
	cmp reference/dependencies.proof .build/dependencies.proof
	cat reference/Bundle.lean reference/BundleExamples.lean > .build/BundleExamples.lean
	$(LEAN) .build/BundleExamples.lean > .build/bundle-examples.proof
	.build/loeb import .build/bundle-examples.proof
	cat reference/Bundle.lean reference/PrimitiveTypes.lean > .build/PrimitiveTypes.lean
	$(LEAN) .build/PrimitiveTypes.lean > .build/primitive-types.proof
	.build/loeb import .build/primitive-types.proof
	python3 bench/differential/check_cases.py
	python3 bench/differential/level_oracle.py --out .build/levels_oracle_tests.blood
	cmp kernel/levels_oracle_tests.blood .build/levels_oracle_tests.blood

verify-mathlib: check-fixtures
	test -n "$(MATHLIB)"
	test "$$(git -C "$(MATHLIB)" rev-parse HEAD)" = "$(MATHLIB_REV)"
	python3 reference/mathlib_source.py "$(MATHLIB)" .build/CheckMathlib.lean > .build/lean-path
	LEAN_PATH="$$(cat .build/lean-path)" $(LEAN) .build/CheckMathlib.lean > .build/mathlib.proof
	cat $(MATHLIB_PROOFS) | cmp - .build/mathlib.proof

benchmark: build
	test -n "$(MATHLIB)"
	python3 bench/mathlib/benchmark.py --mathlib "$(MATHLIB)" --output .build/report.json

differential-lean: build
	python3 bench/differential/fuzz.py levels --loeb .build/loeb --out .build/levels --seed 1 --cases 5000
	python3 bench/differential/corpus.py --out .build/primitives
	python3 bench/differential/fuzz.py --loeb .build/loeb --corpus .build/primitives \
		--out .build/differential-primitives --seed 1 --mutants-per-bundle 20

differential: differential-lean benchmark
	python3 bench/differential/fuzz.py --loeb .build/loeb --corpus .build/report.bundles \
		--out .build/differential --seed 1 --mutants-per-bundle 20
