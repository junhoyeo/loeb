#!/usr/bin/env python3
"""Run `loeb import` on files that try to crash it, to stop it from ending or to use up the memory.

    python3 bench/hostile/hostile.py [--loeb .build/loeb] [--only TEXT] [--seed 1] [--keep DIR] [--output FILE]

Each case is one NDJSON file, written to a temporary folder and removed after its run. Exit status
0 or 1 is right whatever the file says: the file is accepted, or refused with an error. A signal,
another exit status (a trap of Blood gives 101), more than 60 s or more than 2 GB is a finding, and
then this script exits with 1. The cases run one at a time.

nat.ndjson is what lean4export writes for `Nat.rec`; the cases that need a well-typed start use it.
arithmetic.ndjson.gz is the same for the functions on Nat that the kernel computes itself, for the
cases with large numbers:

    lean4export Init -- Nat.rec Nat.add Nat.sub Nat.mul Nat.pow Nat.div Nat.mod Nat.gcd Nat.beq Nat.ble \\
        Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight
"""
import argparse
import gzip
import json
import os
import random
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BYTES = 2 << 30
TOP = 2**64 - 1
CASES = {}


def case(*sizes):
    """Registers a function as one case, or as one case for each size."""
    def add(f):
        name = f.__name__.replace("_", "-")
        for size in sizes or [None]:
            CASES[name if size is None else f"{name}-{size}"] = (f, size)
        return f
    return add


class File:
    """Writes lines of the format and counts the names, levels and expressions."""

    def __init__(self, out, nat=True):
        self.out = out
        self.names, self.levels, self.exprs = 1, 1, 0
        lines = (HERE / "nat.ndjson").read_text().splitlines()
        for line in lines if nat else lines[:1]:
            self.line(json.loads(line))
        # Indices in nat.ndjson.
        self.nat, self.zero, self.succ, self.type0, self.anon = 1, 6, 11, 0, 0
        self.x = 4
        self.type0_level = 1

    def with_arithmetic(self):
        """Starts again, after the declarations of arithmetic.ndjson.gz."""
        self.out.seek(0)
        self.out.truncate()
        self.names, self.levels, self.exprs = 1, 1, 0
        self.named, dotted = {}, {0: ""}
        for line in gzip.open(HERE / "arithmetic.ndjson.gz", "rt"):
            obj = json.loads(line)
            if "in" in obj:
                part = obj.get("str") or obj["num"]
                dotted[obj["in"]] = f"{dotted[part['pre']]}.{part.get('str', part.get('i'))}".lstrip(".")
                self.named[dotted[obj["in"]]] = obj["in"]
            self.line(obj)
        self.type0 = self.sort(self.level("succ", 0))
        self.nat, self.zero = self.const(self.named["Nat"]), self.const(self.named["Nat.zero"])
        self.x = self.named["Nat"]

    def raw(self, text):
        self.out.write(text if isinstance(text, bytes) else text.encode("utf-8", "surrogatepass"))

    def line(self, obj):
        self.names += "in" in obj
        self.levels += "il" in obj
        self.exprs += "ie" in obj
        self.raw(json.dumps(obj, separators=(",", ":"), ensure_ascii=False) + "\n")

    def name(self, text, pre=0):
        i = self.names
        self.line({"in": i, "str" if isinstance(text, str) else "num":
                   {"pre": pre, "str": text} if isinstance(text, str) else {"pre": pre, "i": text}})
        return i

    def level(self, kind, value):
        i = self.levels
        self.line({"il": i, kind: value})
        return i

    def expr(self, kind, value):
        i = self.exprs
        self.line({"ie": i, kind: value})
        return i

    def app(self, f, a):
        return self.expr("app", {"fn": f, "arg": a})

    def lam(self, d, b):
        return self.expr("lam", {"name": self.x, "type": d, "body": b, "binderInfo": "default"})

    def pi(self, d, b):
        return self.expr("forallE", {"name": self.x, "type": d, "body": b, "binderInfo": "default"})

    def let(self, t, v, b):
        return self.expr("letE", {"name": self.x, "type": t, "value": v, "body": b, "nondep": False})

    def proj(self, name, i, e):
        return self.expr("proj", {"typeName": name, "idx": i, "struct": e})

    def const(self, name, us=()):
        return self.expr("const", {"name": name, "us": list(us)})

    def var(self, i):
        return self.expr("bvar", i)

    def lit(self, n):
        return self.expr("natVal", str(n))

    def sort(self, level):
        return self.expr("sort", level)

    def define(self, name, ty, value, params=()):
        n = self.name(name) if isinstance(name, str) else name
        self.line({"def": {"name": n, "levelParams": list(params), "type": ty, "value": value, "hints": "abbrev",
                           "safety": "safe", "all": [n]}})
        return n

    def theorem(self, name, ty, value):
        n = self.name(name)
        self.line({"thm": {"name": n, "levelParams": [], "type": ty, "value": value, "all": [n]}})
        return n

    def inductive(self, types, nparams=0, params=(), recs=(), **change):
        """`types` is a list of (name, type, [(constructor, type)])."""
        all_ = [t[0] for t in types]
        vals = [{"name": n, "levelParams": list(params), "type": ty, "numParams": nparams, "numIndices": 0, "all": all_,
                 "ctors": [c for c, _ in ctors], "numNested": 0, "isRec": False, "isReflexive": False, "isUnsafe": False}
                for n, ty, ctors in types]
        ctors = [{"name": c, "levelParams": list(params), "type": ty, "induct": n, "cidx": i, "numParams": nparams,
                  "numFields": 0, "isUnsafe": False} for n, _, cs in types for i, (c, ty) in enumerate(cs)]
        for v in vals:
            v.update({k: x for k, x in change.items() if k in v})
        for c in ctors:
            c.update({k: x for k, x in change.items() if k in c})
        self.line({"inductive": {"types": vals, "ctors": ctors, "recs": list(recs)}})


