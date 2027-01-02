"""Build a private Lean frontend with three typed probes. Never modify the toolchain."""
import argparse, hashlib, os, pathlib, subprocess, shutil
P = pathlib.Path
here = P(__file__).resolve().parent

def build(root, out):
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PATH=str(root/'bin')+':'+os.environ['PATH'])
    def run(args):
        subprocess.run(['nice', *map(str,args)],cwd=out,env=env,check=True)
    version=subprocess.check_output([root/'bin/lean','--version'],text=True)
    if 'version 4.35.0' not in version:raise ValueError('requires pinned Lean 4.35.0 release')
    mods = [('Basic','def isExprDefEq (t s : Expr)', 'def isLevelDefEq', 'eq','(t s : Expr)','Bool','t s'),
            ('WHNF','partial def whnfImp (e : Expr)', 'def reduceProjOf?', 'whnf','(e : Expr)','Expr','e'),
            ('SynthInstance','def synthInstance? (type : Expr)', 'def trySynthInstance','instance','(type : Expr) (maxResultSize? : Option Nat := none)','Option Expr','type maxResultSize?')]
    objs=[]
    for mod,needle,_,tag,params,ret,args in mods:
        p=out/'Lean/Meta'/f'{mod}.lean';p.parent.mkdir(parents=True,exist_ok=True)
        text=(root/'src/lean/Lean/Meta'/p.name).read_text()
        i=text.index(needle)
        name=needle.split('def ')[1].split(' ')[0]
        j=text.index('\n\n',i)
        # isExprDefEq has a multi-paragraph block comment.
        if mod=='Basic': j=text.index('\n\n',text.index('checkpointDefEq (mayPostpone := true) <| Meta.isExprDefEqAux t s',i))
        start=i
        if mod=='WHNF': start=text.rindex('@[export lean_whnf]',0,i)
        orig=text[i:j].replace(name,'loebOriginal'+mod, -1 if mod=='WHNF' else 1)
        wrapper=(f'set_option compiler.ignoreBorrowAnnotation true in\n@[extern "loeb_probe_{tag}"] opaque loebProbe{mod} {params} (act : MetaM ({ret})) : MetaM ({ret})\n\n'
                 +('set_option compiler.ignoreBorrowAnnotation true in\n@[export lean_whnf]\n' if mod=='WHNF' else '')
                 +f'def {name} {params} : MetaM ({ret}) := loebProbe{mod} {args} (loebOriginal{mod} {args})')
        p.write_text(text[:start]+orig+'\n\n'+wrapper+text[j:])
        c=out/f'{mod}.c';o=c.with_suffix('.o')
        stamp=out/(mod+'.stamp')
        digest=hashlib.sha256(p.read_bytes()+(root/'include/lean/version.h').read_bytes()).hexdigest()
        if not o.exists() or not stamp.exists() or stamp.read_text()!=digest:
            run([root/'bin/lean','-R','.', '-c',c,p]);run([root/'bin/leanc','-DLEAN_EXPORTING','-O2','-c',c,'-o',o])
            stamp.write_text(digest)
        objs.append(o)
    shutil.copyfile(here/'Capture.lean',out/'Capture.lean')
    run([root/'bin/lean','-R','.','-c','Capture.c','Capture.lean'])
    run([root/'bin/leanc','-DLEAN_EXPORTING','-O2','-c','Capture.c','-o','Capture.o'])
    run(['/usr/bin/clang','-O2','-I',root/'include','-c',here/'sample.c','-o','sample.o'])
    run([root/'bin/leanc','-O2','-Wl,-export_dynamic','Capture.o','sample.o',*objs,'-o','capture'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=P);p.add_argument('out',type=P)
    a=p.parse_args();build(a.root.resolve(),a.out.resolve())
