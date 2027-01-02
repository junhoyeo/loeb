#!/usr/bin/env python3
"""Write the comparison with Lean on the homepage from bench/lean/results.json.

    python3 tools/site/bench.py

Replaces the section with the id `bench` in site/index.html. The typical results
are also named in the hero and the FAQ of index.html, in the descriptions of both
pages, in site/llms.txt and in the share image. The script lists the places that
still name another number.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
HEIGHT = 160
# The version that bench/lean/results.json measures. Change it together with the results.
VERSION = "0.1.1"
ARROW = ('<svg class="out" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" '
         'stroke-linecap="square" aria-hidden="true"><path d="M2.25 9.75 9.5 2.5M4.25 2.25H9.75V7.75"/></svg>')
TABS = [("vs-kernel", "kernel"), ("vs-size", "proof size"), ("vs-command", "command"), ("vs-memory", "memory")]


def stamp(text):
    return f'<span class="stamp">{text}</span>'


def intro(text):
    return f'<p class="try">{text}</p>'


def microseconds(ns):
    return f"{ns / 1000:.0f} µs" if ns >= 1e5 else f"{ns / 1000:.1f} µs"


def gain(ratio, digits, word):
    return "about the same" if ratio < 1.05 else f"{ratio:.{digits}f}× {word}"


def table(first, rows, word):
    """Rows are (name, Löb, Lean, decimals of the ratio, format)."""
    body = "".join(
        f'<tr><th scope="row">{name}</th><td class="wide"><svg class="bar" viewBox="0 0 400 14" '
        f'preserveAspectRatio="none" aria-hidden="true"><rect class="ink" width="{max(3, loeb / lean * 400):.1f}" '
        f'height="14"/></svg></td><td class="red">{gain(lean / loeb, digits, word)}</td>'
        f"<td>{show(loeb)}</td><td>{show(lean)}</td></tr>"
        for name, loeb, lean, digits, show in rows)
    return (f'<table class="bench"><thead><tr><th scope="col">{first}</th><th scope="col" class="wide"><span class="ends">'
            '<span class="red">Löb</span><span>Lean (100%)</span></span></th><th></th><th scope="col">Löb</th>'
            f'<th scope="col">Lean</th></tr></thead><tbody>{body}</tbody></table>')


def comparison(theorems, unit, word, show, show_total, label):
    """One column for each theorem, then the least, typical and best result and the total."""
    pairs = sorted(((t[f"loeb_{unit}"], t[f"lean_{unit}"], t["name"]) for t in theorems), key=lambda p: p[1] / p[0])
    columns = "".join(f"M{i * 5} {HEIGHT}v-{a / b * HEIGHT:.1f}h4v{a / b * HEIGHT:.1f}z" for i, (a, b, _) in enumerate(pairs))
    chart = (f'<svg class="columns" viewBox="0 0 {len(pairs) * 5 - 1} {HEIGHT}" preserveAspectRatio="none" role="img" '
             f'aria-label="{label}"><path class="ink" d="{columns}"/></svg>')
    ends = [f"{b / a:.1f}×" for a, b, _ in (pairs[0], pairs[-1])]
    legend = (f'<p class="legend"><span>{ends[0]}</span><span>each column is one theorem. red is Löb, the full height is '
              f"Lean.</span><span>{ends[1]}</span></p>")
    rows = [(html.escape(name.replace("Mathlib.Tactic.", "")).replace(".", ".<wbr>"), a, b, 1, show)
            for a, b, name in (pairs[0], pairs[len(pairs) // 2], pairs[-1])]
    rows.append((f"all {len(pairs)} together", sum(p[0] for p in pairs), sum(p[1] for p in pairs), 1, show_total))
    return chart + legend + table("theorem", rows, word)


def commands(values, word, show):
    rows = [(f"{name}.lean", v["loeb"], v["lean"], 0, show) for name, v in values.items()]
    first = values["Identity"]
    return table("file", [*rows, ("Identity.lean, no library", first["loeb"], first["prelude"], 0, show)], word)


def section(result):
    theorems, faster, smaller = result["theorems"], result["times_faster"], result["times_smaller"]
    count = len(theorems)
    # Runs differ by a few percent, so a ratio close to 1 is not called faster.
    every = f"faster on all {count}" if faster["min"] >= 1.1 else f"not slower on any of the {count}"
    command, memory = result["command_ms"], result["memory_bytes"]
    least = int(min(v["lean"] / v["loeb"] for v in command.values()) // 10 * 10)
    megabytes = lambda v: f"{v / 1e6:.1f} MB"
    typical_time, typical_size = (stamp(f"{v:.1f}× {w}") for v, w in ((faster["median"], "faster"), (smaller["median"], "smaller")))
    panels = {
        "vs-kernel": intro(f'{typical_time} for the typical theorem, and {every}.')
        + comparison(theorems, "ns", "faster", microseconds, lambda v: f"{v / 1e6:.1f} ms", f"Time to check each of {count} theorems, Löb against Lean"),
        "vs-size": intro(f'{typical_size} for the typical theorem, and smaller for all {count}.')
        + comparison(theorems, "bytes", "smaller", lambda v: f"{v:,} B", megabytes, f"Size of {count} proof files, Löb against Lean"),
        "vs-command": intro(f'{stamp(f"{least}× faster")} or more on a small file, from start to exit. Lean spends most of that '
                            "loading its library, so the last row skips it.") + commands(command, "faster", lambda v: f"{v:.1f} ms"),
        "vs-memory": intro(f'{stamp("1 MB")} at its peak on a small file. Lean needs about {memory["Identity"]["lean"] / 1e6:.0f} MB, '
                           f'or {memory["Identity"]["prelude"] / 1e6:.0f} MB without its library.') + commands(memory, "less", megabytes),
    }
    tabs = "".join(f'<button type="button" role="tab" id="tab-{i}" aria-controls="{i}" aria-selected="{str(i == TABS[0][0]).lower()}">'
                   f"{name}</button>" for i, name in TABS)
    pages = "\n".join(f'<div id="{i}" role="tabpanel" aria-labelledby="tab-{i}">\n{panels[i]}\n</div>' for i, _ in TABS)
    return f"""<section class="band" id="bench">
