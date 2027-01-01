# bsym.sh OUT : translated build of the working tree with symbols
. ~/loeb-work/aot-env.sh; cd ${TREE:-~/loeb-work/aot}; sed 's/build "$entry" --release/build "$entry" --release --symbols/' runtime/aot_build.sh > ~/loeb-work/tmp-aot/aot_build_sym.sh; nice sh ~/loeb-work/tmp-aot/aot_build_sym.sh loeb.elab.main $1 2>&1 | tail -2
