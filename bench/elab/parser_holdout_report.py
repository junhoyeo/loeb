"""Write the comparison report from row-per-file JSONL outputs."""
import argparse
import json
from collections import Counter
from pathlib import Path
from collections import defaultdict


def load(path):
    return {r['module']:r for line in path.read_text().splitlines() if (r:=json.loads(line))}


def group(r):
    f = r.get('first', {})
    expected, got = f.get('expected',''), f.get('actual','')
    if r.get('setup_error'): return 'Import or runtime failure'
    if 'binderTactic' in expected and 'byTactic' in got: return 'Default binder tactic wrapped as a term'
    if '_private.' in expected and '_private.0.' in got: return 'Missing main module in private syntax kind'
    if 'para{' in expected or 'Lean.Doc.Syntax.' in expected: return 'Structured Verso documentation'
    if 'deprecated_module' in expected: return 'Deprecated-module command'
    if 'grindPattern' in f.get('kind',''): return 'Grind pattern or its constraints'
    if expected.startswith('atom') and got.startswith('ident'): return 'Symbol recognized as an identifier'
    if got.startswith('error ') and f.get('kind') in ('Lean.Parser.Command.declaration','lemma'):
        return 'Declaration could not be parsed (inner cause unclassified)'
    if got.startswith('error '): return 'Unsupported command: '+f.get('kind','unknown')
    if expected.startswith('node') and got.startswith('node'): return 'Node kind, arity or span differs'
    return 'Other child or command-boundary difference'


def pct(n,d):
    return f'{n:,}/{d:,} ({100*n/d:.1f}%)' if d else 'n/a'


def summarize(data):
    rows=list(data.values())
    valid=[r for r in rows if 'commands' in r]
    complete=[r for r in valid if r['contiguous']]
    timed=[r for r in valid if r.get('attempted_ns') is not None and r.get('lean_ms') is not None]
    pairs=[r for r in complete if r.get('contiguous_ns') is not None and r.get('lean_ms') is not None]
    return dict(N=len(rows),oracle=len(valid),files=len(complete),commands=sum(r['commands'] for r in valid),
                equal=sum(r['equal'] for r in valid),timed=len(timed),lean=sum(r['lean_ms'] for r in timed)/1000,
                loeb=sum(r['attempted_ns'] for r in timed)/1e9,pairs=len(pairs),
                paired_lean=sum(r['lean_ms'] for r in pairs)/1000,paired_loeb=sum(r['contiguous_ns'] for r in pairs)/1e9)


