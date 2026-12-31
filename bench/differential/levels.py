"""Generated proof bundles for every place where a kernel looks at a universe level.

`generate(seed, count)` yields (family, group, text). It depends on nothing but its arguments, so
a run can be repeated. The generator does not predict verdicts: it only aims at pairs of levels
that are close enough for both verdicts to occur, and Lean's kernel decides. The two exceptions
are the family `numbers`, which every checker must reject, and SELFTEST, whose verdicts were
confirmed with the kernel of Lean 4.35.0.

A level is a tuple: ("zero",), ("param", n), ("succ", l), ("max", l, r) or ("imax", l, r).
A term is the list of its postfix opcodes.
"""
import itertools
import random

MAX_DEPTH = 4
MAX_PARAMS = 4

# --------------------------------------------------------------------------- levels

ZERO = ("zero",)


def param(n):
    return ("param", n)


def succ(l):
    return ("succ", l)


def lmax(a, b):
    return ("max", a, b)


def imax(a, b):
    return ("imax", a, b)


ONE = succ(ZERO)


def kids(l):
    return () if l[0] in ("zero", "param") else l[1:]


def depth(l):
    return 1 + max(map(depth, kids(l))) if kids(l) else 0


def params_of(l):
    return {l[1]} if l[0] == "param" else set().union(*map(params_of, kids(l)))


def substitute(l, args):
    """Parameter n becomes args[n]; no node is simplified."""
    if l[0] == "param":
        return args[l[1]]
    return (l[0], *(substitute(k, args) for k in kids(l)))


def positive(l):
    """Whether l is positive for all values of its parameters."""
    if l[0] in ("max", "imax"):
        return positive(l[2]) or (l[0] == "max" and positive(l[1]))
    return l[0] == "succ"


def max_args(l):
    return max_args(l[1]) + max_args(l[2]) if l[0] == "max" else [l]


def random_level(rng, k, height):
    if height == 0 or rng.random() < 0.15:
        return param(rng.randrange(k)) if k and rng.random() < 0.8 else ZERO
    if k and height >= 3 and rng.random() < 0.15:
        # The one way to a max below a succ in a normal form: `normalize` moves a succ into a max,
        # but not into an imax that mk_imax then turns into a max.
        inner = lmax(param(rng.randrange(k)), random_level(rng, k, height - 3))
        return succ(imax(rng.choice([ZERO, ONE]), inner))
    op = rng.choices(["succ", "max", "imax"], [25, 40, 35])[0]
    if op == "succ":
        return succ(random_level(rng, k, height - 1))
    return (op, random_level(rng, k, height - 1), random_level(rng, k, height - 1))


def same_value(l, rng, k):
    """Levels that equal l for all values of the parameters, by one rule at the root."""
    out = [lmax(l, l), lmax(l, ZERO), lmax(ZERO, l), imax(ZERO, l), imax(ONE, l), imax(l, l)]
    # A max is zero, or at least each of its arguments.
    out += [imax(a, l) for a in max_args(l)] * 2
    if l == ZERO:
        out.append(imax(random_level(rng, k, 1), ZERO))
    if l[0] == "succ":
        out.append(lmax(l[1], l))
        if l[1][0] == "max":
            out += [lmax(succ(l[1][1]), succ(l[1][2]))] * 3
    if l[0] == "max":
        a, b = l[1:]
        out += [lmax(b, a)] * 3
        if positive(b):
            out += [imax(a, b)] * 3
        if a[0] == "max":
            out += [lmax(a[1], lmax(a[2], b))] * 2
        if b[0] == "max":
            out += [lmax(lmax(a, b[1]), b[2])] * 2
        if a[0] == b[0] == "succ":
            out += [succ(lmax(a[1], b[1]))] * 3
        if a[0] == b[0] == "imax" and a[1] == b[1]:
            out += [imax(a[1], lmax(a[2], b[2]))] * 3
    if l[0] == "imax":
        a, b = l[1:]
        if positive(b):
            out += [lmax(a, b)] * 3
        if b == ZERO:
            out += [ZERO] * 3
        if b[0] in ("max", "imax"):
            out += [lmax(imax(a, b[1]), imax(a, b[2])) if b[0] == "max" else lmax(imax(a, b[2]), b)] * 3
        if a[0] == "max":
            out += [lmax(imax(a[1], b), imax(a[2], b))] * 3
    return out


