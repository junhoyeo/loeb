#!/usr/bin/env python3
"""Differential tester: replay Löb proof bundles in the real Lean 4 kernel and compare verdicts.

(a) runs the corpus through both checkers and requires agreement; (b) generates deterministic
seeded mutants that stay well-formed bundle streams and classifies each as both-accept,
both-reject, LOEB-ONLY-ACCEPT (Löb accepts a proof the Lean kernel rejects: critical),
LEAN-ONLY-ACCEPT (Lean accepts, Löb rejects: incompleteness) or crash. Every mutant is written
under --out/mutants, so every disagreement has a reproducer; report.json and a stdout summary
give the counts per class and per mutation kind.

    python3 bench/differential/fuzz.py --loeb .build/loeb --corpus DIR --out DIR --seed 1 \
        --mutants-per-bundle 20

(c) `levels` needs no corpus: it generates bundles that exercise every use of a universe level
(levels.py) and compares the two verdicts in the same way.

    python3 bench/differential/fuzz.py levels --loeb .build/loeb --out DIR --seed 1 --cases 5000

Lean runs through Replay.lean (next to this file) with `elan run`, one process per manifest
chunk; a Lean timeout or crash is an infrastructure error, never agreement.
"""
import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

import levels

HERE = Path(__file__).resolve().parent

# Universe parameter counts of the importer's builtins, as in reference/Bundle.lean.
BUILTIN_ARITY = {
    "Eq": 1, "Eq.refl": 1, "Eq.rec": 2,
    "And": 0, "And.intro": 0, "And.left": 0, "And.right": 0, "And.rec": 1,
    "Or": 0, "Or.inl": 0, "Or.inr": 0, "Or.rec": 0,
    "Exists": 1, "Exists.intro": 1, "Exists.rec": 1,
    "True": 0, "True.intro": 0, "True.rec": 1, "False": 0, "False.rec": 1,
    "Iff": 0, "Iff.intro": 0, "Iff.mp": 0, "Iff.mpr": 0, "Iff.rec": 1,
    "List": 1, "List.nil": 1, "List.cons": 1, "List.rec": 2,
    "Nat": 0, "Nat.zero": 0, "Nat.succ": 0, "Nat.rec": 1,
    "Bool": 0, "Bool.true": 0, "Bool.false": 0, "Bool.rec": 1,
}
# Builtin swaps that keep the stream well-formed without touching the stack shape.
_PAIRS = [("Or.inl", "Or.inr"), ("And.left", "And.right"), ("Iff.mp", "Iff.mpr"),
          ("True", "False"), ("Bool.true", "Bool.false"), ("Or", "And")]
CONST_PAIRS = {k: v for a, b in _PAIRS for k, v in ((a, b), (b, a))}

KINDS = [
    "var-bump", "var-dec", "swap-subtree", "const-swap", "level-zero-succ", "level-swap",
    "max-imax", "imax-arg-swap", "param-ordinal", "lam-pi", "thm-def", "type-value-swap",
    "drop-block", "move-block", "root-swap",
]


# --------------------------------------------------------------------------- bundles

class Block:
    __slots__ = ("kind", "name", "arity", "ops")

    def __init__(self, kind, name, arity, ops):
        self.kind, self.name, self.arity, self.ops = kind, name, arity, list(ops)

    def copy(self):
        return Block(self.kind, self.name, self.arity, self.ops)


