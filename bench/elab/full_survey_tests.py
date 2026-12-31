"""The full module list is independent of the input order, and only modules with source and .olean count."""
from pathlib import Path
import tempfile
import unittest

from full_survey import draw, inventory, order


class Full(unittest.TestCase):
    def test_order_and_inventory(self):
        names = [f"M.N{i}" for i in range(50)]
        self.assertEqual(order(names), order(reversed(names)))
        self.assertNotEqual(order(names), names)
        with tempfile.TemporaryDirectory() as tmp:
            src, lib = Path(tmp)/"src", Path(tmp)/"lib"
            for root, files in ((src, ["Init.lean", "Init/A.lean", "Init/NoObject.lean"]), (lib, ["Init.olean", "Init/A.olean", "Init/NoSource.olean"])):
                for f in files:
                    (root/f).parent.mkdir(parents=True, exist_ok=True)
                    (root/f).touch()
            self.assertEqual(sorted(inventory(src, lib, ["Init"])), ["Init", "Init.A"])


    def test_a_sample_leaves_out_the_tuning_files(self):
        names = [f"M.N{i}" for i in range(50)]
        got = draw([*names, "Init.Prelude", "Init.Data.Queue"], 50, 1)
        self.assertEqual(sorted(got), sorted(names))
        self.assertEqual(got, draw([*reversed(names), "Init.Prelude"], 50, 1))


if __name__ == "__main__":
    unittest.main()
