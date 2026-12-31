// Worker processes: fork, one socket per worker, and messages with their length in front.
#include <stdint.h>
#if defined(_WIN32)
int64_t loeb_fork(int32_t *fd) { (void)fd; return -1; }
int64_t loeb_fork_send(int32_t fd, const uint8_t *p, uint64_t n) { (void)fd; (void)p; (void)n; return -1; }
int64_t loeb_fork_read(int32_t fd, uint8_t *p, uint64_t n) { (void)fd; (void)p; (void)n; return -1; }
int64_t loeb_fork_ready(const int32_t *fds, uint64_t n, uint8_t wait) { (void)fds; (void)n; (void)wait; return -1; }
int64_t loeb_fork_reap(int64_t pid, int32_t fd, uint8_t stop) { (void)pid; (void)fd; (void)stop; return -1; }
void loeb_fork_exit(int32_t code) { (void)code; }
void loeb_fork_close(int32_t fd) { (void)fd; }
#else
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>
// A send to a process that has ended is an error, not a signal.
#ifndef MSG_NOSIGNAL
#define MSG_NOSIGNAL 0
#endif
// The child gets 0 and the end that it writes to, the parent the process id and the other end.
int64_t loeb_fork(int32_t *fd) {
    int ends[2];
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, ends) != 0) return -1;
#ifdef SO_NOSIGPIPE
    int on = 1;
    for (int i = 0; i < 2; i++) setsockopt(ends[i], SOL_SOCKET, SO_NOSIGPIPE, &on, sizeof on);
#endif
    pid_t pid = fork();
    if (pid < 0) { close(ends[0]); close(ends[1]); return -1; }
    close(ends[pid == 0 ? 0 : 1]);
    *fd = ends[pid == 0 ? 1 : 0];
    return pid;
}
int64_t loeb_fork_send(int32_t fd, const uint8_t *p, uint64_t n) {
    while (n > 0) {
        ssize_t k = send(fd, p, n, MSG_NOSIGNAL);
        if (k < 0) { if (errno == EINTR) continue; return -1; }
        p += k; n -= (uint64_t)k;
    }
    return 0;
}
// 0 at the end of the messages.
int64_t loeb_fork_read(int32_t fd, uint8_t *p, uint64_t n) {
    for (;;) { ssize_t k = read(fd, p, n); if (k >= 0 || errno != EINTR) return k; }
}
// The position of a socket that has data or is closed, or -2 when there is none and nobody waits.
int64_t loeb_fork_ready(const int32_t *fds, uint64_t n, uint8_t wait) {
    struct pollfd *ps = calloc(n, sizeof *ps);
    if (!ps) return -1;
    for (uint64_t i = 0; i < n; i++) { ps[i].fd = fds[i]; ps[i].events = POLLIN; }
    int k;
    do k = poll(ps, (nfds_t)n, wait ? -1 : 0); while (k < 0 && errno == EINTR);
    int64_t at = k < 0 ? -1 : -2;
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
void loeb_fork_close(int32_t fd) { close(fd); }
#endif