def small_change(l, rng, k):
    """Levels that differ from l a little; most of them have another value."""
    out = [succ(l), random_level(rng, k, 1)]
    if l[0] == "succ":
        out += [l[1]] * 2
    if l[0] in ("max", "imax"):
        out += [("imax" if l[0] == "max" else "max", l[1], l[2]), (l[0], l[2], l[1]), l[1], l[2]]
    return out


def positions(l, at=()):
    yield at
    for i, kid in enumerate(kids(l), 1):
        yield from positions(kid, (*at, i))


def edit_at(l, at, edit):
    if not at:
        return edit(l)
    return (*l[:at[0]], edit_at(l[at[0]], at[1:], edit), *l[at[0] + 1:])


def rewrite(l, rng, k, rules, steps):
    """Apply `steps` random rules at random nodes, skipping results that are too deep."""
    limit = max(MAX_DEPTH, depth(l))
    for _ in range(steps):
        at = rng.choice(list(positions(l)))
        new = edit_at(l, at, lambda node: rng.choice(rules(node, rng, k)))
        if depth(new) <= limit:
            l = new
    return l


def near(l, rng, k):
    """l rewritten to another form of the same value, and half of the time also changed."""
    l = rewrite(l, rng, k, same_value, rng.randint(0, 3))
    return rewrite(l, rng, k, small_change, 1) if rng.random() < 0.4 else l


def pair(rng, k):
    a = random_level(rng, k, rng.randint(1, MAX_DEPTH))
    b = near(a, rng, k)
    return (a, b) if rng.random() < 0.5 else (b, a)


def zero_level(rng, k, height):
    """A level that is zero for all values of its parameters."""
    if height == 0 or rng.random() < 0.1:
        return ZERO
    if rng.random() < 0.4:
        return lmax(zero_level(rng, k, height - 1), zero_level(rng, k, height - 1))
    return imax(random_level(rng, k, height - 1), zero_level(rng, k, height - 1))


# --------------------------------------------------------------------------- terms

def level_ops(l):
    return [f"param {l[1]}"] if l[0] == "param" else [op for kid in kids(l) for op in level_ops(kid)] + [l[0]]


def sort(l):
    return level_ops(l) + ["sort"]


def var(n):
    return [f"var {n}"]


def const(name, *levels):
    return [op for l in levels for op in level_ops(l)] + [f"const {name} {len(levels)}"]


def app(fun, *args):
    return fun + [op for arg in args for op in arg + ["app"]]


def bind(op, *terms):
    """Nested binders: every term but the last is a domain."""
    return [line for term in terms for line in term] + [op] * (len(terms) - 1)


def pi(*terms):
    return bind("pi", *terms)


def lam(*terms):
    return bind("lam", *terms)


def block(kind, name, arity, ty, value):
    return [f"{kind} {name} {arity}", *ty, *value, "end"]


def bundle(*blocks):
    return "\n".join(["loeb 2", *(line for b in blocks for line in b)]) + "\n"


PROP, TRUE, INTRO, NAT = sort(ZERO), const("True"), const("True.intro"), const("Nat")


# --------------------------------------------------------------------------- families
# Each function returns one bundle from the levels it is given.

def sort_sort(k, a, b):
    """def D : Sort a → True := fun (x : Sort b) => True.intro"""
    return bundle(block("def", "D", k, pi(sort(a), TRUE), lam(sort(b), INTRO)))


def sort_app(k, a, b):
    """def D : True := (fun (f : Sort a → True) => True.intro) (fun (x : Sort b) => True.intro)"""
    return bundle(block("def", "D", k, TRUE, app(lam(pi(sort(a), TRUE), INTRO), lam(sort(b), INTRO))))


def sort_let(k, a, b):
    """def D : True := let f : Sort a → True := fun (x : Sort b) => True.intro; True.intro"""
    return bundle(block("def", "D", k, TRUE, pi(sort(a), TRUE) + lam(sort(b), INTRO) + INTRO + ["let"]))


SORTS = [sort_sort, sort_sort, sort_app, sort_let]


