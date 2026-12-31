"""An actual Lean oracle against deliberately incorrect frontend output."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import compare


class WrongResults(unittest.TestCase):
    def test_binder_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "Binders.lean"
            file.write_text("def binderProbe {T : Type} (x y : T) : T := let answer := x; answer\n")
            original, = compare.lean([file, "Binders"])
            evidence = Path(tmp) / "stream"

            def check(record):
                evidence.write_text(json.dumps(dict(name=record["name"], names=[record["name"]],
                                                    status="ok", declarations=[record])))
                return compare.report(file, "unused", evidence=evidence)

            renamed = copy.deepcopy(original)
            seen = set()
            for node in renamed["nodes"]:
                if node[0] in {"lam", "let", "pi"}:
                    seen.add(node[0])
                    node[1] = ["shadow"]
            self.assertEqual(seen, {"lam", "let", "pi"})
            result = check(renamed)
            self.assertEqual(result["counts"][compare.RENAMED], 1)
            self.assertTrue(result["all_same"])
            self.assertFalse(result["first_differences"])

            changed = copy.deepcopy(renamed)
            changed["nodes"][changed["type"]][2] = "default"  # {T} becomes (T)
            self.assertEqual(check(changed)["counts"]["different type"], 1)

            changed = copy.deepcopy(renamed)
            local = next(row for row in changed["nodes"] if row[0] == "let")
            changed["nodes"].append(["bvar", 0])
            # Append a fresh let and lambda spine, keeping references child-first.
            def replace_body(i):
                row = changed["nodes"][i].copy()
                if row[0] == "let":
                    row[3] = len(renamed["nodes"])
                else:
                    self.assertEqual(row[0], "lam")
                    row[4] = replace_body(row[4])
                changed["nodes"].append(row)
                return len(changed["nodes"]) - 1
            self.assertNotEqual(changed["nodes"][local[3]], ["bvar", 0])
            changed["value"] = replace_body(changed["value"])
            result = check(changed)
            self.assertEqual(result["counts"][compare.CHECKED], 1)
            self.assertFalse(result["all_same"])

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
