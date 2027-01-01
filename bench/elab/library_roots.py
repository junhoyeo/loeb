"""Attribute each blocked Lean declaration to at most one observed strict root."""
from bisect import bisect_right
from collections import Counter, defaultdict, deque
import re

from blockers import reverse_dependencies
from compare import SAME_TERMS, CHECKED
from roots import failures, COMMENT, DECL


def analyze(source, origins, reference, commands, verdicts, exit_code):
    origins = [c for c in origins if c["stop"] > c["start"]] if origins and "stop" in origins[0] else [
        c for c in origins if c["end"] > c["start"]]
    loc = {n:i for i,c in enumerate(origins) for n in c["names"]}
    if set(loc) != {r["name"] for r in reference}:
        raise ValueError("incomplete command-origin inventory")
    starts = [c["start"] for c in origins]
    users = reverse_dependencies(reference)
    excluded = {r["name"] for r in verdicts if r["result"] in (*SAME_TERMS, CHECKED)}
    provided = {r["name"] for c in commands for r in c.get("declarations",[]) if "nodes" in r}
    eligible = set(loc)-excluded
    def match(row):
        a = row["start"]
        i = bisect_right(starts,a)-1
        if i >= 0 and a < origins[i]["end"]:
            return i
        if i+1 < len(origins) and (row["end"] > starts[i+1] or row["name"]=="parser"):
            return i+1
        return None

    named = {id(c): origins[i]["names"] for c in commands if c["status"]!="ok" and (i:=match(c)) is not None}
    failed = failures(source,commands,named)
    events = []
    ids = {}
    def event(row, name, span):
        pos = row["start"]
        if row["name"]=="parser":
            offset = re.search(r"(?:at byte |^error: )(\d+)",row["status"])
            if offset and pos <= int(offset[1]) < len(source):
                pos=int(offset[1])
        if not name and span is not None:
            names = origins[span]["names"]
            m = DECL.search(COMMENT.sub("",source[starts[span]:origins[span]["end"]].decode()))
            name = (m[1] if m else None) or (min(names,key=len) if names else None)
        events.append(dict(line=source[:pos].count(b"\n")+1, start=pos,
                           name=name or row["name"] or "(unnamed command)",status=row["status"]))
        return len(events)-1

    spans = [match(row) for row,_,_ in failed]
    for i,(row,name,parents) in enumerate(failed):
        if parents=={i}:
            ids[i]=event(row,name,spans[i])
    seeds=defaultdict(set)
    tail=None
    for i,(row,_,parents) in enumerate(failed):
        root=min(ids[k] for k in parents)
        span=spans[i]
        names=set(row.get("names",[])) | {row["name"]}
        if span is not None:
            names.update(origins[span]["names"])
        for n in names & eligible:
            seeds[root].add(n)
        # Strict mode aborts at a parser error or an import/header failure.
        # Only a confirmed terminal exit accounts for the subsequent unvisited suffix.
        if commands and row is commands[-1] and exit_code==1:
            if row["name"]=="parser" and span is not None:
                tail=(root,span)
            elif row["start"]==0 and not row.get("names") and span is None:
                tail=(root,0)
    for row in commands:
        for m in row.get("missing_generated",[]):
            n=m["name"]
            if n not in eligible:
                continue
            root=event(dict(row,status=m["status"]),n,match(row))
            seeds[root].add(n)

    # Prefer local command evidence, then dependency distance, then source order.
    assigned={}
    todo=deque()
    for root in sorted(seeds,key=lambda k:events[k]["start"]):
        for n in seeds[root]:
            if n not in assigned:
                assigned[n]=(root,"command")
                if n not in provided: todo.append(n)
    while todo:
        n=todo.popleft()
        for user in users[n] & eligible - provided:
            if user not in assigned and loc[user]>=loc[n]:
                assigned[user]=(assigned[n][0],"dependent")
                todo.append(user)
    if tail is not None:
        root,at=tail
        for n in eligible-assigned.keys():
            if loc[n]>=at:
                assigned[n]=(root,"unvisited_suffix")
    buckets=defaultdict(Counter)
    members=defaultdict(list)
    for n,(root,kind) in assigned.items():
        buckets[root][kind]+=1
        members[root].append(n)
    for i,e in enumerate(events):
        e.update(command=buckets[i]["command"],dependent=buckets[i]["dependent"],
                 unvisited_suffix=buckets[i]["unvisited_suffix"],blocked=sum(buckets[i].values()), names=sorted(members[i]))
    events.sort(key=lambda e:e["start"])
    return dict(events=events, unattributed=len(eligible)-len(assigned))
