"""Generated well-typed terms with `let` and universe levels, for the families `let` and `unfold` of
levels.py.

A term is ("sort", level), ("var", n), ("const", name, levels), ("app", f, a), ("lam", ty, body),
("pi", ty, body) or ("let", ty, value, body). `random_type` builds a type together with the level of
its sort, as Lean's kernel computes it. Then a declaration states that level, or another form of the
type, with levels that are equal in value or slightly changed. `Unfolding` builds a term for a goal
whose types are written with the let variables in scope, so a checker must unfold them. Lean's kernel
decides the verdict.
"""
import levels
from levels import ONE, ZERO, imax, lmax, positive, random_level, succ, substitute

NAT, TRUE, PROP = ("const", "Nat", ()), ("const", "True", ()), ("sort", ZERO)
MAX_OPS = 1500


# --------------------------------------------------------------------------- Lean's mk_max, mk_imax

def offset(l):
    k = 0
    while l[0] == "succ":
        l, k = l[1], k + 1
    return l, k


def mk_max(a, b):
    (p, i), (q, j) = offset(a), offset(b)
    if p == q == ZERO:
        return a if i >= j else b
    if a == b or b == ZERO or (a[0] == "max" and b in a[1:]):
        return a
    if a == ZERO or (b[0] == "max" and a in b[1:]):
        return b
    if p == q:
        return a if i > j else b
    return lmax(a, b)


def mk_imax(a, b):
    if positive(b):
        return mk_max(a, b)
    if b == ZERO or a in (ZERO, ONE) or a == b:
        return b
    return imax(a, b)


# --------------------------------------------------------------------------- terms

def apps(f, *args):
    for a in args:
        f = ("app", f, a)
    return f


def close(binder, context, body):
    for ty, _ in reversed(context):
        body = (binder, ty, body)
    return body


def ops(t):
    if t[0] == "sort":
        return levels.sort(t[1])
    if t[0] == "var":
        return levels.var(t[1])
    if t[0] == "const":
        return levels.const(t[1], *t[2])
    return [op for part in t[1:] for op in ops(part)] + [t[0]]


def map_parts(t, f, depth):
    """Apply f to the subterms of t; the last one of a binder is one level deeper."""
    last = len(t) - 1
    binds = t[0] in ("lam", "pi", "let")
    return (t[0], *(f(part, depth + (binds and i == last)) for i, part in enumerate(t[1:], 1)))


def lift(t, n, depth=0):
    if t[0] in ("sort", "const"):
        return t
    if t[0] == "var":
        return ("var", t[1] + n) if t[1] >= depth else t
    return map_parts(t, lambda part, d: lift(part, n, d), depth)


def instantiate(t, value, depth=0):
    if t[0] in ("sort", "const"):
        return t
    if t[0] == "var":
        return lift(value, depth) if t[1] == depth else ("var", t[1] - (t[1] > depth))
    return map_parts(t, lambda part, d: instantiate(part, value, d), depth)


def map_levels(t, f):
    if t[0] == "sort":
        return ("sort", f(t[1]))
    if t[0] == "const":
        return ("const", t[1], tuple(map(f, t[2])))
    return t if t[0] == "var" else (t[0], *(map_levels(part, f) for part in t[1:]))


def contract(t, rng, chance):
    """Reduce some of the lets and redexes."""
    if t[0] in ("sort", "const", "var"):
        return t
    if t[0] == "let" and rng.random() < chance:
        return contract(instantiate(t[3], t[2]), rng, chance)
    if t[0] == "app" and t[1][0] == "lam" and rng.random() < chance:
        return contract(instantiate(t[1][2], t[2]), rng, chance)
    return (t[0], *(contract(part, rng, chance) for part in t[1:]))


# --------------------------------------------------------------------------- types with their levels

class Types:
    def __init__(self, rng, k):
        self.rng, self.k = rng, k

    def level(self, height=2):
        return random_level(self.rng, self.k, self.rng.randint(0, height))

    def near(self, l):
        """Another form of the same value, and seldom a small change."""
        l = levels.rewrite(l, self.rng, self.k, levels.same_value, self.rng.choice([0, 0, 1, 1, 2]))
        return levels.rewrite(l, self.rng, self.k, levels.small_change, 1) if self.rng.random() < 0.06 else l

    def near_levels(self, t):
        return map_levels(t, lambda l: self.near(l) if self.rng.random() < 0.3 else l)

    def random_type(self, context, height):
        """A type and the level of its sort. `context` has (type, level) for each variable, where the
        level is set when the variable is itself a type of that sort."""
        rng, x = self.rng, self.rng.random()
        variables = [(i, l) for i, (_, l) in enumerate(reversed(context)) if l is not None]
        if variables and (height == 0 or x < 0.25):
            i, l = rng.choice(variables)
            return ("var", i), l
        if height == 0 or x < 0.32:
            return rng.choice([(NAT, ONE), (TRUE, ZERO), (PROP, ONE)])
        if x < 0.38:
            l = self.level(1)
            return ("sort", l), succ(l)
        a, a_level = self.random_type(context, height - 1)
        if x < 0.62:
            b, b_level = self.random_type(context + [(a, None)], height - 1)
            return ("pi", a, b), mk_imax(a_level, b_level)
        if x < 0.88:
            # A local type whose declared sort has another form than the sort of its value.
            declared = self.near(a_level)
            b, b_level = self.random_type(context + [(("sort", declared), declared)], height - 1)
            if rng.random() < 0.75:
                return ("let", ("sort", declared), a, b), b_level
            return ("app", ("lam", ("sort", declared), b), a), b_level
        elements = [(i, lift(ty, i + 1)) for i, (ty, l) in enumerate(reversed(context)) if l is None]
        if x < 0.94 and elements:
            i, ty = rng.choice(elements)
            b, b_level = self.random_type(context + [(ty, None)], height - 1)
            return ("let", ty, ("var", i), b), b_level
        if a_level[0] == "succ":
            return apps(("const", "List", (self.near(a_level[1]),)), a), succ(a_level[1])
        return a, a_level

    def context(self, size):
        out = []
        for _ in range(size):
            if self.rng.random() < 0.7:
                l = self.level()
                out.append((("sort", l), l))
            else:
                out.append((self.random_type(out, 1)[0], None))
        return out


