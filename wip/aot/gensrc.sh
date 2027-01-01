# gensrc.sh TREE LIST OUT : the source tree with generated code for a list, without a build
. ~/loeb-work/aot-env.sh; cd ~/loeb-work/tmp-aot
L=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)/lib/lean; mkdir -p $3
rsync -a --delete --exclude /.build --exclude /.git $1/ $3/
cp $2 $3/runtime/aot_functions.txt; rm -rf $3.new
$1/.build/aot-gen $L Lean $2 $3.new; cp $3.new/*.blood $3/runtime/; rm -rf $3.new
