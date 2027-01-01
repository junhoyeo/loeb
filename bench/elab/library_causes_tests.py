"""Follow-up errors count under the command that failed first, and nothing else moves."""
import unittest

from library_causes import key, rerooted

SOURCE = """variable {D : Type*} [Category* D]

theorem uses (x : D) : x = x := rfl

@[stacks 00I9]
def Good (n : Nat) : Prop := True

variable {a b : Nat} [Good a]

theorem later : a = a := rfl

abbrev Hom.monoid : Monoid (X) where
  mul := 1

attribute [instance] Hom.monoid

theorem one_def : (1 : X) = 1 := rfl

theorem free (n : Nat) : n = n := by simp

theorem other : (1 : Z) = free 1 := rfl
""".splitlines()


def event(line, name, status, blocked=1):
    return dict(line=line, name=name, status=status, blocked=blocked)


class Causes(unittest.TestCase):
    def roots(self, *events, unmatched=()):
        record = dict(roots=dict(events=list(events)), unmatched={n: ["error", ""] for n in unmatched})
        return {e["line"]: (root["line"], kinds) for e, root, kinds in rerooted(record, SOURCE)}

    def test_links(self):
        got = self.roots(event(1, "(unnamed command)", "error: 5: compiled result has wrong type", 0),
                         event(3, "uses", "error: 9: unknown identifier: D"),
                         event(5, "Good", "unsupported: attribute "),
                         event(10, "later", "error: 9: unknown identifier: a"),
                         event(12, "Hom.monoid", "unsupported: postponed elaboration"),
                         event(17, "one_def", "error: 0: failed to synthesize instance: OfNat"),
                         event(21, "other", "error: 9: unknown identifier: free"), unmatched=["free", "Hom.monoid"])
        self.assertEqual(got, {1: (1, []), 3: (1, ["variable"]), 5: (5, []), 10: (5, ["variable"]), 12: (12, []),
                               17: (12, ["instance"]), 21: (21, [])})

    def test_no_link_without_an_earlier_failure(self):
        self.assertEqual(self.roots(event(3, "uses", "error: 9: unknown identifier: D"),
                                    event(17, "one_def", "error: 0: failed to synthesize instance: OfNat")),
                         {3: (3, []), 17: (17, [])})

    def test_keys(self):
        self.assertEqual(key(event(5, "Good", "unsupported: attribute "), SOURCE), "unsupported: attribute stacks")
        self.assertEqual(key(event(3, "A.uses", "error: 9: unknown identifier: uses"), SOURCE),
                         "error: unknown identifier: the recursive declaration itself")
        self.assertEqual(key(event(3, "x", "error: 0: kernel rejected Foo._proof_2: Error.TypeMismatch"), SOURCE),
                         "error: kernel rejected: Error.TypeMismatch")


if __name__ == "__main__":
    unittest.main()
