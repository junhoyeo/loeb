# Many files

`loeb check (FILE.lean | DIR)... [-j N] [--old] [-D NAME=VALUE]... [--search DIR]...` checks several files. The rule
that decides the design: **a file gives the same output, byte for byte, as in a run of its own.**

## Level A: a process for each file

`projects_check.blood` makes the plan and `project_run.blood` runs it.

- The files of one Lake workspace are one job. The plan has every module that a target reaches in the
  packages that can change, imports first. A target is always checked. Another module is checked only
  when it is not built, and then Löb writes its module files into a temporary folder.
- A module is built when Lake's trace has the hash of its source and the hashes that its imports have
  now (`project_trace.blood`). So Löb checks again what Lake would build again. With `--old`, as in
  Lake, a module is built when its `.olean` is not older than its source: the traces of a Mathlib from
  the cache have no such hashes.
- One loop starts a step when its imports are finished, up to N (default: the number of cores) at a
  time. Each is a `loeb check --one`, today's check of one file. The system shares the mapped `.olean`
  files between the processes. The loop uses no threads: only `main` could provide Blood's pool, and
  `main.blood` belongs to the trusted program.
- Without `-j`, the memory limits the number of processes too (`project_memory.blood`). A file that starts
  Lean's runtime needs up to 5.4 GB, and no file says that it will, so Löb expects 5.5 GB for each until
  four checks have finished, and then the largest amount that a check has needed. Nine tenths of the memory
  that is free at the start are used, and nothing starts while less than one such amount is free. One process
  always runs. Löb writes a line to stderr when the memory holds a file back. `-j N` starts N processes and
  looks at no memory.
- Each module gets the options that Lake gives to `lean` (`project_options.blood`): `leanOptions`, `moreLeanArgs`
  and `weakLeanArgs` of the package and the library in a `lakefile.toml`. Löb follows `autoImplicit`,
  `relaxedAutoImplicit` and `maxSynthPendingDepth`, and skips `linter.*` and `pp.*`. A module with another option is
  "not supported yet". `-D NAME=VALUE` wins over them. Löb does not run a `lakefile.lean` and says so; a check of
  Mathlib needs `-D autoImplicit=false -D maxSynthPendingDepth=3`. stderr has the options of the run.
- The output is printed in the order of the plan, whatever finishes first.
- A module that fails, is in a cycle or is missing has an error of its own. What imports it, also
  through a module that is not checked, is reported as `not checked`. The exit code is 1 when a file
  has an error, else 3 when Löb cannot tell for one, else 0.

## Level B: one process (`ModuleStore`, active for multi-file `loeb-elab` and `loeb check -j 1`)

Lean starts one process per file, and each one imports everything again. One process can read each
module once.

### What a file pays for its imports

Profile of `Mathlib.CategoryTheory.ObjectProperty.ContainsZero` on 86ec84a, in shares of the run:

| Cost | Share | Depends on the set of imports |
| --- | ---: | --- |
| Read the files, check every object (`module_check_part`) | 24% | no |
| Decode the code of the macros (`rt_load`) | 33% | decoding no, the lookup by name yes |
| Decode parser descriptors (`parser_load_descr`) | 19% | no, except for name resolution |
| Map the files of the macros (`rt_prepare_macros`) | 17% | no, but which of them a file can use |
| Intern names (`module_name`) | 22% | no |
| Read the extension entries into the tables of the file (`module_extensions`) | 4% | decoding no, the tables yes, and on the order |
| Enter the constants by name (`module_index`) | 2% | yes, and on the order |

The shares are of nested functions and overlap. Nearly everything is a function of one module.

### Data structures

`ModuleStore` (`project_store.blood`) belongs to the process. `State` belongs to one file.

**Shared**, in the store:
- the arenas of names, levels and terms, so that an id means the same in every file;
- for each module and view (public, or with the private parts): the checked and mapped file, its
  imports, its constants as (name, address), and its extension entries, decoded (`ModuleEntry`);
- the decoded code of the macros with the functions of each module (`IrTable`), and the decoded parser
  descriptors.

**Per file**, in the `State`, new for each file: the constants by name, instances, simp set, parser
and notation tables, reducibility, namespaces, classes, structures, aliases, attributes, options,
scopes, metavariables, every cache of the elaborator, the kernel, and which macro code is visible.

A file borrows the store: `store_begin` moves the arenas into its `State`, `store_enter` moves the
image of each imported module, `store_return` takes all of them back.

### Isolation and order

- A table of a file is filled only by `module_visit`, which walks the imports of *that* file as Lean's
  `importModules` does and applies the entries of each module when it reaches it. So a file cannot see
  a module that it does not import, and the order of the entries is the one of Lean's module list.
- Two views of a module are two entries of the store. A public import never sees private parts that
  another file loaded: the parts of the larger view go to `ModuleImage.spare` when a file ends.
- Macro code is found by name, and two modules that no file imports together can have a function of the
  same name. `rt_next_file` clears the functions by name, so a file finds only modules that it mapped.
- The arenas show no order: ids differ from those of a separate process, and nothing may sort by an id
  of a name, level or term. Names are compared by their text, as in Lean.
- The terms of the commands are cut from the arena at the end of a file (`StoreMark`), with every
  cache entry that names one. Terms that the import made stay. Free variables and metavariables are
  numbered per file, so a term with one must never be found by the next file.

### Failures and changes

- A module that cannot be read is not stored; the file that imports it fails, the next one goes on.
- The process assumes, as Lean does, that no imported file changes while it runs.

### Next steps, by the profile of what remains

1. A file of the project as a module for the next files, from memory, in dependency order. A file
   that failed has no entry, so nothing that depends on it can count as checked.
2. One index for all loaded modules, with a filter by the modules of the file and a rank for their
   order, in place of the entries that each file enters in its own maps.
3. Keep the parser tables of the previous file when the next one has the same imports in the same order.
