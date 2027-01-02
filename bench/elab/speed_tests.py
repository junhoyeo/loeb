#!/usr/bin/env python3
"""python3 bench/elab/speed_tests.py"""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from speed import environment, lean_commands, offsets, own_ratio, verdict
from compare import HERE
from measure import MODULES
from speed_bases import flagged, kind, least, moved, search, spent
from speed_check import accepted, five, ratio, reason
from speed_commands import by_cause
from speed_gate import GROUPS, judge
from speed_report import mean


class Speed(unittest.TestCase):
    def test_verdicts(self):
        self.assertEqual(verdict(0, ""), ["accepted"])
        self.assertEqual(verdict(1, "/a/b.lean:10:57: omega could not"), ["rejected", 10])
        self.assertEqual(verdict(3, "not supported yet: x at 1:1"), ["unfinished"])

    def test_columns_are_characters(self):
        at = offsets("α b\nαβ c".encode())
        self.assertEqual(at({"line": 1, "column": 2}), 3)
        self.assertEqual(at({"line": 2, "column": 3}), 10)

    def test_lean_times_go_to_the_command_before_them(self):
        def message(line, data):
            return json.dumps({"data": data, "pos": {"line": line, "column": 0}})
        output = "\n".join([
            message(1, "elaboration took 2ms\ncompilation (IR) took 500us\n"),
            message(3, "type checking took 1ms\nlinting took 0.25ms\n"), "no JSON"])
        rows = lean_commands(output, b"def a\n\ndef b\n", [0, 7])
        self.assertEqual(rows[0], {"ms": 2.0, "extra": 0.5})
        self.assertEqual(rows[7], {"ms": 1.0, "extra": 0.25})

    def test_own_part_is_without_the_imports(self):
        m = {k: {"cpu_s": v} for k, v in
             {"loeb_elab": 1.5, "loeb_header": 1.0, "lean": 3.0, "lean_header": 2.0}.items()}
        self.assertEqual(own_ratio(m, "lean", "cpu_s"), .5)
        m["lean_header"]["cpu_s"] = 2.99
        self.assertIsNone(own_ratio(m, "lean", "cpu_s"))

    def test_mean_of_a_ratio_and_its_inverse(self):
        self.assertAlmostEqual(mean([4, .25]), 1)

    def test_packages_inside_or_beside_mathlib(self):
        with tempfile.TemporaryDirectory() as tmp:
            built = [Path(tmp, *p, ".lake/build/lib/lean") for p in (("m",), ("m", ".lake/packages/q"), ("b",))]
            for p in built:
                p.mkdir(parents=True)
            with patch.dict(os.environ, {"LEAN_PATH": ""}):
                self.assertEqual(environment(Path(tmp, "m"))["LEAN_PATH"], ":".join(map(str, built)))
            with patch.dict(os.environ, {"LEAN_PATH": "/given"}):
                self.assertEqual(environment(Path(tmp, "m"))["LEAN_PATH"], "/given")

    def test_a_command_belongs_to_its_largest_part(self):
        c = {"module": "A", "name": "x", "line": 1, "lean_ms": 1.0}
        slow = [{**c, "start": 0, "loeb_ms": 9.0}, {**c, "start": 5, "loeb_ms": 4.0}, {**c, "start": 7, "loeb_ms": 2.0}]
        groups = by_cause(slow, {"A": {0: {"native": 2.0, "vm_sync": 7.0}, 5: {"native": 3.0, "vm_sync": 1.0}}})
        self.assertEqual([(g["cause"], g["commands"], g["part_ms"], g["loeb_ms"]) for g in groups],
                         [("vm_sync", 1, 8, 9), ("native", 1, 5, 4), ("no trace", 1, 0, 2)])

    def test_only_a_large_and_slow_command_is_flagged(self):
        old = {k: {"ms": ms} for k, ms in {1: 80, 2: 100, 3: 20, 4: 9000}.items()}
        new = {k: {"ms": ms} for k, ms in {1: 120, 2: 149, 3: 90, 4: 8000, 5: 500}.items()}
        self.assertEqual(flagged(old, new), {1: (80, 120)})

    def test_the_least_time_counts(self):
        row = lambda ms: {"name": "x", "ms": ms}
        full = {"ok": {1: row(5), 9: row(7)}, "starts": [1, 4, 9], "failed": {4: "why"}}
        cut = {"ok": {1: row(3)}, "starts": [1], "failed": {}}
        self.assertEqual(least([cut, full]), {**full, "ok": {1: row(3), 9: row(7)}})
        self.assertEqual(full["ok"][1]["ms"], 5)

    def test_failed_commands_have_times_too(self):
        run = {"ok": {1: {"name": "x", "ms": 5}}, "starts": [1, 4], "failed": {4: "why"}, "failed_ms": {4: 20}}
        older = {"ok": {1: {"name": "x", "ms": 3}}, "starts": [1, 4], "failed": {4: "why"}}
        best = least([older, run, {**run, "failed_ms": {4: 12}}])
        self.assertEqual((best["ok"][1]["ms"], best["failed_ms"]), (3, {4: 12}))
        self.assertEqual([spent(best, k) for k in (1, 4)], [3, 15])

    def test_a_cost_that_moved(self):
        # An earlier command started the machine and failed; now it does not need it.
        self.assertTrue(moved({"old_ms": 3000, "new_ms": 10000, "spent_ms": [10500, 10100]}))
        self.assertFalse(moved({"old_ms": 300, "new_ms": 2900, "spent_ms": [9000, 11500]}))

    def test_accepted_needs_the_word_and_the_exit_code(self):
        self.assertTrue(accepted(0, "axioms: a\nchecked: F.lean\n"))
        self.assertFalse(accepted(0, "not checked: F.lean\n"))
        self.assertFalse(accepted(3, "checked: F.lean\n"))

    def test_reason_of_a_refusal(self):
        self.assertEqual(reason("exit 1: /a/B.lean:138:32: Unknown constant `List.x`"), (1, "Unknown constant …", 138))
        self.assertEqual(reason("exit 3: B.lean: not supported yet: registration of linter option linter.all at 23:1"),
                         (3, "registration of linter option", 23))
        self.assertEqual(reason("exit 3: B.lean: not supported yet: missing A.x for B.x: unsupported: "
                                "validation of attribute gcongr at 85:1"), (3, "validation of attribute gcongr", 85))
        self.assertEqual(reason("over 600 s"), (None, "over 600 s", None))

    def test_five_numbers(self):
        row = lambda file, group, tactics, ms, first=False: {
            "file": file, "group": group, "tactics": tactics, "first": first,
            "median": {"loeb_check": {"wall_s": ms, "instructions": 1}, "lean": {"wall_s": 1, "instructions": 2}}}
        rows = [row("a", "small", False, 2, True), row("b", "small", True, 9), row("Mathlib.C", "sample", True, 3),
                row("D", "sample", False, .5), row("E", "long", False, .1)]
        n = five(rows)
        self.assertEqual((n["small"]["file"], n["tactics_least"]["file"], n["tactics_most"]["file"]), ("a", "Mathlib.C", "b"))
        # The long files were chosen because Loeb finishes them.
        self.assertEqual([r["file"] for r in n["library"]], ["D"])
        self.assertEqual((ratio(rows[0], "instructions"), ratio(rows[2], "instructions")), (.5, None))

    def test_kind_of_a_command(self):
        self.assertEqual(kind("/-- a def -/\n@[simp, foo [a]] private\nnoncomputable abbrev x := 1"), "abbrev")
        self.assertEqual(kind("set_option a.b true in\n-- why\nopen Foo in theorem x : y := z"), "theorem")
        self.assertEqual(kind("open Foo\n\nlemma in_x"), "open")
        self.assertEqual(kind("scoped[Foo] attribute [simp] x"), "attribute")

    def test_no_file_twice(self):
        modules = json.loads((HERE / "speed-bases.json").read_text())["modules"]
        self.assertEqual(len(modules), len(set(modules)))

    def test_the_first_slow_commit(self):
        for first in range(5):
            self.assertEqual(search(range(5), lambda c: c >= first), first)

    def test_groups_split_the_six_files(self):
        self.assertEqual(sorted(m for ms in GROUPS.values() for m in ms), sorted(MODULES))

    def test_gate(self):
        budget = {"instructions": 1000, "spread": 1.02, "finished": 10}
        noisy = {**budget, "spread": 1.021}
        self.assertEqual(judge(budget, {"instructions": 1050, "finished": 10}), "ok")
        self.assertIn("over", judge(budget, {"instructions": 1051, "finished": 10}))
        self.assertEqual(judge(noisy, {"instructions": 1080, "finished": 10}), "ok")
        self.assertIn("over", judge(noisy, {"instructions": 1081, "finished": 10}))
        self.assertIn("less", judge(budget, {"instructions": 500, "finished": 9}))


if __name__ == "__main__":
    unittest.main()
