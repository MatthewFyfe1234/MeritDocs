"""The test suite: runs the tests listed in testing/tests.txt, each started directly as its own Python process.

       py testing/suite.py                      run the list, staying open for whatever is added to it

   testing/queues.txt is the user's: how many tests of each type run at once, and limits within a type by a test's
   last run in testing/lengths.txt.

       main: 5 at once
       supporting: 15 at once
       supporting over 15 minutes: 5 at once
       supporting over 2 GB: 2 at once
       longest first

   A test never timed counts as over a length limit, and under a memory one. A test a limit holds back waits while one
   under it starts. With shortest first or longest first, on its own line for every type or after a type's number for
   one, a type runs in that order by testing/lengths.txt, tests with no length known last; with neither, in the order
   listed. The suite follows these numbers and never sets them; it only shows the memory left. A higher number starts
   more, a lower one stops nothing and starts no more until enough have ended, and 0, or no line for a type, holds it.

   testing/tests.txt is the tests to be run, under the type each belongs to:

       main:
       unfolding msha days 500 paired

       supporting:
       modality wahis

   A test is taken off the list once it has run, whether it ended well or failed; put back, it runs again. One that
   prints nothing counts as failed, and one ended from outside as stopped. A line starting with # is passed over. A line
   saying wait holds the tests below it, in that queue, until those above have ended, for tests that read others'
   results. Both files are read again whenever they are saved.

   A test's output goes to <test>.log and its progress to <test>.err, in the prospectingclaude/ folder of the dataset
   it names, else data/prospectingclaude/. testing/status.txt shows what is running and what failed, and
   testing/log.txt keeps every start and end. testing/lengths.txt keeps how long each test last took, the most memory
   it held and the projects it ran on, for ordering the list; how long depends on how many ran beside it.
   testing/reset.txt, where there is one, holds a time ("2026-12-23 10:15:00"): the status counts only the tests ended
   since (2026-12-23), so the done and failed counts start again from it; the log keeps everything.
   testing/cleared.txt, the same, for the failed alone: those failed before it are left out (2026-12-23).

   Closing the suite stops no test: opened again, it takes up those still running, and runs again any that ended
   meanwhile, as how they ended is not known."""

import ctypes
import json
import msvcrt
import re
import shlex
import subprocess
import sys
import time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
COUNTS, LIST = HERE / "queues.txt", HERE / "tests.txt"
STATUS, LOG, LENGTHS = HERE / "status.txt", HERE / "log.txt", HERE / "lengths.txt"
RESET, CLEARED = HERE / "reset.txt", HERE / "cleared.txt"
COUNT = re.compile(r"^([A-Za-z][\w -]*?):\s*(\d+)(?:\s+at once)?(?:[\s,]+(shortest|longest) first)?$")
LIMIT = re.compile(r"^([A-Za-z][\w -]*?) over (\d+(?:\.\d+)?) (minutes|GB):\s*(\d+)(?:\s+at once)?$")
ORDER = re.compile(r"^(shortest|longest) first$")
QUEUE = re.compile(r"^([A-Za-z][\w -]*):$")
WAIT = "wait"
SETTLE = 4                                               # seconds a file is left unsaved before it is read
ROUND = 2                                                # seconds between rounds

# ---- the list and the record ----


def key(test):
    """A test's name in file names, the same however its arguments are quoted."""
    return re.sub(r"[^A-Za-z0-9-]+", "_", test.replace('"', "")).strip("_")


def lines_of(path):
    """A file's lines, without comments and blanks."""
    lines = (x.strip() for x in path.read_text(encoding="utf-8-sig").splitlines())
    return [x for x in lines if x and not x.startswith("#")]


