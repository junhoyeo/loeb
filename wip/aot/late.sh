# late.sh BIN FILE SKIP_CPU_SECONDS SECONDS OUT : sample after some CPU time
nice $1 $2 > $5.out 2>$5.err & p=$!
while kill -0 $p 2>/dev/null; do c=$(ps -o time= -p $p | awk -F'[:.]' '{print $1*60+$2}'); [ "${c:-0}" -ge $3 ] && break; sleep .2; done
/usr/bin/sample $p $4 4 -mayDie -file $5 >/dev/null 2>&1; wait $p; grep -o '"status":"[^"]*"' $5.out | head -3
