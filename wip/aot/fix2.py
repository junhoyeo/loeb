import os; os.chdir(os.path.expanduser('~/loeb-work/aot'))
def sub(f,ps):
    t=open(f).read()
    for a,b in ps:
        assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    open(f,'w').write(t)
sub('runtime/object.blood',[
('pub struct Spare { values: Vec<Vec<Vec<Value>>> = [[],[],[],[],[],[],[],[],[]], words: Vec<Vec<u8>> = [] }',
 'pub struct Spare { values: Vec<Vec<Vec<Value>>> = [[],[],[],[],[],[],[],[],[]], words: Vec<Vec<u8>> = [], frames: Vec<Vec<Value>> = [] }'),
('/// The buffers of released objects: by their number of values, and those of eight bytes. Most','/// The buffers of released objects: by their number of values, and those of eight bytes; and the\n/// variables of frames that returned. Most'),
('.Ctor { .. } | .Closure { .. }) { return dec_all','.Ctor { .. } | .Closure { .. } | .Array { .. }) { return dec_all'),
('        .Closure { captures, .. } => move captures,\n        _','        .Closure { captures, .. } => move captures,\n        .Array { items } => move items,\n        _'),
])
sub('runtime/extern_expr.blood',[('''        let scalars: Vec<u8> = Vec.zeroed_u8(if binder {9} else {8})
        for i in 0..8 { scalars[i] = ((data >> (8*i)) & 255).to_u8() }
''','''        let scalars = scalar_buffer(mut vm,if binder {9} else {8},data)
''')])
sub('runtime/vm.blood',[
('''    let xs: Vec<Value> = []
    for i in ids { xs.push(reg(f,i)?) }''','''    let xs: Vec<Value> = Vec.with_capacity(ids.len())
    for i in ids { xs.push(reg(f,i)?) }'''),
('''    let xs = captures.clone()
    for v in xs { vm.inc(v,1)? }
    vm.dec(fnv,1)?
    xs.append_move(move args)
''','''    let xs: Vec<Value> = Vec.with_capacity(captures.len()+args.len())
    xs.append_copy(captures)
    for v in xs { vm.inc(v,1)? }
    vm.dec(fnv,1)?
    xs.append_copy(args)
'''),
('''    let extra = xs.slice(arity,xs.len())
    xs.truncate(arity)
''','''    let extra: Vec<Value> = if xs.len() == arity { [] } else { xs.slice(arity,xs.len()) }
    xs.truncate(arity)
'''),
('''                    ev.dest = frame.dest
                    ev.extra = frame.extra
''','''                    ev.dest = frame.dest
                    ev.extra = std.mem.take(mut frame.extra)
                    spare_frame(mut vm,std.mem.take(mut frame.vars))
'''),
('''                        ev.dest = caller.dest
                        ev.frames.truncate(ev.frames.len()-1)
''','''                        ev.dest = caller.dest
                        if (try ev.frames.pop()) is .Ok(old) { spare_frame(mut vm,std.mem.take(mut old.vars)) }
'''),
('''                    let f = Frame { name: fun,image: d.image,pc: d.body,dest: ev.dest,''','''                    let vars: Vec<Value> = if (try vm.spare.frames.pop()) is .Ok(old) { move old } else { Vec.with_capacity(32) }
                    vars.push(.Tagged(0))
                    let f = Frame { name: fun,image: d.image,pc: d.body,vars: move vars,dest: ev.dest,'''),
('priv fn reg(f: Frame','''priv fn spare_frame(mut vm: Vm, move vars: Vec<Value>) {
    if vm.spare.frames.len() < 64 { vars.clear(); vm.spare.frames.push(move vars) }
}

priv fn reg(f: Frame'''),
])