def const_list(k, a, b):
    """def D : (A : Type a) → List.{a} A → True := fun (A : Type a) (x : List.{b} A) => True.intro"""
    return bundle(block("def", "D", k, pi(sort(succ(a)), app(const("List", a), var(0)), TRUE),
                        lam(sort(succ(a)), app(const("List", b), var(0)), INTRO)))


def const_former(k, a, b):
    """def D : Type a → Type a := List.{b}"""
    return bundle(block("def", "D", k, pi(sort(succ(a)), sort(succ(a))), const("List", b)))


def const_nil(k, a, b):
    """def D : (A : Type a) → List.{a} A := List.nil.{b}"""
    return bundle(block("def", "D", k, pi(sort(succ(a)), app(const("List", a), var(0))), const("List.nil", b)))


def const_eq(k, a, b):
    """def D : (A : Sort a) → (x : A) → Eq.{a} x x := Eq.refl.{b}"""
    return bundle(block("def", "D", k, pi(sort(a), var(0), app(const("Eq", a), var(1), var(0), var(0))),
                        const("Eq.refl", b)))


def const_false_rec(k, a, b):
    """def D : (A : Sort a) → False → A := fun (A : Sort a) (h : False) => False.rec.{b} (fun _ => A) h"""
    false = const("False")
    return bundle(block("def", "D", k, pi(sort(a), false, var(1)),
                        lam(sort(a), false, app(const("False.rec", b), lam(false, var(2)), var(0)))))


def const_nat_rec(k, a, b):
    """def D : (A : Sort a) → A → Nat → A := fun A x n => Nat.rec.{b} (fun _ => A) x (fun _ y => y) n"""
    rec = app(const("Nat.rec", b), lam(NAT, var(3)), var(1), lam(NAT, var(3), var(0)), var(0))
    return bundle(block("def", "D", k, pi(sort(a), var(0), NAT, var(2)), lam(sort(a), var(0), NAT, rec)))


def const_def(k, a, b):
    """def C.{u} : Type u := Sort u; def D : C.{a} → True := fun (x : C.{b}) => True.intro"""
    return bundle(block("def", "C", 1, sort(succ(param(0))), sort(param(0))),
                  block("def", "D", k, pi(const("C", a), TRUE), lam(const("C", b), INTRO)))


def const_theorem(k, a, b):
    """theorem C.{u} : (A : Sort u) → A → True := fun A x => True.intro
    theorem D : (A : Sort a) → A → True := C.{b}"""
    def ty(l):
        return pi(sort(l), var(0), TRUE)
    return bundle(block("theorem", "C", 1, ty(param(0)), lam(sort(param(0)), var(0), INTRO)),
                  block("theorem", "D", k, ty(a), const("C", b)))


def const_phantom(k, a, b):
    """theorem C.{u} : True := True.intro; def D : (P : True → Prop) → P C.{a} → P C.{b} := fun P h => h"""
    pred = pi(TRUE, PROP)
    return bundle(block("theorem", "C", 1, TRUE, INTRO),
                  block("def", "D", k, pi(pred, app(var(0), const("C", a)), app(var(1), const("C", b))),
                        lam(pred, app(var(0), const("C", a)), var(0))))


def const_phantom_def(k, a, b):
    """def C.{u} : Nat := Nat.zero; def D : (P : Nat → Prop) → P C.{a} → P C.{b} := fun P h => h"""
    pred = pi(NAT, PROP)
    return bundle(block("def", "C", 1, NAT, const("Nat.zero")),
                  block("def", "D", k, pi(pred, app(var(0), const("C", a)), app(var(1), const("C", b))),
                        lam(pred, app(var(0), const("C", a)), var(0))))


def const_list_rec(k, a, b):
    """def D : (A : Type a) → (P : Nat → Prop) → P 0 → P (List.rec.{1, a} (fun _ => Nat) 0
    (fun _ _ n => n) List.nil.{b}) := fun A P h => h"""
    zero, pred, lists = const("Nat.zero"), pi(NAT, PROP), app(const("List", a), var(2))
    # The scope is A, P, h; each binder of the recursor's arguments adds one to the index of A.
    step = lam(var(2), app(const("List", a), var(3)), NAT, var(0))
    rec = app(const("List.rec", ONE, a), var(2), lam(lists, NAT), zero, step, app(const("List.nil", b), var(2)))
    hyps = [sort(succ(a)), pred, app(var(0), zero)]
    return bundle(block("def", "D", k, pi(*hyps, app(var(1), rec)), lam(*hyps, var(0))))


