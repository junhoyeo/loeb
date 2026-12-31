#include <lean/lean.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdint.h>
#include <stdatomic.h>
static _Thread_local unsigned depth[3];
static atomic_uint_fast64_t counts[3];
static uint64_t available[3], quotas[3];
static int enabled;
LEAN_EXPORT lean_object* loeb_start(uint64_t n0,uint64_t n1,uint64_t n2,uint64_t q0,uint64_t q1,uint64_t q2) {
    available[0]=n0;available[1]=n1;available[2]=n2;
    quotas[0]=q0;quotas[1]=q1;quotas[2]=q2;enabled=1;
    return lean_box(0);
}
LEAN_EXPORT lean_object* loeb_stop(void) {
    enabled=0;
    fprintf(stderr,"COUNTS %llu %llu %llu\n",(unsigned long long)counts[0],(unsigned long long)counts[1],(unsigned long long)counts[2]);
    return lean_box(0);
}
LEAN_EXPORT uint64_t loeb_enter(uint8_t op) {
    uint64_t pick=0;
    if (!depth[op]++ && enabled) {
        uint64_t n=atomic_fetch_add(&counts[op],1), total=available[op], q=quotas[op];
        if(total && n<total && ((n+1)*q/total != n*q/total)) pick=n+1;
    }
    return pick;
}
LEAN_EXPORT lean_object* loeb_leave(uint8_t op) {
    --depth[op];return lean_box(0);
}

LEAN_EXPORT lean_object *loeb_emit_row(b_lean_obj_arg line) {
    fprintf(stdout, "CALL %s\n", lean_string_cstr(line));
    return lean_box(0);
}
