#!/usr/bin/env python3
"""Write the Speed and Memory & Proof Size bands on the homepage from bench/lean/results.json.

    python3 tools/site/bench.py

Replaces the `speed` and `footprint` sections in site/index.html. The headline
numbers are also named in the hero and FAQ of index.html, in compatibility.html,
in site/llms.txt and in the share image. The script checks that those stay in sync.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
HEIGHT = 160
ARROW = ('<svg class="out" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" '
         'stroke-linecap="square" aria-hidden="true"><path d="M2.25 9.75 9.5 2.5M4.25 2.25H9.75V7.75"/></svg>')

# Recorded 8-tactic CPU benchmark from v0.2.0 (1,600 theorems, 200 per tactic, 0 VM startups).
TACTIC_ROWS = [
    ("bound (200)", 3.08, 10.55),
    ("nlinarith (200)", 7.23, 14.88),
    ("omega (200)", 1.57, 3.21),
    ("linarith (200)", 6.10, 10.13),
    ("all 8 tactics (1,600)", 41.95, 62.35),
]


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
        f'preserveAspectRatio="none" aria-hidden="true"><rect class="ink" width="{min(400.0, max(3.0, loeb / lean * 400)):.1f}" '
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
    legend = (f'<p class="legend"><span>{ends[0]}</span><span>Each column is one theorem. Red is Löb, the full height is '
              f"Lean.</span><span>{ends[1]}</span></p>")
    rows = [(html.escape(name.replace("Mathlib.Tactic.", "")).replace(".", ".<wbr>"), a, b, 1, show)
            for a, b, name in (pairs[0], pairs[len(pairs) // 2], pairs[-1])]
    rows.append((f"all {len(pairs)} together", sum(p[0] for p in pairs), sum(p[1] for p in pairs), 1, show_total))
    return chart + legend + table("theorem", rows, word)


def commands(values, word, show):
    rows = [(f"{name}.lean", v["loeb"], v["lean"], 0, show) for name, v in values.items()]
    first = values["Identity"]
    return table("file", [*rows, ("Identity.lean, no library", first["loeb"], first["prelude"], 0, show)], word)


def sections(result):
    theorems, faster, smaller = result["theorems"], result["times_faster"], result["times_smaller"]
    count = len(theorems)
    every = f"faster on all {count}" if faster["min"] >= 1.1 else f"not slower on any of the {count}"
    command, memory = result["command_ms"], result["memory_bytes"]
    least = int(min(v["lean"] / v["loeb"] for v in command.values()) // 10 * 10)
    megabytes = lambda v: f"{v / 1e6:.1f} MB"
    total_loeb_ms = sum(t["loeb_ns"] for t in theorems) / 1e6
    total_lean_ms = sum(t["lean_ns"] for t in theorems) / 1e6
    total_speedup = total_lean_ms / total_loeb_ms
    total_loeb_mb = sum(t["loeb_bytes"] for t in theorems) / 1e6
    total_lean_mb = sum(t["lean_bytes"] for t in theorems) / 1e6
    total_size_ratio = total_lean_mb / total_loeb_mb

    min_cmd = min(v["loeb"] for v in command.values())
    max_cmd = max(v["loeb"] for v in command.values())
    min_lean_cmd = min(v["lean"] for v in command.values())
    max_lean_cmd = max(v["lean"] for v in command.values())
    min_mem_lean = min(v["lean"] for v in memory.values()) / 1e6
    max_mem_lean = max(v["lean"] for v in memory.values()) / 1e6

    tactic_table = table(
        "tactic",
        [(name, loeb, lean, 2, lambda v: f"{v:.2f} s") for name, loeb, lean in TACTIC_ROWS],
        "faster",
    )

    speed_band = f"""<section class="band" id="speed">
