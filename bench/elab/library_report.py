"""Render the frozen discovery sample; owners are triage assignments, not blame."""
from collections import Counter, defaultdict
from statistics import median
import re

from compare import SAME_TERMS, CHECKED, CLASSES
from render_report import table
from type_audit import ALARM, EQUAL, CASCADE, UNKNOWN


def classify(result, reason):
    reason = re.sub(r" at [0-9]+:", ":", reason).strip()
    text = reason.lower()
    if "to_additive" in text:
        return "to_additive", reason.split(": ")[0]
    if text in {"missing field fromjson instance", "missing field tojson instance"} or re.search(r"\bderiving\b", text):
        return "deriving", reason
    if re.search(r"\b(simps!?|mk_iff)\b", text):
        return "simps", reason
    if text == "lean.parser.term.do" or text.startswith("lean.parser.term.doseq"):
        return "do", reason
    if text.startswith(("lean.parser.tactic.conv", "lean.elab.tactic.conv", "conv mode")):
        return "conv", reason
    if result == "different type":
        return "meta", "structural type difference (see kernel audit)"
    if text.startswith("runtime macro ") or text.startswith("runtime tactic "):
        return "olean", "runtime: " + reason.rsplit(": ",1)[-1]
    if text.startswith("depends on failed "):
        return "commands", "depends on failed declaration (upstream not resolved)"
    if text.startswith("unavailable field:"):
        return "terms", "unavailable field"
    if "parent subobject" in text or "inherited field" in text:
        return "inductive", reason
    if text in {"local where declarations", "meta section", "expected unhygienic identifier"} or text.startswith("lean.parser.command."):
        return "commands", reason
    if text=="unknown syntax category":
        return "parser", reason
    if text in {"too many alternative parameters", "dependent congruence cast"}:
        return "tactics", reason
    if text=="nat.casesauxon":
        return "tactics", reason
    if any(x in text for x in ("tactic metaprogram", "lean metaprogram", "unsupported tactic implementation",
                              "lean code", "computed macro action", "non-quotation macro action")):
        return "olean", "runtime: " + reason
    if text in {"lean.parser.tactic.grind", "lean.parser.tactic.omega"} or text.startswith("simproc:"):
        return "olean", "runtime: " + reason
    if text.startswith("registered term elaborator:"):
        return "olean", "runtime: registered term elaborator"
    if re.search(r"(registered (?:term|command|tactic) elaborator|aesop|mathlib\.tactic|batteries\.tactic)", text):
        return "olean", reason
    if text.startswith("imported macro "):
        return "parser", "imported macro expansion"
    if any(x in text for x in ("unconsumed syntax", "command at byte", "parser recovery", "parser token",
                                "parser descriptor", "imported syntax", "macro-scoped", "macro_rules",
                                "notation", "quotation", "imported macro", "macro expansion")):
        return "parser", re.sub(r" at byte \d+", "", reason).split(": ")[0]
    if any(x in text for x in ("type class", "typeclass", "synthinstance", "instance search", "stuck instance",
                                "stuck coercion", "outparam")):
        return "instances", reason.split(": ")[0]
    if text.startswith("attribute ") or text.startswith("set_option ") or text == "declaration metadata differs":
        return "commands", reason
    if "equation generation" in text or "match alternative" in text:
        return "match", reason.split(": ")[0]
    if text.startswith("unavailable local dependency or sorry"):
        return "meta", "alternate body: dependency outside reference set (oracle guard)"
    if text.startswith("stuck term"):
        return "terms", "stuck term elaboration"
    if any(x in text for x in ("inductive", "constructor", "structure", "positivity", "recursor", "deriving")):
        return "inductive", reason.split(": ")[0]
    if any(x in text for x in ("discriminant", "match", "recursion", "recursive", "equation compiler",
                                "termination", "well-founded", "pattern variable")):
        return "match", reason.split(": ")[0]
    if any(x in text for x in ("tactic", "simp", "rewrite", "goals", "by_cases", "induction")) and "attribute" not in text:
        return "tactics", reason.split(": ")[0]
    if any(x in text for x in (".olean", "module import", "imported constant", "unavailable resolved constant",
                                "unavailable kernel dependency")):
        return "olean", reason.split(": ")[0]
    if any(x in text for x in ("attribute", "command", "set_option", "declaration modifier", "namespace command",
                                "section variable", "declaration body", "binder_predicate", "initialize")):
        return "commands", reason.split(": ")[0]
    if any(x in text for x in ("universe", "unification", "definitional equality", "kernel rejected", "metavariable",
                                "postponed elaboration", "recursion depth", "reduction", "heartbeat")):
        return "meta", reason.split(": ")[0]
    # Names are preserved in the per-module outcomes; group name-specific symptoms for triage.
    for key in ("unknown identifier", "unknown constant", "missing builtin", "unresolved identifier or field",
                "invalid field", "unexpected argument", "unresolved implicit", "unsolved implicit"):
        if key in text:
            return "terms", key
    return "terms", reason or result


