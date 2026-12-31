# Parser: second development round

The original development and validation sets now form a single 400-file development set. The next 200 files were selected in commit `45ca4dd`, seed `2027010101`, before tuning. Both lists retain their original files.

| Complete run with all Lean references available | Whole files exact | Commands exact |
|---|---:|---:|
| Original development set at the earlier freeze | 227/300 | 13,288/13,676 |
| Same 300, second-round checkpoint | 288/300 | 13,584/13,676 |
| Former holdout at the earlier freeze | 72/100 | 5,753/5,856 |
| Same 100, after moving them into development | 97/100 | 5,843/5,856 |
| Combined second-round checkpoint | 385/400 | 19,427/19,532 |

[Per-file parse records](parser_holdout_data/round2_checkpoint.jsonl). The checkpoint parser executable had SHA-256 `1a461e7c7338c499f2c8b27a1af6fdd140feccda98b35390ace6d44058165aa9`. On its 385 contiguous exact parses, Löb took 14.298 seconds and Lean took 6.195 seconds, excluding imports. The checkout and temporary release overlay used identical search paths for both tools.

[Per-file macro replay](parser_holdout_data/round2_macros.jsonl) improved from 12,414 to **12,576 of 12,655** exact single steps in all 50 selected files. Of the 46 files with recorded calls, 29 matched every output. The largest remaining groups at this checkpoint were `aesop_cat` (32), dependent product and sum notation (22), and `expandDoIf` and `tfaeHave` (five each). The runner compares syntax shape, spelling and scoped occurrence names; this is not a comparison of the entire runtime object graph. Later code added native dependent sum handlers and updated the VM primitives. Before the temporary import overlay was removed, that build matched 5,745/5,756 in the first 32 files. This partial rerun is not a replacement for the 50-file result.

All 15 former validation failures whose first difference was an unparsed declaration subsequently passed as whole files on focused runs. Later fixes also cleared all 1,598 commands of `Init.Data.UInt.Lemmas`, 108/108 in `Init.Data.Range.Polymorphic.Iterators`, and the quotation-heavy `Mathlib.Util.Delaborators` (20/20) and `Mathlib.Tactic.ToFun` (8/8). These measurements span builds and are not added together to claim full coverage.

The parser frozen for the next measurement is `7225091`, binary SHA-256 `4a395c15458667b32863727077801ce39d4c79f70a27b335655b358ff76360c2`. The shared Mathlib build has 3,085 compiled Mathlib modules. Following the disk-budget change, comparisons use this build directly; the temporary downloaded artifacts are gone. Every selected module gets a row. A missing oracle, parser setup failure, or timeout is not a pass. When the Lean reference fails, a separate Löb traversal reports any unverified parsed commands. Only continuous, matching parses through EOF count as whole-file passes.

`parser_corpus.py` accepts either an explicit module manifest or the complete Init/Std/Mathlib source tree, limits concurrency to two files, and rejects a resume if the binary or module list has changed. Its JSONL files record the first differing child and the parser time; their adjacent `.run.json` files record provenance.

The frozen binary also parsed two subsequent harness handoffs with no reference offsets: all 13 commands of `Std.Tactic.BVDecide.Bitblast.BVExpr.Circuit.Lemmas` and all 129 of `Mathlib.Geometry.Convex.Cone.Pointed`. The latter includes the named quotation in `PointedCone.hull.unexpander`. `Mathlib.Lean.Meta` matched all 18 commands after implementing the term form of `try`. These are source-parser results, not kernel or elaboration results. The command driver should dispatch the `Mathlib.Notation3.notation3` syntax kind to `elab_syntax_command` for its supported notation forms. Quotation method callbacks that need the caller's elaborator environment remain explicitly unsupported by the VM bridge.

**Frozen development rerun:** [400 file records](parser_holdout_data/round2_development.jsonl), [binary and module-list hashes](parser_holdout_data/round2_development.jsonl.run.json). The independent Lean run produced usable references for 261 files. Löb matched 259 complete files, or 259/400 selected files. The other two had import setup failures (`Mathlib.RingTheory.Regular.Depth` and `Mathlib.Condensed.Light.CartesianClosed`); their two commands count against the numerator. The result was **12,975/12,977 exact commands** where a reference was available. There were no observed tree mismatches among the paired parses. The 139 missing references are not counted as passes, and the old overlay results are not substituted.

**Reserved 200-file holdout, seed 2027010101:** all 200 files were attempted once, with the same binary as the frozen development run. [Results](parser_holdout_data/round2_holdout200.jsonl) and [provenance](parser_holdout_data/round2_holdout200.jsonl.run.json). No files were replaced and no holdout results were used to tune this parser.

| Stratum | Selected | Usable Lean reference | Whole files exact | Exact commands / commands with reference |
|---|---:|---:|---:|---:|
| Init | 33 | 33 | 28 | 1,089/1,138 |
| Std | 34 | 34 | 32 | 3,382/4,312 |
| Mathlib | 133 | 67 | 59 | 2,585/2,612 |
| **All** | **200** | **134** | **119** | **7,056/8,062** |

Whole-file coverage was **59.5% of selected files**, or **88.8% of files with a Lean reference**. Command agreement was **87.5%** on the reference commands. Of the 15 files with a reference that did not pass, 14 had parser differences and one failed to import in Löb. All 66 unavailable references were Mathlib files. On the 119 exact paired files, Löb took 3.141 seconds and Lean 1.953 seconds, excluding imports.

One file accounts for 922 of the 1,006 nonmatching commands: `Std.Data.DTreeMap.Internal.Lemmas` matched 1,115/2,037. Its first difference is at byte 999 in `attribute [local instance low] beqOfOrd`. This identifies where to start diagnosing the file; it does not establish a common cause for all 922 differences. Other measured gaps include Verso blocks and paragraph breaks, macro rules, and string literal escapes.

The all-library run enumerates 9,772 source files, including the three top-level modules, and uses at most two concurrent comparisons. Its results are incremental; a partial run must not be read as a final coverage percentage. Use `python3 bench/elab/parser_corpus_report.py RESULTS.jsonl` to report the completed rows with the number pending.