# Deep terms.

@case(1000, 4090, 10000, 1000000)
def deep_argument(f, n):
    t = f.zero
    for _ in range(n):
        t = f.app(f.succ, t)
    f.define("d", f.nat, t)


@case(1000, 4090, 10000, 1000000)
def deep_spine(f, n):
    t = f.succ
    for _ in range(n):
        t = f.app(t, f.zero)
    f.define("d", f.nat, t)


@case(1000, 4090, 10000, 1000000)
def deep_lambda(f, n):
    t, ty = f.zero, f.nat
    for _ in range(n):
        t, ty = f.lam(f.nat, t), f.pi(f.nat, ty)
    f.define("d", ty, t)


@case(1000, 4090, 10000, 1000000)
def deep_dependent_lambda(f, n):
    """The innermost body has the outermost variable, so every walk goes to the end."""
    t, ty = f.var(n - 1), f.nat
    for _ in range(n):
        t, ty = f.lam(f.nat, t), f.pi(f.nat, ty)
    f.define("d", ty, t)


@case(1000, 4090, 10000, 1000000)
def deep_product(f, n):
    ty = f.nat
    for _ in range(n):
        ty = f.pi(f.nat, ty)
    f.define("d", f.type0, ty)


@case(1000, 4090, 10000, 1000000)
def deep_product_domain(f, n):
    ty = f.nat
    for _ in range(n):
        ty = f.pi(ty, f.nat)
    f.define("d", f.type0, ty)


@case(1000, 4090, 10000, 1000000)
def deep_let(f, n):
    t = f.var(0)
    for _ in range(n):
        t = f.let(f.nat, f.zero, t)
    f.define("d", f.nat, t)


@case(1000, 4090, 10000, 1000000)
def deep_let_value(f, n):
    t, v = f.zero, f.var(0)
    for _ in range(n):
        t = f.let(f.nat, t, v)
    f.define("d", f.nat, t)


@case(1000, 4090, 10000, 1000000)
def deep_projection(f, n):
    t = f.zero
    for _ in range(n):
        t = f.proj(1, 0, t)
    f.define("d", f.nat, t)


@case(1000, 4090, 10000, 1000000)
def deep_mdata(f, n):
    t = f.zero
    for _ in range(n):
        t = f.expr("mdata", {"data": {}, "expr": t})
    f.define("d", f.nat, t)


@case(1000, 4090, 10000, 1000000)
def deep_redex(f, n):
    """(fun x => .. ) nested in the argument, so that whnf and inference meet it."""
    t, id_ = f.zero, f.lam(f.nat, f.var(0))
    for _ in range(n):
        t = f.app(id_, t)
    f.define("d", f.nat, t)
    f.define("e", f.nat, f.app(id_, t))


@case(1000, 4090, 10000, 1000000)
def deep_type_mismatch(f, n):
    """Two deep terms that differ at the end, for conversion."""
    a, b = f.zero, f.lit(7)
    for _ in range(n):
        a, b = f.app(f.succ, a), f.app(f.succ, b)
    eq = f.pi(f.nat, f.type0)
    # P : Nat -> Type, and a value of P a at the type P b.
    v0, v1 = f.var(0), f.var(1)
    f.define("d", f.pi(eq, f.pi(f.app(v0, a), f.app(v1, b))), f.lam(eq, f.lam(f.app(v0, a), v0)))


@case(1000, 4090, 10000, 1000000)
def deep_successor_level(f, n):
    l = 0
    for _ in range(n):
        l = f.level("succ", l)
    f.define("d", f.sort(f.level("succ", l)), f.sort(l))


@case(1000, 4090, 10000, 1000000)
def deep_max_level(f, n):
    p = f.name("p")
    l = u = f.level("param", p)
    for i in range(n):
        l = f.level("imax" if i % 2 else "max", [l, u] if i % 3 else [u, l])
    f.define("d", f.sort(f.level("succ", l)), f.sort(l), [p])


@case(1000, 4000, 9900)
def deep_sum(f, n):
    """F : (X : Type) -> (Nat -> .. -> X) -> Nat at a type that is as deep: the sum has a free variable."""
    family = f.pi(f.nat, f.type0)
    chain = f.var(n)
    for _ in range(n):
        chain = f.pi(f.nat, chain)
    fun = f.pi(f.type0, f.pi(chain, f.nat))
    # Under Q : Nat -> Type, F and y.
    arg = f.app(f.var(n + 2), f.var(n))
    for _ in range(n):
        arg = f.pi(f.nat, arg)
    value = f.app(f.var(1), arg)
    result = f.nat
    ty = f.pi(family, f.pi(fun, f.pi(f.nat, result)))
    f.define("d", ty, f.lam(family, f.lam(fun, f.lam(f.nat, value))))


@case(3, 8, 16, 1000)
def deep_lets(f, n):
    """let X1 := Nat -> .. -> X0; let X2 := Nat -> .. -> X1; ..: each step of whnf adds 1000 to the height."""
    family = f.pi(f.nat, f.type0)
    chain = f.var(1000)
    for _ in range(1000):
        chain = f.pi(f.nat, chain)
    # Under Q : Nat -> Type, y, and X0 := Q y.
    t = f.pi(f.nat, f.var(1))
    for _ in range(n):
        t = f.let(f.type0, chain, t)
    t = f.let(f.type0, f.app(f.var(1), f.var(0)), t)
    use = f.app(f.var(0), f.zero)
    f.define("d", f.pi(family, f.pi(f.nat, f.pi(t, f.nat))), f.lam(family, f.lam(f.nat, f.lam(t, use))))