def const_eq_rec(k, a, b):
    """The K rule: def D : (A : Sort a) → (x : A) → (e : Eq.{b} x x) → (P : Nat → Prop) → P 0 →
    P (Eq.rec.{1, a} (motive := fun _ _ => Nat) 0 e) := fun A x e P h => h"""
    zero, pred = const("Nat.zero"), pi(NAT, PROP)
    motive = lam(var(4), app(const("Eq", a), var(5), var(4), var(0)), NAT)
    rec = app(const("Eq.rec", ONE, a), var(4), var(3), motive, zero, var(3), var(2))
    hyps = [sort(a), var(0), app(const("Eq", b), var(1), var(0), var(0)), pred, app(var(0), zero)]
    return bundle(block("def", "D", k, pi(*hyps, app(var(1), rec)), lam(*hyps, var(0))))


CONSTANTS = [const_list, const_former, const_nil, const_eq, const_false_rec, const_nat_rec, const_def,
             const_theorem, const_phantom, const_phantom_def, const_list_rec, const_eq_rec]


def instantiate_type(k, n, t, args, by_hand, kind="def"):
    """C.{us} : Sort t → True := fun (x : Sort t) => True.intro; def D : Sort by_hand → True := C.{args}"""
    return bundle(block(kind, "C", n, pi(sort(t), TRUE), lam(sort(t), INTRO)),
                  block("def", "D", k, pi(sort(by_hand), TRUE), const("C", *args)))


def instantiate_theorem(k, n, t, args, by_hand):
    return instantiate_type(k, n, t, args, by_hand, "theorem")


def instantiate_value(k, n, t, args, by_hand):
    """def C.{us} : Type t := Sort t; def D : C.{args} → True := fun (x : Sort by_hand) => True.intro"""
    return bundle(block("def", "C", n, sort(succ(t)), sort(t)),
                  block("def", "D", k, pi(const("C", *args), TRUE), lam(sort(by_hand), INTRO)))


INSTANTIATE = [instantiate_type, instantiate_theorem, instantiate_value]


def instantiate_nested(k, n, t, m, inner, args, by_hand):
    """def C.{us} : Type t := Sort t; def B.{vs} : Prop := C.{inner} → True
    def D : B.{args} := fun (x : Sort by_hand) => True.intro"""
    return bundle(block("def", "C", n, sort(succ(t)), sort(t)),
                  block("def", "B", m, PROP, pi(const("C", *inner), TRUE)),
                  block("def", "D", k, const("B", *args), lam(sort(by_hand), INTRO)))


def product(k, levels, target):
    """def D : Sort a → .. → Sort z → Sort target := fun (A : Sort a) .. (Z : Sort z) => A → .. → Z"""
    sorts = [sort(l) for l in levels]
    return bundle(block("def", "D", k, pi(*sorts, sort(target)),
                        lam(*sorts, pi(*[var(len(levels) - 1)] * len(levels)))))


def prop_identity(k, l):
    """theorem D : (A : Sort l) → A → A := fun A x => x"""
    return bundle(block("theorem", "D", k, pi(sort(l), var(0), var(1)), lam(sort(l), var(0), var(0))))


def prop_beta(k, l):
    """theorem D : (fun (A : Sort l) => A) True := True.intro"""
    return bundle(block("theorem", "D", k, app(lam(sort(l), var(0)), TRUE), INTRO))


def irrelevance(k, carrier, before=()):
    """def D : (A : carrier) → (P : A → Prop) → (x y : A) → P x → P y := fun A P x y h => h"""
    hyps = [carrier, pi(var(0), PROP), var(1), var(2), app(var(2), var(1))]
    return bundle(*before, block("def", "D", k, pi(*hyps, app(var(3), var(1))), lam(*hyps, var(0))))


def prop_irrelevance(k, l):
    return irrelevance(k, sort(l))


def prop_irrelevance_def(k, l):
    """The carrier is C.{l}, where def C.{u} : Type u := Sort u."""
    return irrelevance(k, const("C", l), [block("def", "C", 1, sort(succ(param(0))), sort(param(0)))])


