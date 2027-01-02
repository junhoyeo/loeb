#!/usr/bin/env python3
"""Render measure.py artifacts as Markdown, keeping incomplete runs next to their coverage."""
import argparse
import csv
from pathlib import Path
import json

from compare import CLASSES, SAME_TERMS
from measure import MODULES


def table(rows):
    def line(row):
        return "| " + " | ".join(str(x).replace("|", "\\|") for x in row) + " |"
    return "\n".join([line(rows[0]), line(["---"] * len(rows[0])), *map(line, rows[1:])])


def ms(x):
    return "—" if x is None else (f"{x:.2f}" if x < 10 else f"{x:.0f}")


def measure_tables(ds):
    yield "## Source coverage\n"
    def same(d):
        return sum(d["counts"][k] for k in SAME_TERMS)

    rows = [["Module", "Lean constants", "Strict matched", "With recovery matched", "Difference", "Restored names (no credit)"]]
    for d in ds:
        n, a, b = d["total"], same(d), same(d["recovery"])
        rows.append([d["module"], n, f"{a} ({100*a/n:.1f}%)", f"{b} ({100*b/n:.1f}%)", f"{b-a:+}", len(d["recovery"]["restored_names"])])
    yield table(rows)
    yield "Strict is the headline result. Both modes use the same source, binary, imports, and independent Lean oracle. Recovery may provide prerequisites to later commands; restored constants themselves never earn credit."
    rows = [["Module (strict / recovery per cell)", "Exact", "Names only", "Flags only", "Names + flags",
             "Checked different body", "Different type", "Unsupported", "Error", "Not reached"]]
    for d in ds:
        rows.append([d["module"], *(f"{d['counts'][k]} / {d['recovery']['counts'][k]}" for k in CLASSES)])
    yield table(rows)
    yield "Each denominator includes generated and private constants, and excludes imports. A different body that Lean's kernel accepts is not an exact match. Import and parser failures before a named declaration leave it not reached."
    rows = [["Module (strict)", "First differences in oracle name order", "First unmatched failure"]]
    for d in ds:
        diff = "; ".join(f"`{v['name']}` ({v['result']})" for v in d["first_differences"][:3])
        un = d["unmatched_commands"]
        rows.append([d["module"], diff or "—", (un[0]["status"] if un else "—")])
    yield table(rows)
    yield "## Strict repair priorities: later declarations that depend on each failed command"
    yield ("Lean's post-command environments identify exactly which local constants each command introduced, "
           "including generated declarations. Starting with the unavailable constants of each failed strict command, "
           "follow reverse references in Lean's types, bodies, projections, inductive metadata and recursor rules. "
           "Count a later declaration once per command, even along multiple paths. Exclude same-command siblings, "
           "constants already provided by strict mode (including as intermediate links), successful later declarations and independently accepted alternative bodies. "
           "The score is dependency exposure, not a promise that one fix will make every dependent pass. "
           "Rankings overlap. Ties prefer more direct users, then earlier source order.")
    for d in ds:
        ranking = d["strict_blockers"]
        yield f"**{d['module']}** — top 20 by unique later affected declarations."
        if ranking["ranked"]:
            yield table([["Line", "Failed command / representative constant", "Strict diagnostic", "Missing constants",
                          "Later affected", "Direct", "Reached / not reached", "Example later dependent"],
                         *[[x["line"], x["command"], x["status"], len(x["seeds"]), x["later"], x["direct"],
                            f"{x['reached']} / {x['not_reached']}", x["examples"][0]]
                           for x in ranking["ranked"][:20]]])
        else:
            yield "No mapped failed command has a later affected dependent in this file."
        if ranking["unmapped_offsets"]:
            yield f"{len(ranking['unmapped_offsets'])} strict failure(s) could not be assigned to a Lean command."
    yield "## Strict: leading causes by number of declarations"
    yield ("Each named Lean constant contributes its first reported blocker or comparison failure once. "
           "The ranking shows the top 20 per file. Unreached constants have no individual diagnosis; "
           "their count and the first unmatched command failure are shown separately.")
    for d in ds:
        causes = d["declaration_causes"]
        yield (f"**{d['module']}**: {sum(c['declarations'] for c in causes)} attributed; "
               f"{d['counts']['not reached']} not reached.")
        if causes:
            yield table([["First observed cause", "Declarations"],
                         *[[c["result"] + (": " + c["reason"] if c["reason"] else ""), c["declarations"]]
                           for c in causes[:20]]])
        else:
            yield "No blocker was attributed to a named declaration."
    yield "The following are the 20 most frequent strict unsupported reasons per file (or all if fewer). Counts are command occurrences, including unnamed commands; they need not equal the number of unsupported constants."
    for d in ds:
        yield "**" + d["module"] + "**: " + ("; ".join(f"{n} × `{k}`" for k, n in
            d["unsupported_commands"]) or "none") + "."
    yield "## End-to-end time\n"
    yield "Five fresh processes per file for each of Lean, strict Löb, and recovery Löb, rotating their order; CPU is child user + system time. Timings are milliseconds. A partial attempt includes the process startup, imports and work until the driver exits; it is not the time to elaborate the file. A speed comparison requires all terms to match up to binder names and let nondep flags and matching term evidence on every timed run."
    rows = [["Module", "Matched strict / recovery / total", "Lean CPU / wall", "Strict CPU / wall", "Recovery CPU / wall", "1m load before → after", "Comparable"]]
    for d in ds:
        times = d["median_ms"]
        def elapsed(s):
            return " / ".join(ms(times[s][k]) for k in ("cpu_ms", "wall_ms")) if s in times else "—"
        rows.append([d["module"], f"{same(d)} / {same(d['recovery'])} / {d['total']}", elapsed("lean"), elapsed("loeb"), elapsed("recovery"),
                    f"{d['load_before'][0]:.1f} → {d['load_after'][0]:.1f}",
                    "yes" if d["speed_comparable"] else "no"])
    yield table(rows)
    yield "Lean phase values are from a separate instrumented run; Löb phases are medians of sums reported during the timed runs. Events may overlap or be nested; they do not sum to CPU or wall time. A dash means the phase was not reported. Earlier drivers charged failed imports to elaboration."
    rows = [["Module", "Lean import / parse / elaborate / kernel", "Strict import / parse / elaborate / kernel",
             "Recovery import / parse / elaborate / kernel"]]
    for d in ds:
        rows.append([d["module"], " / ".join(ms(d["profile"]["phases_ms"].get(k)) for k in
                    ("import", "parsing", "elaboration", "type checking")),
                    *[" / ".join(ms(m["median_loeb_phases_ms"].get(k)) for k in
                        ("import", "parse", "elaborate", "kernel")) for m in (d, d["recovery"])]])
    yield table(rows)
    yield "## What Lean executes in Mathlib\n"
    yield "Here a declaration is counted once per column, using named InfoTree parent contexts and the *executed* term/tactic handler. “Known code” counts registered tactic elaborators or macros whose declaration was not generated by Lean's auxiliary definition machinery. “Any expansion or tactic” also includes notation, declarative rules and rewrites recorded by term elaborators. The columns overlap."
    rows = [["Module", "Named contexts / constants", "Tactic handler", "External tactic handler", "Known code / all constants", "Any expansion or tactic / named contexts"]]
    for d in ds:
        if u := d.get("uses"):
            rows.append([d["module"], f"{u['contexts']} / {u['constants']}", u["tactics"], u["extensions"],
                         f"{u['known_code']} ({100*u['known_code']/u['constants']:.1f}%)",
                         f"{u['tactic_or_macro']} ({100*u['tactic_or_macro']/u['contexts']:.1f}%)"])
    yield table(rows)
    yield "Known code is a lower bound on observed Lean implementation use, not the fraction impossible without an interpreter. A generated macro rule may itself run Lean code, an unnamed command may introduce several constants, and Löb may implement a common handler directly. External means handlers defined in Mathlib, Batteries or Aesop; macros from those packages are not included in that column."
    rows = [["Module", "Interpretation / linting (ms)", "Top tactic execution kinds (ms)", "Top linter/extension-related interpreted routine (ms)"]]
    for d in ds:
        if "uses" not in d:
            continue
        prof = d["profile"]
        ext = prof["top_extension_related_interpretation_ms"][:1]
        rows.append([d["module"], " / ".join(ms(prof["phases_ms"].get(k)) for k in ("interpretation", "linting")),
                    ", ".join(f"{k.removeprefix('Lean.Parser.Tactic.')} {ms(v)}" for k,v in prof["top_tactics_ms"][:3]),
                    ", ".join(f"`{k}` {ms(v)}" for k,v in ext) or "—"])
    yield table(rows)
    yield "Routine times sum profiler events with the same name. The extension column selects interpreted names containing Ext, Linter, lint or tacticAnalysis; it is not an exhaustive measure of extension costs."


def write_rankings(path, ds):
    fields = ("module", "rank", "line", "start", "command", "status", "later", "direct",
              "reached", "not_reached", "seeds", "examples")
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for d in ds:
            for rank, row in enumerate(d["strict_blockers"]["ranked"], 1):
                writer.writerow(dict(row, module=d["module"], rank=rank,
                                     seeds=json.dumps(row["seeds"], ensure_ascii=False),
                                     examples=json.dumps(row["examples"], ensure_ascii=False)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    ap.add_argument("--ranking-csv", type=Path, help="write every positive strict command ranking")
    args = ap.parse_args()
    ds = [json.loads((args.directory/(m+".json")).read_text()) for m in MODULES]
    if args.ranking_csv:
        write_rankings(args.ranking_csv, ds)
    print("\n\n".join(measure_tables(ds)))


if __name__ == "__main__":
    main()