def render(tune, before, final):
    lines=['# Seeded unseen-file comparison','','Selection was frozen in commit `92f4541` before inspecting parser results. '
      'Seeds, exclusions and complete module lists are in [parser_holdout_files.json](parser_holdout_files.json). '
      'The 300-file development set contains 100 Init/Std and 200 Mathlib files. The 100-file holdout is disjoint. '
      'The macro sample was drawn from the development set before measuring. '
      'Sampling used balanced round-robin strata, not uniform sampling by file size.','',
      '| Run | Files with usable Lean oracle | Whole files exact, all selected files | Exact commands, oracle available |',
      '|---|---:|---:|---:|']
    for label,d in [('Development baseline',before),('Development after fixes',tune),('Untuned validation',final)]:
        a=summarize(d)
        lines.append(f"| {label} | {a['oracle']}/{a['N']} | {pct(a['files'],a['N'])} | {pct(a['equal'],a['commands'])} |")
    lines += ['', 'Whole-file passes parse contiguously, including a confirmed EOF. For nonmatching files the command '
        'comparison retries at independently supplied Lean command offsets. Neither those offsets nor a correct prefix are '
        'credited as a whole-file pass.', '', '| Stratum | Whole files exact | Commands exact |','|---|---:|---:|']
    for label,ds in [('Development after fixes',tune),('Untuned validation',final)]:
        for prefix in ['Init.','Std.','Mathlib.']:
            a=summarize({n:r for n,r in ds.items() if n.startswith(prefix)})
            lines.append(f"| {label}: {prefix[:-1]} | {pct(a['files'],a['N'])} | {pct(a['equal'],a['commands'])} |")
    gain=sum(tune[n].get('equal',0)>r.get('equal',0) for n,r in before.items() if n in tune)
    loss=[n for n,r in before.items() if n in tune and tune[n].get('equal',0)<r.get('equal',0)]
    lines += ['', f'{gain} development files gained exact commands; {len(loss)} lost exact commands. '
              f'{sum(r.get("commands")==0 for r in tune.values())} development files and '
              f'{sum(r.get("commands")==0 for r in final.values())} validation files contained only a header.']
    if loss:lines.append('Regressions: '+', '.join(f'`{n}`' for n in sorted(loss))+'.')
    lines += ['', '## First differences', '', 'One first mismatch per nonmatching file, grouped by the first observable symptom. '
              'A rejected declaration does not identify the unsupported term inside it.', '',
              '| First difference | Development before | Development after | Holdout |','|---|---:|---:|---:|']
    cs=[Counter(group(r) for r in d.values() if 'commands' in r and not r['contiguous']) for d in [before,tune,final]]
    for k in sorted(set.union(*(set(c) for c in cs)),key=lambda k:(-cs[0][k],k)):
        lines.append(f'| {k} | {cs[0][k]} | {cs[1][k]} | {cs[2][k]} |')
    lines += ['', '## Aggregate parser time','',
              '| Run | Timed files | Löb attempts (s) | Lean parses (s) | Contiguous exact files | Löb / Lean on exact files (s) |',
              '|---|---:|---:|---:|---:|---:|']
    for label,d in [('Development baseline',before),('Development after fixes',tune),('Untuned validation',final)]:
        a=summarize(d);lines.append(f"| {label} | {a['timed']} | {a['loeb']:.3f} | {a['lean']:.3f} | {a['pairs']} | {a['paired_loeb']:.3f} / {a['paired_lean']:.3f} |")
    lines += ['', 'Times exclude imports, elaboration, serialization, and reference generation. Lean uses its cumulative '
              '`parsing` profiler category. Löb sums monotonic intervals around `parse_command`; for a failed file the table '
              'uses its single isolated traversal, including unsuccessful attempts, rather than adding an earlier partial traversal. '
              'Only the last column measures comparable successful work. These are development builds and single runs on a loaded host.',
              '', '## Macro expansion','', '| Run | Exact one-step outputs | Exact nonempty files | No recorded expansions | Replay setup failures |',
              '|---|---:|---:|---:|---:|']
    for label,d in [('Before',before),('After',tune)]:
        rs=[r for r in d.values() if 'macro_total' in r];nonempty=[r for r in rs if r['macro_total']]
        lines.append(f"| {label} | {pct(sum(r['macro_equal'] for r in rs),sum(r['macro_total'] for r in rs))} | "
                     f"{pct(sum(r['macro_total']==r['macro_equal'] for r in nonempty),len(nonempty))} | "
                     f"{len(rs)-len(nonempty)} | {sum('macro_error' in r for r in rs)} |")
    lines += ['', 'The replay compares the selected registered handler on real Lean input against one fresh Lean step with '
              'the same starting scope and module. Raw spellings, node kinds, child order and scoped names are compared. '
              'An empty InfoTree sample is not a full-file success. A replay setup failure counts as zero exact outputs.',
              '', 'Most frequent remaining handler differences:', '']
    bad=Counter()
    for r in tune.values():bad.update(r.get('macro_failures',{}))
    lines += [f'- `{h}`: {n}' for h,n in bad.most_common(12)]
    lines += ['', '## Measurement details', '',
        'Baseline: `1a79f13`. Candidate: `1ce8251`. The candidate was frozen before the validation run. '
        'The shared Mathlib checkout was read-only. Missing release artifacts were downloaded using the hashes computed '
        'by Mathlib’s own Cache.Hashing at v4.35.0 and unpacked into a temporary overlay. The same module search path '
        'was supplied to Lean and Löb. The candidate driver also receives the module name used by the reference, '
        'so locally declared syntax kinds preserve their private module prefix.', '',
        'The file-level JSONL records retain exact command counts, first offsets, representative differences, '
        'and both timing intervals. The “after” numerator is not extrapolated from repaired examples.']
    failures=defaultdict(list)
    for phase,d in [('Baseline',before),('Candidate',tune),('Validation',final)]:
        for n,row in d.items():
            for k in ('oracle_error','setup_error','isolated_error','macro_error'):
                if row.get(k):
                    failures[(phase,k)].append(n)
    if failures:
        lines+=['','Incomplete measurements:','']
        for (phase,k),ns in failures.items():
            lines.append(f"- {phase}, `{k}`: "+', '.join(f'`{n}`' for n in sorted(ns))+'.')
    else:
        lines+=['','No oracle or runner setup failures remain.']
    lines += ['', '## Reproduce the report', '',
        'Per-file evidence: [baseline](parser_holdout_data/baseline.jsonl), '
        '[candidate](parser_holdout_data/candidate.jsonl), [validation](parser_holdout_data/validation.jsonl).', '',
        '```sh', 'python3 bench/elab/parser_holdout_report.py bench/elab/parser_holdout_data/{baseline,candidate,validation}.jsonl', '```', '',
        'Grammar changes covered tactic defaults for explicit binders, match branches and loops in do notation, '
        'termination boundaries for loop headers, recursive let declarations, grind-pattern constraints, initialize, '
        'and deprecated-module commands. The benchmark driver now supplies the same main module to both parsers. '
        'The macro change implements Mathlib.Util.Notation3’s wrapping and substitution of extended binders.']
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ['baseline','candidate','holdout']:ap.add_argument(n,type=Path)
    a=ap.parse_args();print(render(load(a.candidate),load(a.baseline),load(a.holdout)),end='')
