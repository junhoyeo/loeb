#!/bin/sh
# shp.sh BINARY/SHAPE: one shape on one binary, 60 s and 6 GB at most
cd "$HOME/loeb-work/replay/.build/data"; b=${1%%/*}; s=${1#*/}
sh q.sh python3 shapes.py ./$b 60 $s > "shp2/$b.$s" 2>&1
