"""Exercise survey recovery and timeout behavior without running the corpus."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import library
from library_report import classify, file_distribution, ranked_causes
from compare import EXACT, SAME_TERMS
from library_roots import analyze


class Survey(unittest.TestCase):
    def test_file_distribution(self):
        def row(name, size, exact, renamed=0):
            counts = dict.fromkeys(SAME_TERMS, 0)
            counts[EXACT], counts[SAME_TERMS[1]] = exact, renamed
            return dict(module=name, total=size, counts=counts)

        files = [row("Big", 100, 5, 5), row("Small", 2, 2), row("Empty", 0, 0),
                 row("Other", 3, 2, 1), row("Unverified", 10, 0)]
        mid, n, name, size, matched, total = file_distribution(files)
        self.assertAlmostEqual(mid, 0.55)
        self.assertEqual((n, name, size, matched, total), (4, "Big", 100, 5, 15))

    def test_timeout_preserves_denominator_and_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            code=directory/"slow.py"
            code.write_text("import time\ntime.sleep(20)\n")
            task=dict(module="Example",built_count=11)
            with patch.object(library,"__file__",str(code)), patch.object(library,"LIMIT",.05):
                result=library.run_one(task,directory,library.Budget(1),1)
            self.assertEqual(result["status"],"timeout")
            self.assertEqual(result["total"],11)
            self.assertEqual(result["unverified"],11)
            self.assertFalse(result["complete"])
            self.assertFalse(list(directory.glob(".work-*")))
            with patch("library.subprocess.Popen",side_effect=AssertionError("reran completed module")):
                self.assertEqual(library.run_one(task,directory,library.Budget(1),1),result)

    def test_a_killed_file_is_repeated_and_never_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, log = Path(tmp)/"dies.py", Path(tmp)/"runs"
            code.write_text(f"import os\nopen({str(log)!r},'a').write('x')\nos.kill(os.getpid(),9)\n")
            out = Path(tmp)/"out"
            out.mkdir()
            with patch.object(library, "__file__", str(code)):
                result = library.run_one(dict(module="Example", built_count=3), out, library.Budget(1), 1)
            self.assertEqual((result["status"], log.read_text(), list(out.iterdir())), ("killed", "xx", []))

    def test_files_with_compiled_tactics_reserve_the_runtime(self):
        self.assertEqual([library.reservation(n) for n in (60, 740, 6415)], [2048, 6144, 6415])

    def test_a_growing_driver_is_stopped(self):
        grow = "import time\nx=[]\nfor _ in range(200): x.append(bytearray(10*2**20)); time.sleep(.02)"
        with tempfile.TemporaryDirectory() as tmp:
            out, err = Path(tmp)/"o", Path(tmp)/"e"
            with self.assertRaises(library.MemoryLimit):
                library.run_measured([sys.executable, "-c", grow], out, err, 300)
            self.assertEqual(library.run_measured([sys.executable, "-c", "raise SystemExit(3)"], out, err, 300)[0], 3)

    def test_budget_bounds_the_running_files(self):
        budget, lock, now, peak = library.Budget(6), threading.Lock(), [0], [0]
        def job(need):
            with lock:
                now[0] += need
                peak[0] = max(peak[0], now[0])
            time.sleep(.01)
            with lock:
                now[0] -= need
        with ThreadPoolExecutor(8) as pool:
            for f in [pool.submit(budget, n, lambda n=n: job(n)) for n in (4, 3, 3, 2, 9, 1, 5, 2)]:
                f.result(timeout=5)
        # 9 is above the budget, so it must run alone.
        self.assertEqual(peak[0], 9)

    def test_reference_is_reused_until_its_source_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/"A.lean"
            file.write_text("def a := 1")
            with patch.object(library, "lean", return_value=[{"name": "a"}]) as run, \
                    patch.object(library, "task_lean", return_value="4.35.0"):
                first = library.reference(file, "A", Path(tmp)/"cache")
                self.assertEqual(library.reference(file, "A", Path(tmp)/"cache"), first)
                self.assertEqual(run.call_count, 1)
                file.write_text("def a := 2")
                library.reference(file, "A", Path(tmp)/"cache")
                self.assertEqual(run.call_count, 2)

    def test_roots_weight_declarations_not_command_count(self):
        source = b"def Alpha := bad\ndef Beta := Alpha\ndef Gamma := Beta\ndef Delta := 0\ndef Tail := 0\n"
        starts = [0]+[i+1 for i,v in enumerate(source) if v==10]
        names = [["Alpha","Alpha.aux"],["Beta"],["Gamma"],["Delta"],["Tail"]]
        origins = [dict(start=starts[i],end=starts[i+1]-1,names=ns) for i,ns in enumerate(names)]
        ref = [dict(name=n,id=n.split("."),meta=["theorem"],
                    nodes=[["const",["Beta"],[]]] if n=="Gamma" else [])
               for ns in names for n in ns]
        rows = [dict(start=starts[0],end=starts[1]-1,name="Alpha",status="unsupported: type mismatch"),
                dict(start=starts[1],end=starts[2]-1,name="Beta",status="error: 24: unknown identifier: Alpha"),
                dict(start=starts[2],end=starts[2],name="parser",status=f"unsupported: command at byte {starts[2]}")]
        verdict = [dict(name=r["name"],result="not reached") for r in ref]
        res=analyze(source,origins,ref,rows,verdict,1)
        self.assertEqual(res["unattributed"],0)
        root,stop=res["events"]
        self.assertEqual((root["name"],root["command"]),("Alpha",3))
        self.assertEqual((stop["name"],stop["command"],stop["unvisited_suffix"]),("Gamma",1,2))
        self.assertEqual([(e["blocked"],len(e["names"])) for e in res["events"]],[(3,3),(3,3)])
        self.assertIn("Alpha.aux",root["names"])
        ranked=ranked_causes([dict(module="Probe",roots=res)])
        self.assertEqual(sum(g["blocked"] for g in ranked),6)
        self.assertTrue(all(len(g["examples"])<=3 for g in ranked))

    def test_earlier_unreached_names_are_not_charged_to_a_later_stop(self):
        ref=[dict(name=n,id=[n],meta=["axiom"],nodes=[]) for n in ("Previous","Stop","Later")]
        origins=[dict(start=i*4,end=i*4+3,names=[r["name"]]) for i,r in enumerate(ref)]
        rows=[dict(start=4,end=4,name="parser",status="unsupported: command at byte 4")]
        res=analyze(b"aaa bbb ccc",origins,ref,rows,[dict(name=r["name"],result="not reached") for r in ref],1)
        self.assertEqual(res["events"][0]["blocked"],2)
        self.assertEqual(res["unattributed"],1)

    def test_explicit_failed_dependency_overrides_unrelated_source_mentions(self):
        from roots import failures
        source=b"def First := bad\ndef Other := bad\ndef Next := Other\n"
        cmds=[dict(start=0,end=16,name="First",status="unsupported: generator"),
              dict(start=17,end=33,name="Other",status="unsupported: notation"),
              dict(start=34,end=len(source),name="Next",status="unsupported: depends on failed First.generated")]
        origins={id(cmds[0]):["First","First.generated"]}
        self.assertEqual(failures(source,cmds,origins)[2][2],{0})

    def test_runtime_routing(self):
        self.assertEqual(classify("unsupported","registered tactic elaborator: Demo.test")[0],"olean")
        self.assertEqual(classify("unsupported","stuck instance: Decidable")[0],"instances")
        self.assertEqual(classify("different type","")[0],"meta")


if __name__=="__main__":
    unittest.main()
