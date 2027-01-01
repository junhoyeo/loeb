# cold.sh LABEL SRC [env] : instructions, memory and time of a build without caches
. ~/loeb-work/aot-env.sh; l=$1; cd $2; shift 2; rm -rf /tmp/aot-db-$l; ~/loeb-work/tmp-aot/q.sh true
/usr/bin/time -l nice env BLOOD_OBJ_CACHE=0 "$@" blood --db /tmp/aot-db-$l build loeb.elab.main --release --self-profile -o /tmp/aot-cold-$l > /tmp/aot-cold-$l.log 2>&1
echo "$l $(grep -E 'peak rss' /tmp/aot-cold-$l.log) $(awk '/ real /{print $1" s, user "$3} /maximum resident/{printf "rss %.2f GB ",$1/1e9} /instructions/{printf "%.0f G instr ",$1/1e9} /peak memory/{printf "footprint %.2f GB",$1/1e9}' /tmp/aot-cold-$l.log)"; grep -E "^(emit|check|close|render) " /tmp/aot-cold-$l.log; rm -rf /tmp/aot-db-$l
