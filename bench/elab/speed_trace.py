#!/usr/bin/env python3
"""Put timers into a separate checkout of Loeb, to say why a command is slow.

    git worktree add --detach .build/trace HEAD
    python3 bench/elab/speed_trace.py .build/trace
    cd .build/trace && blood build loeb.elab.main --release -o ../loeb-elab-trace

It changes the sources, so never run it on a checkout with work in it. For each command, the built
driver prints one line to stderr: `TRACE start {nanoseconds per part}`. The parts do not overlap:

    vm_start      start of the machine for compiled tactics
    vm_sync       earlier commands that the machine repeats, without vm_kernel
    vm_tactic     compiled tactics and elaborators, without vm_kernel
    vm_kernel     Loeb's kernel on the declarations that the machine adds
    again         elaboration of the command again after each compiled tactic
    copies        copies and rollbacks of the state and of the kernel around compiled tactics
    macro_code    decoding of the compiled code of macros
    kernel_import the kernel on imported declarations
    kernel_own    the kernel on the declarations of the command
    native        the rest of the elaboration
"""
from pathlib import Path
import subprocess
import sys

NOW = "std.perf.now_ns()"
CHANGES = {
    "runtime/object.blood": [("    broken: Option<str> = .None,\n}", "    broken: Option<str> = .None,\n    t_kernel: u64 = 0,\n}")],
    "runtime/ir.blood": [("    plain: bool = false,\n}", "    plain: bool = false,\n    t_load: u64 = 0, t_depth: u64 = 0,\n}")],
    "runtime/ir_mapped.blood": [
        ("priv fn rt_load(mut store: loeb.rt.IrStore, mod: u64) fails { ElabError } {\n",
         "priv fn rt_load(mut store: loeb.rt.IrStore, mod: u64) fails { ElabError } {\n"
         f"    let begun = {NOW}\n    store.t_depth += 1\n"
         "    let result = try rt_load_timed(mut store,mod)\n    store.t_depth -= 1\n"
         f"    if store.t_depth == 0 {{ store.t_load += {NOW}-begun }}\n    result?\n}}\n\n"
         "priv fn rt_load_timed(mut store: loeb.rt.IrStore, mod: u64) fails { ElabError } {\n")],
    "runtime/lean_add_decl.blood": [
        ("priv fn kernel_add(mut vm: Vm,kenv: Value,decl: Value,check: bool) -> Value fails { RtError } {\n",
         "priv fn kernel_add(mut vm: Vm,kenv: Value,decl: Value,check: bool) -> Value fails { RtError } {\n"
         f"    let begun = {NOW}\n    let result = try kernel_add_timed(mut vm,kenv,decl,check)\n"
         f"    vm.t_kernel += {NOW}-begun\n    result?\n}}\n\n"
         "priv fn kernel_add_timed(mut vm: Vm,kenv: Value,decl: Value,check: bool) -> Value fails { RtError } {\n")],
    "elab/bridge.blood": [
        ("pub struct Bridge { kernel: loeb.Kernel, admitted: Map<u64, u64> }",
         "pub struct Bridge { kernel: loeb.Kernel, admitted: Map<u64, u64>, t_own: u64 = 0 }"),
        ("    b.admit(s, id)?\n}\n\npriv fn bridge_const_id",
         f"    let begun = {NOW}\n    let result = try b.admit(s, id)\n"
         f"    if visiting.len() == 1 {{ b.t_own += {NOW}-begun }}\n    result?\n}}\n\npriv fn bridge_const_id")],
    "runtime/file_runtime.blood": [
        ("header_ns:u64 = 0,\n}", "header_ns:u64 = 0,\n    t_start:u64 = 0, t_sync:u64 = 0, t_service:u64 = 0, t_vk_sync:u64 = 0, t_vk_service:u64 = 0,\n"
         "    t_again:u64 = 0, t_copies:u64 = 0,\n}"),
        ("        rt.initialized_ns = start.elapsed_ns()\n", "        rt.initialized_ns = start.elapsed_ns()\n        rt.t_start += rt.initialized_ns\n"),
        ("        rt.synchronized_ns += start.elapsed_ns()\n", "        rt.synchronized_ns += start.elapsed_ns()\n        rt.t_sync += start.elapsed_ns()\n"),
    ],
}
REPLAY = [
    ("    let baseline = module_snapshot(mut s)\n    let result = try command_replay_attempts",
     f"    let snap = {NOW}\n    let baseline = module_snapshot(mut s)\n    rt.t_copies += {NOW}-snap\n    let result = try command_replay_attempts"),
    ("        let attempt = try elab_command(mut s,cmd)\n",
     f"        let begun = {NOW}\n        let attempt = try elab_command(mut s,cmd)\n        if proofs != 0 {{ rt.t_again += {NOW}-begun }}\n"),
    ("        file_runtime_prepare(mut rt,baseline)?\n",
     "        let vk0 = rt.vm.t_kernel\n        let start0 = rt.t_start\n        file_runtime_prepare(mut rt,baseline)?\n        rt.t_vk_sync += rt.vm.t_kernel-vk0\n"),
    ("        let bmark = b.save()?\n",
     f"        let c0 = {NOW}\n        let bmark = b.save()?\n        let c1 = {NOW}\n        rt.t_copies += c1-c0\n        let vk1 = rt.vm.t_kernel\n"),
    ("        let restored = try b.restore(bmark)\n        if restored is .Err(_) {",
     f"        let restored = try b.restore(bmark)\n        rt.t_service += {NOW}-c1\n        rt.t_vk_service += rt.vm.t_kernel-vk1\n        if restored is .Err(_) {{"),
    ("        module_continue(mut s,baseline.clone())?\n        s.tactics.compiled = move cache\n",
     f"        let c2 = {NOW}\n        module_continue(mut s,baseline.clone())?\n        s.tactics.compiled = move cache\n        rt.t_copies += {NOW}-c2\n"),
]
MAIN = [
    ("    let before = std.sys.Clock.now()\n    let target = command_decl_name(mut s, cmd)\n",
     "    let before = std.sys.Clock.now()\n    let load0 = s.parser.runtime.t_load\n    let own0 = b.t_own\n"
     "    rt.t_start = 0\n    rt.t_sync = 0\n    rt.t_service = 0\n    rt.t_vk_sync = 0\n    rt.t_vk_service = 0\n    rt.t_again = 0\n    rt.t_copies = 0\n"
     "    let target = command_decl_name(mut s, cmd)\n"),
    ("    command_report_missing(name, status, s.stx[cmd].start, s.stx[cmd].end, parse_ns,\n",
     "    let t_all = elaborated_at - before\n    let t_load = s.parser.runtime.t_load.saturating_sub(load0)\n    let t_own = b.t_own.saturating_sub(own0)\n"
     "    let t_kernel = checked_at - kernel_start - evidence_ns\n"
     "    let t_known = rt.t_start+rt.t_sync+rt.t_service+rt.t_again+rt.t_copies+t_load\n"
     "    std.sys.Stdio.eprintln(\"TRACE ${s.stx[cmd].start} {\\\"vm_start\\\":${rt.t_start},\\\"vm_sync\\\":${rt.t_sync.saturating_sub(rt.t_vk_sync)},"
     "\\\"vm_tactic\\\":${rt.t_service-rt.t_vk_service},\\\"vm_kernel\\\":${rt.t_vk_sync+rt.t_vk_service},\\\"again\\\":${rt.t_again},"
     "\\\"copies\\\":${rt.t_copies},\\\"macro_code\\\":${t_load},\\\"kernel_own\\\":${std.num.min(t_own,t_kernel)},"
     "\\\"kernel_import\\\":${t_kernel.saturating_sub(t_own)},\\\"native\\\":${t_all.saturating_sub(t_known)}}\")\n"
     "    command_report_missing(name, status, s.stx[cmd].start, s.stx[cmd].end, parse_ns,\n"),
]


def patch(path, changes):
    text = path.read_text()
    for old, new in changes:
        if text.count(old) != 1:
            raise SystemExit(f"{path}: the source has changed, {text.count(old)} places for: {old[:80]!r}")
        text = text.replace(old, new)
    path.write_text(text)


def main():
    root = Path(sys.argv[1]).resolve()
    if not (root / ".git").is_file():
        raise SystemExit("expected a separate git worktree")
    if subprocess.check_output(["git", "-C", root, "status", "--porcelain", "-uno"], text=True):
        raise SystemExit("the worktree has changes")
    replay = [p for d in ("elab", "runtime") for p in (root / d).glob("*.blood")
              if "priv fn command_replay_attempts(" in p.read_text()]
    if len(replay) != 1:
        raise SystemExit("command_replay_attempts has moved")
    for name, changes in CHANGES.items():
        patch(root / name, changes)
    patch(replay[0], REPLAY)
    patch(root / "elab/main.blood", MAIN)


if __name__ == "__main__":
    main()
