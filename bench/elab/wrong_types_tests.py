"""A file without a verdict is no evidence, and an old alarm stays until its file is measured again."""
import unittest

from wrong_types import count, fill, owner, read_kinds, sentence, summary


def run(commit, sample, verified, wrong=(), other=()):
    return dict(commit=commit, sample=sample, verified=list(verified), other={m: "crash" for m in other},
                wrong=[dict(module=m, name=n, kernel="unequal", difference="another type") for m, n in wrong])


class WrongTypes(unittest.TestCase):
    def test_history_and_counts(self):
        runs = [run("old", "s", ["A", "B"], [("A", "a"), ("B", "b")]), run("new", "s", ["A"], other=["B", "C"]),
                run("new", "t", ["A", "D"], [("D", "d")])]
        now = {r["name"]: (r["wrong_now"], r["last_measured"]) for r in summary(runs, ["old", "new"])}
        self.assertEqual(now, {"a": (False, "new"), "b": (True, "old"), "d": (True, "new")})
        self.assertEqual(count(runs, "new"), (1, 1, 2, 2, {"another type": 1}))
        self.assertEqual(count(runs, "old"), (2, 2, 2, 0, {"another type": 2}))

    def test_owner(self):
        self.assertEqual([owner("A", "x.match_3", "another type"), owner("A", "x._proof_1", "another type"),
                          owner("A", "foo", "order of universe parameters"), owner("A", "foo", "another type"),
                          owner("Init.Data.Slice.Lemmas", "x.match_3", "another type")],
                         ["match?", "commands?", "commands?", "open", "do"])

    def test_kinds(self):
        text = "intro **Order**\n\n## A\n\n### `a`\n\nLine 3. Difference: **order of universe parameters**.\n\n### `gone`\n\nLöb does not give it.\n"
        kinds = read_kinds(text)
        self.assertEqual(kinds, [dict(module="A", name="a", difference="order of universe parameters")])
        runs = [run("c", "s", ["A", "B"], [("A", "a"), ("A", "b"), ("B", "a")])]
        for w in runs[0]["wrong"][:2]:
            w["difference"] = "not compared"
        self.assertEqual(sentence(fill(runs, kinds), "c"),
                         "3 declarations in 2 of 2 sampled files on commit c have a type that differs from Lean's; 1 of them only in "
                         "the order of their universe parameters; for 1 the kind of difference was not compared.")
        self.assertEqual(runs[0]["wrong"][0]["difference"], "not compared")


if __name__ == "__main__":
    unittest.main()