def root_cause(status):
    result, _, reason = status.partition(":")
    reason = re.sub(r"^\d+:\s*", "", reason.strip())
    reason = re.sub(r"^(command|unconsumed syntax) at byte \d+.*$", r"\1 at byte", reason)
    if reason == "command at byte":
        return "parser", "could not parse command"
    if reason == "unconsumed syntax at byte":
        return "parser", "unconsumed command syntax"
    return classify(result, reason or status)


def ranked_causes(results):
    groups = {}
    for r in results:
        for event in r.get("roots", {}).get("events", []):
            key = root_cause(event["status"])
            group = groups.setdefault(key, dict(owner=key[0], cause=key[1], blocked=0, command=0,
                                               dependent=0, unvisited_suffix=0, roots=0, examples=[]))
            for field in ("blocked", "command", "dependent", "unvisited_suffix"):
                group[field] += event[field]
            group["roots"] += 1
            group["examples"].append(dict(module=r["module"], **event))
    ordered = sorted(groups.values(), key=lambda g: (-g["blocked"], -g["roots"], g["owner"], g["cause"]))
    for g in ordered:
        candidates = sorted(g["examples"], key=lambda e: (-e["blocked"], e["module"], e["start"]))
        unique = []
        modules = set()
        for e in candidates:
            if e["module"] not in modules and len(unique)<3:
                unique.append(e)
                modules.add(e["module"])
        g["examples"] = (unique + [e for e in candidates if e not in unique])[:3]
    return ordered


def root_example(e):
    return f"{e['module']}:{e['line']} · {e['name']} · {e['status']}"


def root_sections(results):
    ranked = ranked_causes(results)
    totals = Counter()
    for g in ranked:
        for field in ("blocked", "command", "dependent", "unvisited_suffix", "roots"):
            totals[field] += g[field]
    unmapped = sum(r.get("roots",{}).get("unattributed",0) for r in results)
    unverified = sum(r.get("unverified",0) for r in results)
    yield "## Cross-library root priorities"
    yield (f"**{totals['blocked']:,} unique declarations attributed to {totals['roots']:,} observed roots.** "
           f"{totals['command']:,} come from failed commands, {totals['dependent']:,} from dependent kernel terms, "
           f"and {totals['unvisited_suffix']:,} from source left unvisited after a terminal stop. "
           f"{unmapped:,} other nonmatching declarations lack a traced root; {unverified:,} were not verified.")
    yield ("An explicit `depends on failed NAME` links to its earlier failed producer when identified. Otherwise, `roots.py` identifies failed commands that do not mention names from an earlier failed command "
           "(a text heuristic, not proof of causation). Lean's per-command environments identify their constants, "
           "including generated siblings. Assign each affected declaration once: first to the earliest root of "
           "its failed command, then via the shortest local kernel-reference path, finally to a confirmed "
           "terminal parser/import stop for its still-unvisited suffix. Ties use source order. "
           "Successful and independently checked terms earn no blocker weight. A suffix count measures lost "
           "reach, not how many declarations a fix would make correct. First-root order below is chronological, "
           "not impact order. Wrong-type discrepancies are listed separately.")
    yield table([["Rank","Owner","Root cause","Blocked declarations","Failed cmd","Dependent","Unvisited suffix",
                  "Root events","Examples: module:line · name · status (up to 3)"],
                 *[[i,g["owner"],g["cause"],g["blocked"],g["command"],g["dependent"],g["unvisited_suffix"],g["roots"],
                    "<br>".join(root_example(e) for e in g["examples"])] for i,g in enumerate(ranked,1)]])
    yield "## First observed strict root in each file"
    rows=[["Module","Line","Name","Status","Declarations attributed to this root"]]
    for r in results:
        first=next(iter(r.get("roots",{}).get("events",[])),None)
        if first:
            rows.append([r["module"],first["line"],first["name"],first["status"],first["blocked"]])
        else:
            why = ("comparison unavailable: "+r["status"] if "roots" not in r else
                   "complete match" if r["complete"] else "no failing command observed")
            rows.append([r["module"],"—","—",why,"—"])
    yield table(rows)
    for r in results:
        if r.get("root_note"):
            yield f"{r['module']}: {r['root_note']}"