# --------------------------------------------------------------------------- declarations

def define(name, k, ty, value):
    return levels.block("def", name, k, ops(ty), ops(value))


def convertible(context, k, sort, a, b):
    """fun context (P : sort -> Prop) (h : P a) => h, stated with P b."""
    context = context + [(("pi", sort, PROP), None), (("app", ("var", 0), lift(a, 1)), None)]
    ty = close("pi", context, ("app", ("var", 1), lift(b, 2)))
    return define("D", k, ty, close("lam", context, ("var", 0)))


def gen_let(rng):
    k = rng.randint(1, 3)
    types = Types(rng, k)
    context = types.context(rng.randint(1, 3))
    ty, level = types.random_type(context, rng.randint(2, 4))
    sort = ("sort", types.near(level) if rng.random() < 0.8 else level)
    shape = rng.choice(["type", "argument", "convert", "element", "irrelevance", "instance", "convert_instance"])
    if shape == "type":
        blocks = [define("D", k, close("pi", context, sort), close("lam", context, ty))]
    elif shape == "argument":
        use = ("app", ("lam", close("pi", context, sort), ("const", "True.intro", ())), close("lam", context, ty))
        blocks = [define("D", k, TRUE, use)]
    elif shape == "convert":
        blocks = [convertible(context, k, sort, ty, types.near_levels(contract(ty, rng, 0.5)))]
    elif shape == "element":
        other = lift(types.near_levels(contract(ty, rng, 0.7)), 1)
        value = rng.choice([("var", 0), ("let", other, ("var", 0), ("var", 0))])
        context = context + [(ty, None)]
        blocks = [define("D", k, close("pi", context, other), close("lam", context, value))]
    elif shape == "irrelevance":
        # (x y : ty) (P : ty -> Prop) (h : P y) : P x
        context = context + [(ty, None), (lift(ty, 1), None), (("pi", lift(ty, 2), PROP), None),
                             (("app", ("var", 0), ("var", 1)), None)]
        goal = ("app", ("var", 1), ("var", 3))
        blocks = [define("D", k, close("pi", context, goal), close("lam", context, ("var", 0)))]
    else:
        j = rng.randint(1, 3)
        args = [random_level(rng, j, rng.randint(0, 2)) for _ in range(k)]
        at_args = lambda l: substitute(l, args)
        family = define("F", k, close("pi", context, ("sort", level)), close("lam", context, ty))
        context = [(map_levels(t, at_args), None) for t, _ in context]
        use = apps(("const", "F", tuple(args)), *(("var", i) for i in reversed(range(len(context)))))
        types = Types(rng, j)
        sort = ("sort", types.near(at_args(level)))
        if shape == "instance":
            use = define("D", j, close("pi", context, sort), close("lam", context, use))
        else:
            other = types.near_levels(contract(map_levels(ty, at_args), rng, 0.5))
            use = convertible(context, j, sort, use, other)
        blocks = [family, use]
    text = levels.bundle(*blocks)
    return [text] if text.count("\n") <= MAX_OPS else []


# --------------------------------------------------------------------------- lets that must unfold

