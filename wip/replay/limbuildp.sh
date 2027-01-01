#!/bin/sh
# limbuild.sh STEPS ROOM: loeb with these limits, as loeb-STEPSm-ROOMmb. ROOM 0: no limit on what is stored.
export ELAN_HOME="$HOME/loeb-work/replay/.build/elan" PATH="$HOME/.blood:$HOME/.elan/bin:$PATH"
cd "$HOME/loeb-work/replay/.build/data"; D=limp-$1-$2; rm -rf $D; cp -Rc lim $D; cd $D
r=$2; [ $r = 0 ] && r=1000000
sed -i '' "s/^pub const DECLARATION_BUDGET: u64 = .*/pub const DECLARATION_BUDGET: u64 = ${1}000000/" interchange/export_load.blood
sed -i '' "s/^priv const ROOM: u64 = .*/priv const ROOM: u64 = ${r}000000/" kernel/state.blood
blood build loeb.main --release -o ../loebp-$1-$2 2>&1 | grep -v advice | tail -1; cd ..; rm -rf $D