def read_counts():
    """How many of each type's tests run at once, which first, and the limits within it by a test's last length or
       memory, {type: (number, "shortest", "longest" or None, [(minutes or GB, threshold, number)])}. A line half
       typed raises, and the numbers last read stand."""
    counts, limits, first = {}, [], None
    for line in lines_of(COUNTS):
        limit, count, order = LIMIT.match(line), COUNT.match(line), ORDER.match(line)
        if limit:
            limits.append((limit[1], limit[3], float(limit[2]), int(limit[4])))
        elif count:
            counts[count[1]] = [int(count[2]), count[3], []]
        elif order:
            first = order[1]
        else:
            raise ValueError(f"{COUNTS.name}: cannot read \"{line}\", so the numbers before it stand")
    for name, kind, threshold, number in limits:
        if name not in counts:
            raise ValueError(f"{COUNTS.name}: a limit for {name}, which has no number of its own")
        counts[name][2].append((kind, threshold, number))
    return {name: (n, own or first, rules) for name, (n, own, rules) in counts.items()}, []


def over(test, kind, threshold, known):
    """Whether a test's last run went over the threshold: minutes, or GB of memory. A test never timed counts as over
       a length, as long ones are the ones to hold back, and as under a memory."""
    last = known.get(key(test))
    if kind == "minutes":
        return last is None or float(last[0]) >= threshold
    return last is not None and last[1] != "" and float(last[1]) >= threshold


def read_list():
    """The tests to be run, {queue: tests}, and what could not be read."""
    queues, wrong, seen, queue = {}, [], set(), None
    for line in lines_of(LIST):
        head = QUEUE.match(line)
        if head:
            queue = queues.setdefault(head[1], [])
            continue
        line = line.removeprefix("simulation.")
        module = line.split()[0]
        if queue is None:
            wrong.append(f"{LIST.name}: {line}: above the first queue")
        elif line == WAIT:
            queue.append(WAIT)
        elif not (ROOT / "simulation" / (module.replace(".", "/") + ".py")).exists():
            wrong.append(f"{LIST.name}: {line}: no test called {module}")
        elif key(line) in seen:
            wrong.append(f"{LIST.name}: {line}: listed twice")
        else:
            seen.add(key(line))
            queue.append(line)
    return queues, wrong


class Saved:
    """A file read again once saved and then left for SETTLE seconds, what was last read standing until then."""

    def __init__(self, path, read, empty):
        self.path, self.read, self.value, self.wrong, self.time = path, read, empty, [], None

    def look(self):
        try:
            saved = self.path.stat().st_mtime
            if saved != self.time and (self.time is None or time.time() - saved > SETTLE):
                self.value, self.wrong = self.read()
                self.time = saved                        # only once read, so a file open elsewhere is tried again
        except (OSError, ValueError) as e:
            self.wrong = [str(e)]


def take_off(ended):
    """The tests ended, by key, taken off the list in the file; whether it could be written."""
    try:
        lines = LIST.read_text(encoding="utf-8-sig").splitlines(keepends=True)
        kept = [x for x in lines if x.strip().startswith("#") or key(x.strip().removeprefix("simulation.")) not in ended]
        LIST.write_text("".join(kept), encoding="utf-8")
        return True
    except OSError:                                      # open elsewhere for a moment
        return False


def record(event, test, detail="", queue=""):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{event}\t{test}\t{detail}\t{queue}\n"
    for _ in range(300):                                 # tried again for a minute while open elsewhere
        try:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(line)
            return
        except OSError:
            time.sleep(0.2)
    raise OSError(f"{LOG.name} could not be written for a minute: {line.strip()}")


def recorded():
    """The last event of each test, {key: (time, event, test, detail, queue)}, the latest last: start, done, failed
       or stopped."""
    last = {}
    if LOG.exists():
        for line in LOG.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t")
            if len(parts) == 5:
                last.pop(key(parts[2]), None)
                last[key(parts[2])] = tuple(parts)
    return last


