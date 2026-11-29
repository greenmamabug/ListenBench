"""Windows implementation of the flock operations used by ListenBench."""
import errno
import msvcrt
import os
import time

LOCK_SH, LOCK_EX, LOCK_NB, LOCK_UN = 1, 2, 4, 8


def flock(file, operation):
    fd = file if isinstance(file, int) else file.fileno()
    position = os.lseek(fd, 0, os.SEEK_CUR)
    mode = (msvcrt.LK_UNLCK if operation & LOCK_UN else
            msvcrt.LK_NBRLCK if operation & LOCK_SH else msvcrt.LK_NBLCK)
    try:
        while True:
            os.lseek(fd, 0, os.SEEK_SET)
            try:
                msvcrt.locking(fd, mode, 1)
                return
            except OSError as exc:
                if operation & LOCK_UN or exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise
                if operation & LOCK_NB:
                    raise BlockingIOError(errno.EAGAIN, 'File is locked') from exc
                time.sleep(0.05)
    finally:
        os.lseek(fd, position, os.SEEK_SET)
