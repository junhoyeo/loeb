#!/usr/bin/env python3
"""Run `loeb check` on hostile `.ir`/`.olean`, tactic, large-file, and memory-cap inputs.

    python3 bench/hostile/hostile_elab.py [--loeb .build/loeb] [--only TEXT] [--seconds 60]

Every case must terminate cleanly with exit status 0 (accepted), 1 (refused), or 3 (unsupported /
resource cap), within the time and 2 GB RSS ceiling, with no signal and no panic/trap.
"""
import argparse
import os
import random
import signal
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BYTES = 2 << 30
LEAN_VERSION = b"4.35.0".ljust(33, b"\x00")
LEAN_RELEASE = b"eb6cafb7290e8bd5f2937522d8d804f58f02bafc"
ELAB_CASES = {}


def elab_case(*, expect_codes=(0, 1, 3), expect_stderr=None):
    """Registers a hostile elaborator / runtime case."""
    def add(f):
        name = "elab-" + f.__name__.replace("_", "-")
        ELAB_CASES[name] = (f, expect_codes, expect_stderr)
        return f
    return add


def olean_header(base, root, gmp=1):
    """Construct a valid Lean 4.35.0 `.olean` v2 96-byte header."""
    return (
        b"olean"
        + bytes([2, gmp])
        + LEAN_VERSION
        + LEAN_RELEASE
        + struct.pack("<QQ", base, root)
    )


def write_lean(root, rel, content):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        p.write_bytes(content)
    else:
        p.write_text(content, encoding="utf-8")
    return p


# ------------------------------------------------------------ hostile .ir / .olean

