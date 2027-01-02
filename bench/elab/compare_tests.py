"""An actual Lean oracle against deliberately incorrect frontend output."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import compare
from type_audit import ALARM, EQUAL, CASCADE, UNKNOWN, classify_types
from blockers import rank_blockers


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
            result = check(changed)
            self.assertEqual(result["counts"]["different type"], 1)
            self.assertEqual(result["type_audit"][0]["category"], EQUAL)
            self.assertFalse(result["all_same"])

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

    def test_let_nondep(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "LetFlags.lean"
            names = ["unchanged", "flag", "both", "boundType", "boundValue", "body", "badFlag", "noFlag"]
            file.write_text("".join(f"def {n} (x : Nat) : Nat := let y := Nat.succ x; y\n" for n in names)
                            + "axiom flagInType : (let T := Nat; T)\n")
            commands = []
            for record in compare.lean([file, "LetFlags"]):
                name = record["name"]
                let, = [node for node in record["nodes"] if node[0] == "let"]
                if name != "unchanged":
                    let[5] = not let[5]
                if name == "both":
                    let[1] = ["renamed"]
                elif name in ("boundType", "boundValue", "body"):
                    # Change exactly one child as well as the flag. All references
                    # are earlier nodes; none of the three changes is flag-only.
                    field = {"boundType": 2, "boundValue": 3, "body": 4}[name]
                    replacement = let[2 if field != 2 else 3]
                    self.assertNotEqual(let[field], replacement)
                    let[field] = replacement
                elif name == "badFlag":
                    let[5] = 1
                elif name == "noFlag":
                    let.pop()
                commands.append(dict(name=name, status="ok", declarations=[record]))
            evidence = Path(tmp) / "stream"
            evidence.write_text("\n".join(map(json.dumps, commands)))
            r = compare.report(file, "unused", evidence=evidence)
            results = {row["name"]: row["result"] for row in r["declarations"]}
            self.assertEqual(results["unchanged"], compare.EXACT)
            self.assertEqual(results["flag"], compare.NONDEP)
            self.assertEqual(results["flagInType"], compare.NONDEP)
            self.assertEqual(results["both"], compare.RENAMED_NONDEP)
            for n in ("boundType", "boundValue", "body"):
                self.assertNotIn(results[n], compare.SAME_TERMS)
            for n in ("badFlag", "noFlag"):
                self.assertEqual(results[n], "error")

    def test_missing_generated(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "Generated.lean"
            file.write_text("namespace Generated\n"
                            "theorem beq_ext (a b : Nat) (h : a = b) : a = b := h\n"
                            "attribute [ext] beq_ext\nend Generated\n")
            reference = compare.lean([file, "Generated"])
            by_name = {r["name"]: r for r in reference}
            source, sibling = "Generated.beq_ext", "Generated.beq_ext_iff"
            self.assertEqual(set(by_name), {source, sibling})
            emit = dict(name=source, status="ok", names=[source], declarations=[by_name[source]])
            entry = dict(declaration=source, attribute="ext", name=sibling, status="unsupported: ext iff")
            attr = dict(name="", status="ok", names=[], declarations=[], missing_generated=[entry])
            evidence = Path(tmp) / "stream"
            evidence.write_text("\n".join(map(json.dumps, [emit, attr])))
            report = compare.report(file, "unused", evidence=evidence)
            self.assertEqual(report["missing_generated"], [entry])
            self.assertEqual(report["unsupported_commands"], [])
            self.assertEqual(report["unsupported"], [("ext iff", 1)])
            self.assertEqual(report["counts"][compare.EXACT], 1)
            self.assertFalse(report["all_same"])

            def verdicts(cmds):
                rows, _, diagnostics = compare.compare(reference, cmds, self.fail)
                return {r["name"]: r["result"] for r in rows}, diagnostics

            # Missing names never become an extra constant or get guessed from the attribute.
            for n in (None, "Generated.absent"):
                unknown = dict(entry, name=n)
                results, diagnostics = verdicts([dict(emit, missing_generated=[unknown])])
                self.assertEqual(results, {source: compare.EXACT, sibling: "not reached"})
                self.assertEqual(diagnostics, [unknown])
            self.assertEqual(verdicts([emit]), ({source: compare.EXACT, sibling: "not reached"}, []))
            # Listing a missing name alongside the source must not synthesize an evidence record.
            results, _ = verdicts([dict(emit, names=[source, sibling], missing_generated=[entry])])
            self.assertEqual(results, {source: compare.EXACT, sibling: "unsupported"})
            both = dict(emit, names=[source, sibling], declarations=reference)
            for cmds in ([attr, both], [both, attr]):
                self.assertEqual(verdicts(cmds)[0], {source: compare.EXACT, sibling: "error"})
            with self.assertRaises(ValueError):
                compare.split_stream([dict(attr, missing_generated=[dict(entry, status="ok")])], file)

    def test_later_dependency_impact(self):
        # Two unavailable siblings A/B, a retained sibling P, a diamond
        # (A -> X,Y -> Z), a successful user and an unrelated later failure.
        uses = {"A": [], "B": [], "P": [], "X": ["A"], "Y": ["A", "B"], "Z": ["X", "Y"],
                "Ok": ["A"], "Other": ["P", "Ok"]}
        reference = [dict(name=n, id=[n], meta=["theorem"],
                          nodes=[["const", [dep], []] for dep in ds]) for n, ds in uses.items()]
        origins = [dict(start=i*10, end=i*10+8, names=ns) for i, ns in enumerate(
            [["A", "B", "P"], ["X"], ["Y"], ["Z"], ["Ok"], ["Other"]])]
        rows = [dict(name=n, result=("same term" if n == "Ok" else "not reached" if n == "Z"
                                     else "unsupported")) for n in uses]
        cmd = dict(start=0, end=8, name="A", status="unsupported: test", declarations=[{"name":"P","nodes":[]}])
        succeeded = dict(start=40, end=48, name="Ok", status="ok", declarations=[{"name":"Ok","nodes":[]}])
        ranked = rank_blockers(reference, origins, [cmd, succeeded], rows, b" " * 60)["ranked"]
        self.assertEqual(len(ranked), 1)
        top = ranked[0]
        self.assertEqual(top["seeds"], ["A", "B"])
        self.assertEqual((top["direct"], top["later"], top["reached"], top["not_reached"]), (2, 3, 2, 1))

    def test_type_defeq_and_failed_autobinder(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/"Conversion.lean"
            file.write_text("abbrev Alias := Nat\ndef deltaProbe : Nat := 0\n"
                            "axiom Missing : Type\naxiom usesMissing : Missing → Missing\n")
            mod = "Conversion"
            reference = compare.lean([file,mod])
            by_name = {r["name"]:r for r in reference}
            delta = copy.deepcopy(by_name["deltaProbe"])
            delta["type"] = len(delta["nodes"])
            delta["nodes"].append(["const",["Alias"],[]])
            uses = copy.deepcopy(by_name["usesMissing"])
            uses.update(type=4,nodes=[["zero"],["succ",0],["sort",1],["bvar",0],
                                      ["pi",["Missing"],"implicit",2,3]])
            cmds = [dict(name="Missing",status="unsupported: test",start=1),
                    dict(name="deltaProbe",status="ok",start=2,declarations=[delta]),
                    dict(name="usesMissing",status="ok",start=3,declarations=[uses])]
            check=lambda: {v["name"]:v for v in compare.audit_types(
                file,mod,{"deltaProbe","usesMissing"},cmds,reference)}
            audit=check()
            self.assertEqual(audit["deltaProbe"]["category"],EQUAL)
            self.assertEqual(audit["usesMissing"]["category"],CASCADE)
            self.assertEqual(audit["usesMissing"]["witness"],"Missing")
            cmds[0]["start"]=9  # A later failure cannot explain an earlier type.
            self.assertEqual(check()["usesMissing"]["category"],ALARM)

        # Never interpret a timeout or missing target name as a kernel 'false'.
        target = {"id":["x"],"meta":["axiom"]}
        kernel = dict(kernel="check error",detail="timeout",reference_type_constants=[],
                      candidate_type_constants=[],reference_implicit=[],candidate_implicit=[])
        self.assertEqual(classify_types({"x":target},{"x":kernel},{"x":0},{})[0]["category"],UNKNOWN)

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
                    cmd.update(status="unsupported: test feature", names=[n, "sibling"],
                               declarations=[r, {"name": "sibling"}])
                elif n in ("sibling", "unseen"):
                    continue
                rows.append(cmd)
            evidence = Path(tmp) / "stream"
            evidence.write_text("\n".join(map(json.dumps, rows)))
            r = compare.report(file, "unused", evidence=evidence, trust_olean=True)
            self.assertEqual(r["restored_names"], ["sibling"])
            self.assertFalse(r["all_same"])
            self.assertEqual(r["import_ms"], .25)
            actual = {x["name"]: x["result"] for x in r["declarations"]}
            self.assertEqual(actual, dict(gold=compare.EXACT, other=compare.CHECKED,
                badType="different type", badValue="error", missing="error",
                unimplemented="unsupported", sibling="unsupported", unseen="not reached", cycle="error"))
            self.assertEqual(r["unsupported"], [("test feature", 2)])
            self.assertEqual([(v["name"],v["category"]) for v in r["type_audit"]], [("badType",ALARM)])
            causes = r["declaration_causes"]
            self.assertEqual(causes[0], dict(result="unsupported", reason="test feature", declarations=2))
            self.assertEqual(sum(c["declarations"] for c in causes), 6)


if __name__ == "__main__":
    unittest.main()
