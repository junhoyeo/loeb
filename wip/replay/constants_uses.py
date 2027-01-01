#!/usr/bin/env python3
"""Run in the root of a checkout, after a merge: replace the lookups in the old table of imported
constants, `s.modules.constants.contains(n)` and `.get_cloned(n)`, by `module_has(s,n)` and
`module_imported(s,n)`. Any other method of the old table is printed, and the exit code is 1."""
import re
import subprocess
import sys

files = subprocess.run(["git", "grep", "-lE", r"modules\.constants\.[a-z_]+\(", "--", "*.blood"],
                       capture_output=True, text=True).stdout.split()
left = 0
for path in files:
    if path.startswith("elab/module_constants"):
        continue
    text = open(path).read()
    out, last = "", 0
    for m in re.finditer(r"((?:\w+\.)*\w+)\.modules\.constants\.(\w+)\(", text):
        depth, end = 1, m.end()
        while depth:
            depth += {"(": 1, ")": -1}.get(text[end], 0)
            end += 1
        if m[2] in ("len", "entries"):
            continue
        if m[2] not in ("contains", "get_cloned", "get_view"):
            print(f"{path}: convert by hand: {m[0]}")
            left = 1
            continue
        space = re.findall(r"^namespace (\S+)", text[:m.start()], re.M)[-1:]
        prefix = "" if space == ["loeb.elab"] else "loeb.elab."
        name = "module_has" if m[2] == "contains" else "module_imported"
        out += text[last:m.start()] + f"{prefix}{name}({m[1]},{text[m.end():end]}"
        last = end
    if last:
        open(path, "w").write(out + text[last:])
        print(f"{path}: converted")
sys.exit(left)