def lengths():
    """Each test's last full run, {key: (minutes, most memory in GB, projects, when, test)}, as text, blank where not
       known."""
    out = {}
    if LENGTHS.exists():
        for line in LENGTHS.read_text(encoding="utf-8").splitlines():
            parts = [x.strip() for x in line.split("\t")]
            if len(parts) == 5 and not line.startswith("#"):
                out[key(parts[4])] = tuple(parts)
    return out


def keep_lengths(known):
    """The lengths file written again, the longest first."""
    lines = ["# each test's last full run: minutes, the most memory it held (GB), projects, when, test"]
    for minutes, memory, projects, when, test in sorted(known.values(), key=lambda x: -float(x[0])):
        lines.append(f"{minutes:>7}\t{memory:>5}\t{projects:>6}\t{when:10}\t{test}")
    LENGTHS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def files(test):
    """A test's output and progress files."""
    words = shlex.split(test)
    # the dataset's folder, in data or a group of it (data/llm, 2026-12-24), as business.folders finds it
    home = next((d for d in (DATA / words[1], *DATA.glob(f"*/{words[1]}")) if (d / "dataset.json").is_file()),
                None) if len(words) > 1 and words[1].strip("./\\*") == words[1] else None
    folder = (home or DATA) / "prospectingclaude"
    folder.mkdir(exist_ok=True)
    return folder / f"{key(test)}.log", folder / f"{key(test)}.err"


def last_line(path):
    """The last line of a test's progress file."""
    try:
        with open(path, "rb") as f:
            f.seek(max(0, path.stat().st_size - 4000))
            lines = [x.strip() for x in re.split(r"[\r\n]+", f.read().decode("utf-8", "replace")) if x.strip()]
        return lines[-1] if lines else ""
    except OSError:
        return ""


# ---- processes, asked of Windows ----

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
READ, SET, ALIVE, KILLED = 0x1000, 0x0200, 259, 0xFFFFFFFF      # KILLED: the code of one ended from outside


class Throttling(ctypes.Structure):
    """Whether Windows may hold a process's speed down: control 1 to say, state 0 for not."""
    _fields_ = [("version", wintypes.ULONG), ("control", wintypes.ULONG), ("state", wintypes.ULONG)]


class Memory(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
        (n, ctypes.c_size_t) for n in ("peak_set", "set", "peak_paged", "paged", "peak_nonpaged", "nonpaged",
                                       "pagefile", "peak_pagefile", "private")]


class System(ctypes.Structure):
    _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
        (n, ctypes.c_ulonglong) for n in ("total", "free", "total_page", "free_page", "total_virtual",
                                          "free_virtual", "extended")]


kernel.OpenProcess.restype = wintypes.HANDLE
kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
kernel.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Memory), wintypes.DWORD]


class Running:
    """A test under way: its process, held open so that its exit code can be read once it ends."""

    def __init__(self, test, pid, since):
        self.test, self.since, self.most = test, since, 0.0      # most: the most memory it has held, in GB
        self.handle = kernel.OpenProcess(READ | SET, False, pid)
        # Windows saves power on a process with no window, keeping it to the slow cores: told not to
        full = Throttling(1, 1, 0)
        kernel.SetProcessInformation(self.handle, 4, ctypes.byref(full), ctypes.sizeof(full))

    def code(self):
        """Its exit code, or None while it runs."""
        code = wintypes.DWORD()
        if not self.handle or not kernel.GetExitCodeProcess(self.handle, ctypes.byref(code)):
            return -1
        return None if code.value == ALIVE else code.value

    def memory(self):
        """The memory it holds, in GB."""
        m = Memory(cb=ctypes.sizeof(Memory))
        kernel.K32GetProcessMemoryInfo(self.handle, ctypes.byref(m), m.cb)
        self.most = max(self.most, m.peak_pagefile / 2 ** 30)
        return m.private / 2 ** 30

    def minutes(self):
        return (time.time() - self.since) / 60

    def close(self):
        if self.handle:
            kernel.CloseHandle(self.handle)


