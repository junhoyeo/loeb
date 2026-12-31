"""Check the installed Lean exporter and the real audit CLI as one pipeline."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SAMPLES = [
    "keep", "via", "zero", "recorded", "ordinary", "numeral", "transparent",
    "covered", "addition", "order", "sum", "increasing", "cast", "explicit",
    "conversion", "indirect",
]


def verify(binary, toolchain, directory):
    def lean(*args):
        return subprocess.run(
            ["elan", "run", f"leanprover/lean4:v{toolchain}", *args],
            cwd=directory, env={**os.environ, "LEAN_PATH": str(directory)},
            stdout=subprocess.PIPE, check=True,
        ).stdout

    def export(module, names, filename):
        path = directory / filename
        path.write_bytes(lean("leanexport", module, "--", *("AuditDemo." + n for n in names)))
        lean("leanchecker", "--from-export", path.name)
        return path

    for module in ("Samples", "Previous"):
        # Separate environments: the two modules deliberately reuse names.
        src = module + ".lean"
        (directory / src).write_bytes((HERE / src).read_bytes())
        lean("lean", "-o", module + ".olean", src)
    samples = export("Samples", SAMPLES, "samples.ndjson")
    prior = export("Previous", ["numeral", "recorded", "keep"], "prior.ndjson")

    def audit(name, code, *args, source=samples):
        run = subprocess.run(
            [binary, "audit", source, "--decl", "AuditDemo." + name, "--json", *args],
            capture_output=True, text=True, check=False,
        )
        if run.returncode != code:
            raise AssertionError(f"{name}: expected exit {code}, got {run.returncode}: {run.stdout} {run.stderr}")
        out = json.loads(run.stdout)
        if code == 3:
            assert out["error"]
        else:
            assert out["schema"] == 1
            assert out["artifact"]["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
            assert out["artifact"]["target"] == "AuditDemo." + name
        return out

    # Independently generated, small, directly runnable README examples.
    for n in ("via", "numeral"):
        path = export("Samples", [n], n + ".ndjson")
        if toolchain == "4.35.0":
            assert path.read_bytes() == (HERE / path.name).read_bytes(), path.name

    for name, rule, expected, actual in [
        ("numeral", "OfNat.ofNat", "7", "0"), ("addition", "HAdd.hAdd", "5", "2"),
        ("order", "LT.lt", "false", "true"), ("cast", "Coe.coe", "2", "0"),
    ]:
        report = audit(name, 1)
        # The proof is valid: it proves another statement than the text suggests.
        assert report["replay"]["status"] == "Accepted" and not report["axioms"]
        [change] = [f for f in report["findings"] if f["status"] == "Different"]
        assert (change["rule"], change["expected"], change["actual"]) == (rule, expected, actual)
        assert change["instance"] and change["path"] and change["trace"]

    for name in ("ordinary", "transparent", "sum", "increasing", "conversion"):
        report = audit(name, 0)
        assert report["findings"] and all(f["status"] == "Match" for f in report["findings"])
        assert report["replay"]["status"] == "Accepted"
    for name in ("covered", "explicit"):
        report = audit(name, 2)
        assert report["coverage"]["unresolved"] == 1 and report["replay"]["status"] == "Accepted"

    assert audit("via", 0)["declarations"] == 2  # Unrelated axioms must not count.
    assert audit("zero", 0)["reduced_equation"] == "0 = 0"
    report = audit("indirect", 1)
    assert report["axioms"] == ["AuditDemo.premise"] and report["replay"]["status"] == "Unsupported"
    assert audit("keep", 0, "--against", prior)["comparison"]["status"] == "Match"
    assert audit("via", 0, "--against", prior, "--against-decl", "AuditDemo.keep")["comparison"]["status"] == "Match"
    for name in ("recorded", "numeral"):
        report = audit(name, 1, "--against", prior)
        assert report["comparison"]["status"] == "Different"
        assert report["reference"]["sha256"] == hashlib.sha256(prior.read_bytes()).hexdigest()
        if name == "numeral":
            assert report["reduced_equation"] == "0 = 0"

    # A matching statement cannot conceal an ill-typed proof dependency.
    rows = [json.loads(line) for line in (directory / "via.ndjson").read_bytes().splitlines()]
    dependency = next(row["thm"] for row in rows if "thm" in row)
    dependency["value"] = dependency["type"]
    broken = directory / "broken.ndjson"
    broken.write_text("".join(json.dumps(row) + "\n" for row in rows))
    rejected = audit("via", 1, "--against", samples, source=broken)
    assert rejected["comparison"]["status"] == "Match" and rejected["replay"]["status"] == "Rejected"
    audit("missing", 3)
    audit("count", 3)
    audit("via", 3, "--against", prior)
    print(f"Lean {toolchain}: audit CLI passed on {len(SAMPLES)} targets, reference comparisons and invalid inputs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--loeb", type=Path, default=Path(".build/loeb"))
    parser.add_argument("--toolchain", choices=["4.35.0", "4.37.1"], default="4.35.0")
    opts = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="loeb-audit-") as tmp:
        verify(opts.loeb.resolve(), opts.toolchain, Path(tmp))
