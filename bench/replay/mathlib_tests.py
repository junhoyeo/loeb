"""Run with python3 bench/replay/mathlib_tests.py."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mathlib_plan as plan
from mathlib_olean import Olean

MATHLIB = Path("/Users/junhoyeo/first-two-rank-drops/.lake/packages/mathlib/.lake/build/lib/lean")
MODULE = MATHLIB / "Mathlib/Data/Nat/Basic.olean"


class PlanTests(unittest.TestCase):
    def test_shares_are_proportional_and_cover_every_folder(self):
        weights = {"a": 900, "b": 90, "c": 9, "d": 1}
        for total in (4, 5, 10, 100):
            share = plan.allocate(weights, total)
            self.assertEqual(sum(share.values()), total)
            self.assertTrue(all(n >= 1 for n in share.values()))
            self.assertGreaterEqual(share["a"], share["b"])
            self.assertGreaterEqual(share["b"], share["c"])
        self.assertEqual(plan.allocate({"a": 1, "b": 1}, 2), {"a": 1, "b": 1})
        with self.assertRaises(SystemExit):
            plan.allocate(weights, 3)

    def test_sample_is_reproducible_and_spread(self):
        names = [f"Mathlib.{p}.{i}" for p in ("Algebra", "Topology") for i in range(50)]
        names += [f"Init.Data.{i}" for i in range(30)] + ["Qq", "Aesop.Main"]
        first = plan.draw_sample(names, 12, 20261231)
        self.assertEqual(first, plan.draw_sample(names, 12, 20261231))
        self.assertEqual(len(first), 12)
        self.assertEqual(sorted(first), first)
        self.assertEqual({plan.folder(n) for n in first}, {"Mathlib.Algebra", "Mathlib.Topology", "Init", "Qq", "Aesop"})
        self.assertNotEqual(first, plan.draw_sample(names, 12, 20261232))
        self.assertEqual(plan.folder("Mathlib.Data.Nat.Basic"), "Mathlib.Data")
        self.assertEqual(plan.folder("Init.Prelude"), "Init")

    def test_order_puts_imports_first_and_refuses_a_cycle(self):
        imports = {"c": ["b"], "b": ["a"], "a": [], "d": ["c", "a"]}
        order = plan.import_order(["d"], imports)
        self.assertEqual(order, ["a", "b", "c", "d"])
        self.assertEqual(plan.closure_sizes(order, imports), {"a": 0, "b": 1, "c": 2, "d": 3})
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            plan.import_order(["x"], {"x": ["y"], "y": ["x"]})

    @unittest.skipUnless(MODULE.is_file(), "no built Mathlib at the known path")
    def test_headers_of_a_module_of_the_module_system(self):
        with Olean(MODULE) as module:
            parts, is_module = len(module.parts), module.is_module
            imports = module.imports()
            public = module.public_constants()
            complete = module.constants()
        self.assertEqual(parts, 3)
        self.assertTrue(is_module)
        self.assertEqual(imports[0][0], "Init")
        self.assertLess(len(public), len(complete))
        axioms = {n for n, k in public if k == "axiom"}
        theorems = {n for n, k in complete if k == "thm"}
        self.assertTrue(axioms and axioms <= theorems)
        self.assertTrue(all(k != "axiom" for _, k in complete))
        with tempfile.NamedTemporaryFile(suffix=".olean") as scratch:
            scratch.write(b"olean 3" + bytes(96))
            scratch.flush()
            with self.assertRaises(ValueError):
                Olean(scratch.name)


if __name__ == "__main__":
    unittest.main()
