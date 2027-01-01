# usage: cmp2.sh BINARY FILE... : run translated (the limit of the build) and interpreted (LOEB_AOT=0), compare output
. ~/loeb-work/aot-env.sh; bin=$1; shift; D=$(mktemp -d /tmp/aotcmp.XXXX)
strip(){ sed -E 's/"(import|parse|elab|kernel)_ms":[0-9.e-]+/"\1_ms":0/g' $1; }
for f in "$@"; do b=$(basename $f .lean)
for m in on off; do if [ $m = on ]; then env -u LOEB_AOT /usr/bin/time -l $bin $f > $D/$b.$m 2> $D/$b.$m.err; else LOEB_AOT=0 /usr/bin/time -l $bin $f > $D/$b.$m 2> $D/$b.$m.err; fi
awk -v m=$m -v b=$b '/user/{u=$3;s=$5} /instructions/{i=$1} /maximum/{r=$1} END{printf "%-10s %-3s cpu %.2f s instr %.2f G rss %.0f MB",b,m,u+s,i/1e9,r/1e6}' $D/$b.$m.err; echo "  $(grep -o '"status":"[^"]*"' $D/$b.$m | sort | uniq -c | tr '\n' ' ' | cut -c1-90)"; done
strip $D/$b.on > $D/a; strip $D/$b.off > $D/b; [ -s $D/a ] && cmp -s $D/a $D/b && echo "   same output" || { echo "   DIFFERENT"; diff $D/a $D/b | cut -c1-200 | head -4; }; done