def parse_bundle(text):
    """Split a v2 bundle into blocks; raises ValueError on anything else."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or lines[0] != "loeb 2":
        raise ValueError("missing loeb 2 header")
    blocks, i = [], 1
    while i < len(lines):
        kind, name, arity = lines[i].split(" ")
        if kind not in ("def", "theorem"):
            raise ValueError(f"bad block header {lines[i]!r}")
        i += 1
        start = i
        while i < len(lines) and lines[i] != "end":
            i += 1
        if i == len(lines):
            raise ValueError("missing end")
        blocks.append(Block(kind, name, int(arity), lines[start:i]))
        i += 1
    if not blocks:
        raise ValueError("no blocks")
    return blocks


def render(blocks):
    out = ["loeb 2"]
    for b in blocks:
        out.append(f"{b.kind} {b.name} {b.arity}")
        out.extend(b.ops)
        out.append("end")
    return "\n".join(out) + "\n"


def const_refs(blocks):
    """Names a block list mentions through `const`, mapped to the level count used."""
    refs = collections.defaultdict(set)
    for b in blocks:
        for op in b.ops:
            if op.startswith("const "):
                _, name, k = op.split(" ")
                refs[name].add(int(k))
    return refs


# --------------------------------------------------------------------------- subtree analysis

class Node:
    __slots__ = ("start", "end", "kind", "shape")

    def __init__(self, start, end, kind, shape):
        self.start, self.end, self.kind, self.shape = start, end, kind, shape


def pops(op):
    if op.startswith("const "):
        return int(op.rsplit(" ", 1)[1])
    if op in ("succ", "sort"):
        return 1
    if op in ("max", "imax", "app", "lam", "pi"):
        return 2
    if op == "let":
        return 3
    return 0  # zero, param N, var N


def shape_of(op, kids):
    """Structural key: binder structure and constant names, but not var indices or levels."""
    if op.startswith("var "):
        return "bvar"
    if op.startswith("const "):
        return "const:" + op.split(" ")[1]
    if op == "sort":
        return "sort"
    if op in ("app", "lam", "pi", "max", "imax", "succ"):
        return f"{op}({','.join(k.shape for k in kids)})"
    if op == "let":
        return f"let({kids[0].shape},{kids[2].shape})"  # type and body; the value is a term of its own
    return op  # zero, param N


def analyze(block):
    """Return (nodes, kids, final_stack, pairs). `pairs` lists (i, j, same_shape) for term nodes."""
    ops = block.ops
    nodes, kids = [None] * len(ops), [None] * len(ops)
    pairs = []
    stack = []
    for i, op in enumerate(ops):
        n = pops(op)
        if n > len(stack):
            raise ValueError("stack underflow")
        kids_i = stack[len(stack) - n:] if n else []
        del stack[len(stack) - n:]
        if op.startswith("var ") or op == "sort" or op in ("app", "lam", "pi", "let") or op.startswith("const "):
            kind = "term"
        else:
            kind = "level"
        shape = shape_of(op, kids_i)
        start = kids_i[0].start if kids_i else i
        node = Node(start, i, kind, shape)
        nodes[i], kids[i] = node, kids_i
        for lower in stack:
            if lower.kind == kind:
                pairs.append((lower.end, i, lower.shape == shape))
        stack.append(node)
    return nodes, kids, stack, pairs


def swap_ranges(ops, a, b):
    """Swap two disjoint inclusive ranges of a block's opcodes."""
    (s1, e1), (s2, e2) = sorted([a, b])
    return ops[:s1] + ops[s2:e2 + 1] + ops[e1 + 1:s2] + ops[s1:e1 + 1] + ops[e2 + 1:]


def rng_choice(rng, seq):
    return seq[rng.randrange(len(seq))] if seq else None


# --------------------------------------------------------------------------- mutations
# Each mutation takes (blocks, rng, corpus) and returns new blocks or None when not applicable.

def m_var_bump(blocks, rng, _):
    hits = [(bi, i) for bi, b in enumerate(blocks) for i, op in enumerate(b.ops) if op.startswith("var ")]
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, i = hit
    out[bi].ops[i] = f"var {int(out[bi].ops[i].split()[1]) + 1}"
    return out


def m_var_dec(blocks, rng, _):
    hits = [(bi, i) for bi, b in enumerate(blocks) for i, op in enumerate(b.ops)
            if op.startswith("var ") and int(op.split()[1]) > 0]
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, i = hit
    out[bi].ops[i] = f"var {int(out[bi].ops[i].split()[1]) - 1}"
    return out


def m_swap_subtree(blocks, rng, _):
    """Swap two term subtrees that coexist on one stack: same shape when the block has such a pair."""
    best = []
    for bi, b in enumerate(blocks):
        nodes, kids, _, pairs = analyze(b)
        for i, j, same in pairs:
            if same and b.ops[nodes[i].start:nodes[i].end + 1] != b.ops[nodes[j].start:nodes[j].end + 1]:
                best.append((bi, nodes[i], nodes[j]))
    if best:
        bi, a, c = rng_choice(rng, best)
    else:
        loose = []
        for bi, b in enumerate(blocks):
            nodes, kids, _, pairs = analyze(b)
            for i, j, _ in pairs:
                if b.ops[nodes[i].start:nodes[i].end + 1] != b.ops[nodes[j].start:nodes[j].end + 1]:
                    loose.append((bi, nodes[i], nodes[j]))
        if not loose:
            return None
        bi, a, c = rng_choice(rng, loose)
    out = [b.copy() for b in blocks]
    out[bi].ops = swap_ranges(out[bi].ops, (a.start, a.end), (c.start, c.end))
    return out


def m_const_swap(blocks, rng, _):
    """Or.inl<->Or.inr, And.left<->And.right, Iff.mp<->Iff.mpr, True<->False, Bool.true<->Bool.false,
    Or<->And, and Nat.zero <-> Nat.succ applied to Nat.zero (which keeps the term a Nat)."""
    hits = []
    for bi, b in enumerate(blocks):
        nodes, kids, _, _ = analyze(b)
        for i, op in enumerate(b.ops):
            if op.startswith("const ") and op.split(" ")[1] in CONST_PAIRS:
                hits.append(("pair", bi, i, None))
            elif op == "const Nat.zero 0":
                hits.append(("zero", bi, i, None))
            elif op == "app" and kids[i][0].start == kids[i][0].end and b.ops[kids[i][0].start] == "const Nat.succ 0":
                hits.append(("unsucc", bi, nodes[i], kids[i][1]))
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    tag, bi, x, y = hit
    if tag == "pair":
        name = out[bi].ops[x].split(" ")[1]
        out[bi].ops[x] = out[bi].ops[x].replace(f"const {name} ", f"const {CONST_PAIRS[name]} ", 1)
    elif tag == "zero":  # Nat.zero -> Nat.succ Nat.zero
        out[bi].ops[x:x + 1] = ["const Nat.succ 0", "const Nat.zero 0", "app"]
    else:  # Nat.succ e -> e
        out[bi].ops[x.start:x.end + 1] = out[bi].ops[y.start:y.end + 1]
    return out


