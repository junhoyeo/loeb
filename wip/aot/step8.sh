cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; T=$PWD
while pgrep -f "sh step7.sh" >/dev/null; do sleep 2; done
TREE=$T/ux sh q.sh sh bsymt.sh $T/bin-uxs
export LOEB_RUNTIME_DIR=$T/ux/runtime/compiled
sh q.sh true
(nice /usr/bin/time -l ./bin-ux lie/Twice.lean 2>&1 >/dev/null | grep "instructions ret\|real" | tr '\n' ' '; echo Twice) &
sh late.sh $T/bin-uxs $T/lie/Plain.lean 6 20 $T/lie/plain.sample; wait; date
