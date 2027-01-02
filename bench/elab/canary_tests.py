"""The canary fails for a loss and for a new alarm, and never passes an unmeasured file."""
import unittest

from canary import FILES, judge
from compare import CLASSES, EXACT


def result(verdicts, different=(), alarms=()):
    counts = dict.fromkeys(CLASSES, 0)
    for v in verdicts.values():
        counts[v] += 1
    return dict(module="M", status="ok", source="s", oracle="o", total=len(verdicts), counts=counts,
                unmatched={n: [v, ""] for n, v in verdicts.items() if v != EXACT},
                different=list(different), alarms=dict(alarms))


class Canary(unittest.TestCase):
    def verdict(self, old, new):
        rest = {m: result(dict(a=EXACT)) for m in FILES}
        first = next(iter(FILES))
        return [len(x) for x in judge(dict(rest, **{first: old}), dict(rest, **{first: new}))]

    def test_verdicts(self):
        good = result(dict(a=EXACT, b="different type"), ["b"])
        self.assertEqual(self.verdict(good, good), [0, 0, 0])
        self.assertEqual(self.verdict(good, result(dict(a="unsupported", b=EXACT))), [1, 0, 0])
        self.assertEqual(self.verdict(result(dict(a=EXACT, b="error")),
                                      result(dict(a=EXACT, b="different type"), ["b"], dict(b="unequal"))), [0, 1, 0])
        self.assertEqual(self.verdict(good, result(dict(a=EXACT, b="different type"), ["b"], dict(b="unequal"))), [0, 0, 0])
        self.assertEqual(self.verdict(good, dict(module="M", status="driver exit -9")), [0, 0, 1])


    def test_a_file_without_a_base_is_not_compared(self):
        new = {m: result(dict(a="error")) for m in FILES}
        first, *rest = FILES
        lost, _, unmeasured = judge({first: result(dict(a=EXACT))}, new)
        self.assertEqual(([x[0] for x in lost], unmeasured), ([first], []))


if __name__ == "__main__":
    unittest.main()
