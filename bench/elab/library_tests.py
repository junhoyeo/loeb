"""Exercise survey recovery and timeout behavior without running the corpus."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import library
from library_report import classify


class Survey(unittest.TestCase):
    def test_timeout_preserves_denominator_and_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            code=directory/"slow.py"
            code.write_text("import time\ntime.sleep(20)\n")
            task=dict(module="Example",built_count=11)
            with patch.object(library,"__file__",str(code)), patch.object(library,"LIMIT",.05):
                result=library.run_one(task,directory)
            self.assertEqual(result["status"],"timeout")
            self.assertEqual(result["total"],11)
            self.assertEqual(result["unverified"],11)
            self.assertFalse(result["complete"])
            self.assertFalse(list(directory.glob(".work-*")))
            with patch("library.subprocess.Popen",side_effect=AssertionError("reran completed module")):
                self.assertEqual(library.run_one(task,directory),result)

    def test_runtime_routing(self):
        self.assertEqual(classify("unsupported","registered tactic elaborator: Demo.test")[0],"olean")
        self.assertEqual(classify("unsupported","stuck instance: Decidable")[0],"instances")
        self.assertEqual(classify("different type","")[0],"meta")


if __name__=="__main__":
    unittest.main()