class Unfolding:
    """Here `context` has (type, value) for each variable, with the value None outside of a let."""

    def __init__(self, rng, k):
        self.rng, self.types = rng, Types(rng, k)

    def normal(self, t, context):
        """The normal form of t without let variables."""
        if t[0] in ("sort", "const"):
            return t
        if t[0] == "var":
            value = context[-1 - t[1]][1]
            return t if value is None else self.normal(lift(value, t[1] + 1), context)
        if t[0] == "let":
            return self.normal(instantiate(t[3], t[2]), context)
        if t[0] == "app":
            f = self.normal(t[1], context)
            if f[0] == "lam":
                return self.normal(instantiate(f[2], t[2]), context)
            return ("app", f, self.normal(t[2], context))
        return (t[0], self.normal(t[1], context), self.normal(t[2], context + [(t[1], None)]))

    def type_of(self, i, context):
        return self.normal(lift(context[-1 - i][0], i + 1), context)

    def fold(self, t, context):
        """Write let variables for some of their values in the normal form t."""
        for i in range(len(context)):
            if context[-1 - i][1] is not None and self.rng.random() < 0.6 and self.normal(("var", i), context) == t:
                return ("var", i)
        if t[0] in ("sort", "const", "var"):
            return t
        inner = context if t[0] == "app" else context + [(t[1], None)]
        return (t[0], self.fold(t[1], context), self.fold(t[2], inner))

    def number(self, context, height):
        known = [("var", i) for i in range(len(context)) if self.type_of(i, context) == NAT]
        if known and self.rng.random() < 0.7:
            return self.rng.choice(known)
        if height == 0 or self.rng.random() < 0.4:
            return ("const", "Nat.zero", ())
        return ("app", ("const", "Nat.succ", ()), self.number(context, height - 1))

    def goal(self, context, height):
        """A type in normal form with its level."""
        rng, known = self.rng, []
        for i in range(len(context)):
            if context[-1 - i][1] is None:
                ty = self.type_of(i, context)
                if ty[0] == "sort":
                    known.append((("var", i), ty[1]))
                if ty == ("pi", NAT, PROP):
                    known += [(("app", ("var", i), self.normal(self.number(context, 1), context)), ZERO)] * 2
        x = rng.random()
        if known and x < 0.55:
            return rng.choice(known)
        if height == 0 or x < 0.7:
            return rng.choice([(NAT, ONE), (TRUE, ZERO)])
        a, a_level = self.goal(context, height - 1)
        if x < 0.8 and a_level[0] == "succ":
            return ("app", ("const", "List", (a_level[1],)), a), a_level
        b, b_level = self.goal(context + [(a, None)], height - 1)
        return self.normal(("pi", a, b), context), mk_imax(a_level, b_level)

    def bind(self, context, goal, height):
        """A let or a redex around a term of the goal, or None."""
        rng = self.rng
        ty, level = self.goal(context, 2)
        if rng.random() < 0.45:
            declared, value = ("sort", self.types.near(level)), self.fold(ty, context)
        else:
            declared, value = self.fold(ty, context), self.term(context, ty, height - 1)
        if value is None:
            return None
        redex = rng.random() < 0.15
        body = self.term(context + [(declared, None if redex else value)], lift(goal, 1), height - 1)
        if body is None:
            return None
        return ("app", ("lam", declared, body), value) if redex else ("let", declared, value, body)

    def term(self, context, goal, height):
        """A term whose type has the normal form `goal`, or None."""
        rng = self.rng
        if height > 0 and rng.random() < 0.6:
            bound = self.bind(context, goal, height)
            if bound is not None:
                return bound
        known = [(("var", i), self.type_of(i, context)) for i in range(len(context))]
        exact = [v for v, ty in known if ty == goal]
        if exact and rng.random() < 0.75:
            return rng.choice(exact)
        if goal[0] == "pi":
            domain = self.fold(goal[1], context)
            body = self.term(context + [(domain, None)], goal[2], max(height - 1, 0))
            return None if body is None else ("lam", domain, body)
        functions = [(v, ty) for v, ty in known if ty[0] == "pi" and height > 0]
        rng.shuffle(functions)
        for v, ty in functions:
            argument = self.term(context, ty[1], height - 1)
            if argument is not None and self.normal(instantiate(ty[2], argument), context) == goal:
                return ("app", v, argument)
        if exact:
            return rng.choice(exact)
        if goal == TRUE:
            return ("const", "True.intro", ())
        if goal == NAT:
            return self.number(context, 2)
        if goal[0] == "app" and goal[1][0] == "const" and goal[1][1] == "List":
            return ("app", ("const", "List.nil", goal[1][2]), self.fold(goal[2], context))
        return None


def gen_unfold(rng):
    k = rng.randint(1, 3)
    unfolding = Unfolding(rng, k)
    context = []
    for _ in range(rng.randint(1, 4)):
        x = rng.random()
        ty = (("sort", unfolding.types.level()) if x < 0.45 else ("pi", NAT, PROP) if x < 0.6
              else unfolding.goal(context, 2)[0])
        context.append((ty, None))
    if rng.random() < 0.75:  # A hypothesis proves the goal.
        ty = unfolding.goal(context, 2)[0]
        context.append((ty, None))
        goal = unfolding.normal(lift(ty, 1), context)
    else:
        goal = unfolding.goal(context, 2)[0]
    term = unfolding.term(context, goal, 5)
    if term is None:
        return []
    value = ops(close("lam", context, term))
    variables = [i for i, op in enumerate(value) if op.startswith("var ")]
    if "let" not in value or not variables:
        return []
    if rng.random() < 0.35:  # Break one index.
        i = rng.choice(variables)
        value[i] = f"var {max(0, int(value[i][4:]) + rng.choice([-1, 1]))}"
    text = levels.bundle(levels.block("def", "D", k, ops(close("pi", context, goal)), value))
    return [text] if text.count("\n") <= MAX_OPS else []
