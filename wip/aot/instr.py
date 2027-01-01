import re
def sub(f,*prs):
    t=open(f).read()
    for a,b in prs:
        assert t.count(a)==1,(f,a,t.count(a)); t=t.replace(a,b)
    open(f,'w').write(t)
sub('kernel/state.blood',('priv fn clear_caches(','pub fn Kernel.used(k: Kernel) -> u64 { k.budget - k.remaining }\n\npriv fn clear_caches('))
sub('elab/bridge.blood',
 ('pub struct Bridge { kernel: loeb.Kernel, admitted: Map<u64, u64> }','pub struct Bridge { kernel: loeb.Kernel, admitted: Map<u64, u64>, pk: Vec<str> = [] }'),
 ('    b.admitted.insert(id, decl)\n}\n\n/// Admit a theorem','    b.admitted.insert(id, decl)\n    let k = match s.env.consts[id].kind { .Theorem { .. } => "thm", .Definition { .. } => "def", .Opaque { .. } => "opq", _ => "ax" }\n    b.pk.push("$k ${b.kernel.used()} ${s.names.show(s.env.consts[id].name)}")\n}\n\n/// Admit a theorem'))
t=open('elab/bridge_inductive.blood').read()
a='    for i in 0..recs.len() { b.admitted.insert(recs[i], block.recursors[i]) }\n'
assert t.count(a)==1
open('elab/bridge_inductive.blood','w').write(t.replace(a,a+'    b.pk.push("ind ${b.kernel.used()} ${s.names.show(s.env.consts[id].name)}")\n'))
sub('runtime/object.blood',('    steps: u64 = 0,\n','    steps: u64 = 0,\n    pf_steps: Map<u64,u64> = Map.new(), pf_ext: Map<u64,u64> = Map.new(), pf_k: Vec<str> = [],\n'))
sub('runtime/vm.blood',
 ('priv fn run_steps(mut vm: Vm, mut f: Frame) -> Action fails { RtError } {\n','priv fn run_steps(mut vm: Vm, mut f: Frame) -> Action fails { RtError } {\n    let at = vm.steps\n    let who = f.name\n    defer vm.pf_steps.insert(who,(vm.pf_steps.get_cloned(who) ?? 0)+vm.steps-at+1)\n'),
 ('                if d.ext is .Some(id) {\n','                if d.ext is .Some(id) {\n                    vm.pf_ext.insert(fun,(vm.pf_ext.get_cloned(fun) ?? 0)+1)\n'))
open('runtime/vm.blood','a').write('''
pub fn Vm.pf_dump(mut vm: Vm, phase: str) needs { std.sys.Stdio } {
    for k in vm.pf_steps.keys_view() { std.sys.Stdio.eprintln("PF\\t$phase\\tS\\t${vm.pf_steps.get_cloned(k) ?? 0}\\t${vm.ir.names.show(k)}") }
    for k in vm.pf_ext.keys_view() { std.sys.Stdio.eprintln("PF\\t$phase\\tE\\t${vm.pf_ext.get_cloned(k) ?? 0}\\t${vm.ir.names.show(k)}") }
    for l in vm.pf_k { std.sys.Stdio.eprintln("PK\\t$phase\\t$l") }
    std.sys.Stdio.eprintln("PHASE\\t$phase")
    vm.pf_steps = Map.new(); vm.pf_ext = Map.new(); vm.pf_k = []
}
''')
sub('runtime/lean_kernel_session.blood',
 ('pub fn SessionKernel.admit(','pub fn SessionKernel.trace(mut k: SessionKernel) -> Vec<str> { std.mem.replace(mut k.inner.pk,[]) }\n\npub fn SessionKernel.admit('),
 ('    if ses.s.env.by_name.contains(own) { return .None }\n','    if ses.s.env.by_name.contains(own) { vm.pf_k.push("RESTART known ${ses.s.names.show(own)}"); return .None }\n'),
 ('!session_same(mut vm,ses,kenv,dep)? { return .None }','!session_same(mut vm,ses,kenv,dep)? { vm.pf_k.push("RESTART other ${ses.s.names.show(dep)}"); return .None }'),
 ('    if (try ses.kernel.admit(mut ses.s,id)) is .Err(e) { fail add_refused(mut vm,e)? }\n','''    vm.pf_k.push("ASK tag=$tag loaded=${visited.len()} ${ses.s.names.show(own)}")
    let res = try ses.kernel.admit(mut ses.s,id)
    for l in ses.kernel.trace() { vm.pf_k.push(l.clone()) }
    if res is .Err(e) { vm.pf_k.push("REFUSED"); fail add_refused(mut vm,e)? }
'''))
sub('runtime/lean_add_decl.blood',('    let built = try loeb.elab.rt_inductive(','    vm.pf_k.push("INDUCTIVE ${s.names.show(given[0])}")\n    let built = try loeb.elab.rt_inductive('),
 ('        let b = Bridge.new(budget)\n        for id in first','        let b = Bridge.new(budget)\n        for id in first'))
sub('runtime/convert_tactic.blood',('    let result = if req.kind==.Macro {\n','    vm.pf_dump("before")\n    let result = if req.kind==.Macro {\n'),
 ('    let pair = vm.field(result,0)?\n    if vm.tag(result)? != 0 {','    vm.pf_dump("tactic")\n    let pair = vm.field(result,0)?\n    if vm.tag(result)? != 0 {'))
sub('elab/main.blood',('    let checked_at = std.sys.Clock.now()\n    // A gen','    for l in b.pk { std.sys.Stdio.eprintln("PD\\t$name\\t$l") }\n    b.pk = []\n    let checked_at = std.sys.Clock.now()\n    // A gen'))
