// Lean calls the C library for these, and its results differ from other correct implementations in
// the last bit. Arguments and results are bit patterns; `op` is the place in `MATH_SYMBOLS`.
#include <stdint.h>
#if defined(__wasm__)
uint64_t loeb_native_math(uint64_t op, uint64_t a, uint64_t b, uint64_t c) { __builtin_trap(); }
#else
#include <math.h>
#include <string.h>

#define UNARY(F) F(0, sin) F(1, cos) F(2, tan) F(3, asin) F(4, acos) F(5, atan) F(6, sinh) \
    F(7, cosh) F(8, tanh) F(9, asinh) F(10, acosh) F(11, atanh) F(12, exp) F(13, exp2) F(14, log) \
    F(15, log2) F(16, log10) F(17, sqrt) F(18, cbrt) F(19, ceil) F(20, floor) F(21, round) F(22, fabs)

static double wide(uint64_t op, double x, double y, double z) {
    switch (op) {
#define F(n, name) case n: return name(x);
    UNARY(F)
#undef F
    case 23: return atan2(x, y);
    case 24: return pow(x, y);
    case 25: return fma(x, y, z);
    default: __builtin_trap();
    }
}

static float narrow(uint64_t op, float x, float y, float z) {
    switch (op) {
#define F(n, name) case n: return name##f(x);
    UNARY(F)
#undef F
    case 23: return atan2f(x, y);
    case 24: return powf(x, y);
    case 25: return fmaf(x, y, z);
    default: __builtin_trap();
    }
}

uint64_t loeb_native_math(uint64_t op, uint64_t a, uint64_t b, uint64_t c) {
    uint64_t bits[3] = {a, b, c};
    if (op < 32) {
        double x[3], r;
        memcpy(x, bits, sizeof x);
        r = wide(op, x[0], x[1], x[2]);
        memcpy(&a, &r, sizeof r);
        return a;
    }
    uint32_t low[3] = {(uint32_t)a, (uint32_t)b, (uint32_t)c}, out;
    float x[3], r;
    memcpy(x, low, sizeof x);
    r = narrow(op - 32, x[0], x[1], x[2]);
    memcpy(&out, &r, sizeof r);
    return out;
}
#endif