def prop_irrelevance_fun(k, l, domain=ONE):
    """def D : (B : Sort domain) → (A : Sort l) → (P : (B → A) → Prop) → (x y : B → A) → P x → P y"""
    def fun(n):  # B → A below n more binders
        return pi(var(n + 1), var(n + 1))
    hyps = [sort(domain), sort(l), pi(fun(0), PROP), fun(1), fun(2), app(var(2), var(1))]
    return bundle(block("def", "D", k, pi(*hyps, app(var(3), var(1))), lam(*hyps, var(0))))


PROPOSITIONS = [prop_identity, prop_beta, prop_irrelevance, prop_irrelevance_def, prop_irrelevance_fun]


# Uses that both checkers accept when `levels` has the right length.
NUMBER_USES = [
    ("List", 1, lambda c: pi(app(c, NAT), TRUE)),
    ("Eq", 1, lambda c: app(c, NAT, const("Nat.zero"), const("Nat.zero"))),
    ("Exists", 1, lambda c: app(c, NAT, lam(NAT, TRUE))),
    ("True", 0, lambda c: c),
    ("And", 0, lambda c: app(c, TRUE, TRUE)),
]


def numbers_const(k, use, levels):
    """def D : Prop := a use of a built-in constant at `levels`"""
    name, _, term = use
    return bundle(block("def", "D", k, PROP, term(const(name, *levels))))


def numbers_block(k, n, levels):
    """def C.{n parameters} : Prop := True; def D : Prop := C.{levels}"""
    return bundle(block("def", "C", n, PROP, TRUE), block("def", "D", k, PROP, const("C", *levels)))


def numbers_param(k, l):
    """def D : Prop := Sort l → True"""
    return bundle(block("def", "D", k, PROP, pi(sort(l), TRUE)))


# --------------------------------------------------------------------------- random cases
# Each function returns a list of bundles; a list of several is one group.

def gen_sort(rng):
    k = rng.randint(1, MAX_PARAMS)
    return [rng.choice(SORTS)(k, *pair(rng, k))]


def gen_const(rng):
    k = rng.randint(1, MAX_PARAMS)
    return [rng.choice(CONSTANTS)(k, *pair(rng, k))]


def polymorphic_level(rng, n):
    """A level in which a max or an imax contains a parameter."""
    while True:
        l = random_level(rng, n, rng.randint(1, 3))
        if any(op in level_ops(l) for op in ("max", "imax")) and params_of(l):
            return l


def gen_instantiate(rng):
    k, n = rng.randint(1, MAX_PARAMS), rng.randint(1, 3)
    t = polymorphic_level(rng, n)
    if rng.random() < 0.2:
        # `instantiate` keeps a subterm without parameters. This is visible below a succ, where
        # `imax (max 0 0) l` and `l` can have different normal forms.
        closed = rng.choice([lmax(ZERO, ZERO), imax(ZERO, ZERO), imax(ONE, ZERO), imax(ZERO, ONE)])
        t = succ(imax(closed, lmax(param(rng.randrange(n)), t) if rng.random() < 0.5 else t))
    args = [random_level(rng, k, rng.randint(0, 2)) for _ in range(n)]
    if rng.random() < 0.7:
        by_hand = substitute(t, args)
        by_hand = near(by_hand, rng, k) if rng.random() < 0.6 else by_hand
        return [rng.choice(INSTANTIATE)(k, n, t, args, by_hand)]
    m = rng.randint(1, 3)
    inner = [random_level(rng, m, rng.randint(0, 2)) for _ in range(n)]
    args = [random_level(rng, k, rng.randint(0, 2)) for _ in range(m)]
    by_hand = substitute(substitute(t, inner), args)
    by_hand = near(by_hand, rng, k) if rng.random() < 0.6 else by_hand
    return [instantiate_nested(k, n, t, m, inner, args, by_hand)]


def gen_product(rng):
    k = rng.randint(1, MAX_PARAMS)
    levels = [random_level(rng, k, rng.randint(0, 3)) for _ in range(rng.choice([2, 2, 3, 4]))]
    if rng.random() < 0.2:
        levels[0] = levels[-1]  # imax u u = u
    target = levels[-1]
    for l in reversed(levels[:-1]):
        target = imax(l, target)
    return [product(k, levels, near(target, rng, k) if rng.random() < 0.8 else target)]