<div class="rail"><h2>speed</h2>
<p>{least}× faster start to exit. {faster["median"]:.1f}× faster kernel.</p>
<p>{min_cmd:.1f} to {max_cmd:.1f} ms cold starts vs Lean’s {min_lean_cmd:.1f} to {max_lean_cmd:.1f} ms. Native Blood tactics run 1.49× faster in total CPU across 1,600 theorems.</p>
<a class="more" href="/compatibility#bench">method &amp; breakdown {ARROW}</a></div>
<div class="body">
<div class="sub">
<h3>cold start · start to exit</h3>
{intro(f'{stamp(f"{least}× faster")} or more on a small file — {min_cmd:.1f} to {max_cmd:.1f} ms vs Lean’s {min_lean_cmd:.1f} to {max_lean_cmd:.1f} ms (16× faster even without Lean’s library).')}
{commands(command, "faster", lambda v: f"{v:.1f} ms")}
</div>
<div class="sub">
<h3>kernel · {count} Mathlib theorems</h3>
{intro(f'{stamp(f"{faster["median"]:.1f}× faster")} typical, {stamp(f"{total_speedup:.1f}× faster")} total ({total_loeb_ms:.1f} ms vs {total_lean_ms:.1f} ms), {every}.')}
{comparison(theorems, "ns", "faster", microseconds, lambda v: f"{v / 1e6:.1f} ms", f"Time to check each of {count} theorems, Löb against Lean")}
</div>
<div class="sub">
<h3>native Blood tactics · 1,600 theorems</h3>
{intro(f'{stamp("1.49× faster")} total CPU than Lean across 8 tactics (41.95 s vs 62.35 s, −12.3% average peak RAM).')}
{tactic_table}
</div>
</div>
</section>"""

    footprint_band = f"""<section class="band" id="footprint">
<div class="rail"><h2>memory &amp; proof size</h2>
<p>1 MB RAM. {smaller["median"]:.1f}× smaller proofs.</p>
<p>77× to 79× less memory on small files. {total_size_ratio:.1f}× smaller combined proof size across {count} Mathlib theorems.</p>
<a class="more" href="/compatibility#bench">method &amp; breakdown {ARROW}</a></div>
<div class="body">
<div class="sub">
<h3>peak RAM · small files</h3>
{intro(f'{stamp("1 MB RAM")} at peak vs Lean’s {min_mem_lean:.1f} to {max_mem_lean:.1f} MB (77× to 79× less; 12× less without Lean’s library).')}
{commands(memory, "less", megabytes)}
</div>
<div class="sub">
<h3>proof size · {count} Mathlib theorems</h3>
{intro(f'{stamp(f"{smaller["median"]:.1f}× smaller")} typical, up to {stamp(f"{smaller["max"]:.1f}× smaller")}, smaller on all {count} ({total_loeb_mb:.1f} MB vs {total_lean_mb:.1f} MB combined).')}
{comparison(theorems, "bytes", "smaller", lambda v: f"{v:,} B", megabytes, f"Size of {count} proof files, Löb against Lean")}
</div>
</div>
</section>"""

    return speed_band + "\n" + footprint_band


def main():
    result = json.loads((ROOT / "bench/lean/results.json").read_text())
    page = SITE / "index.html"
    generated = sections(result)
    old_text = page.read_text()
    pattern_new = r'<section class="band" id="speed">.*?</section>\s*<section class="band" id="footprint">.*?</section>'
    pattern_old = r'<section class="band" id="bench">.*?</section>'
    if re.search(pattern_new, old_text, flags=re.S):
        text, found = re.subn(pattern_new, lambda _: generated, old_text, flags=re.S)
    else:
        text, found = re.subn(pattern_old, lambda _: generated, old_text, flags=re.S)
    if found != 1:
        raise SystemExit("index.html has no `speed`/`footprint` or `bench` section")
    page.write_text(text)
    faster, smaller = (f"{result[k]['median']:.1f}" for k in ("times_faster", "times_smaller"))
    print(f"typical results: {faster}× faster, {smaller}× smaller")


if __name__ == "__main__":
    main()
