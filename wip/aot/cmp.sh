# usage: cmp.sh BINARY FILE... : run translated and interpreted, compare the output, show the cost
. ~/loeb-work/aot-env.sh; bin=$1; shift
strip(){ sed -E 's/"(import|parse|elab|kernel)_ms":[0-9.e-]+/"\1_ms":0/g' $1; }
for f in "$@"; do b=$(basename $f .lean)
for m in 1 0; do LOEB_AOT=$m /usr/bin/time -l $bin $f > /tmp/cmp.$b.$m 2> /tmp/cmp.$b.$m.err; awk -v m=$m -v b=$b '/user/{u=$3;s=$5} /instructions/{i=$1} /maximum/{r=$1} END{printf "%-10s aot=%s cpu %.2f s (user %.2f) instr %.2f G rss %.0f MB",b,m,u+s,u,i/1e9,r/1e6}' /tmp/cmp.$b.$m.err; echo "  $(grep -o '"status":"[^"]*"' /tmp/cmp.$b.$m | sort | uniq -c | tr '\n' ' ' | cut -c1-90)"; done
strip /tmp/cmp.$b.1 > /tmp/a; strip /tmp/cmp.$b.0 > /tmp/b; cmp -s /tmp/a /tmp/b && echo "   same output" || { echo "   DIFFERENT"; diff /tmp/a /tmp/b | cut -c1-200 | head -4; }; done