def m_level_zero_succ(blocks, rng, _):
    """`zero` -> `zero succ`: preferring a level that is itself a sort, which turns Prop into Type."""
    before_sort, other = [], []
    for bi, b in enumerate(blocks):
        for i, op in enumerate(b.ops):
            if op == "zero":
                (before_sort if i + 1 < len(b.ops) and b.ops[i + 1] == "sort" else other).append((bi, i))
    hit = rng_choice(rng, before_sort or other)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, i = hit
    out[bi].ops[i:i + 1] = ["zero", "succ"]
    return out


def m_level_swap(blocks, rng, _):
    """Swap the first and last universe argument of a `const NAME K` with K >= 2 (Eq.rec, List.rec, blocks)."""
    hits = []
    for bi, b in enumerate(blocks):
        nodes, kids, _, _ = analyze(b)
        for i, op in enumerate(b.ops):
            if op.startswith("const ") and len(kids[i]) >= 2:
                hits.append((bi, kids[i][0], kids[i][-1]))
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, first, last = hit
    out[bi].ops = swap_ranges(out[bi].ops, (first.start, first.end), (last.start, last.end))
    return out


def m_max_imax(blocks, rng, _):
    hits = [(bi, i) for bi, b in enumerate(blocks) for i, op in enumerate(b.ops) if op in ("max", "imax")]
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, i = hit
    out[bi].ops[i] = "max" if out[bi].ops[i] == "imax" else "imax"
    return out


def m_imax_arg_swap(blocks, rng, _):
    hits = []
    for bi, b in enumerate(blocks):
        nodes, kids, _, _ = analyze(b)
        for i, op in enumerate(b.ops):
            if op == "imax":
                hits.append((bi, kids[i][0], kids[i][1]))
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, lhs, rhs = hit
    out[bi].ops = swap_ranges(out[bi].ops, (lhs.start, lhs.end), (rhs.start, rhs.end))
    return out


def m_param_ordinal(blocks, rng, _):
    hits = [(bi, i, int(op.split()[1])) for bi, b in enumerate(blocks) if b.arity >= 2
            for i, op in enumerate(b.ops) if op.startswith("param ")]
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, i, n = hit
    arity = out[bi].arity
    m = rng.randrange(arity - 1)
    m = m + 1 if m >= n else m
    out[bi].ops[i] = f"param {m}"
    return out


def m_lam_pi(blocks, rng, _):
    hits = [(bi, i) for bi, b in enumerate(blocks) for i, op in enumerate(b.ops) if op in ("lam", "pi")]
    hit = rng_choice(rng, hits)
    if hit is None:
        return None
    out = [b.copy() for b in blocks]
    bi, i = hit
    out[bi].ops[i] = "pi" if out[bi].ops[i] == "lam" else "lam"
    return out


def m_thm_def(blocks, rng, _):
    bi = rng.randrange(len(blocks))
    out = [b.copy() for b in blocks]
    out[bi].kind = "def" if out[bi].kind == "theorem" else "theorem"
    return out


def m_type_value_swap(blocks, rng, _):
    bi = rng.randrange(len(blocks))
    nodes, kids, final, _ = analyze(blocks[bi])
    if len(final) != 2:
        return None
    ty, val = final
    if ty.start != 0 or ty.kind != "term" or val.kind != "term":
        return None
    out = [b.copy() for b in blocks]
    out[bi].ops = out[bi].ops[val.start:val.end + 1] + out[bi].ops[ty.start:ty.end + 1]
    return out


def used_names(blocks, start):
    refs = set()
    for b in blocks[start:]:
        for op in b.ops:
            if op.startswith("const "):
                refs.add(op.split(" ")[1])
    return refs


def m_drop_block(blocks, rng, _):
    """Drop a non-root block, preferring one a later block still names."""
    if len(blocks) < 2:
        return None
    used = [i for i in range(len(blocks) - 1) if blocks[i].name in used_names(blocks, i + 1)]
    pick = used if used and rng.random() < 0.8 else list(range(len(blocks) - 1))
    i = rng_choice(rng, pick)
    return [b.copy() for j, b in enumerate(blocks) if j != i]


def m_move_block(blocks, rng, _):
    """Move a block after the first block that names it, breaking dependency-first order."""
    if len(blocks) < 2:
        return None
    candidates = []
    for i in range(len(blocks) - 1):
        for u in range(i + 1, len(blocks)):
            if blocks[i].name in used_names([blocks[u]], 0):
                candidates.append((i, u))
                break
    hit = rng_choice(rng, candidates)
    if hit is None:
        return None
    i, u = hit
    moved = blocks[i].copy()
    rest = [b.copy() for j, b in enumerate(blocks) if j != i]
    rest.insert(u, moved)  # u indexes the original list; after removing i < u it is the user's slot
    return rest


