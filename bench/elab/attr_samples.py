"""Draw the module samples used to measure the Mathlib attributes.

    attr_samples.py MATHLIB_ROOT OUT_DIR

writes one list per sample, a module per line, for the runner
`blood build loeb.attribute_corpus.main`. The lists in bench/elab/attr_samples
were drawn from Mathlib v4.35.0 with the seeds below.
"""
import os
import random
import re
import sys


def modules(root, pattern, skip):
    found = []
    for folder, _, files in os.walk(os.path.join(root, "Mathlib")):
        for name in files:
            path = os.path.join(folder, name)
            module = os.path.relpath(path, root)[:-5].replace(os.sep, ".")
            if name.endswith(".lean") and not module.startswith(skip):
                with open(path, encoding="utf-8") as text:
                    if re.search(pattern, text.read()):
                        found.append(module)
    return sorted(found)


def samples(root):
    simps = modules(root, r"simps", "Mathlib.Tactic.Simps")
    first = random.Random(1).sample(simps, 200)
    rest = [m for m in simps if m not in set(first)]
    yield "simps_1", first
    yield "simps_2", random.Random(2).sample(rest, 200)
    for name, pattern in (
        ("to_additive", r"to_additive"),
        ("to_dual", r"to_dual"),
        ("reassoc", r"\breassoc\b(?!_of)"),
        ("elementwise", r"\belementwise\b(?!_of)"),
        ("map", r"(?m)^(?!.*simps)(?:@\[|attribute \[)(?:.*[ (])?map(?: \(attr|\]|,)"),
    ):
        drawn = modules(root, pattern, "Mathlib.Tactic")
        random.Random(11).shuffle(drawn)
        yield f"{name}_1", drawn[:40]
        if len(drawn) > 40:
            yield f"{name}_2", drawn[40:80]


def main():
    root, out = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    for name, drawn in samples(root):
        with open(os.path.join(out, name + ".txt"), "w", encoding="utf-8") as text:
            text.write("\n".join(drawn) + "\n")
        print(name, len(drawn))


if __name__ == "__main__":
    main()
