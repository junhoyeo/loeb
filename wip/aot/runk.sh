# runk.sh BIN TREE FILE OUT : run one file with the counters
. ~/loeb-work/aot-env.sh; cd ~/loeb-work/tmp-aot; LOEB_RUNTIME_DIR=$PWD/$2/runtime/compiled sh q.sh nice /usr/bin/time -l ./$1 $3 > $4.out 2> $4.err
grep -o '"status":"[^"]*"' $4.out | sort | uniq -c