def m_root_swap(blocks, rng, corpus):
    """Replace the root block by another bundle's root when that root only names builtins and
    blocks this bundle defines (with the same level counts)."""
    if len(corpus) < 2:
        return None
    mine = {b.name: b.arity for b in blocks[:-1]}
    names_all = {b.name for b in blocks}
    order = list(corpus)
    rng.shuffle(order)
    for other in order:
        root = corpus[other][-1]
        if root.name in names_all or root.name in BUILTIN_ARITY:
            continue
        ok = True
        for name, ks in const_refs([root]).items():
            arity = mine.get(name, BUILTIN_ARITY.get(name))
            if arity is None or ks != {arity}:
                ok = False
                break
        if ok:
            return [b.copy() for b in blocks[:-1]] + [root.copy()]
    return None


MUTATIONS = {
    "var-bump": m_var_bump, "var-dec": m_var_dec, "swap-subtree": m_swap_subtree,
    "const-swap": m_const_swap, "level-zero-succ": m_level_zero_succ, "level-swap": m_level_swap,
    "max-imax": m_max_imax, "imax-arg-swap": m_imax_arg_swap, "param-ordinal": m_param_ordinal,
    "lam-pi": m_lam_pi, "thm-def": m_thm_def, "type-value-swap": m_type_value_swap,
    "drop-block": m_drop_block, "move-block": m_move_block, "root-swap": m_root_swap,
}


def make_mutants(name, blocks, corpus, seed, count, seen):
    """Deterministic per bundle: cycle through a shuffled kind list, skipping kinds that do not apply
    and texts already produced (`seen` holds the digests of every bundle so far, parents included)."""
    rng = random.Random(f"{seed}/{name}")
    order = list(KINDS)
    rng.shuffle(order)
    parent = hashlib.sha1(render(blocks).encode()).hexdigest()
    made, noop, attempts = [], 0, 0
    while len(made) < count and attempts < count * len(KINDS) * 4:
        kind = order[attempts % len(order)]
        attempts += 1
        try:
            out = MUTATIONS[kind](blocks, rng, corpus)
        except (ValueError, IndexError):
            out = None
        if out is None:
            continue
        digest = hashlib.sha1(render(out).encode()).hexdigest()
        if digest == parent or digest in seen:
            noop += 1
            continue
        seen.add(digest)
        made.append((kind, render(out)))
    return made, noop


# --------------------------------------------------------------------------- checkers

def run_loeb(loeb, path, timeout):
    try:
        p = subprocess.run([loeb, "import", str(path)], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"status": "crash", "reason": f"timeout after {timeout}s"}
    if p.returncode == 0 and p.stdout.startswith("checked:"):
        return {"status": "accepted"}
    m = re.search(r"Error\.(\w+)", p.stderr)
    if p.returncode == 1 and m:
        return {"status": "rejected", "error": m.group(1)}
    return {"status": "crash", "reason": f"exit {p.returncode}: {p.stderr.strip()[:200]!r}"}


def lean_cmd(toolchain, replay):
    return ["elan", "run", toolchain, "lean", "--run", str(replay)]


class HarnessError(RuntimeError):
    """Replay.lean itself failed to run (a compile error, a missing toolchain): never a verdict."""


def run_lean_chunk(cmd, paths, tmp, timeout):
    """One Lean process for a manifest chunk: {path: result}, or None when it timed out.
    Raises HarnessError when the harness did not run at all."""
    manifest = tmp / f"manifest-{os.getpid()}-{time.monotonic_ns()}.txt"
    manifest.write_text("\n".join(str(p) for p in paths) + "\n")
    env = {**os.environ, "LOEB_MANIFEST": str(manifest)}
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        manifest.unlink(missing_ok=True)
        return None
    manifest.unlink(missing_ok=True)
    results = {}
    for line in p.stdout.splitlines():
        if line.startswith("{"):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            results[r.get("path")] = r
    if p.returncode != 0 and not results and re.search(r"error(\(lean\.\w+\))?:", p.stdout + p.stderr):
        raise HarnessError(f"Replay.lean did not compile or run:\n{(p.stdout + p.stderr).strip()[-2000:]}")
    return results


def run_lean(cmd, paths, tmp, timeout, procs):
    """Replay paths in parallel Lean processes. Paths a process did not report (it crashed or timed
    out, on that file or on a neighbour) run again in smaller chunks, down to single files; a
    single file that still has no verdict is an infrastructure error for that file only. Raises
    HarnessError if the harness does not run."""
    results, infra = {}, []
    chunks = [paths[i:i + 250] for i in range(0, len(paths), 250)]

    def work(chunk):
        return run_lean_chunk(cmd, chunk, tmp, timeout)

    with cf.ThreadPoolExecutor(procs) as ex:
        futures = {ex.submit(work, c): c for c in chunks}
        while futures:
            done, _ = cf.wait(list(futures), return_when=cf.FIRST_COMPLETED)
            for f in done:
                chunk = futures.pop(f)
                r = f.result()  # propagates HarnessError
                if r:
                    results.update(r)
                # A process that crashed or timed out reports part of its chunk, or nothing.
                missing = [p for p in chunk if str(p) not in results]
                if not missing:
                    continue
                if len(chunk) == 1:
                    infra.append({"path": str(missing[0]),
                                  "reason": f"Lean harness failed or timed out after {timeout}s"})
                    continue
                half = (len(missing) + 1) // 2
                for part in (missing[:half], missing[half:]):
                    if part:
                        futures[ex.submit(work, part)] = part
    return results, infra