@case(1000, 2000, 3000)
def deep_at_depth(f, n):
    """A deep product with a variable, below n nested applications."""
    family = f.pi(f.nat, f.type0)
    m = 4000 - n
    # Under Q : Nat -> Type and y.
    chain = f.app(f.var(m + 1), f.var(m))
    for _ in range(m):
        chain = f.pi(f.nat, chain)
    t, id_ = f.pi(f.nat, f.pi(chain, f.nat)), f.lam(f.type0, f.var(0))
    for _ in range(n):
        t = f.app(id_, t)
    f.define("d", f.pi(family, f.sort(f.type0_level)), f.lam(family, t))


@case(1000, 100000, 1000000)
def deep_name(f, n):
    x = 0
    for _ in range(n):
        x = f.name("a", x)
    f.define(x, f.nat, f.zero)


@case(1000, 10000, 100000)
def deep_name_many_times(f, n):
    x = 0
    for i in range(n):
        x = f.name("a", x)
        f.define(x, f.nat, f.zero)


# Terms that are small as a file and exponential as a tree.

@case(64, 10000, 100000)
def wide_application(f, n):
    t = f.zero
    for _ in range(n):
        t = f.app(t, t)
    f.define("d", f.nat, t)


@case(64, 1000, 4000)
def wide_product(f, n):
    ty = f.nat
    for _ in range(n):
        ty = f.pi(ty, ty)
    f.define("d", f.type0, ty)


@case(64, 1000, 3000)
def wide_open_product(f, n):
    """A variable of `n` types that are bound around it, and another one at each depth."""
    ty = f.var(n)
    for _ in range(n - 1):
        ty = f.pi(ty, ty)
    kind = f.type0
    for _ in range(n + 1):
        ty, kind = f.lam(f.type0, ty), f.pi(f.type0, kind)
    f.define("d", kind, ty)


@case(24, 64, 1000)
def wide_let(f, n):
    """let x := Prod x x, whose value doubles when it is unfolded."""
    arrow = f.pi(f.var(0), f.var(1))
    t = f.var(0)
    for _ in range(n):
        t = f.let(f.type0, arrow, t)
    f.define("d", f.type0, f.let(f.type0, f.nat, t))


@case(24, 64, 1000)
def wide_definitions(f, n):
    """d(i+1) := d(i) -> d(i)"""
    last = f.nat
    for i in range(n):
        last = f.const(f.define(f"d{i}", f.type0, f.pi(last, last)))
    other = f.nat
    for i in range(n):
        other = f.const(f.define(f"e{i}", f.type0, f.pi(other, other)))
    f.define("same", f.pi(last, other), f.lam(last, f.var(0)))


@case(24, 64, 1000)
def wide_level(f, n):
    p, q = f.name("p"), f.name("q")
    l, m = f.level("param", p), f.level("param", q)
    for i in range(n):
        l, m = f.level("max", [l, m]), f.level("imax", [m, l])
    f.define("d", f.sort(f.level("succ", l)), f.sort(m), [p, q])


@case(40, 1000)
def shared_level_twice(f, n):
    """The same shared level, built separately in two declarations and compared."""
    p = f.name("p")
    u = f.level("param", p)
    last = None
    for i in range(2):
        l = u
        for _ in range(n):
            l = f.level("max", [l, f.level("succ", l)])
        d = f.define(f"d{i}", f.sort(f.level("succ", l)), f.sort(l), [p])
        last = f.const(d, [l])
    f.define("e", f.sort(f.level("succ", l)), last, [p])


@case(30, 100, 1000)
def nested_imax(f, n):
    """imax (imax .. ) p, compared with the same level after one `max`."""
    p, q = f.name("p"), f.name("q")
    a, b = f.level("param", p), f.level("param", q)
    l = a
    for i in range(n):
        l = f.level("imax", [l, b if i % 2 else a])
    f.define("d", f.sort(f.level("succ", f.level("max", [l, l]))), f.sort(l), [p, q])


@case(30, 100, 1000)
def nested_imax_shared(f, n):
    p, q = f.name("p"), f.name("q")
    l, b = f.level("param", p), f.level("param", q)
    for _ in range(n):
        l = f.level("imax", [l, f.level("imax", [b, l])])
    f.define("d", f.sort(f.level("succ", f.level("max", [l, b]))), f.sort(l), [p, q])


@case(10, 100, 1000)
def level_by_unfolding(f, n):
    """d(i+1).{p, q} := d(i).{max p q, imax q p}: no line has a large level."""
    p, q = f.name("p"), f.name("q")
    a, b = f.level("param", p), f.level("param", q)
    x, y = f.level("max", [a, b]), f.level("imax", [b, a])
    one = f.type0
    d = f.define("d0", one, f.nat, [p, q])
    for i in range(n):
        d = f.define(f"d{i + 1}", one, f.const(d, [x, y]), [p, q])
    e = f.define("e", one, f.nat)
    f.define("same", f.pi(f.const(d, [a, b]), f.const(e)), f.lam(f.const(d, [a, b]), f.var(0)), [p, q])


# Reduction that does not end soon.

@case()
def ackermann(f, _):
    """Nested recursion on literals: more steps than any budget."""
    rec = f.const(5, [1])
    nat_nat = f.pi(f.nat, f.nat)
    outer = f.const(5, [1])
    motive1, motive2 = f.lam(f.nat, f.nat), f.lam(f.nat, nat_nat)
    v0, v1 = f.var(0), f.var(1)
    one = f.app(f.succ, f.zero)
    # step n ih m := Nat.rec (ih 1) (fun _ r => ih r) m
    ih = f.var(2)
    inner = f.lam(f.nat, f.lam(f.nat, f.app(f.var(3), v0)))
    body = f.app(f.app(f.app(f.app(rec, motive1), f.app(v1, one)), inner), v0)
    step = f.lam(f.nat, f.lam(nat_nat, f.lam(f.nat, body)))
    ack = f.app(f.app(f.app(outer, motive2), f.succ), step)
    big = f.app(f.app(f.app(ack, f.lit(4)), f.lit(4)), f.zero)
    value = f.app(f.app(ack, f.lit(4)), f.lit(4))
    p = f.pi(f.nat, f.type0)
    f.define("d", f.pi(p, f.pi(f.app(v0, value), f.app(v1, f.zero))), f.lam(p, f.lam(f.app(v0, value), v0)))


