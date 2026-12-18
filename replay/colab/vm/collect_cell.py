# Run as a cell (root).  /work/out is nobody's, so it is read as nobody, under the network filter, into a
# file that root opened in root's directory.  The state is read first, so a "done" printed here means
# the pack below was made after the job ended.  Logs are root's own files; their last 2 MB are copied.
import os, subprocess, sys
K = "/content/k"
state = open(K + "/state.json").read() if os.path.exists(K + "/state.json") else "{}"
final = K + "/collect/out.tgz"
try:      # pack.py does the work in a process of its own: see its header
    r = subprocess.run([sys.executable, "-I", K + "/pack.py"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
    rc = int(r.stdout.strip()) if r.stdout.strip().lstrip("-").isdigit() else -1
except subprocess.TimeoutExpired:
    rc = -2
for name in ("driver", "base", "fetch", "work"):
    p = f"{K}/logs/{name}.log"
    if os.path.exists(p):
        with open(p, "rb") as f:
            f.seek(max(0, os.path.getsize(p) - (2 << 20)))
            data = f.read()
        with open(f"{K}/collect/{name}.log", "wb") as g:
            g.write(data)
        print(f"TAIL {name}:", data[-300:].decode("utf-8", "replace").replace("\n", " | "))
print("COLLECT", rc, os.path.getsize(final) if os.path.exists(final) else 0)
print("STATE", state)
