"""Equal output must never come from two runs that both failed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from parallel_rows import Refused, blank, compare

SOURCE = b"import A\n\ndef a := 1\n-- between\n/- x /- y -/ z -/\ndef b := 2\n"
HEAD = {"file": "F.lean", "import_ms": 1.5}


def row(text, status="ok", **extra):
    at = SOURCE.index(text)
    return dict(dict(name="n", names=["n"], status=status, start=at, end=at + len(text), parse_ms=0.1, elab_ms=2.0,
                     kernel_ms=3e-05, declarations=[{"name": "n"}]), **extra)


A, B = row(b"def a := 1"), row(b"def b := 2")
STOP = dict(row(b"import A", "error: 0: module Init not found on search path"), start=0, declarations=[], names=[])


def out(*rows, code=0, errors=""):
    return [json.dumps(r, separators=(",", ":")) for r in rows], code, errors


class Rows(unittest.TestCase):
    def refused(self, one, other, why):
        with self.assertRaisesRegex(Refused, why):
            compare(one, other, SOURCE)

    def test_equal_up_to_the_times(self):
        later = out(dict(HEAD, import_ms=9), dict(A, elab_ms=7.25), dict(B, kernel_ms=1))
        self.assertEqual(compare(out(HEAD, A, B), later, SOURCE), (2, 2, []))
        self.assertEqual(compare(out(HEAD, A, B), out(HEAD, A, dict(B, names=["m"])), SOURCE), (2, 2, [2]))

    def test_two_equal_failures_are_refused(self):
        for run, why in [
                (out(HEAD, STOP, code=1), "stopped at n: error: 0: module Init"),
                (out(HEAD, A, dict(B, name="parser", status="error: expected term", end=B["start"]), code=1), "stopped at parser"),
                (out(HEAD, A, B, code=139), "ended with 139"), (out(HEAD, A, B, code=-9), "ended with -9"),
                (out(), "no rows"), ((["trap"], 1, ""), "no JSON"), (out(HEAD), "no commands"), (out(A, B), "no row for the file"),
                (out(HEAD, A), "no row for the source after"), (out(HEAD, A, B, code=1), "does not agree"),
                (out(HEAD, A, dict(B, status="error: x")), "does not agree")]:
            with self.subTest(why):
                self.refused(run, run, why)

    def test_one_failure_is_refused(self):
        self.refused(out(HEAD, A, B), out(HEAD, A, errors="crash"), "3 sequential rows and 2 with workers: crash")
        self.refused(out(HEAD, A, B), out(HEAD, A, B, code=1), "does not agree")

    def test_a_failed_command_is_a_result(self):
        run = out(HEAD, A, dict(B, status="unsupported: x", declarations=[]), code=1)
        self.assertEqual(compare(run, run, SOURCE), (2, 1, []))

    def test_a_file_without_imports(self):
        source = b"def a := 1\ndef b := 2\n"
        a, b = dict(A, start=0, end=10), dict(B, start=11, end=21)
        self.assertEqual(compare(out(HEAD, a, b), out(HEAD, a, b), source), (2, 2, []))
        failed = out(HEAD, dict(a, status="error: x", declarations=[]), b, code=1)
        self.assertEqual(compare(failed, failed, source), (2, 1, []))

    def test_comments(self):
        self.assertTrue(blank(b" \n-- def\n/- a /- b -/ -- c -/ "))
        for text in (b"-- a\ndef", b"/- a -/ def", b"/- a /- b -/"):
            self.assertFalse(blank(text))


@unittest.skipUnless(os.environ.get("LOEB_ELAB") and os.environ.get("LOEB_PROOFS"), "needs LOEB_ELAB and LOEB_PROOFS")
class Programs(unittest.TestCase):
    def call(self, text, path):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d, "F.lean")
            file.write_text(text)
            return subprocess.run([sys.executable, Path(__file__).with_name("parallel_rows.py"), file, "--jobs", "1,3", "--mathlib", d,
                                   "--sequential", os.environ["LOEB_ELAB"], "--parallel", os.environ["LOEB_PROOFS"]],
                                  env=dict(os.environ, LEAN_PATH=path), capture_output=True, text=True)

    def test_a_broken_search_path_is_refused(self):
        p = self.call("theorem a : True := trivial\n", "/nonexistent")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertRegex(p.stdout, r"REFUSED .*stopped at Init: error: 0: module Init not found on search path")
        self.assertNotIn("equal", p.stdout)

    def test_a_file_that_runs_is_equal(self):
        p = self.call("prelude\naxiom P : Prop\ntheorem a (h : P) : P := h\n", "/nonexistent")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(p.stdout.count("2 commands, 2 declarations, 0 different"), 2)


if __name__ == "__main__":
    unittest.main()
