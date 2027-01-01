# usage: gen.sh LIST  -> generated files in the source tree
. ~/loeb-work/aot-env.sh; cd ~/loeb-work/aot
R="$HOME/loeb-work/aot/runtime/compiled:$LEAN_PATH:$HOME/loeb-work/tmp-aot/oracle"
rm -rf ../tmp-aot/gen4; .build/aot-gen "$R" AotAll $1 ../tmp-aot/gen4 2>&1 | tail -1
find runtime -name 'aot_code_*.blood' -delete; cp ../tmp-aot/gen4/*.blood runtime/
