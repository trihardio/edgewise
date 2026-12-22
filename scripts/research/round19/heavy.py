"""Run one heavy job when a slot is free: python heavy.py <command ...>. Two slots for the whole round (8 GB Mac),
and a third while macOS reports at least MIN_FREE percent of memory free."""
import fcntl, os, pathlib, subprocess, sys, time

SLOTS = 3
MIN_FREE = 35
root = pathlib.Path(__file__).parent / ".slots"
root.mkdir(exist_ok=True)
files = [open(root / str(i), "w") for i in range(SLOTS)]
waited = time.time()
while True:
    for n, f in enumerate(files):
        if n == 2 and int(subprocess.check_output(["sysctl", "-n", "kern.memorystatus_level"])) < MIN_FREE:
            continue
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            continue
        print(f"[slot after {time.time() - waited:.0f}s]", file=sys.stderr, flush=True)
        env = {**os.environ, "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2", "POLARS_MAX_THREADS": "2"}
        sys.exit(subprocess.call(["nice", "-n", "10", *sys.argv[1:]], env=env))
    time.sleep(2)
