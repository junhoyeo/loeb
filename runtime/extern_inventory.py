"""Summarize extern_inventory.lean's gzip TSV and the matching include/lean/lean.h."""
import collections
import gzip
import re
import sys
from pathlib import Path

def category(symbol):
    groups = [
        ("Kernel, environment, expressions and sharing", r"add_decl|kernel_|env_|environment|instantiate|abstract_|expr_|level_|find_expr|replace_expr|is_def_eq|whnf|sharecommon|share_common|mk_expr|mk_level|has_expr|fold_apps|collect_fvars"),
        ("Names and hashes", r"name_|mk_name|hash|mangle"),
        ("Natural and signed integers", r"nat_|int_|big_|gmp|uint64_to_nat|usize_to_nat"),
        ("Fixed-width integers and characters", r"u?int(8|16|32|64)|u?size_|char_|byte_swap"),
        ("Floating point", r"float|double"),
        ("Strings and UTF-8", r"string|utf8|str_|substr"),
        ("Arrays and buffers", r"array|buffer|bytes"),
        ("IO and platform", r"io_|system_|platform|time_|clock_|random|process_|file_|fs_|st_mk_world"),
        ("Tasks and references", r"task|thunk|ref_|st_ref|mutex|promise|atomic|thread|channel"),
        ("Object representation and memory", r"alloc|ctor_|box|unbox|object_|inc_|dec_|mark_|apply_|closure|rc_|is_scalar|is_exclusive|free"),
        ("Diagnostics and control", r"dbg|panic|trace|sorry|heartbeat|interrupt")]
    return next((g for g,p in groups if re.search(p,symbol.removeprefix("lean_"),re.I)), "Other runtime and compiler")

def main(edges, header, dest):
    names={}; externs={}; graph={}; modules=collections.Counter()
    full=collections.Counter(); partial=collections.Counter(); roots=[]
    def intern(s):
        i=names.get(s)
        if i is None: i=names[s]=len(names)
        return i
    with gzip.open(edges,'rt') as f:
        for line in f:
            tag,*r=line.rstrip('\n').split('\t')
            if tag=='M':
                mod=r[0].split('/lib/lean/')[-1].removesuffix('.ir').replace('/','.')
                modules[mod.split('.')[0]]+=1
            elif tag=='D':
                caller=intern(r[0]);graph[caller]=[]
                if r[0] in ('Lean.Elab.runFrontend','Lean.Elab.IO.processCommands'):roots.append(caller)
            elif tag=='E':externs.setdefault(intern(r[0]),set()).add(tuple(r[1:]))
            elif tag=='C':
                i=intern(r[0]);graph[caller].append(i);full[i]+=int(r[1]);partial[i]+=int(r[2])
            else: raise ValueError(tag)
    seen=set();todo=roots[:]
    while todo:
        i=todo.pop()
        if i not in seen:seen.add(i);todo.extend(graph.get(i,()))
    syms=collections.defaultdict(set); specials=[]
    for n,i in names.items():
        if i not in externs or i in graph:continue
        for kind,backend,sym in sorted(externs[i]):
            if kind=='standard':syms[sym].add(i)
            else:specials.append((n,kind,backend,sym,i))
    h=re.sub(r'/\*.*?\*/|//[^\n]*','',Path(header).read_text(),flags=re.S)
    headers=set(re.findall(r'^(?:static\s+inline|LEAN_EXPORT)\s+[^#;{}]+?\b(lean_\w+)\s*\(',h,re.M))
    groups=collections.defaultdict(list)
    for s in set(syms)|headers:
        ids=syms.get(s,set())
        groups[category(s)].append((s,sum(full[i] for i in ids),sum(partial[i] for i in ids),bool(ids&seen),s in headers,bool(ids)))
    with open(dest,'w') as out:
        def emit(s=''):print(s,file=out)
        q=chr(96)
        emit('# Lean 4.35.0 extern inventory');emit()
        emit('Compiled images scanned: '+', '.join(f'{k}: {v}' for k,v in sorted(modules.items()))+'. Mathlib sources without a built image are outside this count.');emit()
        emit(f'{len(graph):,} distinct IR function bodies; {len(syms):,} distinct named foreign symbols; {len(headers):,} routines declared or defined in lean.h. FAP counts direct full-application instructions; PAP counts named closure creation sites. Counts include generated wrappers and exclude indirect invocations through a register. Header-only routines may be used by other C code without any named IR sites.');emit()
        emit('**Step C:** F means statically reachable from '+', '.join(sorted(n for n,i in names.items() if i in roots))+'. This is not a trace of Init/Prelude.lean: not every branch runs, and indirect calls, initializers and dynamic dispatch can reach unmarked functions. Actual per-file requirements remain unmeasured.');emit()
        emit('Kernel admission (lean_add_decl) must call Löb’s public kernel API. Expression and level substitution, metavariable instantiation, defeq, whnf, environment updates and ShareCommon require their Lean C++ semantics. A missing extern must report its name.');emit()
        emit('Reproduce: compile runtime/extern_inventory.lean with Lean 4.35.0 and leanc; feed batches of up to 80 trusted .ir paths on stdin, concatenate stdout, gzip it, then run '+q+'python3 runtime/extern_inventory.py edges.tsv.gz include/lean/lean.h runtime/externs.md'+q+'. Scan each image once, with its .ir.sig beside it; each batch process releases its compacted regions on exit.');emit()
        for g,rows in sorted(groups.items()):
            emit('## '+g);emit();emit('| C symbol | FAP | PAP | Frontend | Source |');emit('|---|---:|---:|:---:|---|')
            for s,f,p,c,h,e in sorted(rows,key=lambda r:(-r[1]-r[2],r[0])):
                emit(f'| {q}{s}{q} | {f} | {p} | {"F" if c else ""} | '+('IR + header' if e and h else 'IR' if e else 'header')+' |')
            emit()
        emit('## Non-symbol extern entries');emit();emit('Inline templates, backend hooks and opaque stubs do not name a C extern. IR function bodies take precedence over opaque stubs.');emit()
        for n,k,b,s,i in sorted(specials):emit(f'- {q}{n}{q}: {k} ({b}), {full[i]} FAP / {partial[i]} PAP'+(f': {q}{s}{q}' if s else ''))
    print(len(graph),len(syms),len(headers),len(roots),len(specials))
if __name__=='__main__':main(*sys.argv[1:])