@case(100000, 10000000)
def long_recursion(f, n):
    """Nat.rec that builds a deep open term: fun x => succ (.. (succ x))."""
    rec, v0 = f.const(5, [1]), f.var(0)
    count = f.app(f.app(f.app(rec, f.lam(f.nat, f.nat)), v0), f.lam(f.nat, f.lam(f.nat, f.app(f.succ, v0))))
    t = f.app(count, f.lit(n))
    p = f.pi(f.nat, f.type0)
    v1 = f.var(1)
    v2 = f.var(2)
    count1 = f.app(f.app(f.app(rec, f.lam(f.nat, f.nat)), v1), f.lam(f.nat, f.lam(f.nat, f.app(f.succ, v0))))
    ty = f.pi(p, f.pi(f.nat, f.pi(f.app(v1, t), f.app(v2, v1))))
    f.define("d", ty, f.lam(p, f.lam(f.nat, f.lam(f.app(v1, t), v0))))


@case(1000, 100000, 1000000, 100000000)
def long_accumulation(f, n):
    """G n x := Nat -> Q (succ (.. (succ x))), made by reduction: a deep open term that no line has."""
    v0, v1 = f.var(0), f.var(1)
    family = f.pi(f.nat, f.type0)
    rec = f.const(5, [f.level("succ", 1)])
    base = f.lam(f.nat, f.pi(f.nat, f.app(f.var(3), v1)))
    step = f.lam(f.nat, f.lam(family, f.lam(f.nat, f.app(v1, f.app(f.succ, v0)))))
    g = f.app(f.app(f.app(f.app(rec, f.lam(f.nat, family)), base), step), f.lit(n))
    fun = f.pi(f.nat, f.app(g, v0))
    ty = f.pi(family, f.pi(fun, f.pi(f.nat, f.nat)))
    f.define("d", ty, f.lam(family, f.lam(fun, f.lam(f.nat, f.app(f.app(v1, v0), f.zero)))))


@case(10, 14, 17)
def large_steps(f, n):
    """Each step of a recursion replaces a variable in a term with 2^n leaves."""
    v0, v1 = f.var(0), f.var(1)
    pair = f.pi(f.nat, f.pi(f.nat, f.nat))
    row = [f.app(f.app(f.var(3), v0), f.lit(i)) for i in range(2**n)]
    while len(row) > 1:
        row = [f.app(f.app(f.var(3), a), b) for a, b in zip(row[::2], row[1::2])]
    step = f.lam(f.nat, f.lam(f.pi(f.nat, f.nat), f.lam(f.nat, f.app(v1, row[0]))))
    count = f.app(f.app(f.app(f.const(5, [1]), f.lam(f.nat, f.pi(f.nat, f.nat))), f.lam(f.nat, v0)), step)
    t = f.app(f.app(count, f.lit(10**6)), f.zero)
    p = f.pi(f.nat, f.type0)
    # Under F : Nat -> Nat -> Nat and P : Nat -> Type; `step` has F right above it.
    ty = f.pi(p, f.pi(pair, f.pi(f.app(f.var(1), t), f.app(f.var(2), f.zero))))
    f.define("d", ty, f.lam(p, f.lam(pair, f.lam(f.app(f.var(1), t), v0))))


@case()
def self_application(f, _):
    """(fun x => x x) (fun x => x x)"""
    w = f.lam(f.nat, f.app(f.var(0), f.var(0)))
    f.define("d", f.nat, f.app(w, w))


# Numbers.

@case(1000, 100000, 1000000, 10000000)
def digits(f, n):
    f.define("d", f.nat, f.lit("9" * n))


@case(100000, 1000000)
def digits_successor(f, n):
    a, b = f.app(f.succ, f.lit("9" * n)), f.lit("1" + "0" * n)
    p = f.pi(f.nat, f.type0)
    v0, v1 = f.var(0), f.var(1)
    f.define("d", f.pi(p, f.pi(f.app(v0, a), f.app(v1, b))), f.lam(p, f.lam(f.app(v0, a), v0)))


def reduce(f, op, a, b):
    """Makes the kernel compute `op a b`."""
    v0, v1 = f.var(0), f.var(1)
    t = f.app(f.app(binary(f, op), a), b)
    p = f.pi(f.nat, f.type0)
    f.define("d", f.pi(p, f.pi(f.app(v0, t), f.app(v1, f.zero))), f.lam(p, f.lam(f.app(v0, t), v0)))


def binary(f, op):
    return f.const(f.named["Nat." + op])


@case(1000, 100000, 16777216, TOP)
def power(f, n):
    f.with_arithmetic()
    reduce(f, "pow", f.lit(2), f.lit(n))


@case()
def power_of_large(f, _):
    f.with_arithmetic()
    reduce(f, "pow", f.lit("7" * 100000), f.lit(1000))


@case(2**24, 2**29, TOP)
def shift_left(f, n):
    f.with_arithmetic()
    reduce(f, "shiftLeft", f.lit(1), f.lit(n))


@case("mul", "div", "mod", "gcd", "sub")
def many_digits(f, op):
    f.with_arithmetic()
    reduce(f, op, f.lit("7" * 60000), f.lit("3" * 30000))


