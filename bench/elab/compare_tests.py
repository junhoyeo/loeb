"""An actual Lean oracle against deliberately incorrect frontend output."""
import json
from pathlib import Path
import tempfile
import unittest
import compare


class WrongResults(unittest.TestCase):
    def test_differential(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "Probe.lean"
            names = "gold other badType badValue missing unimplemented sibling unseen cycle".split()
            file.write_text("".join(f"def {n} : Nat := 0\n" for n in names))
            reference = {r["name"]: r for r in compare.lean([file, "Probe"])}
            self.assertEqual(set(reference), set(names))
            rows = [{"file": str(file), "import_ms": 0.25}]
            for n, r in reference.items():
                cmd = dict(name=n, status="ok", declarations=[r])
                if n == "other":
                    r["nodes"].append(["nat", 7])
                    r["value"] = len(r["nodes"]) - 1
                elif n == "badType":
                    r["type"] = r["value"]
                elif n == "badValue":
                    r["value"] = r["type"]
                elif n == "cycle":
                    r["nodes"].append(["const", ["cycle"], []])
                    r["value"] = len(r["nodes"]) - 1
                elif n == "missing":
                    del cmd["declarations"]
                    cmd["kernel_accepted"] = True
                elif n == "unimplemented":
                    cmd.update(status="unsupported: test feature", names=[n, "sibling"])
                elif n in ("sibling", "unseen"):
                    continue
                rows.append(cmd)
            evidence = Path(tmp) / "stream"
            evidence.write_text("\n".join(map(json.dumps, rows)))
            r = compare.report(file, "unused", evidence=evidence)
            self.assertFalse(r["all_same"])
            self.assertEqual(r["import_ms"], .25)
            actual = {x["name"]: x["result"] for x in r["declarations"]}
            self.assertEqual(actual, dict(gold=compare.EXACT, other=compare.CHECKED,
                badType="different type", badValue="error", missing="error",
                unimplemented="unsupported", sibling="unsupported", unseen="not reached", cycle="error"))
            self.assertEqual(r["unsupported"], [("test feature", 2)])


if __name__ == "__main__":
    unittest.main()