def discovery_modules():
    import json
    from pathlib import Path
    return json.loads(Path(__file__).with_name("library-sample.json").read_text())["modules"]


def type_rows(result):
    """Old checkpoints have structural mismatches but no independent type recheck."""
    checked = {x["name"]:x for x in result.get("type_audit", [])}
    return [checked.get(n, dict(name=n, category=UNKNOWN, kernel="not checked", detail=""))
            for n in result["wrong_types"]]


def type_sections(results):
    rows = [(r["module"],x) for r in results for x in type_rows(r)]
    yield "## Kernel audit of different types"
    yield ("The original `different type` verdict is a **structural** difference in the type or universe signature. "
           "It remains outside strict coverage. This audit checks that the candidate denotes a type, aligns "
           "universe parameters by position, and asks Lean 4.35's `Kernel.isDefEq` in the source environment. "
           "Category (b) establishes type equality only; it does not validate the body or grant a match. "
           "A resource or lookup exception is not a negative equality decision.")
    counts = Counter(x["category"] for _,x in rows)
    yield table([["Category","Declarations"], *[[k,counts[k]] for k in (ALARM,EQUAL,CASCADE,UNKNOWN)]])
    if counts[ALARM]:
        alarm_outcomes = Counter(x["kernel"] for _,x in rows if x["category"]==ALARM)
        yield "Alarm outcomes: " + "; ".join(f"{state}: {n}" for state,n in sorted(alarm_outcomes.items())) + ". An ill-typed expression was rejected before conversion; it is not an isDefEq false."
    for k in (ALARM,CASCADE,EQUAL,UNKNOWN):
        members=[(mod,x) for mod,x in rows if x["category"]==k]
        if not members:
            continue
        yield "**"+k+"**"
        yield table([["Module","Declaration","Kernel outcome","Evidence"],
                     *[[m,x["name"],x["kernel"],x.get("witness","")+
                        (" ("+x["via"]+")" if "via" in x else
                         (x["detail"].splitlines()[0] if x.get("detail") else "—"))] for m,x in members]])
    yield ("For category (c) the strict driver must have reported an earlier failed declaration, and its "
           "reference constant must be absent from the candidate type and replaced by a same-named implicit binder. "
           "Generated siblings inherit that witness only across explicit type or inductive-family links in the "
           "same source command. A generated name or an earlier error by itself does not suppress an alarm. "
           "A `depends on failed NAME` command status is a failure with no type credit; it is not a kernel mismatch.")


def file_distribution(results):
    def matched(r):
        return sum(r["counts"][k] for k in SAME_TERMS)

    shares = [matched(r)/r["total"] for r in results if r["total"]]
    # Select by Lean's inventory, independent of the driver's successes.
    largest = min(results, key=lambda r: (-r["total"], r["module"]))
    rest = [r for r in results if r["module"] != largest["module"]]
    return (median(shares) if shares else None, len(shares), largest["module"],
            largest["total"], sum(map(matched, rest)), sum(r["total"] for r in rest))


