#!/usr/bin/env python3
"""Differential test on lean4export closures: mutate every closure, give each mutant to Löb and to
the kernel of Lean 4.35.0, compare the verdicts.

    python3 bench/export/fuzz.py --corpus .build/corpus/mathlib --loeb .build/loeb --out .build/fuzz --seed 1
    python3 bench/export/fuzz.py --corpus .build/corpus/core --out .build/fuzz-core --limit 50   # oracle alone

(a) The parents: every closure of the corpus through the oracle (and Löb); all must be accepted.
(b) Mutants: deterministic seeded edits of the closures, batch by batch. Each mutant is still a
    valid file of the format (every index dense and defined before its use) and goes through both
    checkers; only the mutants whose verdicts differ, crash or hit the axiom policy stay under
    --out/mutants as reproducers (the seed reproduces every mutant), so the disk stays bounded. The classes are both-accept,
    both-reject, LOEB-ONLY-ACCEPT (Löb accepts what the kernel rejects: critical),
    LEAN-ONLY-ACCEPT (the kernel accepts, Löb rejects: incompleteness or axiom policy) and crash.
    A mutant the oracle cannot parse is a bug of the generator and fails the run.

Mutations: a `bvar` index, the two sides of an `app`, a `const` name, the levels of a `const` or
`sort` (`succ`, `max`↔`imax`, a parameter, a swap, zero), `lam`↔`forallE`, a `proj` index or type
name, a `natVal`, the hint of a `def`, `thm`↔`def`, dropping or moving a declaration, and inside
`inductive`: `numParams`, `numIndices`, a constructor type, the order of constructors (in the
types and in the `ctors` array), a recursor rule, a dropped recursor, `isUnsafe`, `k`. The oracle
rejects a file that states something false about itself (the `ctors` array in another order, an
unsafe constructor or recursor of a safe type, a missing recursor) as the loader does.

Exit status: 0 only when no verdict differs (policy cases do not count) and nothing crashed
(without --loeb: when the oracle parsed every mutant); 1 otherwise; 3 when the harness itself failed.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import copy
import hashlib
import json
import os
import random
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from benchmark import POLICY_ERRORS, TOOLCHAIN, HarnessError, classify, load_corpus, run_loeb, run_nanoda, run_oracle, sha256

HERE = Path(__file__).resolve().parent
DECLARATIONS = ("axiom", "def", "thm", "opaque", "quot", "inductive")
PRIMITIVE_KEY = {"name": "in", "level": "il", "expr": "ie"}
# Fields that hold the index of a primitive, and of which kind; `[]` is a list of indices.
REFERENCES = {"pre": "name", "param": "name", "name": "name", "levelParams": "name[]", "all": "name[]",
              "induct": "name", "typeName": "name", "ctor": "name",
              "succ": "level", "max": "level[]", "imax": "level[]", "sort": "level", "us": "level[]",
              "type": "expr", "value": "expr", "body": "expr", "fn": "expr", "arg": "expr", "struct": "expr",
              "rhs": "expr", "expr": "expr"}
HINTS = ["opaque", "abbrev", {"regular": 0}]

KINDS = [
    "bvar", "app-swap", "const-name",
    "level-succ", "max-imax", "level-param", "level-swap", "level-zero", "sort-level",
    "lam-forall", "proj-index", "proj-type", "natval", "hint", "thm-def", "drop-decl", "move-decl",
    "ind-num-params", "ind-num-indices", "ind-ctor-type", "ind-ctor-order", "ind-rec-rule", "ind-k",
    "ind-ctor-array-order", "ind-rec-drop", "ind-unsafe",
]
CLASSES = ["both-accept", "both-reject", "LOEB-ONLY-ACCEPT", "LEAN-ONLY-ACCEPT", "policy", "crash"]


def dumps(obj) -> str:
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def remap(value, maps):
    """Rewrite every primitive index of a parsed line with the new indices."""
    if isinstance(value, list):
        return [remap(v, maps) for v in value]
    if not isinstance(value, dict):
        return value
    out = {}
    for key, item in value.items():
        if key in REFERENCES:
            kind, plural = REFERENCES[key], REFERENCES[key].endswith("[]")
            out[key] = [maps[kind.rstrip("[]")][i] for i in item] if plural else maps[kind][item]
        else:
            out[key] = remap(item, maps)
    return out


class Record:
    """One line after the metadata: a primitive (`kind` name/level/expr with its index) or a
    declaration. `raw` is the text of the line the file had; a record a mutation made has none."""
    __slots__ = ("kind", "idx", "obj", "raw")

    def __init__(self, kind, idx, obj, raw=None):
        self.kind, self.idx, self.obj, self.raw = kind, idx, obj, raw

    @property
    def decl_kind(self):
        return next((k for k in DECLARATIONS if k in self.obj), None) if self.kind == "decl" else None


class Model:
    def __init__(self, meta, records, meta_raw=None, const_table=None):
        self.meta, self.records, self.meta_raw = meta, records, meta_raw
        self._const_table = const_table  # shared by copies: edits never change expression indices

    @classmethod
    def parse(cls, text: str) -> "Model":
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        meta = json.loads(lines[0])
        if "meta" not in meta:
            raise ValueError("the first line is not the metadata object")
        records = []
        for line in lines[1:]:
            obj = json.loads(line)
            if any(k in obj for k in DECLARATIONS):
                records.append(Record("decl", None, obj, line))
            else:
                kind = next((k for k, key in PRIMITIVE_KEY.items() if key in obj), None)
                if kind is None:
                    raise ValueError(f"unknown line {sorted(obj)}")
                records.append(Record(kind, obj[PRIMITIVE_KEY[kind]], obj, line))
        return cls(meta, records, lines[0])

    def copy(self) -> "Model":
        """A copy that shares the records: a mutation replaces the records it changes (see `edit`)."""
        return Model(self.meta, list(self.records), self.meta_raw, self.const_table())

    def edit(self, pos: int) -> Record:
        """A private deep copy of the record at `pos`, for a mutation to change in place."""
        r = self.records[pos]
        new = Record(r.kind, r.idx, copy.deepcopy(r.obj))
        self.records[pos] = new
        return new

    def render(self) -> str:
        """The file text. Primitives are numbered again in file order (index 0 is anonymous and
        zero, never written), so an inserted or dropped line keeps every index dense and defined
        before its use."""
        maps = {"name": {0: 0}, "level": {0: 0}, "expr": {}}
        for r in self.records:
            if r.kind != "decl":
                maps[r.kind][r.idx] = len(maps[r.kind])
        renumbered = any(k != v for m in maps.values() for k, v in m.items())
        out = [self.meta_raw or dumps(self.meta)]
        for r in self.records:
            if r.raw is not None and not renumbered:
                out.append(r.raw)  # untouched line, indices as they were
                continue
            obj = dict(r.obj)
            if r.kind != "decl":
                obj[PRIMITIVE_KEY[r.kind]] = maps[r.kind][r.idx]
            out.append(dumps(remap(obj, maps)))
        return "\n".join(out) + "\n"

    def render_check(self, text: str) -> bool:
        """Rendering without a mutation gives the same JSON lines as the original file."""
        mine, theirs = self.render().split("\n"), text.split("\n")
        if mine and mine[-1] == "":
            mine.pop()
        if theirs and theirs[-1] == "":
            theirs.pop()
        return len(mine) == len(theirs) and all(json.loads(a) == json.loads(b) for a, b in zip(mine, theirs))

    # ---- queries the mutations use

    def primitives(self, kind, *tags):
        return [r for r in self.records if r.kind == kind and (not tags or any(t in r.obj for t in tags))]

    def decls(self, *kinds):
        return [r for r in self.records if r.kind == "decl" and (not kinds or r.decl_kind in kinds)]

    def parts(self, record: Record) -> list[dict]:
        """The declaration objects of one declaration line (one, or the parts of an inductive block)."""
        body = record.obj[record.decl_kind]
        return [body] if record.decl_kind != "inductive" else body["types"] + body["ctors"] + body["recs"]

    def declared_names(self) -> list[tuple[int, int]]:
        """(name index, number of universe parameters) of every constant the file declares."""
        return [(p["name"], len(p["levelParams"])) for r in self.decls() for p in self.parts(r)]

    def universe_params(self) -> set[int]:
        return {n for r in self.decls() for p in self.parts(r) for n in p["levelParams"]}

    def const_table(self) -> dict[int, set[int]]:
        """For every expression index, the names of the constants it mentions (memoized; an
        expression only mentions earlier expressions, so one pass in file order fills it)."""
        table = getattr(self, "_const_table", None)
        if table is None:
            table = {}
            for r in self.records:
                if r.kind != "expr":
                    continue
                obj = r.obj
                names = set()
                if "const" in obj:
                    names.add(obj["const"]["name"])
                for key in ("fn", "arg", "type", "body", "value", "struct", "expr"):
                    ref = obj.get(key)
                    if isinstance(ref, int):
                        names |= table[ref]
                table[r.idx] = names
            self._const_table = table
        return table

    def const_names_used(self, record: Record) -> set[int]:
        """Names of the constants a declaration mentions through its expressions."""
        body = record.obj[record.decl_kind]
        if record.decl_kind == "inductive":
            roots = [t["type"] for t in body["types"]] + [c["type"] for c in body["ctors"]] \
                + [rc["type"] for rc in body["recs"]] + [rule["rhs"] for rc in body["recs"] for rule in rc["rules"]]
        else:
            roots = [body["type"]] + ([body["value"]] if "value" in body else [])
        table = self.const_table()
        names = set()
        for e in roots:
            names |= table[e]
        return names

    def name_positions(self) -> dict[int, int]:
        """Position in the file of every name index: a reference may only name an earlier one."""
        return {r.idx: i for i, r in enumerate(self.records) if r.kind == "name"}

    def new_index(self, kind) -> int:
        return max((r.idx for r in self.primitives(kind)), default=0) + 1

    def position(self, record: Record) -> int:
        return next(i for i, r in enumerate(self.records) if r is record)


# --------------------------------------------------------------------------- mutations
# Each takes a Model and a Random, and returns a mutated copy or None when it does not apply.

def pick(rng, items):
    return items[rng.randrange(len(items))] if items else None


def m_bvar(m, rng):
    r = pick(rng, m.primitives("expr", "bvar"))
    if r is None:
        return None
    out = m.copy()
    rec = out.edit(m.position(r))
    rec.obj["bvar"] = rec.obj["bvar"] + rng.choice([1, -1]) if rec.obj["bvar"] > 0 else rec.obj["bvar"] + 1
    return out


def m_app_swap(m, rng):
    r = pick(rng, m.primitives("expr", "app"))
    if r is None:
        return None
    out = m.copy()
    obj = out.edit(m.position(r)).obj["app"]
    obj["fn"], obj["arg"] = obj["arg"], obj["fn"]
    return out


def m_const_name(m, rng):
    """`const` under another declared name: one with the same number of universe parameters when there is."""
    r = pick(rng, m.primitives("expr", "const"))
    if r is None:
        return None
    const = r.obj["const"]
    before = m.name_positions()
    declared = [(n, k) for n, k in m.declared_names() if n != const["name"] and before[n] < m.position(r)]
    if not declared:
        return None
    same = [n for n, k in declared if k == len(const["us"])]
    name = pick(rng, same) if same and rng.random() < 0.8 else pick(rng, declared)[0]
    out = m.copy()
    out.edit(m.position(r)).obj["const"]["name"] = name
    return out


def level_uses(m):
    """(record, key path) of every level index a `sort` or `const` names."""
    uses = []
    for r in m.primitives("expr", "sort", "const"):
        if "sort" in r.obj:
            uses.append((r, ("sort",)))
        else:
            uses += [(r, ("const", "us", i)) for i in range(len(r.obj["const"]["us"]))]
    return uses


def at(obj, path):
    for key in path[:-1]:
        obj = obj[key]
    return obj, path[-1]


def m_level_succ(m, rng):
    """Wrap a level in `succ`: a new level line goes right before the expression that uses it."""
    hit = pick(rng, level_uses(m))
    if hit is None:
        return None
    out = m.copy()
    r, path = hit
    rec = out.edit(m.position(r))
    holder, key = at(rec.obj, path)
    new = Record("level", m.new_index("level"), {"il": None, "succ": holder[key]})
    new.obj["il"] = new.idx
    holder[key] = new.idx
    out.records.insert(m.position(r), new)
    return out


def m_level_zero(m, rng):
    hit = pick(rng, level_uses(m))
    if hit is None:
        return None
    out = m.copy()
    r, path = hit
    holder, key = at(out.edit(m.position(r)).obj, path)
    holder[key] = 0
    return out


def m_max_imax(m, rng):
    r = pick(rng, m.primitives("level", "max", "imax"))
    if r is None:
        return None
    out = m.copy()
    obj = out.edit(m.position(r)).obj
    obj["imax" if "max" in obj else "max"] = obj.pop("max" if "max" in obj else "imax")
    return out


def m_level_param(m, rng):
    r = pick(rng, m.primitives("level", "param"))
    if r is None:
        return None
    before = m.name_positions()
    others = sorted(n for n in m.universe_params() - {r.obj["param"]} if before[n] < m.position(r))
    if not others:
        return None
    out = m.copy()
    out.edit(m.position(r)).obj["param"] = pick(rng, others)
    return out


def m_level_swap(m, rng):
    r = pick(rng, [r for r in m.primitives("expr", "const") if len(r.obj["const"]["us"]) >= 2])
    if r is None:
        return None
    out = m.copy()
    us = out.edit(m.position(r)).obj["const"]["us"]
    i, j = rng.sample(range(len(us)), 2)
    us[i], us[j] = us[j], us[i]
    return out


def m_sort_level(m, rng):
    r = pick(rng, m.primitives("expr", "sort"))
    if r is None:
        return None
    pos = m.position(r)
    earlier = sorted({q.idx for q in m.records[:pos] if q.kind == "level"} | {0})
    earlier = [i for i in earlier if i != r.obj["sort"]]
    if not earlier:
        return None
    out = m.copy()
    out.edit(pos).obj["sort"] = pick(rng, earlier)
    return out


def m_lam_forall(m, rng):
    r = pick(rng, m.primitives("expr", "lam", "forallE"))
    if r is None:
        return None
    out = m.copy()
    obj = out.edit(m.position(r)).obj
    obj["forallE" if "lam" in obj else "lam"] = obj.pop("lam" if "lam" in obj else "forallE")
    return out


def m_proj_index(m, rng):
    r = pick(rng, m.primitives("expr", "proj"))
    if r is None:
        return None
    out = m.copy()
    proj = out.edit(m.position(r)).obj["proj"]
    proj["idx"] = proj["idx"] + rng.choice([1, -1]) if proj["idx"] > 0 else proj["idx"] + 1
    return out


def m_proj_type(m, rng):
    r = pick(rng, m.primitives("expr", "proj"))
    if r is None:
        return None
    pos = m.position(r)
    before = m.name_positions()
    types = [t["name"] for q in m.decls("inductive") for t in q.obj["inductive"]["types"]
             if m.position(q) < pos and before[t["name"]] < pos]
    types = [n for n in types if n != r.obj["proj"]["typeName"]]
    if not types:
        return None
    out = m.copy()
    out.edit(pos).obj["proj"]["typeName"] = pick(rng, types)
    return out


def m_natval(m, rng):
    r = pick(rng, m.primitives("expr", "natVal"))
    if r is None:
        return None
    out = m.copy()
    obj = out.edit(m.position(r)).obj
    value = int(obj["natVal"])
    obj["natVal"] = str(value + 1 if value == 0 else value + rng.choice([1, -1]))
    return out


def m_hint(m, rng):
    r = pick(rng, m.decls("def"))
    if r is None:
        return None
    out = m.copy()
    body = out.edit(m.position(r)).obj["def"]
    body["hints"] = pick(rng, [h for h in HINTS if h != body["hints"]])
    return out


def m_thm_def(m, rng):
    """`thm` becomes an opaque `def`; a `def` becomes a `thm`, which the kernel accepts only when
    its type is a proposition."""
    r = pick(rng, m.decls("thm", "def"))
    if r is None:
        return None
    out = m.copy()
    rec = out.edit(m.position(r))
    body = rec.obj.pop(rec.decl_kind)
    if rec.decl_kind == "thm":
        rec.obj["def"] = {**body, "hints": "opaque", "safety": "safe"}
    else:
        rec.obj["thm"] = {k: v for k, v in body.items() if k not in ("hints", "safety")}
    return out


def users_of(m):
    """For every declaration, the first later declaration that names one of its constants."""
    decls = m.decls()
    names = [{p["name"] for p in m.parts(d)} for d in decls]
    uses = [m.const_names_used(d) for d in decls]
    return decls, names, uses


def m_drop_decl(m, rng):
    """Drop a declaration, preferring one that a later declaration still names."""
    decls, names, uses = users_of(m)
    if len(decls) < 2:
        return None
    used = [d for i, d in enumerate(decls[:-1]) if any(names[i] & u for u in uses[i + 1:])]
    d = pick(rng, used) if used and rng.random() < 0.8 else pick(rng, decls[:-1])
    out = m.copy()
    del out.records[m.position(d)]
    return out


def m_move_decl(m, rng):
    """Move a declaration line after the first later declaration that names it. The primitives of
    the file stay where they are, so the file is still valid NDJSON; the user now names a constant
    that is not declared yet."""
    decls, names, uses = users_of(m)
    moves = []
    for i, d in enumerate(decls[:-1]):
        for j in range(i + 1, len(decls)):
            if names[i] & uses[j]:
                moves.append((d, decls[j]))
                break
    hit = pick(rng, moves)
    if hit is None:
        return None
    d, user = hit
    out = m.copy()
    start, user_pos = m.position(d), m.position(user)
    rec = out.records.pop(start)
    out.records.insert(user_pos, rec)  # after the pop the user sits at user_pos - 1
    return out


def m_ind_num_params(m, rng):
    r = pick(rng, m.decls("inductive"))
    if r is None:
        return None
    out = m.copy()
    types = out.edit(m.position(r)).obj["inductive"]["types"]
    n = types[0]["numParams"]
    delta = 1 if n == 0 else rng.choice([1, -1])
    for t in types:
        t["numParams"] = t["numParams"] + delta
    return out


def m_ind_num_indices(m, rng):
    r = pick(rng, m.decls("inductive"))
    if r is None:
        return None
    out = m.copy()
    types = out.edit(m.position(r)).obj["inductive"]["types"]
    n = types[0]["numIndices"]
    delta = 1 if n == 0 else rng.choice([1, -1])
    for t in types:
        t["numIndices"] = t["numIndices"] + delta
    return out


def earlier_exprs(m, pos, not_this):
    return [q.idx for q in m.records[:pos] if q.kind == "expr" and q.idx != not_this]


def m_ind_ctor_type(m, rng):
    r = pick(rng, m.decls("inductive"))
    if r is None:
        return None
    pos = m.position(r)
    ctors = r.obj["inductive"]["ctors"]
    hit = pick(rng, ctors)
    if hit is None:
        return None
    others = earlier_exprs(m, pos, hit["type"])
    if not others:
        return None
    out = m.copy()
    target = [c for c in out.edit(pos).obj["inductive"]["ctors"] if c["name"] == hit["name"]][0]
    target["type"] = pick(rng, others)
    return out


def m_ind_ctor_order(m, rng):
    r = pick(rng, [d for d in m.decls("inductive") if len(d.obj["inductive"]["types"][0]["ctors"]) >= 2])
    if r is None:
        return None
    out = m.copy()
    types = out.edit(m.position(r)).obj["inductive"]["types"]
    ctors = types[0]["ctors"]
    rotation = ctors[1:] + ctors[:1]
    for t in types:
        t["ctors"] = rotation
    return out


def m_ind_rec_rule(m, rng):
    recs = [(d, rc, rule) for d in m.decls("inductive") for rc in d.obj["inductive"]["recs"] for rule in rc["rules"]]
    hit = pick(rng, recs)
    if hit is None:
        return None
    d, rc, rule = hit
    pos = m.position(d)
    others = earlier_exprs(m, pos, rule["rhs"])
    if not others:
        return None
    out = m.copy()
    target = [r2 for rc2 in out.edit(pos).obj["inductive"]["recs"] if rc2["name"] == rc["name"]
              for r2 in rc2["rules"] if r2["ctor"] == rule["ctor"]][0]
    target["rhs"] = pick(rng, others)
    return out


def m_ind_k(m, rng):
    recs = [(d, rc) for d in m.decls("inductive") for rc in d.obj["inductive"]["recs"]]
    hit = pick(rng, recs)
    if hit is None:
        return None
    d, rc = hit
    out = m.copy()
    target = [rc2 for rc2 in out.edit(m.position(d)).obj["inductive"]["recs"] if rc2["name"] == rc["name"]][0]
    target["k"] = not target["k"]
    return out


def m_ind_ctor_array_order(m, rng):
    """The `ctors` array of the line in another order than the types name them: a false statement
    about the file itself, which the kernel does not look at."""
    r = pick(rng, [d for d in m.decls("inductive") if len(d.obj["inductive"]["ctors"]) >= 2])
    if r is None:
        return None
    out = m.copy()
    body = out.edit(m.position(r)).obj["inductive"]
    body["ctors"] = list(reversed(body["ctors"]))
    return out


def m_ind_rec_drop(m, rng):
    """A recursor missing from `recs`."""
    r = pick(rng, [d for d in m.decls("inductive") if d.obj["inductive"]["recs"]])
    if r is None:
        return None
    out = m.copy()
    body = out.edit(m.position(r)).obj["inductive"]
    del body["recs"][rng.randrange(len(body["recs"]))]
    return out


def m_ind_unsafe(m, rng):
    """`isUnsafe: true` on a constructor or a recursor of a safe type."""
    r = pick(rng, m.decls("inductive"))
    if r is None:
        return None
    body0 = r.obj["inductive"]
    parts = body0["ctors"] + body0["recs"]
    if not parts:
        return None
    hit = pick(rng, parts)
    out = m.copy()
    body = out.edit(m.position(r)).obj["inductive"]
    target = [p for p in body["ctors"] + body["recs"] if p["name"] == hit["name"]][0]
    target["isUnsafe"] = not target["isUnsafe"]
    return out


MUTATIONS = {
    "bvar": m_bvar, "app-swap": m_app_swap, "const-name": m_const_name,
    "level-succ": m_level_succ, "max-imax": m_max_imax, "level-param": m_level_param,
    "level-swap": m_level_swap, "level-zero": m_level_zero, "sort-level": m_sort_level,
    "lam-forall": m_lam_forall, "proj-index": m_proj_index, "proj-type": m_proj_type,
    "natval": m_natval, "hint": m_hint, "thm-def": m_thm_def, "drop-decl": m_drop_decl, "move-decl": m_move_decl,
    "ind-num-params": m_ind_num_params, "ind-num-indices": m_ind_num_indices, "ind-ctor-type": m_ind_ctor_type,
    "ind-ctor-order": m_ind_ctor_order, "ind-rec-rule": m_ind_rec_rule, "ind-k": m_ind_k,
    "ind-ctor-array-order": m_ind_ctor_array_order, "ind-rec-drop": m_ind_rec_drop, "ind-unsafe": m_ind_unsafe,
}


def make_mutants(name, model, seed, count, seen):
    """Deterministic per parent: cycle through a shuffled kind list, skip kinds that do not apply
    and texts already produced (`seen` holds the digests of every file so far, parents included)."""
    rng = random.Random(f"{seed}/{name}")
    order = list(KINDS)
    rng.shuffle(order)
    made, noop, attempts = [], 0, 0
    while len(made) < count and attempts < count * len(KINDS) * 4:
        kind = order[attempts % len(order)]
        attempts += 1
        try:
            out = MUTATIONS[kind](model, rng)
        except (KeyError, IndexError, ValueError):
            out = None
        if out is None:
            continue
        text = out.render()
        digest = hashlib.sha1(text.encode()).hexdigest()
        if digest in seen:
            noop += 1
            continue
        seen.add(digest)
        made.append((kind, text))
    return made, noop


# --------------------------------------------------------------------------- main

def table(title, header, rows):
    widths = [max(len(str(x)) for x in col) for col in zip(header, *rows)] if rows else [len(h) for h in header]
    print(title)
    print("  " + "  ".join(str(h).rjust(w) for h, w in zip(header, widths)))
    for row in rows:
        print("  " + "  ".join(str(x).rjust(w) for x, w in zip(row, widths)))


def parent_batches(parents, max_bytes):
    """Groups of parents whose closures together stay under max_bytes; the mutants of a batch are
    about `mutants_per_file` times that on disk."""
    batch, size = [], 0
    for p in parents:
        if batch and size + p["bytes"] > max_bytes:
            yield batch
            batch, size = [], 0
        batch.append(p)
        size += p["bytes"]
    if batch:
        yield batch


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", required=True, type=Path, help="directory of *.ndjson closures")
    parser.add_argument("--out", required=True, type=Path, help="output directory (mutants, report.json)")
    parser.add_argument("--loeb", type=Path, help="Löb CLI; without it only the oracle runs")
    parser.add_argument("--nanoda", type=Path, help="nanoda_bin, a third opinion")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--mutants-per-file", type=int, default=20)
    parser.add_argument("--limit", type=int, default=0, help="only the first N parents (0 = all)")
    parser.add_argument("--build-dir", type=Path, default=HERE.parents[1] / ".build")
    parser.add_argument("--timeout", type=float, default=60.0, help="seconds per `loeb import`")
    parser.add_argument("--oracle-timeout", type=float, default=900.0, help="seconds per Lean process")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    parser.add_argument("--lean-procs", type=int, default=4)
    parser.add_argument("--lean-chunk", type=int, default=40, help="files per Lean process")
    parser.add_argument("--batch-mb", type=float, default=20.0,
                        help="closure MB per batch of parents; about 20 x this of mutants on disk at a time")
    args = parser.parse_args(argv)
    return args


def run(args):
    mut_dir = args.out / "mutants"
    mut_dir.mkdir(parents=True, exist_ok=True)
    for stale in mut_dir.glob("*.ndjson"):
        stale.unlink()
    loeb = str(args.loeb.resolve()) if args.loeb else None
    if loeb and not (os.path.isfile(loeb) and os.access(loeb, os.X_OK)):
        raise HarnessError(f"--loeb {loeb} is not an executable file")
    nanoda = str(args.nanoda.resolve()) if args.nanoda else None
    started = time.time()
    parents = load_corpus(args.corpus, args.limit)
    if not parents:
        raise HarnessError(f"no *.ndjson files in {args.corpus}")
    def parse(parent):
        """The model of a closure; rendering it without a mutation must give the file back."""
        text = Path(parent["path"]).read_text(encoding="utf-8")
        try:
            model = Model.parse(text)
        except (ValueError, json.JSONDecodeError) as e:
            raise HarnessError(f"{parent['path']} is not a lean4export file: {e}")
        if not model.render_check(text):
            raise HarnessError(f"rendering {parent['path']} without a mutation changed it")
        return model


    # ---- (a) the parents
    parent_paths = [p["path"] for p in parents]
    oracle, parent_infra = run_oracle(parent_paths, args.build_dir, args.oracle_timeout, args.lean_procs, args.lean_chunk)
    infra = list(parent_infra)
    loeb_results = {}
    if loeb:
        with cf.ThreadPoolExecutor(args.workers) as ex:
            loeb_results = dict(zip(parent_paths, ex.map(lambda p: run_loeb(loeb, Path(p), args.timeout), parent_paths)))
    for p in parents:
        p["oracle"], p["loeb"] = oracle.get(p["path"]), loeb_results.get(p["path"])
        p["class"] = classify(p["loeb"], p["oracle"]) if loeb else ("accepted" if p["oracle"] and p["oracle"]["verdict"] == "accept" else "rejected")
    bad_parents = [p for p in parents if (p["oracle"] is None or p["oracle"]["verdict"] != "accept")
                   or (loeb and p["class"] not in ("both-accept", "policy"))]
    policy_parents = [p for p in parents if p["class"] == "policy"]
    print(f"parents: {len(parents)} closures, {len(parents) - len(bad_parents) - len(policy_parents)} accepted by both, "
          f"{len(policy_parents)} refused by Löb's axiom policy"
          + ("" if not bad_parents else f"; NOT accepted by both: {len(bad_parents)}"))
    for p in bad_parents[:10]:
        print(f"  {p['name']}: lean={p['oracle']} loeb={p['loeb']}")
    for x in parent_infra[:5]:
        print(f"  infra: {x}")

    # ---- (b) mutants, batch by batch: a batch's files go through both checkers and the mutants
    # whose verdicts agree are deleted at once, so only the reproducers stay on disk.
    seen = {hashlib.sha1(Path(p["path"]).read_bytes()).hexdigest() for p in parents}
    mutants, noop, unparseable = [], 0, []
    batches = list(parent_batches(parents, args.batch_mb * 10**6))
    with tempfile.TemporaryDirectory(prefix="loeb-fuzz-") as tmp_dir, cf.ThreadPoolExecutor(args.workers) as pool:
        for n, batch in enumerate(batches, start=1):
            made = []
            for p in batch:
                produced, skipped = make_mutants(p["name"], parse(p), args.seed, args.mutants_per_file, seen)
                noop += skipped
                for j, (kind, text) in enumerate(produced):
                    path = mut_dir / f"{p['name']}__{j:02d}_{kind}.ndjson"
                    path.write_text(text, encoding="utf-8")
                    made.append({"parent": p["name"], "kind": kind, "path": str(path)})
            if loeb:
                for m, r in zip(made, pool.map(lambda m: run_loeb(loeb, Path(m["path"]), args.timeout), made)):
                    m["loeb"] = r
            if nanoda:
                for m, r in zip(made, pool.map(lambda m: run_nanoda(nanoda, Path(m["path"]), args.timeout, tmp_dir), made)):
                    m["nanoda"] = r
            verdicts, failures = run_oracle([m["path"] for m in made], args.build_dir, args.oracle_timeout,
                                            args.lean_procs, args.lean_chunk)
            infra += failures
            kept = 0
            for m in made:
                m["oracle"] = verdicts.get(m["path"])
                if m["oracle"] is None:
                    m["class"] = "crash"
                elif m["oracle"]["verdict"] == "reject" and (m["oracle"]["reason"] or "").startswith("badformat"):
                    unparseable.append(m)
                    m["class"] = "crash"
                else:
                    m["class"] = classify(m.get("loeb"), m["oracle"]) if loeb else (
                        "accepted" if m["oracle"]["verdict"] == "accept" else "rejected")
                if m["class"] in ("both-accept", "both-reject", "accepted", "rejected"):
                    Path(m["path"]).unlink(missing_ok=True)  # the seed reproduces it
                else:
                    kept += 1
            mutants += made
            print(f"batch {n}/{len(batches)}: {len(batch)} parents, {len(made)} mutants, {kept} kept on disk, "
                  f"{time.time() - started:.0f}s", flush=True)
    print(f"mutants: {len(mutants)} distinct files from {len(parents)} parents, {args.mutants_per_file} asked per parent "
          f"({noop} repeated draws skipped), seed {args.seed}")
    counts = collections.Counter(m["class"] for m in mutants)
    by_kind = collections.defaultdict(collections.Counter)
    for m in mutants:
        by_kind[m["kind"]][m["class"]] += 1

    classes = CLASSES if loeb else ["accepted", "rejected", "crash"]
    total = len(mutants)
    print(f"Löb vs Lean {TOOLCHAIN}: differential fuzz, seed {args.seed}, {args.mutants_per_file} mutants per parent")
    table("class", ["count", "share", "class"],
          [[counts.get(c, 0), f"{100 * counts.get(c, 0) / max(total, 1):.1f}%", c] for c in classes]
          + [[len(infra), "", "infra (no verdict from the oracle)"]])
    table("by mutation kind", ["kind"] + classes + ["total"],
          [[k] + [by_kind[k].get(c, 0) for c in classes] + [sum(by_kind[k].values())] for k in KINDS])
    lean_share = sum(by_kind[k].get("both-accept", 0) + by_kind[k].get("accepted", 0) for k in KINDS)
    print(f"Lean's kernel accepts {lean_share} of {total} mutants ({100 * lean_share / max(total, 1):.1f}%)")
    if loeb:
        causes = collections.Counter((m["loeb"].get("error"), m["loeb"].get("decl"), (m["oracle"]["reason"] or "")[:90])
                                     for m in mutants if m["class"] == "both-reject")
        print("both-reject causes, top 8 (Löb error x declaration x Lean's first words):")
        for (error, decl, reason), n in causes.most_common(8):
            print(f"  {n:5d}  {error} at {decl}  |  Lean: {reason}")
    else:
        causes = collections.Counter()
        reasons = collections.Counter((m["oracle"]["reason"] or "")[:90] for m in mutants if m["class"] == "rejected")
        print("Lean's reasons for rejecting, top 8:")
        for reason, n in reasons.most_common(8):
            print(f"  {n:5d}  {reason}")
    for cls in (("LOEB-ONLY-ACCEPT", "LEAN-ONLY-ACCEPT", "policy") if loeb else ()):
        rows = [m for m in mutants if m["class"] == cls]
        print(f"{cls}: {len(rows)}" + ("  (kinds: " + ", ".join(f"{k} {n}" for k, n in collections.Counter(m['kind'] for m in rows).most_common()) + ")" if cls == "policy" else ""))
        for m in rows[:25]:
            print(f"  {Path(m['path']).name}: Löb {m['loeb'].get('error')} at {m['loeb'].get('decl')} | Lean: {(m['oracle']['reason'] or '')[:150]}")
    crashes = [m for m in mutants if m["class"] == "crash"]
    print(f"crashes: {len(crashes)}; unparseable mutants: {len(unparseable)}; oracle failures: {len(infra)}")
    for m in unparseable[:10]:
        print(f"  UNPARSEABLE {Path(m['path']).name}: {m['oracle']['reason']}")
    for m in crashes[:10]:
        print(f"  crash {Path(m['path']).name}: loeb={m.get('loeb')} lean={m['oracle']}")
    for x in infra[:5]:
        print(f"  infra {x}")
    if nanoda:
        nc = collections.Counter((m["class"], m["nanoda"]["status"]) for m in mutants)
        print("nanoda (class x nanoda status): " + ", ".join(f"{k[0]}/{k[1]} {v}" for k, v in sorted(nc.items())))

    report = {
        "schema": "loeb-export-fuzz-report-1",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seed": args.seed, "mutants_per_file": args.mutants_per_file, "corpus_dir": str(args.corpus),
        "loeb": {"path": loeb, "sha256": sha256(Path(loeb))} if loeb else None,
        "nanoda": {"path": nanoda, "sha256": sha256(Path(nanoda))} if nanoda else None,
        "parents": {"total": len(parents), "accepted_by_both": len(parents) - len(bad_parents) - len(policy_parents),
                    "policy": [p["name"] for p in policy_parents],
                    "not_accepted": [{"name": p["name"], "loeb": p.get("loeb"), "oracle": p["oracle"]} for p in bad_parents]},
        "mutants": {"total": total, "noop_skipped": noop, "classes": {c: counts.get(c, 0) for c in classes}, "infra": len(infra),
                    "unparseable": [{"path": m["path"], "kind": m["kind"], "reason": m["oracle"]["reason"]} for m in unparseable]},
        "by_kind": {k: {c: by_kind[k].get(c, 0) for c in classes} for k in KINDS},
        "both_reject_causes": [{"loeb_error": k[0], "decl": k[1], "lean_reason": k[2], "count": n} for k, n in causes.most_common(40)] if loeb else [],
        "lean_reject_reasons": [{"lean_reason": k, "count": n} for k, n in collections.Counter((m["oracle"]["reason"] or "")[:200] for m in mutants if m["class"] == "rejected").most_common(40)] if not loeb else [],
        "loeb_only_accept": [m for m in mutants if m["class"] == "LOEB-ONLY-ACCEPT"],
        "lean_only_accept": [m for m in mutants if m["class"] == "LEAN-ONLY-ACCEPT"],
        "policy": [m for m in mutants if m["class"] == "policy"],
        "policy_by_kind": dict(collections.Counter(m["kind"] for m in mutants if m["class"] == "policy")),
        "crashes": crashes,
        "infra": infra,
        "records": [{"path": m["path"], "parent": m["parent"], "kind": m["kind"], "class": m["class"],
                     "loeb": m.get("loeb"), "oracle": m["oracle"], "nanoda": m.get("nanoda")} for m in mutants],
        "elapsed_s": round(time.time() - started, 1),
    }
    (args.out / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"elapsed {time.time() - started:.1f}s; report: {args.out / 'report.json'}")
    differing = [m for m in mutants if m["class"] in ("LOEB-ONLY-ACCEPT", "LEAN-ONLY-ACCEPT")]
    ok = not (differing or crashes or unparseable or infra or bad_parents)
    return 0 if ok else 1


def main(argv=None) -> int:
    sys.stdout.reconfigure(line_buffering=True)  # progress lines reach the log file when redirected
    args = parse_args(argv)
    try:
        return run(args)
    except HarnessError as e:
        print(f"INFRASTRUCTURE ERROR: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
