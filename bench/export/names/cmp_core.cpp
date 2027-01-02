// Runs the C++ `name::cmp_core` of Lean v4.35.0 itself on the names that
// bench/export/names/Names.lean sorted with its port of that function, and checks that their
// order is the one of `cmp_core`: for every i < j, cmp_core(names[i], names[j]) < 0. The C++
// function comes from the static library of the toolchain, so this is the ground truth that
// the Lean port and, through the table, `name_cmp` in interchange/export_names.blood agree with.
//
//   P=$(elan root)/toolchains/leanprover--lean4---v4.35.0     # the toolchain root
//   LOEB_NAMES_TXT=/tmp/names.txt elan run leanprover/lean4:v4.35.0 lean --run \
//       bench/export/names/Names.lean > interchange/export_names_table_tests.blood
//   clang++ -std=c++17 -I "$P/include" bench/export/names/cmp_core.cpp \
//       "$P"/lib/lean/libLean.a "$P"/lib/lean/libleancpp.a "$P"/lib/lean/libInit.a \
//       "$P"/lib/lean/libStd.a "$P"/lib/lean/libleanrt.a "$P"/lib/lean/libmimalloc_paranoid.a \
//       "$P"/lib/libuv.a "$P"/lib/libgmp.a -framework CoreFoundation -framework Security -o /tmp/cmp_core
//   /tmp/cmp_core /tmp/names.txt

#include "lean/lean.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

namespace lean {
// The declaration of `name::cmp_core` in src/util/name.h; the toolchain ships only lean.h.
struct name { static int cmp_core(lean_object * a, lean_object * b); };
}

// A name from `s:TEXT|n:NUMERAL|...`, root first, as Lean's runtime builds it: `Name.str` is
// constructor 1 and `Name.num` constructor 2, each with the prefix in field 0.
static lean_object * parse(const std::string & line) {
    lean_object * n = lean_box(0);
    size_t at = 0;
    while (at < line.size()) {
        size_t bar = line.find('|', at);
        if (bar == std::string::npos) bar = line.size();
        std::string part = line.substr(at, bar - at);
        lean_object * next;
        if (part.size() >= 2 && part[0] == 's') {
            next = lean_alloc_ctor(1, 2, 0);
            lean_ctor_set(next, 1, lean_mk_string(part.c_str() + 2));
        } else {
            next = lean_alloc_ctor(2, 2, 0);
            lean_ctor_set(next, 1, lean_box(std::strtoul(part.c_str() + 2, nullptr, 10)));
        }
        lean_ctor_set(next, 0, n);
        lean_inc(n);
        n = next;
        at = bar + 1;
    }
    return n;
}

int main(int argc, char ** argv) {
    if (argc != 2) { std::fprintf(stderr, "usage: cmp_core NAMES_TXT\n"); return 2; }
    std::ifstream in(argv[1]);
    std::vector<lean_object *> names;
    std::string line;
    while (std::getline(in, line)) if (!line.empty()) names.push_back(parse(line));
    long checked = 0;
    for (size_t i = 0; i < names.size(); i++) {
        for (size_t j = i + 1; j < names.size(); j++) {
            int c = lean::name::cmp_core(names[i], names[j]);
            checked++;
            if (c >= 0) {
                std::fprintf(stderr, "cmp_core says names[%zu] >= names[%zu]\n", i, j);
                return 1;
            }
        }
        if (lean::name::cmp_core(names[i], names[i]) != 0) { std::fprintf(stderr, "not reflexive\n"); return 1; }
    }
    std::printf("cmp_core agrees on %zu names, %ld pairs\n", names.size(), checked);
    return 0;
}
