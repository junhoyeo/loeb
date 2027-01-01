#!/usr/bin/env python3
"""python3 bench/elab/check_canary_tests.py"""
import os
from pathlib import Path
import tempfile
import unittest

from check_canary import check, judge, measure, verdict


def found(pairs):
    return judge({str(i): dict(code=a) for i, (a, _) in enumerate(pairs)},
                 {str(i): dict(code=b, raw=b) for i, (_, b) in enumerate(pairs)})


class Canary(unittest.TestCase):
    def test_only_a_new_rejection_fails(self):
        self.assertEqual(verdict(found([(0, 0), (3, 3), (1, 1), (0, 3), (3, 0), (1, 0), (1, 3)])), 0)
        self.assertEqual(verdict(found([(0, 1)])), 1)
        self.assertEqual(verdict(found([(3, 1)])), 1)
        self.assertEqual(verdict(found([(0, None)])), 2)
        self.assertEqual(verdict(found([(0, None), (3, 1)])), 1)
        self.assertEqual(verdict(found([(0, 3), (3, 0)]), strict=True), 1)
        self.assertEqual(verdict(found([(0, 0), (3, 0), (1, 3)]), strict=True), 0)
        self.assertEqual(verdict(found([(0, None)]), strict=True), 2)
        f = found([(0, 3), (3, 0), (1, 0), (1, 3)])
        self.assertEqual((len(f["lost"]), len(f["gained"])), (1, 3))

    def test_a_process_that_is_ended_has_no_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "loeb"
            exe.write_text('#!/bin/sh\n. "$2"\n')
            exe.chmod(0o755)
            for name, text in dict(good="exit 0", bad="echo why; exit 1", odd="exit 101", dead="kill -9 $$", slow="sleep 9").items():
                (Path(tmp) / name).write_text(text)
            code = {n: check(str(exe), Path(tmp) / n, 1 if n == "slow" else 60)["code"] for n in ("good", "bad", "odd", "dead", "slow")}
            self.assertEqual(code, dict(good=0, bad=1, odd=None, dead=None, slow=None))
            self.assertEqual(check(str(exe), Path(tmp) / "bad", 60)["text"], "why")
            rows = measure(str(exe), ["t:good", "t:bad", "t:good2"], {}, {"t": Path(tmp)}, 6000, 60)
            self.assertEqual({e: r["code"] for e, r in rows.items()}, {"t:good": 0, "t:bad": 1, "t:good2": None})


if __name__ == "__main__":
    unittest.main()
