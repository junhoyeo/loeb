#!/usr/bin/env python3
"""Compare `loeb import -j N` with `-j 1`: exit status, stdout and stderr must be the same bytes.

    python3 bench/parallel/compare.py --loeb .build/loeb --corpus .build/corpus/core [--mutants 20] [--seed 1]
    python3 bench/parallel/compare.py --loeb .build/loeb --hostile
    python3 bench/parallel/compare.py --loeb .build/loeb --repeat 100 FILE...

`--corpus` takes each file of the directory and mutants of it. A mutant has one to four of the
changes of bench/export/fuzz.py, so that a file can have several wrong declarations and the first
one must be found. `--hostile` takes the cases of bench/hostile/hostile.py. `--repeat` runs each
file many times. Exit status 1 when an output differs.
"""
import argparse
import collections
import concurrent.futures as cf
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE.parent / "export"), str(HERE.parent / "hostile")]


def output(loeb, path, workers):
    run = subprocess.run([loeb, "import", str(path), "-j", str(workers)], capture_output=True)
    return run.returncode, run.stdout, run.stderr


def compare(args, path, label, counts):
    """The differences for one file, and what `-j 1` says."""
    want = output(args.loeb, path, 1)
    bad = []
    for n in counts:
        got = output(args.loeb, path, n)
        if got != want:
            bad.append(f"{label} -j {n}: {got}, with -j 1: {want}")
    if bad and args.keep:
        args.keep.mkdir(parents=True, exist_ok=True)
        (args.keep / f"{abs(hash(label))}.ndjson").write_bytes(path.read_bytes())
    code, _, err = want
    kind = "accepted" if code == 0 else err.decode(errors="replace").split("Error.")[-1].split()[0] if b"Error." in err else f"exit {code}"
    return bad, kind


def mutant(model, rng):
    from fuzz import KINDS, MUTATIONS
    for _ in range(rng.randint(1, 4)):
        for _ in range(40):
            try:
                out = MUTATIONS[rng.choice(KINDS)](model, rng)
            except (KeyError, IndexError, ValueError):
                out = None
            if out is not None:
                model = out
                break
    return model.render()


def corpus_file(args, path, tmp):
    from fuzz import Model
    results = [compare(args, path, path.name, args.counts)]
    model = Model.parse(path.read_text())
    copy = tmp / f"{abs(hash(path.name))}.ndjson"
    for i in range(args.mutants):
        copy.write_text(mutant(model, random.Random(f"{args.seed}/{path.name}/{i}")))
        results.append(compare(args, copy, f"{path.name} mutant {i}", args.counts))
    copy.unlink(missing_ok=True)
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--loeb", default=".build/loeb")
    ap.add_argument("--corpus", type=Path)
    ap.add_argument("--mutants", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0, help="only the first N files")
    ap.add_argument("--hostile", action="store_true")
    ap.add_argument("--repeat", type=int, default=0)
    ap.add_argument("--workers", default="2,8", help="the numbers of threads to compare")
    ap.add_argument("--processes", type=int, default=4, help="files at the same time")
    ap.add_argument("--keep", type=Path, help="keep the files with a difference here")
    ap.add_argument("files", nargs="*", type=Path)
    args = ap.parse_args()
    args.counts = [int(n) for n in args.workers.split(",")]
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for path in args.files:
            results.append(compare(args, path, str(path), args.counts * max(1, args.repeat)))
        if args.corpus:
            files = sorted(args.corpus.glob("*.ndjson"))[:args.limit or None]
            with cf.ProcessPoolExecutor(args.processes) as pool:
                for r in pool.map(corpus_file, [args] * len(files), files, [tmp] * len(files)):
                    results += r
        if args.hostile:
            import hostile
            for name, (make, size) in hostile.CASES.items():
                random.seed(f"{args.seed} {name}")
                path = tmp / "case.ndjson"
                with open(path, "w+b") as out:
                    make(hostile.File(out), size)
                results.append(compare(args, path, name[:60], args.counts))
    bad = [line for lines, _ in results for line in lines]
    for line in bad:
        print(line[:1000])
    kinds = collections.Counter(kind for _, kind in results)
    print(f"{len(results)} files, -j {args.workers}: {len(bad)} differences; " + ", ".join(f"{k} {n}" for k, n in kinds.most_common()))
    return 1 if bad or not results else 0


if __name__ == "__main__":
    sys.exit(main())