def gen_prop(rng):
    k = rng.randint(1, MAX_PARAMS)
    l = zero_level(rng, k, rng.randint(1, MAX_DEPTH))
    if rng.random() < 0.45:
        l = rewrite(l, rng, k, small_change, rng.randint(1, 2))
    shape = rng.choice(PROPOSITIONS)
    if shape is prop_irrelevance_fun:
        return [shape(k, l, random_level(rng, k, 2))]
    return [shape(k, l)]


def gen_order(rng):
    """One pair of levels under every assignment of its parameters to the numbers 0..k-1."""
    k = rng.randint(2, MAX_PARAMS)
    if rng.random() < 0.5:
        a, b = pair(rng, k)
    else:
        # imax p (max .. p ..) has the value of the max. mk_max can drop the imax only when the
        # sorted arguments leave it next to p, so the order of the names decides.
        args = [param(n) if rng.random() < 0.6 else succ(param(n)) for n in range(k)]
        rng.shuffle(args)
        b = args[-1]
        for l in reversed(args[:-1]):
            b = lmax(l, b)
        a = imax(rng.choice(args), b)
        if depth(a) < MAX_DEPTH and rng.random() < 0.3:
            a, b = succ(a), succ(b)
        if rng.random() < 0.3:
            b = rewrite(b, rng, k, same_value, 1)
    return [sort_sort(k, *(substitute(l, [param(n) for n in order]) for l in (a, b)))
            for order in itertools.permutations(range(k))]


def gen_numbers(rng):
    k = rng.randint(0, MAX_PARAMS)
    shape = rng.randrange(3)
    if shape == 2:
        l = random_level(rng, k, rng.randint(0, 3))
        at = rng.choice([p for p in positions(l) if not kids(edit_get(l, p))])
        bad = param(rng.choice([k, k + 1, k + rng.randint(2, 40)]))
        return [numbers_param(k, edit_at(l, at, lambda _: bad))]
    use = rng.choice(NUMBER_USES)
    n = use[1] if shape == 0 else rng.randint(0, MAX_PARAMS)
    count = rng.choice([c for c in range(MAX_PARAMS + 2) if c != n])
    levels = [random_level(rng, k, rng.randint(0, 2)) for _ in range(count)]
    return [numbers_const(k, use, levels) if shape == 0 else numbers_block(k, n, levels)]


def edit_get(l, at):
    for i in at:
        l = l[i]
    return l


from typed_terms import gen_let, gen_unfold  # Here, because typed_terms uses the functions above.

# Family, generator, share of the cases in percent. `sort` takes what the others leave.
FAMILIES = [("order", gen_order, 15), ("const", gen_const, 10), ("instantiate", gen_instantiate, 15),
            ("product", gen_product, 12), ("prop", gen_prop, 10), ("numbers", gen_numbers, 3),
            ("let", gen_let, 10), ("unfold", gen_unfold, 15), ("sort", gen_sort, None)]


