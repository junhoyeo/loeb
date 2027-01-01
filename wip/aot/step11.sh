cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; T=$PWD
ALL=1 python3 quick.py $T/ud $T/bin-ud $T/bin-uy; date
TREE=$T/uy sh q.sh sh bsymt.sh $T/bin-uys; date
