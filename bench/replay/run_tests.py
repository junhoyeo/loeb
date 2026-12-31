"""Run with python3 bench/replay/run_tests.py."""
import asyncio
import json
import sys
import unittest

from run import execute, verdict


class RunnerTests(unittest.TestCase):
    def test_require_exactly_one_reference_target(self):
        name = 'Init.Data'
        for rc, output in [(0, ''), (0, 'replaying Init.Data.Nat'),
                           (0, 'replaying Init.Data\nreplaying Init.Data.Nat'),
                           (1, 'replaying Init.Data')]:
            self.assertEqual(verdict(name, True, rc, output, '')['status'], 'error')

    def test_no_pass_from_incomplete_or_wrong_module(self):
        report = dict(module='Init', complete=True, accepted=1, rejected=0, unsupported=0)
        self.assertEqual(verdict('Init', False, 0, json.dumps(report), '')['status'], 'complete')
        for changes in [dict(module='Std'), dict(complete=False), dict(accepted=-1)]:
            out = json.dumps({**report, **changes})
            self.assertEqual(verdict('Init', False, 0, out, '')['status'], 'error')

    def test_fuel_limit_is_not_a_type_error(self):
        report = dict(module='Init', complete=False, accepted=1, rejected=1, unsupported=0,
                      cause='error: kernel rejected f: Error.OutOfFuel', phase='admit', target='f')
        row = verdict('Init', False, 0, json.dumps(report), '')
        self.assertEqual(row, dict(status='fuel exhausted', accepted=1, target='f'))

    def test_resource_stops_are_not_rejections(self):
        for source, timeout, mib, expected in [
            ('import time; time.sleep(10)', 1, 128, 'timeout'),
            ('import time; time.sleep(10)', 10, 1, 'memory'),
            ('print("." * 2000000)', 10, 128, 'output limit'),
        ]:
            result = asyncio.run(execute([sys.executable, '-c', source], timeout, mib))
            self.assertEqual(verdict('Init', False, *result), {'status': expected})


if __name__ == '__main__':
    unittest.main()
