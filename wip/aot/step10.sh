cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; L=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)/lib/lean
rm -rf half; mkdir half; rsync -a --exclude .build uy/.build/aot/src/ half/; rm half/runtime/aot_code_*
(cd uy; cp runtime/aot_gen_main.blood /tmp/gm.bak; sed -i '' 's/,200000)/,100000)/' runtime/aot_gen_main.blood; blood build loeb.aot_gen.main --release -o ../gen-half 2>&1 | tail -1; git checkout runtime/aot_gen_main.blood; rm -rf ../half-new; ../gen-half $L Lean runtime/aot_functions.txt ../half-new 2>&1 | tail -1)
cp half-new/*.blood half/runtime/; ls half/runtime/aot_code_* | wc -l
python3 mem.py default uy/.build/aot/src
python3 mem.py jobs4 uy/.build/aot/src 4 | head -1
python3 mem.py half half | head -1
date
