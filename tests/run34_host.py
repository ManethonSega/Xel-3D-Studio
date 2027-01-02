"""Close a test-owned browser host and verify its live engine probes exit."""
import psutil


def close_host(proc):
    # A probe can finish between taskkill /T enumerating the tree and acting
    # on each PID. Track process identities and check actual exit instead.
    try:
        children = psutil.Process(proc.pid).children(recursive=True) if proc.poll() is None else []
    except psutil.NoSuchProcess:
        children = []
    proc.terminate()
    proc.wait(timeout=20)
    _, pending = psutil.wait_procs(children, timeout=2)
    for probe in pending:
        try:
            probe.kill()
        except psutil.NoSuchProcess:
            pass
    _, alive = psutil.wait_procs(pending, timeout=10)
    for probe in alive:
        try:
            if probe.is_running() and probe.status() != psutil.STATUS_ZOMBIE:
                raise RuntimeError(f"Browser host left a running probe {probe.pid}")
        except psutil.NoSuchProcess:
            pass
    print("PASS browser host exit and cleanup of", len(children), "child processes")
