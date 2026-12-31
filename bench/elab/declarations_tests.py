"""A loss must stay visible when the counts of two runs are equal."""
import contextlib
import io
import unittest

from compare import CLASSES, EXACT
from declarations import diff, unmatched


def run(verdicts, **extra):
    counts = dict.fromkeys(CLASSES, 0)
    for v in verdicts.values():
        counts[v] += 1
    rows = [dict(name=n, result=v, reason="") for n, v in verdicts.items()]
    return {"M": dict(dict(module="M", source="s", oracle="o", total=len(rows), counts=counts,
                           unmatched=unmatched(rows)), **extra)}


def outcome(old, new):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = diff(old, new)
    return code, out.getvalue()


class Declarations(unittest.TestCase):
    def test_equal_counts_do_not_hide_a_loss(self):
        code, text = outcome(run(dict(a=EXACT, b="unsupported")), run(dict(a="error", b=EXACT)))
        self.assertEqual(code, 1)
        self.assertIn("LOST a -> error", text)
        self.assertIn("1 lost, 1 gained", text)

    def test_other_binder_names_are_still_a_match(self):
        self.assertEqual(outcome(run(dict(a=EXACT)), run({"a": "same term, other binder names"}))[0], 0)

    def test_an_alternative_body_is_a_loss(self):
        self.assertEqual(outcome(run(dict(a=EXACT)),
                                 run({"a": "same type and the kernel accepts the value"}))[0], 1)

    def test_an_unfinished_module_is_not_a_pass(self):
        code, text = outcome(run(dict(a=EXACT)), {"M": dict(module="M", status="timeout")})
        self.assertEqual(code, 1)
        self.assertIn("NOT COMPARED", text)

    def test_different_inputs_are_refused(self):
        with self.assertRaises(ValueError):
            diff(run(dict(a=EXACT)), run(dict(a=EXACT), source="other"))
        broken = run(dict(a="error"))
        broken["M"]["unmatched"] = {}
        with self.assertRaises(ValueError):
            diff(broken, broken)


if __name__ == "__main__":
    unittest.main()
