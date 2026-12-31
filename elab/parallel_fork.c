// Worker processes: fork, one pipe per worker, and messages with their length in front.
#include <stdint.h>
#if defined(_WIN32)
int64_t loeb_fork(int32_t *fd) { (void)fd; return -1; }
int64_t loeb_fork_send(int32_t fd, const uint8_t *p, uint64_t n) { (void)fd; (void)p; (void)n; return -1; }
int64_t loeb_fork_read(int32_t fd, uint8_t *p, uint64_t n) { (void)fd; (void)p; (void)n; return -1; }
int64_t loeb_fork_ready(const int32_t *fds, uint64_t n) { (void)fds; (void)n; return -1; }
int64_t loeb_fork_reap(int64_t pid, int32_t fd, uint8_t stop) { (void)pid; (void)fd; (void)stop; return -1; }
void loeb_fork_exit(int32_t code) { (void)code; }
#else
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>
// The child gets 0 and the end that it writes to, the parent the process id and the other end.
int64_t loeb_fork(int32_t *fd) {
    int ends[2];
    if (pipe(ends) != 0) return -1;
    pid_t pid = fork();
    if (pid < 0) { close(ends[0]); close(ends[1]); return -1; }
    if (pid == 0) signal(SIGPIPE, SIG_DFL);
    close(ends[pid == 0 ? 0 : 1]);
    *fd = ends[pid == 0 ? 1 : 0];
    return pid;
}
int64_t loeb_fork_send(int32_t fd, const uint8_t *p, uint64_t n) {
    while (n > 0) {
        ssize_t k = write(fd, p, n);
        if (k < 0) { if (errno == EINTR) continue; return -1; }
        p += k; n -= (uint64_t)k;
    }
    return 0;
}
// 0 at the end of the messages.
int64_t loeb_fork_read(int32_t fd, uint8_t *p, uint64_t n) {
    for (;;) { ssize_t k = read(fd, p, n); if (k >= 0 || errno != EINTR) return k; }
}
// Wait until one of the pipes has data or is closed. The result is its position.
int64_t loeb_fork_ready(const int32_t *fds, uint64_t n) {
    struct pollfd *ps = calloc(n, sizeof *ps);
    if (!ps) return -1;
    for (uint64_t i = 0; i < n; i++) { ps[i].fd = fds[i]; ps[i].events = POLLIN; }
    int k;
    do k = poll(ps, (nfds_t)n, -1); while (k < 0 && errno == EINTR);
    int64_t at = -1;
    for (uint64_t i = 0; k > 0 && i < n; i++) if (ps[i].revents) { at = (int64_t)i; break; }
    free(ps);
    return at;
}
// The exit code of a child, or 256 when a signal ended it.
int64_t loeb_fork_reap(int64_t pid, int32_t fd, uint8_t stop) {
    int st;
    if (stop) kill((pid_t)pid, SIGKILL);
    close(fd);
    while (waitpid((pid_t)pid, &st, 0) < 0) if (errno != EINTR) return -1;
    return WIFEXITED(st) ? WEXITSTATUS(st) : 256;
}
void loeb_fork_exit(int32_t code) { _exit(code); }
#endif
