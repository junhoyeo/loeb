#!/usr/bin/env python3
"""python3 bench/elab/speed_tests.py"""
import json
import unittest

from speed import lean_commands, offsets, verdict
from measure import MODULES
from speed_gate import GROUPS, judge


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
