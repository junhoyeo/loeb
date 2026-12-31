"""Run with python3 bench/replay/all_tests.py."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import all_run as a

COUNTS = {"axiom": 0, "def": 1, "thm": 1, "opaque": 0, "quot": 0, "induct": 0, "ctor": 0, "rec": 0}


def output(*rows, own=2, accepted=2):
    totals = dict(module="M", own=own, accepted=accepted, rejected=0, unsupported=own - accepted,
                  skipped_unsafe=0, skipped_partial=0)
    return "\n".join(json.dumps(r) for r in (*rows, {"totals": totals}))


class AllRunTests(unittest.TestCase):
    def test_lean_comes_first_and_imports_before_their_users(self):
        modules = {n: {"imports": [[i, 0, 1, 0] for i in deps]} for n, deps in
                   {"Aesop": ["Init"], "Mathlib.B": ["Mathlib.A"], "Mathlib.A": ["Aesop", "Lean.X"],
                    "Lean.X": ["Init"], "Init": []}.items()}
        self.assertEqual(a.depth_order(modules), ["Init", "Lean.X", "Aesop", "Mathlib.A", "Mathlib.B"])

    def test_a_theorem_taken_as_an_axiom_is_not_complete(self):
        rows = [{"name": "d", "kind": "definition", "accepted": True}, {"name": "t", "kind": "theorem", "accepted": True}]
        good = a.read_replay("M", 0, output(*rows), "")
        self.assertEqual(a.compare_counts(good, {"counts": COUNTS})["status"], "complete")
        rows[1]["kind"] = "axiom"
        wrong = a.read_replay("M", 0, output(*rows), "")
        self.assertEqual(a.compare_counts(wrong, {"counts": COUNTS})["status"], "count differs")
        few = a.read_replay("M", 0, output(rows[0], own=1, accepted=1), "")
        self.assertEqual(a.compare_counts(few, {"counts": COUNTS})["status"], "count differs")

    def test_a_failure_keeps_its_cause_and_a_cut_output_is_an_error(self):
        rows = [{"name": "d", "kind": "definition", "rejected": "Error.TypeMismatch"},
                {"name": "t", "kind": "theorem", "unsupported": "depends on e, which was unsupported: depends on d, which was rejected: Error.TypeMismatch"}]
        row = a.read_replay("M", 1, output(*rows, accepted=0), "")
        self.assertEqual(row["status"], "rejected")
        self.assertEqual(row["failures"][1]["error"], "Error.TypeMismatch")
        self.assertEqual(row["failures"][1]["blocked_by"], "e")
        self.assertEqual(a.read_replay("M", 0, json.dumps(rows[0]), "")["status"], "error")

    def test_the_quiet_file_never_holds_the_run_for_longer_than_its_limit(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "QUIET"
            self.assertEqual(a.pause_until(path, 1000), 0)
            path.write_text("1300 speed\n")
            self.assertEqual(a.pause_until(path, 1000), 1300)
            path.write_text("999999\n")
            self.assertEqual(a.pause_until(path, 1000), 1000 + a.PAUSE_AT_MOST)
            path.write_text("speed\n")
            os.utime(path, (900, 900))
            self.assertEqual(a.pause_until(path, 1000), 900 + a.PAUSE_AT_MOST)

    def test_limits_a_pause_and_going_on_after_the_end(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            engine = root / "engine"
            engine.write_text("""#!/bin/sh
case $1 in
  Spin) while :; do :; done;;
  *) echo '{"totals":{"module":"'$1'","own":0,"accepted":0,"rejected":0,"unsupported":0,"skipped_unsafe":0,"skipped_partial":0}}';;
esac
""")
            engine.chmod(0o755)
            none = dict.fromkeys(COUNTS, 0)
            (root / "plan.json").write_text(json.dumps({"roots": [d], "modules": {
                n: {"imports": [], "counts": none} for n in ("Ok", "Spin")}}))
            (root / "QUIET").write_text(f"{int(time.time()) + 2}")
            command = [sys.executable, a.__file__, str(root / "plan.json"), "--binary", str(engine), "--out",
                       str(root / "out"), "--commit", "x", "--cpu", "1", "--quiet-file", str(root / "QUIET")]
            start = time.monotonic()
            subprocess.run([*command, "--limit", "1"], check=True, stdout=subprocess.DEVNULL)
            self.assertGreater(time.monotonic() - start, 0.9)
            again = subprocess.run(command, check=True, capture_output=True, text=True).stdout
            self.assertIn("2 modules, 1 done", again)
            rows = a.load(root / "out" / "results.jsonl")
            self.assertEqual({n: r["status"] for n, r in rows.items()}, {"Ok": "complete", "Spin": "time"})


if __name__ == "__main__":
    unittest.main()
