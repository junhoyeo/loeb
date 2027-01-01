export PATH=$HOME/loeb-work/tmp-aot/bin:$HOME/.blood:$HOME/.elan/bin:$PATH
export LEAN_PATH=$(cat ~/loeb-refs/LEAN_PATH.txt)
quiet(){ while [ -e ~/loeb-refs/QUIET ]; do sleep 5; done; }
export LOEB_RUNTIME_DIR=$HOME/loeb-work/aot/runtime/compiled
lim(){ perl -e 'alarm shift; exec @ARGV or die' "$@"; }
export XDG_CACHE_HOME=$HOME/loeb-work/tmp-aot/cache
