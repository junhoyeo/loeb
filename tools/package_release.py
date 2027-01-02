"""Build one installer archive from a release binary. Run from the repository root."""

import argparse
import re
import tarfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=("macos-arm64", "linux-arm64", "linux-x64"))
    parser.add_argument("binary", type=Path)
    parser.add_argument("--out", type=Path, default=Path(".build/dist"))
    args = parser.parse_args()
    version = re.search(r'^\s*version:\s*"([\d.]+)"', Path("package.blood").read_text(), re.M)[1]
    name = f"loeb-{version}-{args.platform}"
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{name}.tar.gz"

    # Include the portable adapters (4.35.0 and 4.37.1), never a locally linked loeb-worker.
    with tarfile.open(path, "w:gz") as archive:
        archive.add(args.binary, f"{name}/loeb")
        for file in ("LICENSE", "NOTICE", "README.md", "runtime/compiled/FileRuntime.olean",
                     "runtime/compiled/TacticAdapter.olean",
                     "runtime/compiled/v4.37.1/FileRuntime.olean",
                     "runtime/compiled/v4.37.1/TacticAdapter.olean",
                     "examples/project/lakefile.toml",
                     "examples/project/lean-toolchain"):
            archive.add(file, f"{name}/{file}")
        for folder in ("examples", "examples/project", "examples/project/Fixture"):
            for file in sorted(Path(folder).glob("*.lean")):
                archive.add(file, f"{name}/{file}")
        archive.add("reference/dependencies.proof", f"{name}/examples/dependencies.proof")
        archive.add("reference/audit/via.ndjson", f"{name}/examples/via.ndjson")
    print(path)


if __name__ == "__main__":
    main()
