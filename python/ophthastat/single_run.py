"""One protected run at a time, and one in total, in all working copies of a Git repository.

Git worktrees and symbolic links let several folders share the same data, each with its own access
log. So the locks and a list of opened runs live in the repository's shared Git folder. Locks belong
to the operating system: they vanish when their process ends, however it ends.
A second clone, or another computer, has its own Git folder. No program can see that from here;
docs/PROTECTED_EXECUTION_READINESS.md, section 15, says what the operator does about it.
"""

import os
import threading
from contextlib import contextmanager
from pathlib import Path

from .access import ProtectedAccessError, _git


class RunInProgressError(ProtectedAccessError):
    """Another process holds the one place for a protected run."""


_held: dict[Path, int] = {}  # locks of this process, with the thread that holds each


def shared_folder(project) -> Path:
    git = _git(project, "rev-parse", "--git-common-dir")
    folder = (project.root / git) if git else (project.root / "artifacts")
    folder = folder.resolve() / "ophthastat"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _lock(handle, wait: bool) -> bool:
    try:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK if wait else msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
    except OSError:
        return False
    return True


@contextmanager
def _locked(path: Path, wait: bool):
    """Yields whether the lock was obtained. A thread that already holds it passes straight through."""
    if _held.get(path) == threading.get_ident():
        yield True
        return
    with open(path, "a+b") as handle:
        got = _lock(handle, wait)
        while wait and not got:  # Windows gives up after ten seconds
            got = _lock(handle, wait)
        if got:
            _held[path] = threading.get_ident()
        try:
            yield got
        finally:
            if got:
                del _held[path]
                if os.name == "nt":
                    import msvcrt

                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


@contextmanager
def only_run(project, space: str):
    """Hold this for a whole run or release. A second one is refused at once; it does not queue."""
    with _locked(shared_folder(project) / f"{space}_run.lock", wait=False) as got:
        if not got:
            raise RunInProgressError("another protected run or release is in progress")
        yield


@contextmanager
def log_access(project, space: str):
    """Hold this to read or extend the access log. Others wait."""
    with _locked(shared_folder(project) / f"{space}_log.lock", wait=True):
        yield


def opened_runs(project, space: str) -> list[str]:
    """Runs that opened the protected tables, from any working copy."""
    path = shared_folder(project) / f"{space}_opened_runs.txt"
    return path.read_text(encoding="utf-8").split() if path.exists() else []


def record_opened(project, space: str, run: str) -> None:
    path = shared_folder(project) / f"{space}_opened_runs.txt"
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(run + "\n")
        f.flush()
        os.fsync(f.fileno())
