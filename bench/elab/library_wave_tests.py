"""Owners of real failure texts, and a loss or a wrong type must fail a wave."""
import unittest

from compare import CLASSES, EXACT
from library_wave import by_owner, cause, compare, owner
from type_audit import ALARM


def row(verdicts, audit=()):
    counts = dict.fromkeys(CLASSES, 0)
    for v in verdicts.values():
        counts[v] += 1
    return {"M": dict(module="M", source="s", oracle="o", total=len(verdicts), counts=counts,
                      unmatched={n: [v, ""] for n, v in verdicts.items() if v != EXACT},
                      wrong_types=[a["name"] for a in audit], type_audit=list(audit))}


class Wave(unittest.TestCase):
    def test_owners(self):
        for status, who in {
                "unsupported: compiled tactic extern: pow": "runtime",
                "unsupported: Lean.Parser.Tactic.grind": "runtime",
                "unsupported: Mathlib.Tactic.convert": "mathlib-tactics",
                "unsupported: attribute to_fun": "mathlib-tactics",
                "unsupported: attribute norm_cast": "commands",
                "error: 0: failed to synthesize instance: Monoid": "meta",
                "error: 8971: unavailable field: Matroid.subset_closure": "terms",
                "error: 12778: could not assign tactic goal": "tactics"}.items():
            self.assertEqual(owner(status), who, status)

    def test_offsets_do_not_split_a_cause(self):
        self.assertEqual(cause("error: 12778: unsolved goals"), cause("error: 5: unsolved goals"))
        roots = dict(events=[dict(status=f"error: {n}: unsolved goals", blocked=n, line=n, name="x") for n in (4, 7)])
        self.assertEqual(by_owner([dict(module="M", roots=roots)])["tactics"][0]["blocked"], 11)

    def test_loss_and_new_alarm(self):
        audit = [dict(name="b", category=ALARM, kernel="unequal")]
        old, new = row(dict(a=EXACT, b="error")), row(dict(a="error", b="different type"), audit)
        lost, wrong, unmeasured = compare(old, new)
        self.assertEqual(([x[1] for x in lost], [x[1] for x in wrong], unmeasured), (["a"], ["b"], []))
        self.assertEqual(compare(new, new)[1], [])


if __name__ == "__main__":
    unittest.main()
