# usage: three.sh BINARY OUTDIR [MODES] [FILES] : run Mathlib files translated and interpreted, one at a time
. ~/loeb-work/aot-env.sh; bin=$1; out=$2; modes=${3:-"1x 0"}; files=${4:-"Logic/Function/Basic Logic/Relation Data/List/Basic"}; mkdir -p $out
cd ~/loeb-refs/mathlib4-v4.35.0
for f in $files; do b=$(echo $f | tr / _); for m in $modes; do quiet
 [ $m = 0 ] && export LOEB_AOT=0 || unset LOEB_AOT
 nice perl -e 'alarm shift; exec @ARGV' 900 /usr/bin/time -l $bin Mathlib/$f.lean > $out/$b.$m 2> $out/$b.$m.err; e=$?
 awk -v m=$m -v b=$b -v e=$e '/user/{r=$1;u=$3;s=$5} /instructions/{i=$1} /maximum/{x=$1} END{printf "%-22s aot=%-2s exit %s cpu %.1f s (user %.1f) wall %.1f instr %.1f G rss %.0f MB",b,m,e,u+s,u,r,i/1e9,x/1e6}' $out/$b.$m.err
 echo "  ok $(grep -c '"status":"ok"' $out/$b.$m) of $(grep -c '"status"' $out/$b.$m)"; done
 set -- $modes; if [ $# = 2 ]; then for m in $modes; do sed -E 's/"[a-z_]+_ms":[0-9.e-]+/"ms":0/g' $out/$b.$m > /tmp/three.$m; done; cmp -s /tmp/three.$1 /tmp/three.$2 && echo "   same output" || { echo "   DIFFERENT"; diff /tmp/three.$1 /tmp/three.$2 | cut -c1-220 | head -6; }; fi
done