<div class="rail"><h2>faster than Lean</h2>
<p>every Mathlib theorem that Löb can load, checked by Löb and by the kernel of Lean {result["lean"]}.</p>
<p>that is {count} of the {result["scanned"]:,} theorems in 12 modules. the others need features that Löb does not have yet.</p>
<p>measured with version {VERSION}.</p>
<a class="more" href="/compatibility#bench">how it was measured {ARROW}</a></div>
<div class="body">
<div class="tabs" role="tablist" aria-label="Comparisons with Lean" hidden>{tabs}</div><div class="pages">
{pages}
</div>
</div>
</section>"""


def main():
    result = json.loads((ROOT / "bench/lean/results.json").read_text())
    page = SITE / "index.html"
    text, found = re.subn(r'<section class="band" id="bench">.*?</section>', lambda _: section(result), page.read_text(), flags=re.S)
    if found != 1:
        raise SystemExit("index.html has no `bench` section")
    page.write_text(text)
    faster, smaller = (f"{result[k]['median']:.1f}" for k in ("times_faster", "times_smaller"))
    print(f"typical results: {faster}× faster, {smaller}× smaller")
    outside = {"index.html": text.replace(section(result), ""),
               **{n: (SITE / n).read_text() for n in ("compatibility.html", "llms.txt")}}
    for name, body in outside.items():
        for number, word in re.findall(r"(\d+(?:\.\d+)?)(?:×| times) (faster|smaller)", body):
            if number != (faster if word == "faster" else smaller):
                print(f"check site/{name}: {number} times {word}")


if __name__ == "__main__":
    main()
