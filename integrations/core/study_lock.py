"""Crash-released single-writer locks for an automatic research session."""
from contextlib import contextmanager
import os
import time
from .harness import inside


@contextmanager
def lease(folder, *, writer=False):
    """A competing/restarted owner cannot double-dispatch. OS releases lock on process death."""
    filename = inside(folder, ".writer") if writer else inside(folder.parent, "." + folder.name + ".r23")
    with filename.open("a+b") as f:
        if not f.tell():
            f.write(b"0")
            f.flush()
        f.seek(0)
        deadline = time.monotonic() + (30 if writer else 0)
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise ValueError("自动研究场次忙，未重复派发") from None
                time.sleep(0.04)
        yield
