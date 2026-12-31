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
