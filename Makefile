BLOOD ?= blood
TOOLCHAIN := elan run leanprover/lean4:v4.35.0
LEAN ?= $(TOOLCHAIN) lean
# bench/export/setup.sh builds it from the tag v4.35.0 of lean4export.
LEAN4EXPORT := .build/lean4export/.lake/build/bin/lean4export
# Declarations of Lean core whose lean4export closures are the fixtures in reference/export.
EXPORTS := Nat.add_succ Eq.symm Prod.fst propext Quot.sound funext Acc.rec WellFounded.fix Decidable.decide
# The constants that the kernel knows by name. kernel/pins_table.blood has the digests of
# Lean's own declarations of them.
PINS := Nat Nat.zero Nat.succ Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.mod Nat.div Nat.beq Nat.ble \
        Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight Bool Bool.true Bool.false String String.ofList \
        Char Char.ofNat List List.nil List.cons eagerReduce outParam semiOutParam optParam autoParam

MATHLIB_REV := 56a005855ea17e0b0958f73ec801ae140b0a1679
MATHLIB_PROOFS := reference/mathlib/Mathlib.Tactic.GCongr.imp_mono.proof \
                  reference/mathlib/BAll.imp_left.proof reference/mathlib/BAll.imp_right.proof

.PHONY: build test verify verify-audit verify-export verify-mathlib check-fixtures benchmark differential differential-lean \
        corpus benchmark-export differential-export hostile verify-elab

build:
	mkdir -p .build
	$(BLOOD) build loeb.main -o .build/loeb

test: check-fixtures
	$(BLOOD) check
	$(BLOOD) lint
	python3 tools/test_engines_tests.py
	python3 tools/test_engines.py --blood $(BLOOD)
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
	for name in $(EXPORTS); do .build/loeb import reference/export/$$name.ndjson || exit 1; done

# Lean writes the fixtures and the pinned digests again byte for byte, and Lean's kernel and
# Löb agree on hand-written files, on generated inductive declarations and on the literal rules.
verify-export: build
	mkdir -p .build/export .build/pins
	for name in $(EXPORTS); do \
		$(TOOLCHAIN) leanexport Init -- $$name > .build/export/$$name.ndjson && \
		cmp reference/export/$$name.ndjson .build/export/$$name.ndjson || exit 1; \
	done
	$(TOOLCHAIN) leanexport Init -- $(PINS) > .build/pins/lean435.ndjson
	elan run leanprover/lean4:v4.37.1 leanexport Init -- $(PINS) > .build/pins/lean437.ndjson
	$(BLOOD) run loeb.pins.main -- .build/pins/lean435.ndjson .build/pins/lean437.ndjson > .build/pins/pins_table.blood
	cmp kernel/pins_table.blood .build/pins/pins_table.blood
	sh bench/export/setup.sh
	python3 bench/export/benchmark.py --self-test --loeb .build/loeb
	python3 bench/literals/replay.py $(LEAN4EXPORT) .build/loeb
	python3 bench/inductive/oracle.py --out .build/inductive_oracle_tests.blood
	cmp kernel/inductive_oracle_tests.blood .build/inductive_oracle_tests.blood
	python3 bench/inductive/geq_oracle.py --out .build/level_order_tests.blood
	cmp kernel/level_order_tests.blood .build/level_order_tests.blood

verify-audit: build
	python3 reference/audit/verify.py

# What `loeb check` and the replay of `.olean` files say about axioms, unchecked imports and
# modules with parts of two builds, and Lean's compiled tactics inside files.
verify-elab: build
	$(BLOOD) build loeb.elab.main --release -o .build/loeb-elab
	$(BLOOD) build loeb.replay.main --release -o .build/loeb-replay-olean
	.build/loeb check examples/project
	.build/loeb check examples/project --deep
	python3 bench/elab/axioms_tests.py .build/loeb .build/loeb-replay-olean $(LEAN)
	LEAN_PATH="$$($(LEAN) --print-libdir)" python3 runtime/live/check.py .build/loeb-elab
	LEAN_PATH="$$($(LEAN) --print-libdir)" python3 runtime/live/check.py .build/loeb-elab failed

verify: test verify-audit verify-export verify-elab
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

# Deep, huge and malformed exports must end with an answer: exit status 0 or 1, within
# 60 s and 2 GB. A kernel that ran out of fuel, at any budget, must be as good as a new one.
hostile: build
	$(BLOOD) build loeb.budgets.main -o .build/budgets
	gzip -dc bench/hostile/budgets.ndjson.gz > .build/budgets.ndjson
	.build/budgets .build/budgets.ndjson Budgets.
	python3 bench/hostile/hostile.py --loeb .build/loeb

# The dependency closure of each selected Mathlib theorem and of 189 declarations of Lean
# core, one lean4export file for each.
corpus: build
	test -n "$(MATHLIB)"
	test "$$(git -C "$(MATHLIB)" rev-parse HEAD)" = "$(MATHLIB_REV)"
	python3 bench/export/closures.py build
	python3 bench/export/closures.py mathlib --out .build/corpus/mathlib --mathlib "$(MATHLIB)"
	python3 bench/export/closures.py core --out .build/corpus/core

benchmark-export: corpus
	python3 bench/export/benchmark.py --corpus .build/corpus/mathlib --loeb .build/loeb \
		--output .build/export-report-mathlib.json
	python3 bench/export/benchmark.py --corpus .build/corpus/core --loeb .build/loeb \
		--output .build/export-report-core.json

differential-export: corpus
	python3 bench/export/fuzz.py --corpus .build/corpus/mathlib --loeb .build/loeb \
		--out .build/fuzz-mathlib --seed 1 --mutants-per-file 20
	python3 bench/export/fuzz.py --corpus .build/corpus/core --loeb .build/loeb \
		--out .build/fuzz-core --seed 1 --mutants-per-file 20
