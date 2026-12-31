#if defined(__linux__) && !defined(_GNU_SOURCE)
#define _GNU_SOURCE
#endif
// IO.getTID uses the operating-system thread id, not a VM heap handle.
#include <stdint.h>
#if defined(__APPLE__)
#include <pthread.h>
uint64_t loeb_native_thread_id(void) {
    uint64_t id = 0;
    return pthread_threadid_np(NULL, &id) == 0 ? id : 0;
}
#elif defined(__linux__)
#include <unistd.h>
#include <sys/syscall.h>
uint64_t loeb_native_thread_id(void) { return (uint64_t)syscall(SYS_gettid); }
#elif defined(_WIN32)
#include <windows.h>
uint64_t loeb_native_thread_id(void) { return GetCurrentThreadId(); }
#else
uint64_t loeb_native_thread_id(void) { return 0; }
#endif

// The bytes of stack that the calling thread can use, 0 when unknown. The main thread first gets
// up to 64 MB: its limit can go up while it runs, and the system maps the pages when they are used.
#if defined(__APPLE__) || defined(__linux__)
#include <pthread.h>
#include <sys/resource.h>
uint64_t loeb_native_stack(void) {
    size_t size = 0;
#if defined(__APPLE__)
    int is_main = pthread_main_np();
    if (!is_main) size = pthread_get_stacksize_np(pthread_self());
#else
    int is_main = syscall(SYS_gettid) == getpid();
    pthread_attr_t attr;
    if (!is_main && pthread_getattr_np(pthread_self(), &attr) == 0) {
        if (pthread_attr_getstacksize(&attr, &size) != 0) size = 0;
        pthread_attr_destroy(&attr);
    }
#endif
    if (!is_main) return size;
    const rlim_t wanted = 64u << 20;
    struct rlimit r;
    if (getrlimit(RLIMIT_STACK, &r) != 0) return 0;
    if (r.rlim_cur != RLIM_INFINITY && r.rlim_cur < wanted) {
        struct rlimit more = r;
        more.rlim_cur = r.rlim_max == RLIM_INFINITY || r.rlim_max > wanted ? wanted : r.rlim_max;
        if (setrlimit(RLIMIT_STACK, &more) == 0) r = more;
    }
    return r.rlim_cur == RLIM_INFINITY || r.rlim_cur > wanted ? wanted : r.rlim_cur;
}
#else
uint64_t loeb_native_stack(void) { return 0; }
#endif

// Where the stack of the caller ends now.
uint64_t loeb_native_stack_pointer(void) {
#if defined(__GNUC__) || defined(__clang__)
    return (uint64_t)(uintptr_t)__builtin_frame_address(0);
#else
    return 0;
#endif
}