def structure(f):
    """S with the one constructor S.mk : Nat -> S, and the recursor that Lean makes for it."""
    a = f.name("S")
    c, r = f.name("mk", a), f.name("rec", a)
    s, u = f.const(a), 6
    v0, v1, v2 = f.var(0), f.var(1), f.var(2)
    motive = f.pi(s, f.sort(2))
    minor = f.pi(f.nat, f.app(v1, f.app(f.const(c), v0)))
    ty = f.pi(motive, f.pi(minor, f.pi(s, f.app(v2, v0))))
    rhs = f.lam(motive, f.lam(minor, f.lam(f.nat, f.app(v1, v0))))
    rec = {"name": r, "levelParams": [u], "type": ty, "all": [a], "numParams": 0, "numIndices": 0, "numMotives": 1,
           "numMinors": 1, "rules": [{"ctor": c, "nfields": 1, "rhs": rhs}], "k": False, "isUnsafe": False}
    f.inductive([(a, f.type0, [(c, f.pi(f.nat, s))])], recs=[rec], numFields=1)
    return a, c


@case(4, 8, 12, 24)
def repeated_square(f, n):
    f.with_arithmetic()
    mul, t = binary(f, "mul"), f.lit("7" * 60000)
    for _ in range(n):
        t = f.app(f.app(mul, t), t)
    reduce(f, "add", t, t)


@case("mul", "div", "mod", "gcd", "sub", "xor", "land", "lor", "shiftRight")
def bits_2_29(f, op):
    """Numbers of 2^29 bits, made by one shift."""
    f.with_arithmetic()
    shift, sub = binary(f, "shiftLeft"), binary(f, "sub") if op != "sub" else None
    a = f.app(f.app(shift, f.lit(3)), f.lit(2**29))
    b = f.app(f.app(shift, f.lit(1)), f.lit(2**28 + 1))
    if sub:
        a, b = (f.app(f.app(sub, x), f.lit(1)) for x in (a, b))
    reduce(f, op, a, b)


@case(20)
def many_large_numbers(f, n):
    """The numbers of one declaration must not stay in the memory after it."""
    f.with_arithmetic()
    shift, add = binary(f, "shiftLeft"), binary(f, "add")
    p = f.pi(f.nat, f.type0)
    v0, v1 = f.var(0), f.var(1)
    for i in range(n):
        t = f.app(f.app(shift, f.lit(1)), f.lit(2**29 + i))
        same = f.app(f.app(add, t), f.zero)
        f.define(f"d{i}", f.pi(p, f.pi(f.app(v0, t), f.app(v1, same))), f.lam(p, f.lam(f.app(v0, t), v0)))


@case(8)
def many_large_checks(f, n):
    """Checks that each need nearly the whole budget: threads must not have a budget each."""
    define = f.define
    for i in range(n):
        f.define = lambda _, *rest: define(f"d{i}", *rest)
        wide_open_product(f, 280 + 4 * i)


@case(40)
def many_checks_of_one_term(f, n):
    """Checks that fill the caches and make hardly any new term: a limit on new terms is not enough."""
    f.with_arithmetic()
    add = binary(f, "add")
    row = [f.lit(i) for i in range(64)]
    row += [f.app(f.app(add, row[i * 7919 % 64]), f.lit(100 + i)) for i in range(300000)]
    while len(row) > 1:
        row = [f.app(f.app(add, row[i]), row[i + 1]) if i + 1 < len(row) else row[i] for i in range(0, len(row), 2)]
    for i in range(n):
        f.define(f"d{i}", f.nat, row[0])


@case()
def shift_right_by_huge(f, _):
    f.with_arithmetic()
    reduce(f, "shiftRight", f.lit("7" * 1000), f.lit("9" * 1000))


# Counts and indices.

@case(TOP, TOP - 1, 2**63, 2**32, 2**32 - 1)
def variable(f, n):
    f.define("d", f.nat, f.lam(f.nat, f.var(n)))

@case(TOP, TOP - 1, 2**32, 2**32 - 1)
def variable_under_let(f, n):
    f.define("d", f.nat, f.let(f.nat, f.zero, f.app(f.succ, f.app(f.var(0), f.var(n)))))


@case(TOP, TOP - 1, 2**32, 2**32 - 1)
def variable_in_constructor(f, n):
    a, c = f.name("A"), f.name("c")
    f.inductive([(a, f.type0, [(c, f.pi(f.var(n), f.const(a)))])])


@case(TOP, 2**63, 2**32, 100)
def projection_index(f, n):
    a, c = structure(f)
    f.define("first", f.nat, f.proj(a, 0, f.app(f.const(c), f.zero)))
    f.define("d", f.nat, f.proj(a, n, f.app(f.const(c), f.zero)))


@case("numParams", "numIndices", "numNested", "numFields", "cidx")
def huge(f, field):
    a, c = f.name("A"), f.name("c")
    f.inductive([(a, f.type0, [(c, f.pi(f.nat, f.const(a)))])], **{field: TOP})


@case("numParams", "numIndices", "numMotives", "numMinors", "nfields", "hints")
def huge_recursor(f, field):
    """nat.ndjson with one count of its recursor changed."""
    lines = (HERE / "nat.ndjson").read_text().splitlines()
    block = json.loads(lines[-1])
    rec = block["inductive"]["recs"][0]
    if field == "nfields":
        rec["rules"][1]["nfields"] = TOP
    elif field != "hints":
        rec[field] = TOP
    f.out.seek(0)
    f.out.truncate()
    f.raw("\n".join(lines[:-1]) + "\n" + json.dumps(block) + "\n")
    if field == "hints":
        d = f.name("d")
        f.line({"def": {"name": d, "levelParams": [], "type": 1, "value": 6, "hints": {"regular": TOP}, "safety": "safe",
                        "all": [d]}})