def render(results, manifest, sig):
    def tally(rs):
        denom = sum(r["total"] for r in rs)
        same = sum(r["counts"][k] for r in rs for k in SAME_TERMS)
        return [len(rs), denom, same, f"{100*same/denom:.1f}%" if denom else "—",
                sum(r["complete"] for r in rs), sum(len(r["wrong_types"]) for r in rs),
                sum(x["category"]==ALARM for r in rs for x in type_rows(r))]
    groups = defaultdict(list)
    for r in results:
        groups[r["module"].split(".")[0]].append(r)
    totals=tally(results)
    parts = ["# Strict library survey", f"**{totals[2]:,} / {totals[1]:,} declarations matched ({totals[3]}); "
             f"{totals[4]} / {totals[0]} files matched completely.** No recovery or reference parser boundaries. "
             "The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. "
             "Empty modules do not earn a complete-file pass.",
             table([["Group","Files","Lean constants","Matched","Share","Complete files","Structural type differences","Alarms (a)"],
                    *[[k,*tally(groups[k])] for k in ("Init","Std","Lean","Mathlib")],
                    ["Init + Std",*tally(groups["Init"]+groups["Std"])],["All",*totals]])]
    mid, nonempty, largest, size, rest_matches, rest_total = file_distribution(results)
    median_text = f"{100*mid:.1f}%" if mid is not None else "undefined"
    rest_pct = f"{100*rest_matches/rest_total:.1f}%" if rest_total else "undefined"
    parts.insert(2, f"**Median strict share per file: {median_text}** across {nonempty} nonempty files. "
                 f"**Without the largest file: {rest_matches:,} / {rest_total:,} ({rest_pct})** across "
                 f"the other {len(results)-1} files. Largest by Lean declaration count: `{largest}` ({size:,}). "
                 "Empty files have no per-file share; nonempty files with no verified matches count as zero.")
    folders = {r["module"].split(".")[1] for r in groups["Mathlib"]}
    statuses = Counter(r["status"] for r in results)
    parts.append(f"Frozen discovery seed: {manifest['seed']}; 25 Init/Std, 10 Lean and 45 Mathlib modules from "
                 f"{len(folders)} Mathlib top-level folders. Sampling requires source plus a local built module. "
                 "The six targets and previously catalogued benchmark/parser samples were excluded. "
                 "Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. "
                 "This public list is a regression set once used for engineering; the final check uses an independent private draw.")
    parts.append("Structural verdict totals (before kernel type audit): " + "; ".join(
        f"{k}: {sum(r['counts'][k] for r in results):,}" for k in CLASSES) + ".")
    previous = {
        "430cb8c": ("41fb32a", 473, 69, 5337),
        "73a531f": ("430cb8c", 714, 92, 4684),
        "64b6ec8": ("73a531f", 793, 114, 4487),
        "90d6d05": ("64b6ec8", 2105, 60, 3446),
        "926c454": ("90d6d05", 2313, 88, 3271),
        "12cbd7b": ("926c454", 2487, 84, 3188),
        "3df90fc": ("12cbd7b", 4509, 34, 1597),
        "70e3a88": ("3df90fc", 4689, 28, 1512),
    }.get(sig.get("base", "")[:7])
    if previous and manifest["modules"] == discovery_modules():
        rev, matched, wrong, unreached = previous
        current_unreached = sum(r["counts"]["not reached"] for r in results)
        parts.append(f"Previous frozen run ({rev}): {matched:,} matches, {wrong:,} structural type differences and "
                     f"{unreached:,} not reached. Change on {sig['base'][:7]}: {totals[2]-matched:+,} matches, "
                     f"{totals[5]-wrong:+,} structural type differences, {current_unreached-unreached:+,} not reached. "
                     "The runs up to 90d6d05 elaborated the Mathlib references with Lean's default options and a limit "
                     "of 120 s per file; later runs use the options of Mathlib's lakefile.")
    parts.extend(type_sections(results))
    parts.extend(root_sections(results))
    exceptions = [r for r in results if r["status"] not in ("ok", "timeout")]
    limited = [r for r in results if r["status"] == "timeout"]
    parts += ["## Crashes, timeouts and measurement failures",
              f"{statuses['crash']} crashes; {statuses['timeout']} timeouts ({sig['limit_s']} s per file, including the reference check); "
              f"{statuses['protocol error']} protocol errors; {statuses['harness error']} oracle/harness errors. "
              "Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison "
              "contribute no matches; their built private-module constant counts stay in the denominator."]
    if exceptions:
        parts.append(table([["Module","Outcome","Diagnostic / stage"], *[[r["module"],r["status"],
            r["diagnostic"].replace("\n"," ")[:260]] for r in exceptions]]))
    parts += ["## Files stopped by the time limit",
              f"The limit is the same for all files: {sig['limit_s']} s. The first compiled tactic of a file also starts the "
              "runtime inside this limit. These files were not verified; they are not failures of the elaborator.",
              table([["Module","Lean constants","Stage"],*[[r["module"],r["total"],r["diagnostic"]] for r in limited]])
              if limited else "None."]
    large = sorted((r for r in results if r.get("peak_mb", 0) > 2048), key=lambda r: -r["peak_mb"])
    if any("peak_mb" in r for r in results):
        parts += ["## Files above 2 GB",
                  "Peak resident memory of the strict driver, without the Lean reference. Seconds cover the whole measurement "
                  "of the file on a loaded machine and are not a benchmark.",
                  table([["Module","Peak MB","Seconds"],*[[r["module"],r["peak_mb"],round(r["elapsed_s"])] for r in large]])
                  if large else "None."]
    parts += ["## Complete files", ", ".join(r["module"] for r in results if r["complete"]) or "None."]
    buckets=Counter()
    examples={}
    for r in results:
        for x in type_rows(r):
            if x["category"]==ALARM:
                key=("meta","confirmed kernel type alarm (a)")
                buckets[key]+=1
                examples.setdefault(key,(r["module"],x["name"]))
        for c in r["causes"]:
            if c["result"]=="different type":
                continue  # Non-alarms are listed in the independent audit.
            key=classify(c["result"],c["reason"])
            buckets[key]+=c["declarations"]
            examples.setdefault(key,(r["module"],c["reason"] or c["result"]))
    parts += ["## Reached declaration symptoms (separate from root impact)",
              "Only independently confirmed type alarms (a) are included here. These are listed first; "
              "then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. "
              "The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. "
              "Unreached constants and unattributed file-level stops are not charged to guessed causes.",
              table([["Owner","Cause","Declarations","Example module / emitted reason"],
                     *[[k[0],k[1],v,examples[k][0]+": "+examples[k][1]] for k,v in sorted(buckets.items(),
                        key=lambda item:(not item[0][1].startswith("confirmed kernel type"),-item[1],item[0]))]])]
    not_reached=sum(r["counts"]["not reached"] for r in results)
    unknown=sum(r.get("unverified",0) for r in results)
    parts.append(f"{not_reached:,} reference declarations were not reached; {unknown:,} were unverified because a comparison did not finish. "
                 f"{sum(r['counts'][CHECKED] for r in results)} alternative bodies were independently accepted but did not match.")
    parts += ["## Module outcomes",
              table([["Module","Matched / constants","Complete","Outcome","First unmatched command (if any)"],
                     *[[r["module"], f"{sum(r['counts'][k] for k in SAME_TERMS)} / {r['total']}",
                        "yes" if r["complete"] else "no",r["status"],
                        next((x["status"] for x in r.get("unnamed",[])), "—")] for r in results]])]
    parts += ["## Reproduce",
              f"Frontend base: `{sig.get('base', 'see build provenance')}`. Lean: {sig['lean']}. Mathlib: `{sig['mathlib']}`. Frontend SHA-256: `{sig['binary']}`. "
              "Use the checked-in manifest; resume by passing the same cache directory. At most two files run at once. "
              "Only compact per-module records are retained; proof terms and command streams are temporary. "
              "Build the binary at the indicated frontend revision, then use the harness revision containing this report to run the survey.",
              "```sh\nexport PATH=\"$HOME/.elan/bin:$PATH\"\nexport LEAN_PATH=\"$(cat /tmp/loeb-side/LEAN_PATH.txt)\"\n"
              "BLOOD_CC=/usr/bin/clang BLOOD_JOBS=1 nice \"$HOME/.blood/toolchains/v0.0.28/blood\" build loeb.elab.main --release -o /tmp/loeb-elab-library\n"
              f"nice python3 bench/elab/library.py --base {sig.get('base','HEAD')} --loeb-elab /tmp/loeb-elab-library "
              "--mathlib /absolute/path/to/mathlib --out /tmp/library-survey --jobs 1 --report bench/elab/library.md\n```"]
    return "\n\n".join(parts)+"\n"