# --------------------------------------------------------------------------- self-test

def _b(kind, name, arity, *ops):
    """A one-block bundle from its opcodes."""
    return render([Block(kind, name, arity, ops)])


SELFTEST = [
    ("theorem True by True.intro", _b("theorem", "T", 0, "const True 0", "const True.intro 0"), "accepted"),
    ("def with a Prop type is fine", _b("def", "D", 0, "const True 0", "const True.intro 0"), "accepted"),
    ("theorem whose type is a Type", _b("theorem", "T", 0, "zero", "succ", "sort", "zero", "succ", "sort"), "rejected"),
    ("theorem whose type is Prop itself", _b("theorem", "T", 0, "zero", "sort", "zero", "sort"), "rejected"),
    ("Type : Type", _b("def", "D", 0, "zero", "succ", "sort", "zero", "succ", "sort"), "rejected"),
    ("unbound variable in the type", _b("theorem", "T", 0, "zero", "sort", "var 0"), "rejected"),
    ("app pops arg then fun: (fun x : Prop => x) True : Prop",
     _b("def", "D", 0, "zero", "sort", "zero", "sort", "var 0", "lam", "const True 0", "app"), "accepted"),
    ("lam/pi push domain then body: fun (x : Prop) => True.intro : Prop -> True",
     _b("theorem", "T", 0, "zero", "sort", "const True 0", "pi", "zero", "sort", "const True.intro 0", "lam"), "accepted"),
    ("let pushes type, value, body; zeta reduction: let A : Prop := True; fun x : A => x : True -> True",
     _b("def", "D", 0, "const True 0", "const True 0", "pi", "zero", "sort", "const True 0", "var 0", "var 0",
        "lam", "let"), "accepted"),
    ("imax (succ zero) zero is zero: True : Sort (imax 1 0)",
     _b("def", "D", 0, "zero", "succ", "zero", "imax", "sort", "const True 0"), "accepted"),
    ("max (succ zero) (succ zero) is succ zero: Prop : Sort (max 1 1)",
     _b("def", "D", 0, "zero", "succ", "zero", "succ", "max", "sort", "zero", "sort"), "accepted"),
    ("param ordinals: Sort u : Sort (u+1)", _b("def", "D", 1, "param 0", "succ", "sort", "param 0", "sort"), "accepted"),
    ("param ordinals: Sort u is not Sort v", _b("def", "D", 2, "param 0", "sort", "param 1", "sort"), "rejected"),
    ("var 0 is the innermost binder: False -> True by fun x => True.intro",
     _b("theorem", "T", 0, "const False 0", "const True 0", "pi", "const False 0", "const True.intro 0", "lam"), "accepted"),
    ("const with the wrong level count", _b("theorem", "T", 0, "const Eq 0"), "rejected"),
    ("const naming a later block",
     "loeb 2\ndef A 0\nconst B 0\nzero\nsort\nzero\nsort\nend\ndef B 0\nzero\nsucc\nsort\nzero\nsucc\nsort\nend\n",
     "rejected"),
    ("theorem block with an ill-typed value", _b("theorem", "T", 0, "const True 0", "const False 0"), "rejected"),
    ("And.left applied to a proof of Or",
     _b("theorem", "T", 0, "const True 0", "const False 0", "const Or 0", "app", "app", "const True 0", "const False 0",
        "const And 0", "app", "app", "pi", "const True 0", "const False 0", "const And 0", "app", "app",
        "const And.left 0", "const True 0", "const False 0", "const Or 0", "app", "const Or.inl 0", "const True 0",
        "app", "app", "lam"), "rejected"),
    # @Eq.rec.{0, 1} Prop True (fun a' h => a') True.intro True (@Eq.refl.{1} Prop True) : True
    # Lean orders Eq.rec's levels motive-first, so [0, 1] is right and [1, 0] is wrong.
    ("Eq.rec with universe levels in Lean's order (motive first)",
     _b("def", "R", 0, "const True 0", "zero", "zero", "succ", "const Eq.rec 2", "zero", "sort", "app", "const True 0",
        "app", "zero", "sort", "zero", "succ", "const Eq 1", "zero", "sort", "app", "const True 0", "app", "var 0", "app",
        "var 1", "lam", "lam", "app",
        "const True.intro 0", "app", "const True 0", "app", "zero", "succ", "const Eq.refl 1", "zero", "sort", "app",
        "const True 0", "app", "app"),
     "accepted"),
    ("Eq.rec with its two universe levels swapped",
     _b("def", "R", 0, "const True 0", "zero", "succ", "zero", "const Eq.rec 2", "zero", "sort", "app", "const True 0",
        "app", "zero", "sort", "zero", "succ", "const Eq 1", "zero", "sort", "app", "const True 0", "app", "var 0", "app",
        "var 1", "lam", "lam", "app",
        "const True.intro 0", "app", "const True 0", "app", "zero", "succ", "const Eq.refl 1", "zero", "sort", "app",
        "const True 0", "app", "app"),
     "rejected"),
]