@case("-1", "1.5", "1e400", "18446744073709551616", "9" * 100000, '"0"', "null", "true", "[0]", "{}")
def index_is(f, text):
    f.raw(f'{{"ie":{f.exprs},"bvar":{text}}}\n')


@case("later", "self", "far", "gap", "again")
def reference(f, kind):
    n = f.exprs
    i = {"later": n + 1, "self": n, "far": TOP}.get(kind, 0)
    at = {"gap": n + 1, "again": n - 1}.get(kind, n)
    f.line({"ie": at, "app": {"fn": i, "arg": 0}})


@case("name", "type", "value", "levelParams", "all")
def missing_reference(f, field):
    d = {"name": f.name("d"), "levelParams": [], "type": f.nat, "value": f.zero, "hints": "abbrev", "safety": "safe", "all": []}
    d[field] = [TOP] if isinstance(d[field], list) else TOP
    f.line({"def": d})


@case()
def undeclared_constant(f, _):
    f.define("d", f.nat, f.const(f.name("nowhere")))


@case()
def constant_uses_itself(f, _):
    d = f.name("d")
    f.define(d, f.nat, f.const(d))


# Inductive types.

@case()
def cyclic_all(f, _):
    a, b, c = f.name("A"), f.name("B"), f.name("c")
    f.inductive([(a, f.type0, [(c, f.const(a))])], all=[a, b, a])
    f.inductive([(b, f.type0, [])], all=[a])


@case()
def constructor_of_itself(f, _):
    a = f.name("A")
    f.inductive([(a, f.type0, [(a, f.const(a))])], ctors=[a, a, a])


@case(100, 1000, 10000)
def mutual_types(f, n):
    """The `all` of each type is wrong, or the file would grow with the square."""
    names = [f.name(f"A{i}") for i in range(n)]
    ctors = [f.name("c", a) for a in names]
    f.inductive([(a, f.type0, [(c, f.pi(f.const(names[i - 1]), f.const(a)))]) for i, (a, c) in enumerate(zip(names, ctors))], all=[])


@case(100, 1000, 10000)
def constructors(f, n):
    a = f.name("A")
    t = f.const(a)
    f.inductive([(a, f.type0, [(f.name(f"c{i}", a), t) for i in range(n)])])


@case(100, 1000, 4000, 7000, 20000, 100000)
def fields(f, n):
    a = f.name("A")
    ty = f.const(a)
    for _ in range(n):
        ty = f.pi(f.nat, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), ty)])])


@case(100, 1000, 4000, 8000, 20000)
def recursive_fields(f, n):
    a = f.name("A")
    t = ty = f.const(a)
    for _ in range(n):
        ty = f.pi(t, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), ty)])])


@case(100, 1000, 4000, 9000)
def dependent_fields(f, n):
    """x1 : Nat, x2 : P x1 .. as a function of all earlier fields."""
    a = f.name("A")
    p = f.define("P", f.pi(f.nat, f.type0), f.lam(f.nat, f.nat))
    p = f.const(p)
    ty = f.const(a)
    var = f.var(0)
    for _ in range(n):
        ty = f.pi(f.app(p, var), ty)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(f.nat, ty))])])


@case(100, 1000, 4000, 9000)
def parameters(f, n):
    a = f.name("A")
    kind, ty = f.type0, f.const(a)
    for i in range(n):
        ty = f.app(ty, f.var(n - 1 - i))
    for _ in range(n):
        kind, ty = f.pi(f.nat, kind), f.pi(f.nat, ty)
    f.inductive([(a, kind, [(f.name("c", a), ty)])], nparams=n)


@case(100, 1000, 4000, 9000)
def indices(f, n):
    a = f.name("A")
    kind, ty = f.type0, f.const(a)
    for _ in range(n):
        kind, ty = f.pi(f.nat, kind), f.app(ty, f.zero)
    f.inductive([(a, kind, [(f.name("c", a), ty)])], numIndices=n)


def box(f):
    """Box : Type -> Type with Box.mk : (a : Type) -> a -> Box a, and the recursor that Lean makes."""
    b = f.name("Box")
    c, r = f.name("mk", b), f.name("rec", b)
    t, u = f.const(b), 6
    v = [f.var(i) for i in range(5)]
    motive = f.pi(f.app(t, v[0]), f.sort(2))
    minor = f.pi(v[1], f.app(v[1], f.app(f.app(f.const(c), v[2]), v[0])))
    ty = f.pi(f.type0, f.pi(motive, f.pi(minor, f.pi(f.app(t, v[2]), f.app(v[2], v[0])))))
    rhs = f.lam(f.type0, f.lam(motive, f.lam(minor, f.lam(v[2], f.app(v[1], v[0])))))
    rec = {"name": r, "levelParams": [u], "type": ty, "all": [b], "numParams": 1, "numIndices": 0, "numMotives": 1,
           "numMinors": 1, "rules": [{"ctor": c, "nfields": 1, "rhs": rhs}], "k": False, "isUnsafe": False}
    mk = f.pi(f.type0, f.pi(v[0], f.app(t, v[1])))
    f.inductive([(b, f.pi(f.type0, f.type0), [(c, mk)])], nparams=1, recs=[rec], numFields=1)
    return t


@case(1, 10, 100, 1000, 4000)
def deep_nested(f, n):
    """A field Box (Box (.. T)): one auxiliary type for each Box."""
    t = box(f)
    a = f.name("A")
    ty = own = f.const(a)
    for _ in range(n):
        ty = f.app(t, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(ty, own))])], numNested=n)


@case(10, 100, 1000, 4000)
def many_nested(f, n):
    """Fields Box (Nat -> .. -> T), each with another number of arguments."""
    t = box(f)
    a = f.name("A")
    inner = ty = f.const(a)
    for _ in range(n):
        inner = f.pi(f.nat, inner)
        ty = f.pi(f.app(t, inner), ty)
    f.inductive([(a, f.type0, [(f.name("c", a), ty)])], numNested=n)


