"""Every way in which a test could stop counting must fail the run."""
import copy
import unittest

from test_engines import REASON, judge


def report(engine, choices, **changes):
    refused = sum(bool(why) for _, why in choices)
    ran = len(choices)-refused
    return dict(dict(requested_engine=engine, picked=len(choices), executed=ran, passed=ran, failed=0, skipped=0,
                     omitted=0, refused=refused, ok=not refused, exit_code=2 if refused else 0,
                     process_exit=2 if refused else 0,
                     choices=[dict(path=p, name=p, refusal=why) for p, why in choices]), **changes)


FILES = ["kernel/a.blood", "elab/b.blood"]
NATIVE = report("native", [(f, "") for f in FILES])
VM = report("vm", [("kernel/a.blood", ""), ("elab/b.blood", REASON)])


class Engines(unittest.TestCase):
    def test_a_host_test_counts_when_it_passes_natively(self):
        problems, host = judge(VM, NATIVE)
        self.assertEqual((problems, dict(host)), ([], {"elab": 1}))

    def test_only_the_replay_probe_of_bench_may_need_the_host(self):
        for path, folder in ("bench/replay/p.blood", "bench/replay"), ("bench/hostile/p.blood", None), ("replayed/p.blood", None):
            files = ["kernel/a.blood", path]
            problems, host = judge(report("vm", [(files[0], ""), (path, REASON)]), report("native", [(f, "") for f in files]))
            self.assertEqual((len(problems), dict(host)), (0, {folder: 1}) if folder else (1, {}), path)

    def test_bloods_own_verdict_counts(self):
        for vm, native in [
                (VM, dict(NATIVE, ok=False)),
                (VM, dict(NATIVE, exit_code=1)),
                (VM, dict(NATIVE, process_exit=1)),
                (VM, {k: v for k, v in NATIVE.items() if k != "ok"}),
                (dict(VM, exit_code=1), NATIVE),
                (dict(VM, process_exit=-9), NATIVE),
                (dict(VM, ok=True, exit_code=0, process_exit=0), NATIVE)]:
            self.assertEqual(len(judge(vm, native)[0]), 1)
        clean = report("vm", [(f, "") for f in FILES])
        self.assertEqual(judge(clean, NATIVE)[0], [])
        self.assertEqual(len(judge(dict(clean, ok=False, exit_code=2, process_exit=2), NATIVE)[0]), 1)

    def test_failures(self):
        lost = copy.deepcopy(NATIVE)
        lost.update(picked=1, executed=1, passed=1, choices=lost["choices"][:1])
        for vm, native in [
                (report("vm", [("kernel/a.blood", REASON), ("elab/b.blood", "")]), NATIVE),
                (report("vm", [("kernel/a.blood", ""), ("elab/b.blood", "no fuel")]), NATIVE),
                (VM, dict(NATIVE, passed=1, failed=1)),
                (VM, dict(NATIVE, passed=1, executed=1, skipped=1)),
                (dict(VM, passed=0, failed=1), NATIVE),
                (VM, report("native", [("kernel/a.blood", ""), ("elab/b.blood", REASON)])),
                (VM, lost),
                (report("vm", []), report("native", []))]:
            self.assertTrue(judge(vm, native)[0])


if __name__ == "__main__":
    unittest.main()