def start(test):
    """The test started as its own process, outliving the suite."""
    log, err = files(test)
    command = [sys.executable, "-m", *shlex.split("simulation." + test)]
    flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    with open(log, "wb") as out, open(err, "wb") as progress:
        def launch(extra):
            return subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=progress,
                                    creationflags=flags | extra)
        try:
            process = launch(subprocess.CREATE_BREAKAWAY_FROM_JOB)
        except PermissionError:                          # where whatever opened the suite does not allow it
            process = launch(0)
    running = Running(test, process.pid, time.time())
    record("start", test)
    return running


def already_running():
    """The tests already under way when the suite opens, {key: Running}."""
    ask = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object CommandLine -match "
           "'-m simulation\\.' | ForEach-Object { [pscustomobject]@{ pid = $_.ProcessId; line = $_.CommandLine; "
           "since = ([DateTimeOffset]$_.CreationDate).ToUnixTimeSeconds() } } | ConvertTo-Json -Compress")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True, text=True,
                         check=True).stdout.strip()
    found = json.loads(out) if out else []
    tests = {}
    for p in found if isinstance(found, list) else [found]:
        test = re.search(r"-m simulation\.(.*)$", p["line"].strip())
        if test:
            tests[key(test[1])] = Running(test[1].strip(), p["pid"], p["since"])
    return tests


# ---- the suite ----


def ready(tests, running, first=None, known=None):
    """The tests of a queue that can start now, in the order listed, or the shortest or longest first by the lengths
       known, those with none after the rest."""
    out, above = [], False                               # above: whether any above has still to end
    for t in tests:
        if t == WAIT and above:
            break
        if t != WAIT:
            above = True
            if key(t) not in running:
                out.append(t)
    if first:                                            # all of one stretch between waits, so a wait still holds
        way = 1 if first == "shortest" else -1
        out.sort(key=lambda t: (0, way * float(known[key(t)][0])) if key(t) in known else (1, 0))
    return out


def status(counts, queues, wrong, running, last):
    """What is running and waiting, queue by queue, what failed, and the last to end."""
    system = System(length=ctypes.sizeof(System))
    kernel.GlobalMemoryStatusEx(ctypes.byref(system))
    power = (ctypes.c_ubyte * 12)()
    kernel.GetSystemPowerStatus(ctypes.byref(power))
    lines = [f"{datetime.now():%d %b %H:%M:%S}   {len(running)} running, memory free {system.free / 2 ** 30:.1f} of "
             f"{system.total / 2 ** 30:.1f} GB{'   ON BATTERY: it may sleep' if power[0] == 0 else ''}",
             f"to change how many run at once, edit the numbers in {COUNTS.relative_to(ROOT)} and save"]

    def show(test, r):
        return f"  {r.minutes():5.0f} min {r.memory():4.1f} GB  {test}\n      {last_line(files(test)[1])[:110]}"

    listed = {key(t) for tests in queues.values() for t in tests}
    since = RESET.read_text(encoding="utf-8").strip()[:19] if RESET.exists() else ""
    cleared = CLEARED.read_text(encoding="utf-8").strip()[:19] if CLEARED.exists() else ""
    ended = [e for k, e in last.items() if k not in listed and e[0] >= since   # one put back on the list is still to run
             and not (e[1] == "failed" and e[0] < cleared)]
    for name in [*counts, *(q for q in queues if q not in counts)]:
        tests = [t for t in queues.get(name, []) if t != WAIT]
        on = [t for t in tests if key(t) in running]
        done, failed = (sum(e[1] == event and e[4] == name for e in ended) for event in ("done", "failed"))
        number, first, rules = counts.get(name, (None, None, []))
        known = lengths()
        at = f"held, no number in {COUNTS.name}" if number is None else \
             f"{number} at once" + (f", {first} first" if first else "") + "".join(
                 f"; over {threshold:g} {kind} {n} at once ({sum(over(t, kind, threshold, known) for t in on)} running)"
                 for kind, threshold, n in rules)
        lines += ["", f"{name}: {at}   {done} of {len(tests) + done + failed} done, {failed} failed, "
                      f"{len(on)} running, {len(tests) - len(on)} waiting"]
        lines += [show(t, running[key(t)]) for t in on]
    others = [r for k, r in running.items() if k not in listed]
    if others:
        lines += ["", "running, not on the list"] + [show(r.test, r) for r in others]
    failed = [e for e in ended if e[1] == "failed"]
    if failed:
        lines += ["", "failed"] + [f"  {e[0]}  {e[2]} ({e[3]})" for e in failed]
    done = [e for e in ended if e[1] == "done"]
    if done:
        lines += ["", f"done: {len(done)}, the latest"] + [f"  {e[0][11:16]}  {e[2]} ({e[3]})" for e in done[:-9:-1]]
    if wrong:
        lines += ["", "could not be read"] + [f"  {w}" for w in wrong]
    return "\n".join(lines) + "\n"


