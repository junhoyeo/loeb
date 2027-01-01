# Parser: third development round

A file is exact when Löb parses it from the header to the end without help and every node, atom,
identifier spelling and byte range equals Lean 4.35.0. A file without a Lean reference on the shared
Mathlib build is listed as such and is never counted as a pass.

## Samples that were measured once, before any tuning on them

Each list was committed before its measurement. A module is eligible only if its direct imports are
compiled in the shared Mathlib build, because Lean gives no reference otherwise. Files whose imports
are missing are therefore not represented. The draw is stratified by top-level directory, so it is
not uniform over files.

| Sample | Seed | Parser | References | Exact files | Exact commands |
| --- | --- | --- | ---: | ---: | ---: |
| [Third](parser_sample_100.json) | 2027010203 | `83000de` | 99 | 90 | 5,171 / 5,216 (99.1%) |
| [Fourth](parser_sample_100b.json) | 2027010204 | `b4986a0` | 100 | 99 | 5,297 / 5,298 |

**The fourth sample is biased in our favour.** It excludes all files used for tuning, and those
include every failure that the library survey had found by then. So 35 of its 100 files were already
known to pass with the old parser. The part that says something new is the other 65 files: **64 exact,
3,741 of 3,742 commands**. The third sample does not have this selection: its 36 surveyed files
include 6 that the old parser failed.

The one failure of the fourth sample, `.$(x)` in a quotation, was fixed after the measurement. The
table keeps the measured result. Rows: [third](parser_holdout_data/round3_sample100.jsonl),
[fourth](parser_holdout_data/round4_sample100.jsonl).

## The whole library

All 9,772 modules of Init, Std and Mathlib v4.35.0 with the frozen parser `fa26415`: **9,770 modules
(99.98%) and 488,205 of 488,207 commands are exact.** Lean gives a reference for every module and
none is left out. Every row comes from the same parser binary. The run before it, with `41d64fb`, had
9,733 exact modules and 488,022 exact commands.

| Library | Exact modules | Exact commands |
| --- | ---: | ---: |
| Init | 653 / 653 | 38,496 / 38,496 |
| Std | 494 / 494 | 33,592 / 33,592 |
| Mathlib | 8,623 / 8,625 | 416,117 / 416,119 |

[parser_full_run.json](parser_full_run.json) names the two modules that are not exact,
`Mathlib.Tactic.Simps.Basic` and `Mathlib.Util.Notation3`. One command in each was exact with `41d64fb`
and was lost since: `ppSpace` counted as a node in syntax that the file itself declares. That is fixed
after the run and both files are exact again, but the whole library was not measured again, so the
table keeps the measured result. Files of this library were used to develop the parser, so this is a
coverage number and not an unbiased sample.

## 300 modules of the whole library

A plain random draw from all 9,772 modules of Init, Std and Mathlib, seed 2027010205, with nothing
excluded ([list](parser_sample_300.json), [rows](parser_holdout_data/round5_sample300.jsonl)). The
parser is `da2eea3`, measured once. Lean gives a reference for 179 of the 300 on the shared Mathlib
build. The other 121, all in Mathlib, were not compared.

| Set | References | Exact files | Exact commands |
| --- | ---: | ---: | ---: |
| All | 179 | 173 (96.6%) | 10,064 / 10,070 (99.94%) |
| Without the files of earlier samples or tuning | 154 | 148 (96.1%) | 8,156 / 8,162 (99.93%) |

| First cause | Files |
| --- | ---: |
| The file imports a module that is not compiled in the shared build, so Löb stops at the import | 5 |
| Computed syntax priority, `(priority := low - 1)`, in `Mathlib.Data.Set.Defs` | 1 |

There are no other causes. The computed priority was fixed after the measurement.

**Correction.** The five import failures were not valid measurements. Lean cannot import those files
here either: it reports the missing `.olean` and continues with an empty environment. The reference
tool ignored that error, so it recorded a tree of the builtin grammar. It now gives no reference in
this case. The five files belong to the modules that were not compared, 126 instead of 121. This is
a change after the result was known, so both counts are given. The rows file keeps the original rows.

| Set, valid references only | References | Exact files | Exact commands |
| --- | ---: | ---: | ---: |
| All | 174 | 173 (99.4%) | 10,064 / 10,065 (99.99%) |
| Without the files of earlier samples or tuning | 149 | 148 (99.3%) | 8,156 / 8,157 (99.99%) |

The third and fourth samples contain no file with a missing import.

## Files that were used for tuning

| Set | Parser | References | Exact files | Exact commands |
| --- | --- | ---: | ---: | ---: |
| First 100-file validation sample | `b4986a0` | 71 | 71 | 4,607 / 4,607 |
| 300 files with a cached reference | `b4986a0` | 300 | 297 | 23,545 / 23,550 |

The other 29 files of the first sample have no reference on this machine any more. All 29 were exact
in the [round 2 checkpoint](parser_round2.md), which used a temporary overlay of compiled files.

Of the three files in the second row that are not exact, two consist of a `deprecated_module`
command and import a module that is not compiled in the shared build (`Mathlib.Algebra.Lie.Basis`,
`Mathlib.Condensed.CartesianClosed`), so their references are invalid as described above.
`Mathlib.Util.Notation3` was exact, 57 of 57, after `96738b1`.

## Macro steps

46 of the 50 files of the macro sample have recorded steps, and 23 of those are compiled here. Löb
agrees with a fresh Lean step on **3,542 of 3,542**. This includes the 25 steps that were still wrong
and could be reproduced. The steps of the other 23 files were not replayed.

## What changed

- `syntax`, `macro`, `notation` and `notation3` commands become the same parser descriptors that Lean
  stores in a compiled module, with Lean's grouping, token kinds and names. Local and imported syntax
  now share one parser.
- The builtin grammar is a table with one entry per definition of `Lean/Parser`. A test fails if a
  rule refers to one that does not exist.
- Verso's block and inline syntax except the metadata block, including Lean's fallback to one atom for a malformed
  docstring.
- Antiquotations of every builtin parser, splices, `open` and `set_option` inside terms and tactics,
  super- and subscripts, JSX text.
- Builtin and imported parsers compete by longest match and priority. Choice nodes have Lean's order.

[parser_cases](parser_cases) has source files for these features. Compare one with
`parser_compare.py`, using `DumpSyntax.lean` for the reference.

## Not supported

- Parsers written as Lean functions: `theorem_wanted`, `proof_wanted`, `def_wanted`, `instance_wanted`
  and the Verso metadata block `%%%`.
- A `macro_rules` or `macro` whose right-hand side is a Lean program parses, but a file cannot use it
  to expand its own syntax through the parser alone.
