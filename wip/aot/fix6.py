import os; os.chdir(os.path.expanduser('~/loeb-work/aot'))
def sub(f,ps):
    t=open(f).read()
    for a,b in ps:
        assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    open(f,'w').write(t)
sub('runtime/extern_expr_equal.blood',[
('''    if args.len() != 2 { fail .Panic }
    let todo''','''    if args.len() != 2 { fail .Panic }
    if args[0] == args[1] { return extern_bit(true) }
    // Most expressions differ in their hash.
    if op != 2 && args[0] is .Ref { .. } && args[1] is .Ref { .. } && (expr_data(vm,args[0])? ^ expr_data(vm,args[1])?) & 0xffffffff != 0 { return extern_bit(false) }
    let todo'''),
('''    let seen: Set<(u64,u64)> = Set.new()
''','''    let seen: Set<(u64,u64)> = Set.new()
    let count = 0u64
'''),
('''        if !seen.insert((vm.object_id(a)?,vm.object_id(b)?)) { continue }
''','''        // Small terms are done before the set would pay.
        count += 1
        if count > 24 && !seen.insert((vm.object_id(a)?,vm.object_id(b)?)) { continue }
'''),
])
sub('runtime/object.blood',[('''    vm.alloc(.Ctor { tag,fields: move fields,scalars: Vec.zeroed_u8(scalar_bytes) })
''','''    let scalars = scalar_buffer(mut vm,scalar_bytes,0)
    vm.alloc(.Ctor { tag,fields: move fields,scalars: move scalars })
''')])
t=open('runtime/vm.blood').read()
t=t.replace('''priv fn arguments(f: Frame, ids: Vec<u64>) -> Vec<Value> fails { RtError } {
    let xs: Vec<Value> = Vec.with_capacity(ids.len())
''','''priv fn arguments(mut vm: Vm, f: Frame, ids: Vec<u64>) -> Vec<Value> fails { RtError } {
    let n = ids.len()
    if n < 9 && (try vm.spare.values[n].pop()) is .Ok(out) {
        for i in 0..n { out[i] = reg(f,ids[i])? }
        return move out
    }
    let xs: Vec<Value> = Vec.with_capacity(n)
''')
t=t.replace('arguments(f,','arguments(mut vm,f,')
a='''                    for i in 0..xs.len() { put(mut f,d.params[i],xs[i])? }
'''
assert t.count(a)==1; t=t.replace(a,a+'''                    recycle(mut vm,move xs)
''')
open('runtime/vm.blood','w').write(t)
