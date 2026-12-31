# Lean 4.35.0 module imports

The columns below count local entries in the exported `.olean` file itself, before importing dependencies. B is `Mathlib.Basic.Logic.Basic`, F is `Mathlib.Logic.Function.Basic`, L is `Mathlib.Data.List.Basic`, and R is `Mathlib.Logic.Relation`. A dash means no entries. Uninterpreted entries stay in the compact image; they are not installed as elaborator data.

| Persistent extension | B | F | L | R | Data available to the elaborator |
| --- | ---: | ---: | ---: | ---: | --- |
| `Batteries.Tactic.Alias.aliasExt` | 25 | 3 | 4 | 18 | uninterpreted |
| `Batteries.Tactic.Lint.nolintAttr` | — | 1 | — | — | uninterpreted |
| `Batteries.Tactic.transExt` | — | — | — | 2 | uninterpreted |
| `Batteries.Util.LibraryNote.libraryNoteExt` | 3 | — | — | — | uninterpreted |
| `Batteries.machineApplicableDeprecated` | 4 | 3 | 2 | 16 | uninterpreted |
| `Lean.Compiler.LCNF.baseExt` | 11 | 12 | 4 | 9 | uninterpreted |
| `Lean.Compiler.LCNF.impureSigExt` | 19 | 28 | 8 | 13 | uninterpreted |
| `Lean.Compiler.LCNF.monoExt` | 12 | 18 | 7 | 10 | uninterpreted |
| `Lean.Compiler.LCNF.monoTypeExt` | 2 | 2 | — | 11 | uninterpreted |
| `Lean.Compiler.LCNF.specExtension` | 2 | 7 | 2 | 2 | uninterpreted |
| `Lean.Compiler.inlineAttrs` | 2 | 2 | 5 | — | uninterpreted |
| `Lean.Elab.Command.assertExistsExt` | — | — | 5 | — | uninterpreted |
| `Lean.Elab.Term.elabAsElim` | — | — | — | 4 | tagged declarations |
| `Lean.Elab.macroAttribute` | — | 1 | — | — | scoped kind and transformer, supported quotation decision trees on demand |
| `Lean.IR.declMapExt` | 128 | 57 | 8 | 54 | uninterpreted |
| `Lean.Linter.deprecatedAttr` | 5 | 3 | 2 | 16 | uninterpreted |
| `Lean.Meta.Ext.extExtension` | 1 | — | — | — | scope, declaration, priority and keys |
| `Lean.Meta.Grind.grindExt` | 1 | 1 | — | 27 | uninterpreted |
| `Lean.Meta.Match.Extension.extension` | — | 1 | 1 | — | parameters, alternatives, discriminants, overlaps, elimination universe |
| `Lean.Meta.Rfl.reflExt` | — | — | 2 | 3 | scope, declaration and keys |
| `Lean.Meta.Simp.simprocDeclExt` | 2 | — | — | — | uninterpreted |
| `Lean.Meta.Symm.symmExt` | — | — | — | 1 | scope, declaration and keys |
| `Lean.Meta.completionBlackListExt` | — | 2 | — | — | uninterpreted |
| `Lean.Meta.congrExtension` | — | 1 | 1 | — | uninterpreted |
| `Lean.Meta.congrKindsExt` | — | 6 | 4 | — | uninterpreted |
| `Lean.Meta.instanceExtension` | 9 | 30 | 9 | 26 | global/scoped instances, priorities, keys and synthesis order |
| `Lean.Meta.simpExtension` | 26 | 28 | 46 | 19 | theorem, unfold, unfoldThms; scope, keys, proof, priority and flags |
| `Lean.Parser.parserExtension` | — | 3 | — | 1 | scoped tokens, kinds, categories, descriptor declarations and priorities |
| `Lean.PrettyPrinter.Delaborator.appUnexpanderAttribute` | — | 1 | — | — | uninterpreted |
| `Lean.aliasExtension` | 5 | — | — | — | alias and target |
| `Lean.auxRecExt` | 2 | 2 | — | 8 | uninterpreted |
| `Lean.backwardDefeqAttr` | 7 | 19 | 15 | 5 | uninterpreted |
| `Lean.classExtension` | 1 | 1 | — | — | class and output parameter positions |
| `Lean.defeqAttr` | 6 | 15 | 8 | — | uninterpreted |
| `Lean.deprecatedModuleExt` | 1 | 1 | 1 | 1 | uninterpreted |
| `Lean.indirectModUseExt` | — | — | 4 | 3 | uninterpreted |
| `Lean.noConfusionExt` | — | 2 | — | — | uninterpreted |
| `Lean.noncomputableExt` | 7 | 5 | — | — | uninterpreted |
| `Lean.projectionFnInfoExt` | 1 | 1 | — | — | structure (via constructor), parameters, index, class flag |
| `Lean.protectedExt` | 19 | 30 | — | 8 | protected names |
| `_private.Lean.AuxRecursor.0.Lean.sparseCasesOnExt` | — | — | 2 | — | uninterpreted |
| `_private.Lean.Compiler.LCNF.MonoTypes.0.Lean.Compiler.LCNF.trivialStructureInfoExt` | 1 | 1 | — | 3 | uninterpreted |
| `_private.Lean.Compiler.LCNF.ToImpureType.0.Lean.Compiler.LCNF.ctorLayoutExt` | 1 | 1 | — | 8 | uninterpreted |
| `_private.Lean.Compiler.LCNF.ToImpureType.0.Lean.Compiler.LCNF.impureTrivialStructureInfoExt` | 1 | 1 | — | 3 | uninterpreted |
| `_private.Lean.Compiler.LCNF.ToImpureType.0.Lean.Compiler.LCNF.impureTypeExt` | 1 | 1 | — | 3 | uninterpreted |
| `_private.Lean.Compiler.MetaAttr.0.Lean.metaExt` | 5 | 3 | — | 3 | uninterpreted |
| `_private.Lean.Compiler.ModPkgExt.0.Lean.modPkgExt` | 1 | 1 | 1 | 1 | uninterpreted |
| `_private.Lean.Namespace.0.Lean.namespacesExt` | 10 | 8 | 2 | 11 | namespace names |
| `_private.Lean.OriginalConstKind.0.Lean.privateConstKindsExt` | 251 | 256 | 263 | 187 | uninterpreted |
| `_private.Lean.Structure.0.Lean.structureExt` | 1 | 1 | — | — | field names and parents in order |
| `_private.Lean.Util.CollectAxioms.0.Lean.exportedAxiomsExt` | 295 | 302 | 307 | 236 | uninterpreted |
| `ext._@.Mathlib.Tactic.Attr.Register.2133673922._hygCtx._hyg.3` | — | 4 | — | — | uninterpreted |
| `ext._@.Mathlib.Tactic.Attr.Register.3057904468._hygCtx._hyg.3` | 1 | — | — | — | uninterpreted |
| `recExt` | — | — | 13 | 2 | uninterpreted |
| `reducibilityCore` | 11 | 12 | 20 | 17 | all five statuses |

