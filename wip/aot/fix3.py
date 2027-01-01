import os; os.chdir(os.path.expanduser('~/loeb-work/aot'))
def sub(f,ps):
    t=open(f).read()
    for a,b in ps:
        assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    open(f,'w').write(t)
f='runtime/vm.blood'; t=open(f).read()
i=t.index('priv fn run_step('); j=t.index('/// Evaluate a fully applied IR function.')
body=t[i:j]
body=body.replace('''priv fn run_step(mut vm: Vm, mut f: Frame) -> Action fails { RtError } {
    vm.last_function = f.name
''','''/// Run steps of a frame until one leaves it.
priv fn run_steps(mut vm: Vm, mut f: Frame) -> Action fails { RtError } {
    while true {
        let action = run_step(mut vm,mut f)?
        if !(action is .Next) { return move action }
        if vm.fuel == 0 { fail .Timeout }
        vm.fuel -= 1
        vm.steps += 1
    }
    fail .Panic
}

@inline
priv fn run_step(mut vm: Vm, mut f: Frame) -> Action fails { RtError } {
    vm.last_function = f.name
''')
body=body.replace('f.joins.insert(j,id)','f.joins.push((j,id))').replace('''            let .Some(jid) = f.joins.get_cloned(j) else { fail .Panic }
''','''            let at = f.joins.len()
            while at > 0 && f.joins[at-1].0 != j { at -= 1 }
            if at == 0 { fail .Panic }
            let jid = f.joins[at-1].1
''').replace('''            let xs = arguments(f,args)?
            for i in 0..params.len() { put(mut f,params[i],xs[i])? }
''','''            if params.len() == 1 { put(mut f,params[0],reg(f,args[0])?)? } else {
                let xs = arguments(f,args)?
                for i in 0..params.len() { put(mut f,params[i],xs[i])? }
            }
''')
t=t[:i]+body+t[j:]
t=t.replace('ev.action = run_step(mut vm,mut ev','ev.action = run_steps(mut vm,mut ev').replace('joins: Map<u64,u64> = Map.new()','joins: Vec<(u64,u64)> = []')
open(f,'w').write(t)
sub('runtime/ir.blood',[('''    linked: Vec<u64> = [],
''','''    linked: Vec<u64> = [],
    /// The last steps that were looked up in `decoded`: image, place and id.
    recent: Vec<(u64,u64,u64)> = [],
'''),
('''    if vm.ir.decoded.get_cloned((image,p)) is .Some(id) { return id }
''','''    if vm.ir.recent.is_empty() { vm.ir.recent = Vec.filled(4096,(std.u64.MAX,0u64,0u64)) }
    let k = ((p >> 3) ^ (image << 5)) & 4095
    let seen = vm.ir.recent[k]
    if seen.0 == image && seen.1 == p { return seen.2 }
    if vm.ir.decoded.get_cloned((image,p)) is .Some(id) { vm.ir.recent[k] = (image,p,id); return id }
'''),
])
sub('runtime/ir.blood',[('    if vm.ir.decls.contains(name) { return }\n    let .Some(loc)','    if vm.ir.decls.get_view(name) is .Some(_) { return }\n    let .Some(loc)')])
