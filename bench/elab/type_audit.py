"""Refine structural type mismatches without changing strict term-match coverage."""
from collections import defaultdict

ALARM = "a: kernel type alarm"
EQUAL = "b: definitionally equal type"
CASCADE = "c: depends on failed declaration"
UNKNOWN = "unchecked type comparison"


def classify_types(candidates, kernel, positions, failures):
    """C requires a missing constant and matching implicit binder in the divergent type.
    Share a witness only through actual same-command family/dependency edges."""
    names = {tuple(rec["id"]):n for n,rec in candidates.items()}
    result, causes, uses = {}, {}, defaultdict(set)
    for name, rec in candidates.items():
        k = kernel[name]
        state = k["kernel"]
        detail = k["detail"]
        missing = set()
        refrefs = {tuple(x) for x in k["reference_type_constants"]}
        candrefs = {tuple(x) for x in k["candidate_type_constants"]}
        removed = refrefs - candrefs
        binders = set(map(tuple,k["candidate_implicit"])) - set(map(tuple,k["reference_implicit"]))
        for dep in removed:
            pretty = ".".join(map(str,dep))
            if failures.get(pretty,positions[name]) >= positions[name]:
                continue
            if dep[-1:] in binders or dep in binders:
                missing.add(pretty)
        if state == "equal":
            cls = EQUAL
        elif state in ("unequal","different signature","invalid","ill-typed"):
            cls = ALARM
        else:
            cls = UNKNOWN
        result[name] = dict(name=name, category=cls, kernel=state, detail=detail)
        if state != "equal" and missing:
            causes[name] = min(missing)
            result[name].update(category=CASCADE, witness=causes[name], via="missing reference constant replaced by implicit binder")
        # Mutual inductive blocks are introduced together. Only explicit Lean
        # metadata links a parent to its affected constructors, not a name prefix.
        info = rec["meta"]
        family = (info[2] if info[0]=="induct" else [info[1]] if info[0]=="ctor" else
                  info[1] if info[0]=="rec" else [])
        for dep in refrefs | set(map(tuple,family)):
            other = names.get(dep)
            if other and other != name and positions[other] == positions[name]:
                uses[name].add(other)
    changed = True
    while changed:
        changed = False
        for n in candidates:
            if n in causes or result[n]["category"]==EQUAL:
                continue
            prior = sorted(uses[n] & causes.keys())
            if prior:
                parent = prior[0]
                causes[n] = causes[parent]
                result[n].update(category=CASCADE, witness=causes[n], via="same command: "+parent)
                changed = True
    return sorted(result.values(),key=lambda x:x["name"])
