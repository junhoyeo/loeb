# kpatch.py LEVEL : in a scratch tree, 1 = accept an identical declaration again; 2 = also trust proofs of the environment
import sys
L=int(sys.argv[1]); f='runtime/lean_kernel_session.blood'; t=open(f).read()
def r(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
r('    if ses.s.env.by_name.contains(own) { return .None }\n','''    if ses.s.env.by_name.get_cloned(own) is .Some(old) {
        if !session_equal(ses.s.env.consts[old],info) { return .None }
        for dep in loeb.elab.rt_kernel_deps(mut ses.s,old)? {
            if dep != own && !session_same(mut vm,ses,kenv,dep)? { return .None }
        }
        return .Some(own)
    }
''')
r('''        vm.inc(ci,1)?
        ses.held.insert(name,ci)
''','''        vm.inc(ci,1)?
        if ses.held.get_cloned(name) is .Some(old) { vm.dec(old,1)? }
        ses.held.insert(name,ci)
''')
r('priv fn session_same(','''/// Whether a declaration is the one that the session checked. Equal terms have equal ids.
priv fn session_equal(a: loeb.elab.ConstInfo,b: loeb.elab.ConstInfo) -> bool {
    if a.name != b.name || a.params != b.params || a.ty != b.ty || a.safety != b.safety { return false }
    match a.kind {
        .Theorem { value: x } => b.kind is .Theorem { value: y } && x == y,
        .Opaque { value: x } => b.kind is .Opaque { value: y } && x == y,
        .Definition { value: x,height: h,abbreviation: k } => b.kind is .Definition { value: y,height: i,abbreviation: l } && x == y && h == i && k == l,
        _ => false,
    }
}

priv fn session_same(''')
if L>1:
    r('    held: Map<u64,Value> = Map.new(),\n}','    held: Map<u64,Value> = Map.new(),\n    full: bool = false,\n}')
    r('    let fresh = ses.held.is_empty()\n','    let fresh = ses.held.is_empty()\n    let again = result is .Err(.Lean { .. }) && !ses.full\n')
    r('    if result is .Err(e) { fail e.clone() }\n','''    if again {
        if result is .Err(.Lean { value }) { vm.dec(value,1)? }
        vm.kernel_session = .Some(KernelSession { full: true })
        return session_ask(mut vm,kenv,tag,val,ci)?
    }
    if result is .Err(e) { fail e.clone() }
''')
    r('kernel_load_one(mut vm,kenv,mut ses.s,dep,behind)?','kernel_load_one(mut vm,kenv,mut ses.s,dep,behind,!ses.full)?')
    g='runtime/lean_kernel.blood'; t2=open(g).read()
    for a,b in [('dep: u64,behind: bool) -> Option<Value>','dep: u64,behind: bool,trust: bool = false) -> Option<Value>'),
      ('        kernel_info(vm,mut s,vm.tag(ci)?,vm.field(ci,0)?)?\n    } else {','        kernel_info(vm,mut s,vm.tag(ci)?,vm.field(ci,0)?,trust)?\n    } else {'),
      ('tag: u64,v: Value) -> loeb.elab.ConstInfo','tag: u64,v: Value,trust: bool = false) -> loeb.elab.ConstInfo'),
      ('        2 => .Theorem {value:','        2 => if trust { .Axiom } else { .Theorem {value:'),
      ('            .Opaque {value:expr_from_vm_for_kernel(vm,mut s,vm.field(v,1)?)?}','            if trust { .Axiom } else { .Opaque {value:expr_from_vm_for_kernel(vm,mut s,vm.field(v,1)?)?} }')]:
        assert t2.count(a)==1,(a,t2.count(a)); t2=t2.replace(a,b)
    a='.Theorem {value:expr_from_vm_for_kernel(vm,mut s,vm.field(v,1)?)?},'; assert t2.count(a)==1; t2=t2.replace(a,a[:-1]+' },')
    open(g,'w').write(t2)
open(f,'w').write(t)
