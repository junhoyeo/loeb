# Parser comparison with Lean 4.35.0

Blood 0.0.28, parser implementation `b95f346`. All runs started at the module header and advanced only by the offsets returned by the parser. The reference is `DumpSyntax.lean`. Equality includes every kind, child, atom, identifier spelling, and byte range. The reference end marker is excluded because `parse_command` returns `.None`.

| Source | Equal / total | First difference | Löb parse (ms) | Lean parse (ms) | Skipped productions |
|---|---:|---|---:|---:|---:|
| Init.Core | 544/544 | None | 64.7 | 161 | 0 |
| Mathlib.Basic.Logic.Basic | 322/322 | None | 84.7 | 238 | 6 |
| Mathlib.Logic.Function.Basic | 313/313 | None | 201.1 | 80 | 6 |
| Mathlib.Data.List.Basic | 314/314 | None | 77.4 | 135 | 13 |
| Mathlib.Logic.Relation | 249/249 | None | 55.7 | 147 | 6 |

Prelude also matched 790/790, giving 2,532 exact source commands across all six files. This is a parsing result and makes no claim about elaboration or kernel acceptance.

**Timing.** Single runs on a shared, loaded machine; these are not stable speed ratios. Löb used a native development build and summed monotonic clock intervals around `parse_command` only. Lean used the same incremental command driver as the oracle, with `profiler := true`, reporting its cumulative `parsing` category. Import preparation, elaboration between commands and dump serialization are excluded.

**Unsupported registrations.** Core skipped none. All four Mathlib imports contained the following six parsers implemented in Lean:
- `Lean.Doc.Syntax.metadata_block`
- `Batteries.Tactic.command#help_Note___`
- `theorem_wanted`
- `proof_wanted`
- `def_wanted`
- `instance_wanted`

Basic.Logic.Basic, Logic.Function.Basic and Logic.Relation skipped exactly that set. Data.List.Basic additionally skipped:

- `LeanSearchClient.loogle_cmd` — parser written in Lean.
- `ProofWidgets.Jsx.proofWidgetsJsxChild_` — parser written in Lean.
- `Qq.term_=QL_` — unindexed parser descriptor.
- `LeanSearchClient.just_loogle_cmd` — named parser LeanSearchClient.unicode_turnstile.
- `LeanSearchClient.loogle_term` — named parser LeanSearchClient.unicode_turnstile.
- `LeanSearchClient.loogle_tactic` — named parser LeanSearchClient.unicode_turnstile.
- `ProofWidgets.Jsx.term_` — unindexed parser descriptor.

Skipped registrations did not affect the reference trees of these modules. Other inputs can still return `Unsupported`. Imported Lean tactics, parser implementations, and arbitrary macro monadic actions are never run.

**Macro probes.** The Core and Basic.Logic.Basic oracle dumps contain 294 `term_=_`, 252 `term_↔_`, 187 `term¬_` and 76 `term_∧_` nodes in total. On four isolated uses, one expansion from the real imported transformers agreed with Lean: `binrel% Eq x y`, `Iff x y`, `Not x`, and `And x y`. The check compared syntax including canonical byte ranges, normalizing only macro-scope identifiers (Löb stores the scopes separately).

**Reproduce the comparison** from the checkout with the pinned toolchain and a built Mathlib:

```sh
blood build --dev loeb.elab.parser_dump_cli.main -o /tmp/loeb-parser
export LOEB_PARSER_PATH="$LEAN_PATH:$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)/lib/lean"
LOEB_PARSER_SKIPPED=/tmp/skipped.tsv LOEB_PARSER_TIME=/tmp/parser-time.txt \
  python3 bench/elab/parser_compare.py --parser /tmp/loeb-parser "$SOURCE"
```

The timing file contains the number of completed commands and elapsed nanoseconds. A comparison that falls back to reference offsets labels those results as isolated, not contiguous.

**Function.Basic timing follow-up.** To test whether the 201 ms figure was repeatable, seven fresh executions of the same development binary measured 144, 130, 167, 125, 217, 134 and 92 ms. A subsequent five-pair alternating comparison on the same file measured 66, 69, 99, 205 and 63 ms before caching candidate selection; with the cache it measured 68, 75, 127, 64 and 63 ms. Both binaries performed a full contiguous parse, with the initial import outside the timer. The medians were 69.3 and 67.9 ms. The cache avoids repeated scoped-table searches in speculative parses; its measured median improvement was small compared with run-to-run variability. The original 201 vs 80 ms single-sample result does not establish a persistent 2.5× gap.
