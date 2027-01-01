# bld.sh TREE OUT [MATHLIB]: translated build
cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh
cd $1; AOT_MATHLIB=${3:-0} sh ../q.sh nice /usr/bin/time -l sh runtime/aot_build.sh loeb.elab.main ~/loeb-work/tmp-aot/$2 > ../bld-$2.log 2>&1; grep -E "error|real|maximum|wanted" ../bld-$2.log | cut -c1-200; ls -la ../$2; uptime
