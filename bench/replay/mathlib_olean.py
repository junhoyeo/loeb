#!/usr/bin/env python3
"""The headers of Lean 4.35.0 `.olean` files: the import graph and the declarations of a module.

An `.olean` file of version 2 is one compacted region: a 96-byte header, then objects on
8-byte addresses. A module of the module system has up to three parts, `FILE.olean`,
`FILE.olean.server` and `FILE.olean.private`, whose addresses continue the public part.
Theorems are axioms in the public part and have their proofs in the private part, so the
counts include all three. The layout is the one of `elab/module_image.blood`. Nothing here
is trusted, and nothing here checks a declaration.

    from mathlib_olean import Olean
    with Olean(path) as module:
        module.imports(), module.constants()
"""

from __future__ import annotations

import mmap
import os
import struct
from pathlib import Path

LEAN_VERSION = "4.35.0"
KINDS = ("axiom", "def", "thm", "opaque", "quot", "induct", "ctor", "rec")
PRIVATE_PARTS = (".server", ".private")


class Olean:
    """One module: its public part and, when they exist, its server and private parts."""

    def __init__(self, path: str | Path, private: bool = True):
        self.path = str(path)
        self._files: list = []
        self.parts: list[tuple[int, int, mmap.mmap]] = []
        self.roots: list[int] = []
        self.gmp = False
        try:
            self._open(self.path)
            if private:
                for suffix in PRIVATE_PARTS:
                    if os.path.exists(self.path + suffix):
                        self._open(self.path + suffix)
        except BaseException:
            self.close()
            raise

    def _open(self, path: str):
        file = open(path, "rb")
        try:
            region = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
        except ValueError:
            file.close()
            raise ValueError(f"{path}: empty file") from None
        head = region[:96]
        version = head[7:40].rstrip(b"\0").decode()
        if len(head) < 96 or head[:5] != b"olean" or head[5] != 2:
            region.close()
            file.close()
            raise ValueError(f"{path}: not a compacted .olean of version 2")
        if version != LEAN_VERSION:
            region.close()
            file.close()
            raise ValueError(f"{path}: Lean {version}, not {LEAN_VERSION}")
        base, root = struct.unpack_from("<QQ", head, 80)
        self._files.append(file)
        self.parts.append((base, base + len(region), region))
        # Each part has its own ModuleData; the last part lists the declarations with proofs.
        self.roots.append(root)
        self.gmp = head[6] == 1

    def close(self):
        for _, _, region in self.parts:
            region.close()
        for file in self._files:
            file.close()
        self.parts.clear()
        self._files.clear()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    @property
    def bytes(self) -> int:
        return sum(end - base for base, end, _ in self.parts)

    def _region(self, addr: int) -> tuple[mmap.mmap, int]:
        for base, end, region in self.parts:
            if addr < base:
                break
            if addr < end:
                return region, addr - base
        raise ValueError(f"{self.path}: address {addr} is outside the parts")

    def _object(self, addr: int) -> tuple[int, int, int]:
        """`(size, slots, tag)` of the object at `addr`."""
        region, at = self._region(addr)
        return struct.unpack_from("<HBB", region, at + 4)

    def field(self, addr: int, index: int) -> int:
        """Slot `index` of the object at `addr`: an address, or a scalar when odd."""
        region, at = self._region(addr)
        return struct.unpack_from("<Q", region, at + 8 + 8 * index)[0]

    def byte(self, addr: int, index: int) -> int:
        """Byte `index` of the scalar data after the slots."""
        _, slots, _ = self._object(addr)
        region, at = self._region(addr)
        return region[at + 8 + 8 * slots + index]

    def string(self, addr: int) -> str:
        _, _, tag = self._object(addr)
        if tag != 249:
            raise ValueError(f"{self.path}: expected a string at {addr}, found tag {tag}")
        region, at = self._region(addr)
        length = struct.unpack_from("<Q", region, at + 8)[0]
        return region[at + 32:at + 32 + length - 1].decode("utf-8")

    def name(self, addr: int) -> str:
        limbs: list[str] = []
        while addr != 1:
            _, slots, tag = self._object(addr)
            if tag not in (1, 2) or slots != 2:
                raise ValueError(f"{self.path}: expected a Name at {addr}, found tag {tag}")
            region, at = self._region(addr)
            parent, limb = struct.unpack_from("<QQ", region, at + 8)
            if tag == 1:
                limbs.append(self.string(limb))
            elif limb % 2 == 1:
                limbs.append(str(limb // 2))
            else:
                raise ValueError(f"{self.path}: the limb of the Name.num at {addr} is not a scalar")
            addr = parent
        return ".".join(reversed(limbs))

    def array(self, addr: int) -> list[int]:
        _, _, tag = self._object(addr)
        if tag != 246:
            raise ValueError(f"{self.path}: expected an array at {addr}, found tag {tag}")
        region, at = self._region(addr)
        count = struct.unpack_from("<Q", region, at + 8)[0]
        return list(struct.unpack_from(f"<{count}Q", region, at + 24))

    def _module_data(self, part: int = 0) -> tuple[bool, tuple[int, ...]]:
        root = self.roots[part]
        _, slots, tag = self._object(root)
        if tag != 0 or slots != 5:
            raise ValueError(f"{self.path}: the root of part {part} is not a ModuleData")
        region, at = self._region(root)
        return region[at + 48] == 1, struct.unpack_from("<5Q", region, at + 8)

    @property
    def is_module(self) -> bool:
        return self._module_data()[0]

    def imports(self) -> list[tuple[str, int, int, int]]:
        """`(module, importAll, isExported, isMeta)` for each import, in the order of the file."""
        out = []
        for item in self.array(self._module_data()[1][0]):
            out.append((self.name(self.field(item, 0)), self.byte(item, 0),
                        self.byte(item, 1), self.byte(item, 2)))
        return out

    def constants(self) -> list[tuple[str, str]]:
        """`(name, kind)` of each declaration, with the proofs of the private parts when they
        exist: the public part lists theorems as axioms, the last part has their values."""
        _, ptrs = self._module_data(len(self.parts) - 1)
        names, infos = self.array(ptrs[1]), self.array(ptrs[2])
        if len(names) != len(infos):
            raise ValueError(f"{self.path}: {len(names)} names for {len(infos)} declarations")
        return [(self.name(n), KINDS[self._object(i)[2]]) for n, i in zip(names, infos)]

    def extra_names(self) -> list[str]:
        """The auxiliary names of the code generator: they have no type in this module."""
        return [self.name(n) for n in self.array(self._module_data(len(self.parts) - 1)[1][3])]

    def public_constants(self) -> list[tuple[str, str]]:
        """`(name, kind)` of the public part alone, where a theorem is an axiom."""
        _, ptrs = self._module_data(0)
        names, infos = self.array(ptrs[1]), self.array(ptrs[2])
        return [(self.name(n), KINDS[self._object(i)[2]]) for n, i in zip(names, infos)]
