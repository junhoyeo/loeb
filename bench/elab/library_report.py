"""Render the frozen discovery sample; owners are triage assignments, not blame."""
from collections import Counter, defaultdict
import re

from compare import SAME_TERMS, CHECKED, CLASSES
from render_report import table


def classify(result, reason):
    reason = re.sub(r" at [0-9]+:", ":", reason).strip()
    text = reason.lower()
    if result == "different type":
        return "meta", "different kernel type (investigate first divergence)"
    if any(x in text for x in ("tactic metaprogram", "lean metaprogram", "unsupported tactic implementation",
                              "lean code", "computed macro action", "non-quotation macro action")):
        return "olean", "runtime: " + reason
    if text in {"lean.parser.tactic.grind", "lean.parser.tactic.omega"} or text.startswith("simproc:"):
        return "olean", "runtime: " + reason
    if re.search(r"(registered (?:term|command|tactic) elaborator|aesop|mathlib\.tactic|batteries\.tactic)", text):
        return "olean", reason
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


def render(results, manifest, sig):
    def tally(rs):
        denom = sum(r["total"] for r in rs)
        same = sum(r["counts"][k] for r in rs for k in SAME_TERMS)
        return [len(rs), denom, same, f"{100*same/denom:.1f}%" if denom else "—",
                sum(r["complete"] for r in rs), sum(len(r["wrong_types"]) for r in rs)]
    groups = defaultdict(list)
    for r in results:
        groups[r["module"].split(".")[0]].append(r)
    totals=tally(results)
    parts = ["# Strict library survey", f"**{totals[2]:,} / {totals[1]:,} declarations matched ({totals[3]}); "
             f"{totals[4]} / {totals[0]} files matched completely.** No recovery or reference parser boundaries. "
             "The denominator includes local private and generated constants. A checked alternative body and a recovered name earn no credit. "
             "Empty modules do not earn a complete-file pass.",
             table([["Group","Files","Lean constants","Matched","Share","Complete files","Wrong types"],
                    *[[k,*tally(groups[k])] for k in ("Init","Std","Lean","Mathlib")],
                    ["Init + Std",*tally(groups["Init"]+groups["Std"])],["All",*totals]])]
    folders = {r["module"].split(".")[1] for r in groups["Mathlib"]}
    statuses = Counter(r["status"] for r in results)
    parts.append(f"Frozen discovery seed: {manifest['seed']}; 25 Init/Std, 10 Lean and 45 Mathlib modules from "
                 f"{len(folders)} Mathlib top-level folders. Sampling requires source plus a local built module. "
                 "The six targets and previously catalogued benchmark/parser samples were excluded. "
                 "Folder-balanced discovery coverage is not an estimate of uniform whole-library coverage. "
                 "This public list is a regression set once used for engineering; the final check uses an independent private draw.")
    parts.append("Named verdict totals: " + "; ".join(
        f"{k}: {sum(r['counts'][k] for r in results):,}" for k in CLASSES) + ".")
    parts += ["## Wrong types (highest priority)",
              table([["Module","Declaration"], *[[r["module"],n] for r in results for n in r["wrong_types"]]])
              if totals[-1] else "No different types observed; unreached or unverified declarations are not evidence of type agreement."]
    exceptions = [r for r in results if r["status"] != "ok"]
    parts += ["## Crashes, timeouts and measurement failures",
              f"{statuses['crash']} crashes; {statuses['timeout']} timeouts (120 s per file, including the reference check); "
              f"{statuses['protocol error']} protocol errors; {statuses['harness error']} oracle/harness errors. "
              "Crashed files can retain credit only for previously emitted, independently compared terms. Files without a finished comparison "
              "contribute no matches; their built private-module constant counts stay in the denominator."]
    if exceptions:
        parts.append(table([["Module","Outcome","Diagnostic / stage"], *[[r["module"],r["status"],
            r["diagnostic"].replace("\n"," ")[:260]] for r in exceptions]]))
    parts += ["## Complete files", ", ".join(r["module"] for r in results if r["complete"]) or "None."]
    buckets=Counter()
    examples={}
    for r in results:
        for c in r["causes"]:
            key=classify(c["result"],c["reason"])
            buckets[key]+=c["declarations"]
            examples.setdefault(key,(r["module"],c["reason"] or c["result"]))
    parts += ["## Engineering work list",
              "Every named declaration failure is assigned once. Wrong kernel types are listed first regardless of frequency, "
              "then observed causes are grouped by symptom and ordered by affected declarations. Owners are the proposed first investigators. "
              "The olean owner handles imported extension/runtime failures, including tactics implemented in Lean code. "
              "Unreached constants and unattributed file-level stops are not charged to guessed causes.",
              table([["Owner","Cause","Declarations","Example module / emitted reason"],
                     *[[k[0],k[1],v,examples[k][0]+": "+examples[k][1]] for k,v in sorted(buckets.items(),
                        key=lambda item:(not item[0][1].startswith("different kernel type"),-item[1],item[0]))]])]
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