# --------------------------------------------------------------------------- main

def classify(loeb, lean):
    """Compare a Löb result (`status`) with a Replay.lean result (`verdict`); malformed counts as rejected."""
    ls, ln = loeb["status"], lean["verdict"]
    if ls == "crash" or ln == "crash":
        return "crash"
    if ls == "accepted" and ln == "accepted":
        return "both-accept"
    if ls == "accepted":
        return "LOEB-ONLY-ACCEPT"
    if ln == "accepted":
        return "LEAN-ONLY-ACCEPT"
    return "both-reject"


def print_table(title, header, rows):
    widths = [max(len(str(x)) for x in col) for col in zip(header, *rows)] if rows else [len(h) for h in header]
    print(title)
    print("  " + "  ".join(str(h).rjust(w) for h, w in zip(header, widths)))
    for row in rows:
        print("  " + "  ".join(str(x).rjust(w) for x, w in zip(row, widths)))


CLASSES = ["both-accept", "both-reject", "LOEB-ONLY-ACCEPT", "LEAN-ONLY-ACCEPT", "crash"]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    by_levels = argv[:1] == ["levels"]
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    if by_levels:
        ap.add_argument("mode", choices=["levels"])
        ap.add_argument("--cases", type=int, default=5000, help="number of generated bundles")
    else:
        ap.add_argument("--corpus", required=True, type=Path, help="directory of *.proof bundles")
        ap.add_argument("--mutants-per-bundle", type=int, default=20)
        ap.add_argument("--limit", type=int, default=0, help="only the first N bundles (0 = all)")
    ap.add_argument("--loeb", required=True, help="Löb checker binary (`loeb import FILE`)")
    ap.add_argument("--out", required=True, type=Path, help="output directory")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--replay", type=Path, default=HERE / "Replay.lean")
    ap.add_argument("--lean-toolchain", default="leanprover/lean4:v4.35.0")
    ap.add_argument("--workers", type=int, default=min(16, os.cpu_count() or 4), help="parallel Löb processes")
    ap.add_argument("--lean-procs", type=int, default=4, help="parallel Lean processes")
    ap.add_argument("--loeb-timeout", type=float, default=60.0)
    ap.add_argument("--lean-timeout", type=float, default=300.0, help="per Lean process, in seconds")
    args = ap.parse_args(argv)

    args.out.mkdir(parents=True, exist_ok=True)
    loeb = str(Path(args.loeb).resolve())
    cmd = lean_cmd(args.lean_toolchain, args.replay)
    t_start = time.time()

    try:
        return (run_levels if by_levels else run)(args, loeb, cmd, t_start)
    except HarnessError as e:
        print(f"INFRASTRUCTURE ERROR: {e}", file=sys.stderr)
        return 3


def run_selftest(cases, args, loeb, cmd, tmp):
    """Both checkers on hand-written bundles with known verdicts."""
    st_paths = []
    for n, (_, text, _) in enumerate(cases):
        p = tmp / f"selftest-{n:02d}.proof"
        p.write_text(text)
        st_paths.append(p)
    with cf.ThreadPoolExecutor(args.workers) as ex:
        st_loeb = dict(zip(st_paths, ex.map(lambda p: run_loeb(loeb, p, args.loeb_timeout), st_paths)))
    st_lean, st_infra = run_lean(cmd, st_paths, tmp, args.lean_timeout, 1)
    selftest = []
    for (title, _, expected), p in zip(cases, st_paths):
        l, ln = st_loeb[p], st_lean.get(str(p))
        want = {"accepted": "accepted", "rejected": "rejected"}[expected]
        ok = l["status"] == want and ln is not None and (
            ln["verdict"] == "accepted" if expected == "accepted" else ln["verdict"] in ("rejected", "malformed"))
        selftest.append({"case": title, "expected": expected, "loeb": l, "lean": ln, "ok": ok})
    st_fail = [s for s in selftest if not s["ok"]]
    print(f"self-test: {len(selftest) - len(st_fail)}/{len(selftest)} cases match the expected verdict in both checkers"
          + ("" if not st_fail else "  <-- HARNESS OR KERNEL PROBLEM"))
    for s in st_fail:
        print(f"  self-test FAIL {s['case']!r}: expected {s['expected']}, loeb={s['loeb']}, lean={s['lean']}")
    return selftest, st_fail, [{"stage": "selftest", **x} for x in st_infra]