@elab_case(expect_codes=(1, 3))
def ir_truncated(tmp):
    """Truncated `.olean` / `.ir` / `.ir.sig` on search path."""
    write_lean(tmp, "BadIr.olean", olean_header(0x10000000, 0x10000060)[:40])
    write_lean(tmp, "BadIr.ir.sig", b"olean\x02\x01")
    write_lean(tmp, "BadIr.ir", b"olean")
    f = write_lean(tmp, "Main.lean", "prelude\nimport BadIr\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_garbage(tmp):
    """Random binary garbage in `.olean`, `.ir.sig`, `.ir`."""
    rng = random.Random(42)
    write_lean(tmp, "Garbage.olean", rng.randbytes(4096))
    write_lean(tmp, "Garbage.ir.sig", rng.randbytes(4096))
    write_lean(tmp, "Garbage.ir", rng.randbytes(4096))
    f = write_lean(tmp, "Main.lean", "prelude\nimport Garbage\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_bad_version(tmp):
    """`.olean` claiming an unsupported Lean version."""
    bad = b"olean" + bytes([2, 1]) + b"4.99.0".ljust(33, b"\x00") + LEAN_RELEASE + struct.pack("<QQ", 0x10000000, 0x10000060)
    write_lean(tmp, "OldVer.olean", bad + b"\x00" * 64)
    f = write_lean(tmp, "Main.lean", "prelude\nimport OldVer\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_cyclic_ptr(tmp):
    """Crafted `.olean` v2 region whose root object points to itself (cycle / forward ptr)."""
    base = 0x10000000
    root = base + 96
    # Constructor tag=0, nfields=5, size=48 bytes; all 5 fields point to `root` itself.
    hdr = struct.pack("<IHBB", 0, 48, 5, 0)
    obj = hdr + struct.pack("<QQQQQ", root, root, root, root, root)
    write_lean(tmp, "Cyclic.olean", olean_header(base, root) + obj)
    f = write_lean(tmp, "Main.lean", "prelude\nimport Cyclic\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_oversized_array(tmp):
    """Crafted `.olean` v2 region containing an array claiming 2^62 elements."""
    base = 0x10000000
    arr_addr = base + 96
    arr = struct.pack("<IHBBQQ", 0, 1, 0, 246, 1 << 62, 1 << 62)
    root = arr_addr + len(arr)
    obj = struct.pack("<IHBB", 0, 56, 5, 0) + struct.pack("<QQQQQQ", arr_addr, arr_addr, arr_addr, arr_addr, arr_addr, 0)
    write_lean(tmp, "BigArr.olean", olean_header(base, root) + arr + obj)
    f = write_lean(tmp, "Main.lean", "prelude\nimport BigArr\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_huge_string(tmp):
    """Crafted `.olean` v2 region containing a string claiming 2^60 bytes."""
    base = 0x10000000
    str_addr = base + 96
    s_obj = struct.pack("<IHBBQQQ", 0, 1, 0, 249, 1 << 60, 1 << 60, 1 << 60)
    root = str_addr + len(s_obj)
    obj = struct.pack("<IHBB", 0, 56, 5, 0) + struct.pack("<QQQQQQ", str_addr, str_addr, str_addr, str_addr, str_addr, 0)
    write_lean(tmp, "BigStr.olean", olean_header(base, root) + s_obj + obj)
    f = write_lean(tmp, "Main.lean", "prelude\nimport BigStr\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_mismatched_parts(tmp):
    """Module `.olean` with `is_module = 1` paired with damaged `.olean.server` and `.olean.private`."""
    base = 0x10000000
    empty_arr = base + 96
    arr = struct.pack("<IHBBQQ", 0, 1, 0, 246, 0, 0)
    root = empty_arr + len(arr)
    # 5 object fields (imports, constNames, constants, extraConstNames, entries) + 1 byte isModule=1.
    obj = struct.pack("<IHBB", 0, 56, 5, 0) + struct.pack("<QQQQQ", empty_arr, empty_arr, empty_arr, empty_arr, empty_arr) + struct.pack("<Q", 1)
    write_lean(tmp, "Parts.olean", olean_header(base, root) + arr + obj)
    write_lean(tmp, "Parts.olean.server", olean_header(base + 0x10000, base + 0x10060) + b"\xff" * 64)
    write_lean(tmp, "Parts.olean.private", olean_header(base + 0x20000, base + 0x20060) + b"\xff" * 64)
    f = write_lean(tmp, "Main.lean", "prelude\nimport Parts\n")
    return f, ["--search", str(tmp)], {}


@elab_case(expect_codes=(1, 3))
def ir_corrupt_deep(tmp):
    """Hostile `.olean` checked with `--deep` (full object-start validation)."""
    base = 0x10000000
    root = base + 96
    # Misaligned interior pointer inside constructor payload.
    obj = struct.pack("<IHBB", 0, 56, 5, 0) + struct.pack("<QQQQQQ", root + 4, 1, 1, 1, 1, 0)
    write_lean(tmp, "DeepBad.olean", olean_header(base, root) + obj)
    f = write_lean(tmp, "Main.lean", "prelude\nimport DeepBad\n")
    return f, ["--deep", "--search", str(tmp)], {}


@elab_case(expect_codes=(0, 1, 3))
def ir_corrupt_sidecar(tmp):
    """Valid minimal `.olean` paired with hostile `.ir.sig` / `.ir` payloads, triggered during macro/IR mapping."""
    base = 0x10000000
    empty_arr = base + 96
    arr = struct.pack("<IHBBQQ", 0, 1, 0, 246, 0, 0)
    root = empty_arr + len(arr)
    obj = struct.pack("<IHBB", 0, 56, 5, 0) + struct.pack("<QQQQQ", empty_arr, empty_arr, empty_arr, empty_arr, empty_arr) + struct.pack("<Q", 0)
    write_lean(tmp, "BadSidecar.olean", olean_header(base, root) + arr + obj)
    # Corrupted IR sidecar claiming huge array count inside a valid v2 header.
    ir_arr = struct.pack("<IHBBQQ", 0, 1, 0, 246, 1 << 60, 1 << 60)
    write_lean(tmp, "BadSidecar.ir.sig", olean_header(base + 0x10000, base + 0x10060) + ir_arr)
    write_lean(tmp, "BadSidecar.ir", olean_header(base + 0x20000, base + 0x20060) + b"\xde\xad\xbe\xef" * 16)
    f = write_lean(tmp, "Main.lean", "import BadSidecar\ntheorem ok : 1 + 1 = 2 := by simp\n")
    return f, ["--search", str(tmp)], {}


# ------------------------------------------------------------ hostile tactics & elaboration

@elab_case(expect_codes=(1, 3))
def tactic_deep_by(tmp):
    """Deeply nested tactic blocks."""
    depth = 300
    body = "by (" * depth + "exact h" + ")" * depth
    src = f"prelude\ntheorem deep (P : Prop) (h : P) : P := {body}\n"
    f = write_lean(tmp, "DeepBy.lean", src)
    return f, [], {}


@elab_case(expect_codes=(1, 3))
def tactic_simp_loop(tmp):
    """Non-terminating `@[simp]` rewrite rule must stop cleanly without OOM or hang."""
    src = """
axiom f : Nat → Nat
axiom loop (n : Nat) : f n = f (f n)
attribute [simp] loop
theorem t (n : Nat) : f n = n := by simp
"""
    f = write_lean(tmp, "SimpLoop.lean", src)
    return f, [], {}


@elab_case(expect_codes=(1, 3))
def tactic_repeat_loop(tmp):
    """Runaway `repeat` tactic loop must terminate cleanly."""
    src = """
theorem t : True := by
  repeat (have h : True := True.intro; clear h)
"""
    f = write_lean(tmp, "RepeatLoop.lean", src)
    return f, [], {}


@elab_case(expect_codes=(0, 1, 3))
def tactic_branch_blowup(tmp):
    """Branching `constructor` / `cases` tactic creating exponential subgoals."""
    src = """
theorem t (P : Prop) (h : P) :
    ((((P ∧ P) ∧ (P ∧ P)) ∧ ((P ∧ P) ∧ (P ∧ P))) ∧
     (((P ∧ P) ∧ (P ∧ P)) ∧ ((P ∧ P) ∧ (P ∧ P)))) ∧
    ((((P ∧ P) ∧ (P ∧ P)) ∧ ((P ∧ P) ∧ (P ∧ P))) ∧
     (((P ∧ P) ∧ (P ∧ P)) ∧ ((P ∧ P) ∧ (P ∧ P)))) := by
  repeat (first | constructor | assumption)
"""
    f = write_lean(tmp, "Branch.lean", src)
    return f, [], {"LOEB_MAX_ARENA_MB": "64"}


@elab_case(expect_codes=(0, 1, 3))
def exp_def_unfold(tmp):
    """Exponentially wide type via chained definitions (`d(i+1) := d(i) -> d(i)`)."""
    lines = ["prelude", "def d0 : Type := Prop"]
    for i in range(26):
        lines.append(f"def d{i+1} : Type := d{i} → d{i}")
    lines.append("def e0 : Type := Prop")
    for i in range(26):
        lines.append(f"def e{i+1} : Type := e{i} → e{i}")
    lines.append("theorem same : d26 → e26 := fun x => x")
    f = write_lean(tmp, "ExpUnfold.lean", "\n".join(lines) + "\n")
    return f, [], {}


@elab_case(expect_codes=(1, 3))
def deep_lambda(tmp):
    """Deeply nested lambda/pi term exceeding `max_term_depth` must not stack overflow."""
    n = 2200
    ty = "Prop → " * n + "Prop"
    val = "".join(f"fun (_ : Prop) => " for _ in range(n)) + "Prop"
    src = f"prelude\ndef deepLam : {ty} := {val}\n"
    f = write_lean(tmp, "DeepLam.lean", src)
    return f, [], {}


@elab_case(expect_codes=(1, 3))
def deep_app(tmp):
    """Deeply nested application `f (f (.. x))` must not stack overflow."""
    n = 2200
    expr = "f (" * n + "x" + ")" * n
    src = f"prelude\naxiom A : Type\naxiom f : A → A\naxiom x : A\ndef deepApp : A := {expr}\n"
    f = write_lean(tmp, "DeepApp.lean", src)
    return f, [], {}


# ------------------------------------------------------------ large files & arena caps

@elab_case(expect_codes=(0,))
def large_many_decls(tmp):
    """Large file with 2,500 declarations verifies per-command GC keeps memory bounded."""
    lines = ["prelude"]
    for i in range(2500):
        lines.append(f"theorem t{i} (P : Prop) (h : P) : P := h")
    f = write_lean(tmp, "ManyDecls.lean", "\n".join(lines) + "\n")
    return f, [], {}


@elab_case(expect_codes=(0, 1, 3))
def large_huge_nat(tmp):
    """Huge 200,000-digit integer literal in a `.lean` file."""
    digits = "9" * 200000
    src = f"def bigNat : Nat := {digits}\n"
    f = write_lean(tmp, "HugeNat.lean", src)
    return f, [], {}


@elab_case(expect_codes=(0, 1, 3))
def large_huge_string(tmp):
    """Huge 2 MB string literal in a `.lean` file."""
    src = 'def bigStr : String := "' + ("a" * 2_000_000) + '"\n'
    f = write_lean(tmp, "HugeStr.lean", src)
    return f, [], {}


@elab_case(expect_codes=(0,))
def large_huge_comment(tmp):
    """4 MB block comment before a valid theorem."""
    src = "prelude\n/- " + ("x" * 4_000_000) + " -/\ntheorem ok (P : Prop) (h : P) : P := h\n"
    f = write_lean(tmp, "HugeComment.lean", src)
    return f, [], {}


@elab_case(expect_codes=(1, 3))
def binary_source(tmp):
    """Invalid UTF-8 / binary garbage `.lean` file must fail cleanly, never trap."""
    f = write_lean(tmp, "Bin.lean", b"\xff\xfe\x00\x01not utf8 \xc0\x80\n")
    return f, [], {}


@elab_case(expect_codes=(3,), expect_stderr="cap exceeded")
def arena_cap_entries(tmp):
    """Configurable `LOEB_MAX_ARENA_ENTRIES` cap returns clean exit 3."""
    lines = ["prelude"]
    for i in range(60):
        lines.append(f"theorem c{i} (P Q : Prop) (h : P) : Q → P := fun _ => h")
    f = write_lean(tmp, "CapEntries.lean", "\n".join(lines) + "\n")
    return f, [], {"LOEB_MAX_ARENA_ENTRIES": "120"}


@elab_case(expect_codes=(3,), expect_stderr="cap exceeded")
def arena_cap_stx(tmp):
    """Configurable `LOEB_MAX_STX_NODES` cap returns clean exit 3."""
    lines = ["prelude"]
    for i in range(60):
        lines.append(f"theorem s{i} (P : Prop) (h : P) : P := h")
    f = write_lean(tmp, "CapStx.lean", "\n".join(lines) + "\n")
    return f, [], {"LOEB_MAX_STX_NODES": "80"}


@elab_case(expect_codes=(3,), expect_stderr="cap exceeded")
def arena_cap_bytes(tmp):
    """Configurable `LOEB_MAX_ARENA_MB` cap returns clean exit 3."""
    lines = ["prelude"]
    # Distinct live theorems with distinct types/names grow live arena bytes past 1 MB cleanly.
    for i in range(1500):
        lines.append(f"theorem k{i} (p0 p1 p2 p3 p4 p5 : Prop) (h : p0) : p1 → p2 → p3 → p4 → p5 → p0 := fun _ _ _ _ _ => h")
    f = write_lean(tmp, "CapBytes.lean", "\n".join(lines) + "\n")
    return f, [], {"LOEB_MAX_ARENA_MB": "1"}


def rss(pid):
    out = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return int(out) * 1024 if out else 0


def usage_seconds(pid):
    out = subprocess.run(["ps", "-o", "time=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    seconds = 0.0
    for part in out.split(":") if out else []:
        seconds = seconds * 60 + float(part)
    return seconds


def run_check(loeb, path, extra_args, extra_env, limit):
    """Run `loeb check path ...` with time and memory monitoring."""
    start = time.monotonic()
    err = tempfile.TemporaryFile()
    env = os.environ.copy()
    env.update(extra_env)
    child = subprocess.Popen([str(loeb), "check", str(path), *extra_args], stdout=subprocess.DEVNULL, stderr=err, env=env)
    stopped = None
    while True:
        pid, status, usage = os.wait4(child.pid, os.WNOHANG)
        if pid:
            break
        if usage_seconds(child.pid) > limit or time.monotonic() - start > 10 * limit:
            stopped = "timeout"
        elif rss(child.pid) > BYTES:
            stopped = "memory"
        if stopped:
            child.kill()
            _, status, usage = os.wait4(child.pid, 0)
            break
        time.sleep(0.05)
    child.returncode = 0
    peak = usage.ru_maxrss if sys.platform == "darwin" else usage.ru_maxrss * 1024
    err.seek(0)
    text = err.read(2000).decode(errors="replace")
    code = None
    if stopped:
        result = stopped
    elif os.WIFSIGNALED(status):
        result = signal.Signals(os.WTERMSIG(status)).name
    else:
        code = os.waitstatus_to_exitcode(status)
        label = {0: "accepted", 1: "refused", 3: "unsupported"}.get(code, f"exit {code}")
        if peak > BYTES:
            result = "memory"
        else:
            first_line = text.strip().splitlines()[0][:90] if text.strip() else ""
            result = f"{label} ({first_line})" if first_line and code != 0 else label
    return result, code, text, usage.ru_utime + usage.ru_stime, peak


def run_suite(loeb, only="", seconds=60.0):
    """Run matching hostile elaborator cases and return `{name: report_dict}`."""
    results = {}
    for name, (make, expect_codes, expect_stderr) in ELAB_CASES.items():
        if only not in name:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lean_file, extra_args, extra_env = make(root)
            bytes_ = lean_file.stat().st_size
            result, code, stderr, cpu_s, peak = run_check(loeb, lean_file, extra_args, extra_env, seconds)
            ok = (
                code in expect_codes
                and peak <= BYTES
                and (expect_stderr is None or expect_stderr in stderr)
            )
            results[name] = {
                "result": result,
                "seconds": round(cpu_s, 2),
                "peak": peak,
                "bytes": bytes_,
                "ok": ok,
            }
            print(f"{'ok     ' if ok else 'FINDING'} {name}: {result}, {cpu_s:.2f} s, {peak >> 20} MB, file {bytes_ >> 10} KB", flush=True)
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", type=Path, default=Path(".build/loeb"))
    ap.add_argument("--only", default="", help="only cases containing this text")
    ap.add_argument("--seconds", type=float, default=60, help="processor time limit per case")
    args = ap.parse_args()
    results = run_suite(args.loeb.resolve(), only=args.only, seconds=args.seconds)
    bad = [name for name, r in results.items() if not r["ok"]]
    print(f"{len(results)} elab cases, {len(bad)} findings")
    return 1 if bad or not results else 0


if __name__ == "__main__":
    sys.exit(main())