`Lean.Meta.defaultInstanceExtension` is present in Prelude, although none of these four modules defines an entry of its own. It supplies the class, declaration and priority. `Lean.declRangeExt` occurs in the server/private parts; its one-based start lines drive source recovery. `builtinDeclRanges` is a runtime IO.Ref and is not serialized as a persistent extension.

The shared `Env` holds active entries. `s.modules.extensions` holds inactive scoped entries, tactic discrimination keys, the implicit-reducible status (absent from the shared enum), matcher information and parser registrations. The parser can request `module_parser_descr(s, decl)` for concrete `ParserDescr` and `TrailingParserDescr` constructors. `module_macro_rules(s, decl)` reads supported quotation decision trees; successful leaves retain RHS terms with their pattern bindings. Neither function executes Lean metaprograms. Applying RHS quotations, activating scopes and using these entries for tactic search are consumer responsibilities.

**Source recovery.** Call `module_search_path` with the runner's roots before `recover_declarations` (ordinary imports also save the roots). Pass the complete command span, including its documentation comment. The index groups unranged auxiliaries under their nearest ranged ancestor, including private implementation names. Recovery never indexes the source image in the imported constant table. Inductive member lists are metadata: the ordering follows type/value/rule dependencies between declaration blocks, with each constructor following its type. A family of recursors for the same inductive block or an unsafe/partial mutual definition is installed together: its members can refer to one another. A raw parser token has no declaration owner; recovery attaches tokens found in the recovered declaration's descriptor. Entries whose owners cannot be established are left inactive.

**Interchange.** At `feat/lean4-kernel` commit `b9d307f`, `interchange/export_read.blood` models the NDJSON file's ordered vectors. Its expressions omit binder annotations; its declarations retain safety, quotient kind and opaque hints, and group mutual inductives. The elaborator needs binder annotations and interns ids across modules; it also has metavariables and lazy lookups. A one-way adapter for closed declarations is possible, but using the export model directly as the reader's state would lose data and force extra allocation. Neither low-level decoder should call the other.

**Timing.** On this host, after warming the filesystem cache, three fresh release reader processes took 0.29/0.28/0.26 s for `Mathlib.Logic.Relation` (1,195 modules and 94,167 distinct constants). Lean took 1.76/0.88/0.81 s on a file containing `module`, `prelude`, and the same import. These are wall times, not equivalent-work benchmarks: Lean initializes executable extension state and its frontend. The reader validates compact object boundaries and pointer targets and indexes constants in memory. It does not need an on-disk cache for this result. The installed build had 3,085 Mathlib module files (774,513,400 exported bytes) and no Mathlib umbrella. An empty temporary ModuleData importing those 3,085 modules indexed 4,673 modules including dependencies and 366,011 distinct constants in 2.77 s wall time, using 1.23 GiB maximum resident memory. This is the installed subset, not every module in the Mathlib source tree.

Build the standalone driver with `blood build loeb.module_bench.main --release -o /tmp/loeb-module-bench`. Pass the dotted module name and a colon-separated search path including the toolchain's `lib/lean`. Add `private` to time the complete non-module view, or `recover FIRST LAST` to inspect source recovery.
