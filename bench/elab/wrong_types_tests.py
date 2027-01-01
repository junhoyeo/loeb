"""A file without a verdict is no evidence, and an old alarm stays until its file is measured again."""
import unittest

from wrong_types import count, owner, summary


def run(commit, sample, verified, wrong=(), other=()):
    return dict(commit=commit, sample=sample, verified=list(verified), other={m: "crash" for m in other},
                wrong=[dict(module=m, name=n, kernel="unequal", difference="another type") for m, n in wrong])


class WrongTypes(unittest.TestCase):
    def test_history_and_counts(self):
        runs = [run("old", "s", ["A", "B"], [("A", "a"), ("B", "b")]), run("new", "s", ["A"], other=["B", "C"]),
                run("new", "t", ["A", "D"], [("D", "d")])]
        now = {r["name"]: (r["wrong_now"], r["last_measured"]) for r in summary(runs, ["old", "new"])}
        self.assertEqual(now, {"a": (False, "new"), "b": (True, "old"), "d": (True, "new")})
        self.assertEqual(count(runs, "new"), (1, 1, 2, 2))
        self.assertEqual(count(runs, "old"), (2, 2, 2, 0))

    def test_owner(self):
        self.assertEqual([owner("x.match_3", "another type"), owner("x._proof_1", "another type"),
                          owner("foo", "order of universe parameters"), owner("foo", "another type")],
                         ["match", "commands", "commands", "open"])


if __name__ == "__main__":
    unittest.main()
