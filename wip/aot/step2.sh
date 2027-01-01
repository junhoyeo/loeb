cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh
elan run leanprover/lean4:v4.35.0 lean probe/Anon.lean && echo "Lean accepts Anon"
(cd vc; sh ../q.sh nice blood build loeb.elab.main --release -o ../bin-vc 2>&1 | grep -i error)
python3 long.py probe/Anon.lean -- bin-vb bin-vx bin-vc
(cd vx; sh ../q.sh env LEAN_ABORT_ON_NONLINEAR=1 nice blood test --engine native runtime/extern_host_probe_tests.blood 2>&1 | tail -5)
(cd vb; sh ../q.sh env LEAN_ABORT_ON_NONLINEAR=1 nice blood test --engine native runtime/extern_host_probe_tests.blood 2>&1 | tail -3)
date