@case(10, 1000, 4000)
def deep_nested_parameter(f, n):
    """One field Box (Nat -> .. -> T)."""
    t = box(f)
    a = f.name("A")
    inner = ty = f.const(a)
    for _ in range(n):
        inner = f.pi(f.nat, inner)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(f.app(t, inner), ty))])], numNested=1)


@case(64, 1000, 3000)
def wide_constructor(f, n):
    """A field whose type is a wide product of the type itself, for every search of an occurrence."""
    a = f.name("A")
    t = f.const(a)
    ty = f.nat
    for _ in range(n):
        ty = f.pi(ty, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(ty, t))])])


@case(64, 1000, 3000)
def wide_recursive_constructor(f, n):
    """The same with the type itself at the end of each path."""
    a = f.name("A")
    t = f.const(a)
    ty = f.pi(f.nat, t)
    for _ in range(n):
        ty = f.pi(f.nat, f.pi(f.nat, ty)) if _ % 2 else f.pi(ty, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(ty, t))])])


@case(12, 16)
def many_occurrence_searches(f, n):
    """A field (x1 : D) -> .. -> T whose domains share a term with 2^n leaves."""
    a = f.name("A")
    t = ty = f.const(a)
    row = [f.pi(f.nat, f.app(f.lam(f.nat, f.nat), f.lit(i))) for i in range(2**n)]
    while len(row) > 1:
        row = [f.pi(a_, b_) for a_, b_ in zip(row[::2], row[1::2])]
    for i in range(4000):
        ty = f.pi(row[0] if i % 2 else f.nat, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(ty, t))])])


@case(1000, 4000, 100000)
def deep_constructor(f, n):
    """A field whose type is a deep application."""
    a = f.name("A")
    t = f.const(a)
    ty = f.nat
    id_ = f.lam(f.type0, f.var(0))
    for _ in range(n):
        ty = f.app(id_, ty)
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(ty, t))])])


@case(64, 1000)
def unfolding_field(f, n):
    """A field whose type unfolds to a product of 2^n arguments."""
    last = f.nat
    for i in range(n):
        last = f.const(f.define(f"d{i}", f.type0, f.pi(last, last)))
    a = f.name("A")
    f.inductive([(a, f.type0, [(f.name("c", a), f.pi(last, f.const(a)))])])


# Universe parameters.

@case(100, 2000, 20000)
def universe_parameters(f, n):
    ps = [f.name(f"p{i}") for i in range(n)]
    f.define("d", f.nat, f.zero, ps)


@case(100, 2000, 20000)
def universe_parameters_used(f, n):
    ps = [f.name(f"p{i}") for i in range(n)]
    us = [f.level("param", p) for p in ps]
    d = f.define("d", f.nat, f.zero, ps)
    f.define("e", f.nat, f.const(d, us), ps)


@case(100, 2000, 20000)
def universe_maximum(f, n):
    ps = [f.name(f"p{i}") for i in range(n)]
    l = 0
    for p in ps:
        l = f.level("max", [l, f.level("param", p)])
    f.define("d", f.sort(f.level("succ", l)), f.sort(l), ps)


@case(100, 2000, 20000)
def universe_parameters_called_u(f, n):
    ps = [f.name("u")] + [f.name(f"u_{i}") for i in range(1, n)]
    a = f.name("A")
    f.inductive([(a, f.type0, [])], params=ps)


@case(10000)
def one_scope_for_each_declaration(f, n):
    """The same 4,000 terms under 10,000 names of the universe parameter."""
    t = f.nat
    for i in range(4000):
        t = f.pi(f.nat, t)
    for i in range(n):
        f.define(f"d{i}", f.type0, t, [f.name(f"p{i}")])


@case()
def same_universe_parameter_twice(f, _):
    p = f.name("p")
    f.define("d", f.nat, f.zero, [p, f.name("p")])
    f.define("e", f.nat, f.zero, [p, p])


# Names.

@case()
def same_name_twice(f, _):
    f.define("d", f.nat, f.zero)
    f.define("d", f.nat, f.zero)


@case()
def empty_names(f, _):
    f.define("", f.nat, f.zero)
    f.define(f.name("", f.name("")), f.nat, f.zero)
    f.define(0, f.nat, f.zero)
    f.define(0, f.nat, f.zero)


@case()
def numeric_names(f, _):
    f.define(f.name(TOP), f.nat, f.zero)
    f.define(f.name(TOP, f.name(0)), f.nat, f.zero)


@case(100000)
def names_with_a_long_prefix(f, n):
    pre = f.name("a" * 4000)
    for i in range(n):
        f.define(f.name(i, pre), f.nat, f.zero)


@case(10000000)
def long_name(f, n):
    d = f.name("\u00ab" * n)
    f.define(d, f.nat, f.zero)
    f.define(d, f.nat, f.zero)


# Text and bytes.

@case("lone-surrogate", "invalid-utf8", "overlong", "nul", "control", "bom", "utf16")
def text(f, kind):
    head = f'{{"ie":{f.exprs},"strVal":"'.encode()
    body = {"lone-surrogate": b"\\ud800", "invalid-utf8": b"\xff\xfe", "overlong": b"\xc0\x80", "nul": b"\\u0000",
            "control": b"\x01", "bom": b"\xef\xbb\xbf", "utf16": "a".encode("utf-16")}[kind]
    f.raw(head + body + b'"}\n')
    f.exprs += 1
    f.define("d", f.nat, f.exprs - 1)


@case(1000000, 100000000)
def long_string(f, n):
    f.define("d", f.nat, f.expr("strVal", "a" * n))


@case(100000000)
def long_line_of_spaces(f, n):
    f.raw(b"{" + b" " * n + b"}\n")