def serve():
    """The suite, until it is closed."""
    lock = open(HERE / "suite.lock", "w")
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit("the suite is already open")
    running = already_running()
    last = recorded()
    for k, r in running.items():
        if last.get(k, ("", ""))[1] != "start":
            record("start", r.test, "already running")
    for k, (_, event, test, *_) in last.items():         # how these ended is not known, so they stay on the list
        if event == "start" and k not in running:
            record("stopped", test, "ended while the suite was closed")
    counts, queues, ended = Saved(COUNTS, read_counts, {}), Saved(LIST, read_list, {}), set()
    while True:
        counts.look()
        queues.look()
        for k, r in list(running.items()):
            code = r.code()
            if code is not None:
                log = files(r.test)[0]
                empty = code == 0 and not (log.exists() and log.stat().st_size)
                why = ", printed nothing: does it cover this dataset?" if empty else \
                    "" if code == 0 else f", exit {code}: {last_line(files(r.test)[1])}"
                code = code or int(empty)                # every test prints its result
                queue = next((q for q, tests in queues.value.items() if k in map(key, tests)), "")
                event = "done" if code == 0 else "stopped" if code == KILLED else "failed"
                record(event, r.test, (f"{r.minutes():.1f} min" + why).replace("\t", " "), queue)
                if code == 0:
                    size = re.search(r"of (\d+) projects", last_line(files(r.test)[1]))
                    known = lengths()
                    known[k] = (f"{r.minutes():.1f}", f"{r.most:.1f}" if r.most else "", size[1] if size else "",
                                f"{datetime.now():%Y-%m-%d}", r.test)
                    keep_lengths(known)
                r.close()
                del running[k]
                ended.add(k)
        for name, tests in queues.value.items():         # off the list as read, then off the file
            tests[:] = [t for t in tests if key(t) not in ended]
        if ended and take_off(ended):
            ended = set()
        known = lengths()
        for name, tests in queues.value.items():
            number, first, rules = counts.value.get(name, (0, None, []))
            on = [t for t in tests if key(t) in running]
            for t in ready(tests, running, first, known):
                if len(on) >= number:
                    break
                if any(over(t, kind, threshold, known) and
                       sum(over(u, kind, threshold, known) for u in on) >= n for kind, threshold, n in rules):
                    continue                             # held by a limit; a test under it may still start
                running[key(t)] = start(t)
                on.append(t)
        shown = status(counts.value, queues.value, counts.wrong + queues.wrong, running, recorded())
        try:
            STATUS.write_text(shown, encoding="utf-8")
        except OSError:                                  # open elsewhere for a moment
            pass
        print("\x1b[2J\x1b[H" + shown, end="", flush=True)
        time.sleep(ROUND)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        serve()
    except KeyboardInterrupt:
        pass
