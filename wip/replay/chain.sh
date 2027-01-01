# chain.sh COMMIT: the gate on COMMIT after the running gate has ended
while pgrep -f 'data/gate.sh' >/dev/null; do sleep 5; done
sh "$HOME/loeb-work/replay/.build/data/gate.sh" "$1"