@case(100000000)
def long_file_of_newlines(f, n):
    f.raw(b"\n" * n)
    f.define("d", f.nat, f.zero)


@case(1000000, 10000000)
def long_list(f, n):
    f.raw(f'{{"ie":{f.exprs},"const":{{"name":1,"us":[0' + ",0" * n + "]}}\n")


@case(100, 1000000)
def nested_json(f, n):
    f.raw(f'{{"ie":{f.exprs},"mdata":{{"data":{{"a":' + "[" * n + "]" * n + '},"expr":0}}\n')


@case(1000000)
def many_keys(f, n):
    f.raw(f'{{"ie":{f.exprs},"mdata":{{"data":{{' + ",".join(f'"k{i}":0' for i in range(n)) + '},"expr":0}}\n')


@case()
def empty_file(f, _):
    f.out.seek(0)
    f.out.truncate()


@case()
def binary_file(f, _):
    f.out.seek(0)
    f.out.truncate()
    f.raw(random.randbytes(1 << 20))


@case(20)
def truncated(f, n):
    """nat.ndjson cut at a random byte."""
    data = (HERE / "nat.ndjson").read_bytes()
    f.out.seek(0)
    f.out.truncate()
    f.raw(data[:random.randrange(len(data))])


@case(*range(60))
def damaged(f, n):
    """nat.ndjson with random changes of its numbers and bytes."""
    data = bytearray((HERE / "nat.ndjson").read_bytes())
    for _ in range(random.randint(1, 4)):
        at = random.randrange(180, len(data))
        if random.random() < 0.7:
            while not chr(data[at]).isdigit():
                at = 180 + (at - 179) % (len(data) - 180)
            data[at:at + 1] = str(random.choice([0, 1, 2, 3, 5, 9, 12, 35, TOP])).encode()
        else:
            data[at] = random.randrange(256)
    f.out.seek(0)
    f.out.truncate()
    f.raw(bytes(data))


def rss(pid):
    out = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return int(out) * 1024 if out else 0


def run(loeb, path, limit):
    """The result, the seconds of processor time and the peak memory of `loeb import path`, which gets `limit` seconds."""
    start = time.monotonic()
    err = tempfile.TemporaryFile()
    child = subprocess.Popen([loeb, "import", path], stdout=subprocess.DEVNULL, stderr=err)
    stopped = None
    while True:
        pid, status, usage = os.wait4(child.pid, os.WNOHANG)
        if pid:
            break
        if usage_seconds(child.pid) > limit or time.monotonic() - start > 10 * limit:
            stopped = "timeout"
        elif rss(child.pid) > BYTES:
            stopped = "memory"
        if stopped:
            child.kill()
            _, status, usage = os.wait4(child.pid, 0)
            break
        time.sleep(0.05)
    child.returncode = 0
    peak = usage.ru_maxrss if sys.platform == "darwin" else usage.ru_maxrss * 1024
    err.seek(0)
    text = err.read(1000).decode(errors="replace")
    if stopped:
        result = stopped
    elif os.WIFSIGNALED(status):
        result = signal.Signals(os.WTERMSIG(status)).name
    else:
        code = os.waitstatus_to_exitcode(status)
        result = {0: "accepted", 1: "refused"}.get(code, f"exit {code}")
        if peak > BYTES:
            result = "memory"
        if code == 1 and "Error." not in text:
            result = "refused without an error"
        if code == 1 and "Error." in text:
            result += " " + text.split("Error.")[1].split()[0]
        elif code != 0:
            result += " " + text.strip().splitlines()[0][:80] if text.strip() else ""
    return result, usage.ru_utime + usage.ru_stime, peak


def usage_seconds(pid):
    """Processor time so far: the machine can be busy with other things."""
    out = subprocess.run(["ps", "-o", "time=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    seconds = 0.0
    for part in out.split(":") if out else []:
        seconds = seconds * 60 + float(part)
    return seconds


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", type=Path, default=Path(".build/loeb"))
    ap.add_argument("--only", default="", help="only the cases with this text in their name")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--size", type=int, help="this size for the chosen cases instead of their own")
    ap.add_argument("--seconds", type=float, default=60, help="processor time for one case")
    ap.add_argument("--keep", type=Path, help="keep the files of findings in this folder")
    ap.add_argument("--output", type=Path, help="write the results as JSON")
    args = ap.parse_args()
    loeb = args.loeb.resolve()
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (make, size) in CASES.items():
            if args.only not in name:
                continue
            if args.size is not None:
                name, size = f"{make.__name__.replace('_', '-')}-{args.size}", args.size
                if name in results:
                    continue
            name = name if len(name) < 60 else name[:57] + "..."
            random.seed(f"{args.seed} {name}")
            path = Path(tmp) / "case.ndjson"
            with open(path, "w+b") as out:
                make(File(out), size)
            bytes_ = path.stat().st_size
            result, seconds, peak = run(loeb, path, args.seconds)
            ok = result.startswith(("accepted", "refused")) and "without" not in result
            results[name] = {"result": result, "seconds": round(seconds, 2), "peak": peak, "bytes": bytes_, "ok": ok}
            print(f"{'ok     ' if ok else 'FINDING'} {name}: {result}, {seconds:.2f} s, {peak >> 20} MB, file {bytes_ >> 10} KB", flush=True)
            if not ok and args.keep:
                args.keep.mkdir(parents=True, exist_ok=True)
                path.rename(args.keep / f"{name}.ndjson")
    bad = [name for name, r in results.items() if not r["ok"]]
    print(f"{len(results)} cases, {len(bad)} findings")
    if args.output:
        args.output.write_text(json.dumps(results, indent=1) + "\n")
    return 1 if bad or not results else 0


if __name__ == "__main__":
    sys.exit(main())