def run(args, loeb, cmd, t_start):
    classes = CLASSES
    mut_dir, tmp = args.out / "mutants", args.out / "tmp"
    mut_dir.mkdir(exist_ok=True)
    tmp.mkdir(exist_ok=True)
    print(f"Löb vs Lean {args.lean_toolchain}: differential fuzz, seed {args.seed}, {args.mutants_per_bundle} mutants/bundle")
    selftest, st_fail, st_infra = run_selftest(SELFTEST, args, loeb, cmd, tmp)

    # ---- (a) corpus
    corpus_paths = sorted(args.corpus.glob("*.proof"))
    if args.limit:
        corpus_paths = corpus_paths[:args.limit]
    corpus = {p.name: parse_bundle(p.read_text()) for p in corpus_paths}
    with cf.ThreadPoolExecutor(args.workers) as ex:
        par_loeb = dict(zip(corpus_paths, ex.map(lambda p: run_loeb(loeb, p, args.loeb_timeout), corpus_paths)))
    par_lean, par_infra = run_lean(cmd, corpus_paths, tmp, args.lean_timeout, args.lean_procs)
    parents = {}
    for p in corpus_paths:
        l, ln = par_loeb[p], par_lean.get(str(p))
        cls = "infra" if ln is None else ("malformed" if ln["verdict"] == "malformed" else classify(l, ln))
        parents[p.name] = {"path": str(p), "loeb": l, "lean": ln, "class": cls}
    pc = collections.Counter(v["class"] for v in parents.values())
    print(f"corpus: {len(parents)} bundles: " + ", ".join(f"{k} {pc.get(k, 0)}" for k in classes))
    for n, v in parents.items():
        if v["class"] != "both-accept":
            print(f"  corpus DISAGREEMENT {n}: {v}")

    # ---- (b) mutants
    seen = {hashlib.sha1(render(b).encode()).hexdigest() for b in corpus.values()}
    gen_noop, mutants = 0, []
    for name, blocks in corpus.items():
        made, noop = make_mutants(name, blocks, corpus, args.seed, args.mutants_per_bundle, seen)
        gen_noop += noop
        for j, (kind, text) in enumerate(made):
            path = mut_dir / f"{Path(name).stem}__{j:02d}_{kind}.proof"
            path.write_text(text)
            mutants.append({"parent": name, "kind": kind, "path": str(path)})
    with cf.ThreadPoolExecutor(args.workers) as ex:
        loeb_res = dict(zip([m["path"] for m in mutants],
                            ex.map(lambda m: run_loeb(loeb, m["path"], args.loeb_timeout), mutants)))
    lean_res, lean_infra = run_lean(cmd, [m["path"] for m in mutants], tmp, args.lean_timeout, args.lean_procs)
    infra = [{"stage": "corpus", **x} for x in par_infra] + st_infra + lean_infra
    for m in mutants:
        m["loeb"] = loeb_res[m["path"]]
        m["lean"] = lean_res.get(m["path"])
        if m["lean"] is None:
            m["class"] = "infra"
        else:
            m["class"] = classify(m["loeb"], m["lean"])
        m["parent_lean"] = parents[m["parent"]]["lean"]
        m["parent_loeb"] = parents[m["parent"]]["loeb"]
    counts = collections.Counter(m["class"] for m in mutants)
    by_kind = collections.defaultdict(collections.Counter)
    for m in mutants:
        by_kind[m["kind"]][m["class"]] += 1
    def cause(m):
        return (m["loeb"].get("error"), (m["lean"].get("error") or "").split("\n")[0][:70])
    lean_only = collections.Counter(cause(m) for m in mutants if m["class"] == "LEAN-ONLY-ACCEPT")
    both_reject = collections.Counter(cause(m) for m in mutants if m["class"] == "both-reject")
    loeb_only = [m for m in mutants if m["class"] == "LOEB-ONLY-ACCEPT"]
    crashes = [m for m in mutants if m["class"] == "crash"]

    total = len(mutants)
    print(f"mutants: {total} distinct texts from {len(corpus)} bundles (no-op or repeated draws skipped: {gen_noop})")
    print_table("class", ["count", "share", "class"], [[counts.get(c, 0), f"{100 * counts.get(c, 0) / max(total, 1):.1f}%", c] for c in classes] + [[len(infra), "", "infra (Lean harness failure)"]])
    print_table("by mutation kind", ["kind"] + classes + ["total"],
                [[k] + [by_kind[k].get(c, 0) for c in classes] + [sum(by_kind[k].values())] for k in KINDS])
    print("both-reject causes, top 8 (Löb error x Lean first line):")
    for (lerr, lmsg), n in both_reject.most_common(8):
        print(f"  {n:5d}  Löb {lerr}  |  Lean: {lmsg}")
    print(f"LEAN-ONLY-ACCEPT causes (Löb error x Lean first line):")
    for (lerr, lmsg), n in lean_only.most_common():
        print(f"  {n:5d}  Löb {lerr}  |  Lean: {lmsg}")
    for m in loeb_only:
        print(f"  LOEB-ONLY-ACCEPT {m['path']} [{m['kind']}] parent {m['parent']}: Lean {m['lean'].get('verdict')}: "
              f"{m['lean'].get('error', '')[:160]!r}; parent in Lean: {m['parent_lean'] and m['parent_lean'].get('verdict')}")
    for m in crashes:
        print(f"  crash {m['path']} [{m['kind']}]: loeb={m['loeb']} lean={m['lean']}")
    for x in infra:
        print(f"  infra {x}")
    print(f"elapsed {time.time() - t_start:.1f}s; report: {args.out / 'report.json'}")

    report = {
        "seed": args.seed, "mutants_per_bundle": args.mutants_per_bundle, "loeb": loeb,
        "lean_toolchain": args.lean_toolchain, "replay": str(args.replay), "corpus_dir": str(args.corpus),
        "selftest": selftest,
        "corpus": {"bundles": len(parents), "classes": dict(pc), "parents": parents,
                   "differences": {n: v for n, v in parents.items() if v["class"] != "both-accept"}},
        "mutants": {"total": total, "noop_skipped": gen_noop,
                    "classes": {c: counts.get(c, 0) for c in classes}, "infra": len(infra)},
        "by_kind": {k: {c: by_kind[k].get(c, 0) for c in classes} for k in KINDS},
        "both_reject_causes": [{"loeb_error": k[0], "lean_first_line": k[1], "count": n} for k, n in both_reject.most_common()],
        "lean_only_causes": [{"loeb_error": k[0], "lean_first_line": k[1], "count": n} for k, n in lean_only.most_common()],
        "records": [{"path": m["path"], "parent": m["parent"], "kind": m["kind"], "class": m["class"],
                     "loeb": m["loeb"], "lean": m["lean"]} for m in mutants],
        "loeb_only_accept": loeb_only, "crashes": crashes, "infra": infra,
        "lean_only_accept": [m for m in mutants if m["class"] == "LEAN-ONLY-ACCEPT"],
    }
    (args.out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    # Any difference fails the run: in the corpus, in either direction among the mutants, or a
    # bundle that one of the checkers never gave a verdict for.
    corpus_bad = [n for n, v in parents.items() if v["class"] != "both-accept"]
    unchecked = [m for m in mutants if m["class"] == "infra"]
    different = loeb_only or report["lean_only_accept"] or corpus_bad
    return 2 if (different or st_fail or crashes or infra or unchecked) else 0


def run_levels(args, loeb, cmd, t_start):
    case_dir, tmp = args.out / "levels", args.out / "tmp"
    case_dir.mkdir(exist_ok=True)
    tmp.mkdir(exist_ok=True)
    print(f"Löb vs Lean {args.lean_toolchain}: universe levels, seed {args.seed}, {args.cases} cases")
    selftest, st_fail, infra = run_selftest(levels.SELFTEST, args, loeb, cmd, tmp)

    cases = []
    for n, (family, group, text) in enumerate(levels.generate(args.seed, args.cases)):
        path = case_dir / f"{n:05d}-{family}.proof"
        path.write_text(text)
        cases.append({"path": str(path), "family": family, "group": group})
    paths = [c["path"] for c in cases]
    with cf.ThreadPoolExecutor(args.workers) as ex:
        loeb_res = list(ex.map(lambda p: run_loeb(loeb, p, args.loeb_timeout), paths))
    lean_res, lean_infra = run_lean(cmd, paths, tmp, args.lean_timeout, args.lean_procs)
    infra += lean_infra
    by_family = {family: collections.Counter() for family, _, _ in levels.FAMILIES}
    orders = collections.defaultdict(set)
    for c, res in zip(cases, loeb_res):
        c["loeb"], c["lean"] = res, lean_res.get(c["path"])
        c["class"] = "infra" if c["lean"] is None else classify(res, c["lean"])
        by_family[c["family"]][c["class"]] += 1
        if c["family"] == "order" and c["lean"]:
            orders[c["group"]].add(c["lean"]["verdict"])
    # `numbers` breaks the format on purpose; a broken bundle elsewhere is a fault of the generator.
    invalid = [c for c in cases if c["lean"] and (
        c["class"] == "both-accept" if c["family"] == "numbers" else c["lean"]["verdict"] == "malformed")]

    print_table("by family", ["family"] + CLASSES + ["infra", "total"],
                [[f, *(n[c] for c in CLASSES), n["infra"], n.total()] for f, n in by_family.items()])
    print(f"order: Lean's verdict depends on the numbering for {sum(len(v) > 1 for v in orders.values())} "
          f"of {len(orders)} pairs of levels")
    different = [c for c in cases if c["class"] in ("LOEB-ONLY-ACCEPT", "LEAN-ONLY-ACCEPT", "crash")]
    shown = collections.Counter()
    for c in different:
        key = (c["family"], c["class"])
        shown[key] += 1
        if shown[key] <= 3:
            print(f"  {c['class']} {c['path']}: loeb={c['loeb']} lean={c['lean']}")
    if len(different) > sum(min(n, 3) for n in shown.values()):
        print(f"  three for each family and class; report.json lists all {len(different)}")
    for c in invalid:
        print(f"  INVALID CASE {c['path']}: loeb={c['loeb']} lean={c['lean']}")
    for x in infra:
        print(f"  infra {x}")
    print(f"elapsed {time.time() - t_start:.1f}s; report: {args.out / 'report.json'}")
    report = {"mode": "levels", "seed": args.seed, "cases": len(cases), "loeb": loeb,
              "lean_toolchain": args.lean_toolchain, "replay": str(args.replay), "selftest": selftest,
              "by_family": by_family, "invalid": invalid, "infra": infra, "records": cases}
    (args.out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return 2 if (different or st_fail or infra or invalid or len(cases) != args.cases) else 0


if __name__ == "__main__":
    sys.exit(main())
