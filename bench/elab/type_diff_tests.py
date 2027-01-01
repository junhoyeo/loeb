"""The kinds of differences between two types."""
import unittest

from compare import verdict
from type_diff import same


def record(params, nodes):
    return dict(params=params, nodes=nodes, type=len(nodes)-1, value=None, meta=["axiom"])


def two(first, second, params):
    return record(params, [["param", [first]], ["param", [second]], ["const", ["A"], [0, 1]]])


class Types(unittest.TestCase):
    def test_kinds(self):
        lean = two("u", "v", [["u"], ["v"]])
        for mine, kind in ((lean, "equal"),
                           (two("u", "v", [["v"], ["u"]]), "order of universe parameters"),
                           (two("v", "u", [["u"], ["v"]]), "another type"),
                           (two("w", "v", [["w"], ["v"]]), "names of universe parameters")):
            self.assertEqual(verdict(lean, mine), kind)

    def test_first_difference_is_the_application(self):
        def app(head):
            return record([], [["const", [head], []], ["const", ["x"], []], ["app", 0, 1]])
        self.assertEqual(same(app("Add"), 2, app("Mul"), 2), (2, 2, ()))
        self.assertIsNone(same(app("Add"), 2, app("Add"), 2))


if __name__ == "__main__":
    unittest.main()
