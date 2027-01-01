# foot.sh TREE : cold build of the generated tree, peak footprint (counts compressed memory)
. ~/loeb-work/aot-env.sh; cd ~/loeb-work/tmp-aot/$1/.build/aot/src
BLOOD_OBJ_CACHE=0 sh ~/loeb-work/tmp-aot/q.sh nice /usr/bin/time -l ~/.blood/blood build loeb.elab.main --release -o ~/loeb-work/tmp-aot/foot-$1 2>&1 | grep -E "real|maximum|footprint|error"