def generate(seed, count):
    """`count` distinct bundles. A group is a pair of levels of `order`; its bundles stay together,
    except that a small `count` can end inside one."""
    seen, made = set(), 0
    for family, gen, share in FAMILIES:
        rng = random.Random(f"{seed}/{family}")
        end = count if share is None else min(count, made + count * share // 100)
        group = 0
        while made < end:
            group += 1
            for text in gen(rng):
                if text not in seen and made < count:
                    seen.add(text)
                    made += 1
                    yield family, group, text


# --------------------------------------------------------------------------- self-test

U, V, W = param(0), param(1), param(2)


def _below_max(p, q, r):
    """imax p m against m, where m is max p (q+1) r: equal in value for every numbering."""
    m = lmax(p, lmax(succ(q), r))
    return imax(p, m), m


def let_product(l):
    """fun (b : Sort (imax u 1)) => let p : Sort (imax u 0) := True; p → b, stated in Sort l."""
    domain = sort(imax(U, ONE))
    body = sort(imax(U, ZERO)) + TRUE + pi(var(0), var(2)) + ["let"]
    return bundle(block("def", "D", 1, pi(domain, sort(l)), lam(domain, body)))


# (title, bundle, verdict of the kernel of Lean 4.35.0); the title starts with the family.
SELFTEST = [
    ("let: a local type has the declared sort", let_product(imax(U, ONE)), "rejected"),
    ("let: and not the sort of its value", let_product(lmax(imax(U, ZERO), imax(U, ONE))), "accepted"),
    ("sort: max u v is max v u", sort_sort(2, lmax(U, V), lmax(V, U)), "accepted"),
    ("sort: imax 1 u is u", sort_sort(1, imax(ONE, U), U), "accepted"),
    ("sort: (max u v)+1 is max (u+1) (v+1)", sort_sort(2, succ(lmax(U, V)), lmax(succ(U), succ(V))), "accepted"),
    ("sort: imax u 1 is not max u 1", sort_sort(1, imax(U, ONE), lmax(U, ONE)), "rejected"),
    ("sort: imax 1 (u+1) is not u+1", sort_sort(1, imax(ONE, succ(U)), succ(U)), "rejected"),
    ("sort: imax u (imax u v) is not imax u v", sort_sort(2, imax(U, imax(U, V)), imax(U, V)), "rejected"),
    ("sort: imax u v is not max u v", sort_sort(2, imax(U, V), lmax(U, V)), "rejected"),
    ("sort: imax 0 (max u v) is max u v", sort_sort(2, imax(ZERO, lmax(U, V)), lmax(U, V)), "accepted"),
    ("sort: but (imax 0 (max u v))+1 is not (max u v)+1",
     sort_sort(2, succ(imax(ZERO, lmax(U, V))), succ(lmax(U, V))), "rejected"),
    ("sort: an argument at imax u 1 for max u 1", sort_app(1, lmax(U, ONE), imax(U, ONE)), "rejected"),
    ("sort: a let value at imax 1 u for u", sort_let(1, U, imax(ONE, U)), "accepted"),

    ("const: List at max u v and max v u", const_list(2, lmax(U, V), lmax(V, U)), "accepted"),
    ("const: List at imax 1 u and u", const_list(1, imax(ONE, U), U), "accepted"),
    ("const: List at imax u 1 and max u 1", const_list(1, imax(U, ONE), lmax(U, ONE)), "rejected"),
    ("const: a definition at imax 1 u and u", const_def(1, imax(ONE, U), U), "accepted"),
    ("const: a definition at imax u 1 and max u 1", const_def(1, imax(U, ONE), lmax(U, ONE)), "rejected"),
    ("const: a theorem at imax 1 u and u", const_theorem(1, imax(ONE, U), U), "accepted"),
    ("const: a theorem at imax u 1 and max u 1", const_theorem(1, imax(U, ONE), lmax(U, ONE)), "rejected"),
    ("const: proofs C.{u} and C.{v} of one proposition", const_phantom(2, U, V), "accepted"),
    ("const: C.{u} and C.{v} with one value", const_phantom_def(2, U, V), "accepted"),
    ("const: List.rec on List.nil", const_list_rec(2, lmax(U, V), lmax(V, U)), "accepted"),
    ("const: Eq.rec on a variable (K)", const_eq_rec(2, lmax(U, V), lmax(V, U)), "accepted"),

    ("instantiate: imax u v at [1, u] is u", instantiate_type(1, 2, imax(U, V), [ONE, U], U), "accepted"),
    ("instantiate: imax u v at [u, 1] becomes a max, not imax u 1",
     instantiate_type(1, 2, imax(U, V), [U, ONE], imax(U, ONE)), "rejected"),
    ("instantiate: imax u v at [u, 1] is max u 1",
     instantiate_type(1, 2, imax(U, V), [U, ONE], lmax(U, ONE)), "accepted"),
    ("instantiate: imax 1 1 has no parameter and stays",
     instantiate_type(1, 1, lmax(U, imax(ONE, ONE)), [U], lmax(U, imax(ONE, ONE))), "accepted"),
    ("instantiate: (imax (max 0 0) u)+1 keeps max 0 0",
     instantiate_type(2, 1, succ(imax(lmax(ZERO, ZERO), U)), [lmax(U, V)], succ(imax(lmax(ZERO, ZERO), lmax(U, V)))),
     "accepted"),
    ("instantiate: (imax (max 0 0) u)+1 at [max u v] is not (max u v)+1",
     instantiate_type(2, 1, succ(imax(lmax(ZERO, ZERO), U)), [lmax(U, V)], succ(lmax(U, V))), "rejected"),
    ("instantiate: imax u 1 at [u] becomes max u 1",
     instantiate_type(1, 1, imax(U, ONE), [U], lmax(U, ONE)), "accepted"),
    ("instantiate: imax u 1 at [u] is not imax u 1",
     instantiate_type(1, 1, imax(U, ONE), [U], imax(U, ONE)), "rejected"),
    ("instantiate: the value of a definition", instantiate_value(1, 2, imax(U, V), [U, ONE], imax(U, ONE)), "rejected"),
    ("instantiate: the type of a theorem", instantiate_theorem(1, 2, imax(U, V), [U, ONE], imax(U, ONE)), "rejected"),
    ("instantiate: parameters are replaced at once",
     instantiate_type(2, 2, imax(U, V), [V, U], imax(V, U)), "accepted"),
    ("instantiate: through two definitions",
     instantiate_nested(1, 2, imax(U, V), 1, [ONE, U], [U], U), "accepted"),

    ("product: Sort u, Sort v is in Sort (imax u v)", product(2, [U, V], imax(U, V)), "accepted"),
    ("product: Sort u, Sort v is not in Sort (max u v)", product(2, [U, V], lmax(U, V)), "rejected"),
    ("product: Sort u, Sort 1 is in Sort (max u 1)", product(1, [U, ONE], lmax(U, ONE)), "accepted"),
    ("product: Sort u, Sort 1 is not in Sort (imax u 1)", product(1, [U, ONE], imax(U, ONE)), "rejected"),
    ("product: three binders", product(3, [U, V, W], imax(U, imax(V, W))), "accepted"),
    ("product: three binders at u, v, 0", product(2, [U, V, ZERO], ZERO), "accepted"),

    ("prop: a theorem in Sort (imax 1 0)", prop_identity(0, imax(ONE, ZERO)), "accepted"),
    ("prop: a theorem in Sort (max 0 0)", prop_identity(0, lmax(ZERO, ZERO)), "accepted"),
    ("prop: a theorem in Sort (imax u 0)", prop_identity(1, imax(U, ZERO)), "accepted"),
    ("prop: a theorem in Sort u", prop_identity(1, U), "rejected"),
    ("prop: True as an element of Sort (imax u 0)", prop_beta(1, imax(U, ZERO)), "accepted"),
    ("prop: irrelevance in Sort (imax u 0)", prop_irrelevance(1, imax(U, ZERO)), "accepted"),
    ("prop: no irrelevance in Sort (imax 0 u)", prop_irrelevance(1, imax(ZERO, U)), "rejected"),
    ("prop: irrelevance after unfolding", prop_irrelevance_def(1, imax(U, ZERO)), "accepted"),
    ("prop: irrelevance of functions into Sort (max 0 0)", prop_irrelevance_fun(0, lmax(ZERO, ZERO)), "accepted"),

    *((f"order: imax p (max p (q+1) r) is max p (q+1) r only if p is first; p, q, r = {p[1]}, {q[1]}, {r[1]}",
       sort_sort(3, *_below_max(p, q, r)), "accepted" if p == U else "rejected")
      for p, q, r in itertools.permutations([U, V, W])),
    ("order: param 2 is before param 10", sort_sort(12, *_below_max(param(2), param(10), param(11))), "accepted"),
    ("order: param 10 is not before param 2", sort_sort(12, *_below_max(param(10), param(2), param(11))), "rejected"),

    ("numbers: List with no level", numbers_const(0, NUMBER_USES[0], []), "rejected"),
    ("numbers: List with one level", numbers_const(0, NUMBER_USES[0], [ZERO]), "accepted"),
    ("numbers: List with two levels", numbers_const(0, NUMBER_USES[0], [ZERO, ZERO]), "rejected"),
    ("numbers: a block with two of its two levels", numbers_block(0, 2, [ZERO, ONE]), "accepted"),
    ("numbers: a block with one of its two levels", numbers_block(0, 2, [ZERO]), "rejected"),
    ("numbers: param 0 of one parameter", numbers_param(1, U), "accepted"),
    ("numbers: param 1 of one parameter", numbers_param(1, V), "rejected"),
    ("numbers: param 0 of no parameters", numbers_param(0, U), "rejected"),
]
