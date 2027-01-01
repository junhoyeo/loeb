"""Tests of mathlib_tactics.py."""
import unittest

import mathlib_tactics as m


class Calls(unittest.TestCase):
    def test_only_tactic_positions_count(self):
        text = '/- convert -/\ntheorem a := by convert h\n  · use 1 -- aesop\n  exact (by tauto)\n  exact convert.use "\n  use"\n  congr! 1\n  push_cast\n'
        found = {t: [text[:at].count("\n") + 1 for at in ats] for t, ats in m.calls(text).items() if ats}
        self.assertEqual(found, {"convert": [2], "use": [3], "tauto": [4], "congr!": [7], "push_cast": [8]})

    def test_a_call_has_the_verdict_of_its_command(self):
        commands = [{"start": 0, "end": 10, "status": "ok", "names": ["a", "b"]},
                    {"start": 12, "end": 20, "status": "unsupported: x", "names": []},
                    {"start": 20, "end": 30, "status": "unsupported: depends on failed x", "names": []}]
        same = {"result": "same term, other binder names"}
        checked = {"result": "same type and the kernel accepts the value"}
        other = {"result": "different type"}
        verdict = lambda byte, results: m.judge({"byte": byte}, commands, results)[0]
        self.assertEqual(verdict(3, {"a": same, "b": same}), "equal")
        self.assertEqual(verdict(3, {"a": same, "b": checked}), "another term")
        self.assertEqual(verdict(3, {"a": other, "b": checked}), "wrong")
        self.assertEqual(verdict(3, {}), "refused")
        self.assertEqual(verdict(11, {}), "refused")
        self.assertEqual(verdict(15, {}), "refused")
        self.assertEqual(verdict(25, {}), "earlier failure")


if __name__ == "__main__":
    unittest.main()
