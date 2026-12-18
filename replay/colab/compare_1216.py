"""compare_1216.py OUT_DIR : set the outputs of the `cond` machine beside the replay of 16 December.

OUT_DIR is what came back from the machine (out/cond here; out/src has the first few steps too).  The
16 December files are the ones in the parent directory.  Lines that only carry a time, a wall-clock
figure or a step's frame are left out of both sides before comparing.  Prints one line per check
(`absent` for a step the machine did not run or has not reached) and exits 1 if any differs.
"""
import hashlib, os, re, sys

new = sys.argv[1]
old = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FRAME = re.compile(r"^(== [\w.]+: (start|exit) |=== .* start |start 20|end 20|wall |exit \d+$|Command exited)")
SHA = {"main.export": ("56912ea9a0dc3ad25c03c06e38583a198440c926c629833797ce694cfbcfd47f", 814019659),
       "audit.export": ("a862c4861a9d6f6bead7cf07aeaa55c074592bcd0d0b4cedc7d646695eb93303", 997525343),
       "sorry.export": ("cd9ecb6dac5ead58f57cd760d3726404d71fda1f73dc2da81ea3b43e7dc33ec7", 487629746)}
bad = 0


class Absent(Exception):
    pass


def lines(path, keep=lambda s: True):
    if not os.path.exists(path):
        raise Absent(os.path.basename(path))
    with open(path, encoding="utf-8", errors="replace") as f:
        return [s.rstrip("\n") for s in f if not FRAME.match(s) and s.strip() and keep(s)]


def report(name, same, detail):
    global bad
    bad += 0 if same else 1
    print(f"{'same     ' if same else 'DIFFERENT'}  {name}: {detail}")


def exit_code(step):
    with open(f"{new}/{step}.out", encoding="utf-8", errors="replace") as f:
        m = re.findall(rf"^== {re.escape(step)}: exit (-?\d+)", f.read(), re.M)
    return int(m[-1]) if m else None


def digest(ls):
    return hashlib.sha256("\n".join(ls).encode()).hexdigest()[:12]


# the build
jobs = lambda p: re.findall(r"Build completed successfully \((\d+) jobs\)", open(p, errors="replace").read())
a, b = jobs(f"{old}/build.log")[-1], (jobs(f"{new}/build.out") or ["none"])[-1]
report("build", a == b, f"{a} jobs then, {b} now, exit {exit_code('build')}")
sorry = sorted(set(re.findall(r"(\S+\.lean:\d+):\d+: declaration uses `sorry`", open(f"{new}/build.out", errors="replace").read())))
report("build, sorry warnings", len(sorry) == 4, ", ".join(sorry))

# the project's axiom report: the same lines in the same order
ax = lambda s: "depends on axioms" in s or "does not depend" in s
a, b = lines(f"{old}/audit.out", ax), lines(f"{new}/audit_Audit.out", ax)
report("audit, DetPrimality/Audit.lean", a == b,
       f"{len(a)} lines then, {len(b)} now; with sorryAx now: {sum('sorryAx' in s for s in b)}")

# the five other audit scripts
blocks, cur = {}, None
with open(f"{old}/audit_other.out", encoding="utf-8") as f:
    for s in f:
        m = re.match(r"=== (\S+)\.lean", s)
        if m:
            cur = os.path.basename(m.group(1)); blocks[cur] = []
        elif cur and not FRAME.match(s) and s.strip():
            blocks[cur].append(s.rstrip("\n"))
for k, a in blocks.items():
    try:
        b = lines(f"{new}/audit_{k}.out")
    except Absent as e:
        print(f"absent     {e}")
        continue
    report(f"audit, {k}", a == b, f"{len(a)} lines then, {len(b)} now")

# my check file: byte for byte
a, b = lines(f"{old}/check.out"), lines(f"{new}/check.out")
report("check.out", a == b, f"{len(a)} lines then, {len(b)} now, sha256 {digest(a)} / {digest(b)}")

# leanchecker: the set of modules replayed
rep = lambda p: sorted(set(re.findall(r"^replaying (\S+)", open(p, errors="replace").read(), re.M)))
for nm in ("leanchecker", "leanchecker2"):     # the first was killed for memory; see extra_cond.sh
    if not os.path.exists(f"{new}/{nm}.out"):
        print(f"absent     {nm}.out")
        continue
    if exit_code(nm) == 137:
        print(f"killed     {nm}: exit 137 after {len(rep(f'{new}/{nm}.out'))} modules (memory; see extra_cond.sh)")
        continue
    # on 16 December the root module, which is import lines and no declaration, was not a target
    a, b = rep(f"{old}/leanchecker.out"), [m for m in rep(f"{new}/{nm}.out") if m != "DetPrimality"]
    report(nm, a == b and exit_code(nm) == 0,
           f"{len(a)} modules then, the same {len(b)} now" + (" and the root module" if len(b) < len(rep(f"{new}/{nm}.out")) else "")
           + f", exit {exit_code(nm)}"
           + ("" if a == b else f"; only then {sorted(set(a) - set(b))[:5]}; only now {sorted(set(b) - set(a))[:5]}"))

# the two controls
for nm, o in (("leanchecker_control", "leanchecker_control.out"), ("nanoda_control", "nanoda/control.out")):
    cut = lambda s: "panicked at" not in s            # the thread id in nanoda's panic line varies
    try:
        a, b = lines(f"{old}/{o}", cut), lines(f"{new}/{nm}.out", cut)
    except Absent as e:
        print(f"absent     {e}")
        continue
    report(nm, a == b, f"{len(a)} lines then, {len(b)} now")

# the exports: bytes
txt = open(f"{new}/export_sha.out", errors="replace").read() if os.path.exists(f"{new}/export_sha.out") else ""
for k, (h, n) in SHA.items():
    got = re.search(rf"^([0-9a-f]{{64}})\s+{re.escape(k)}", txt, re.M)
    size = re.search(rf"^{re.escape(k)} (\d+) bytes", txt, re.M)
    if not got:
        print(f"absent     the hash of {k}")
        continue
    report(k, bool(got.group(1) == h and size and int(size.group(1)) == n),
           f"sha256 {got.group(1)[:16]}, {size.group(1) if size else '?'} bytes; then {h[:16]}, {n}")

# the second kernel
for nm, o in (("nanoda_main", "nanoda/main.out"), ("nanoda_audit", "nanoda/audit.out"), ("nanoda_sorry", "nanoda/sorry.out")):
    try:
        a, b = lines(f"{old}/{o}"), lines(f"{new}/{nm}.out")
    except Absent as e:
        print(f"absent     {e}")
        continue
    last = lambda ls: next((s for s in reversed(ls) if s.startswith(("Checked", "Error"))), "no verdict line")
    report(nm, a == b, f"{last(a)!r} then, {last(b)!r} now, exit {exit_code(nm)}; {len(a)} lines / {len(b)}")

for nm, o in (("export_count", "nanoda/export_count.out"), ("origins", "nanoda/origins.out")):
    try:
        a, b = lines(f"{old}/{o}"), lines(f"{new}/{nm}.out")
    except Absent as e:
        print(f"absent     {e}")
        continue
    report(nm, a == b, f"{len(a)} lines then, {len(b)} now")

sys.exit(1 if bad else 0)
