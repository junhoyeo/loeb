"""Rank failed source commands using local dependencies of independently elaborated Lean terms."""
from bisect import bisect_right
from collections import defaultdict
from itertools import chain


def reverse_dependencies(reference):
    by_id = {tuple(r["id"]): r["name"] for r in reference}
    users = defaultdict(set)
    for r in reference:
        # DumpEnv emits only nodes reachable from the type, value or recursor rules.
        deps = {tuple(node[1]) for node in r["nodes"] if node[0] in ("const", "proj")}
        info = r["meta"]
        if info[0] == "ctor":
            deps.add(tuple(info[1]))
        elif info[0] == "rec":
            deps.update(map(tuple, chain(info[1], (rule[0] for rule in info[-1]))))
        elif info[0] == "induct":
            deps.update(map(tuple, chain(info[1], info[2])))
        for dep in deps:
            if dep in by_id:
                users[by_id[dep]].add(r["name"])
    return users


def rank_blockers(reference, origins, commands, verdicts, source):
    origin = {n: i for i, c in enumerate(origins) for n in c["names"]}
    if set(origin) != {r["name"] for r in reference} or len(origin) != sum(len(c["names"]) for c in origins):
        raise ValueError("command-origin oracle disagrees with reference constant set")
    users = reverse_dependencies(reference)
    starts = [c["start"] for c in origins]
    if starts != sorted(starts):
        raise ValueError("non-monotone Lean command offsets")
    verdict = {r["name"]: r["result"] for r in verdicts}
    # A dependency path stops at a constant the strict elaborator actually
    # provided, even if comparison later finds that its term differs from Lean.
    by_id = {tuple(r["id"]): r["name"] for r in reference}

    def provided(c):
        return {by_id.get(tuple(r.get("id", [])), r["name"]) for r in c.get("declarations", [])
                if "nodes" in r}

    source_available = set().union(*(provided(c) for c in commands))
    ranked = []
    unmapped = []
    for c in commands:
        failed = c["status"] != "ok"
        missing = {g["name"] for g in c.get("missing_generated", []) if g["name"] in origin}
        if not failed and not missing:
            continue
        a, b = c["start"], c["end"]
        i = bisect_right(starts, a) - 1
        # An early parser stop may point at trivia before the offending command.
        if i < 0 or origins[i]["end"] <= a:
            i += 1
        if i >= len(origins):
            unmapped.append(a)
            continue
        cmd = origins[i]
        if not (cmd["start"] <= a < cmd["end"] or a <= cmd["start"] < b or
                (a == b and c["name"] == "parser" and not source[a:cmd["start"]].strip())):
            unmapped.append(a)
            continue
        # A driver can retain an admitted prefix of a failed multi-declaration
        # command. Those constants are available to subsequent commands.
        seeds = (set(cmd["names"]) - provided(c) if failed else set()) | missing
        if not seeds:
            continue
        direct = set().union(*(users[n] for n in seeds)) - seeds - source_available
        seen = set(seeds)
        todo = list(direct)
        while todo:
            n = todo.pop()
            if n not in seen and n not in source_available and origin[n] >= i:
                seen.add(n)
                todo.extend(users[n] - seen)
        later = {n for n in seen if origin[n] > i and verdict[n] in ("error", "unsupported", "not reached")}
        if not later:
            continue
        reached = sum(verdict[n] != "not reached" for n in later)
        primary = c["name"] if c["name"] in cmd["names"] else next(
            (n for n in cmd["names"] if n in seeds), min(seeds))
        ranked.append(dict(line=source.count(b"\n", 0, cmd["start"]) + 1, start=cmd["start"],
                           command=primary, status=c["status"] if failed else "missing generated",
                           seeds=sorted(seeds), direct=len(direct & later), later=len(later), reached=reached,
                           not_reached=len(later)-reached, examples=sorted(later, key=lambda n: (origin[n], n))[:4]))
    return {"ranked": sorted(ranked, key=lambda x: (-x["later"], -x["direct"], x["start"])),
            "unmapped_offsets": unmapped}
