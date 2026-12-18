# Run once as a cell (root) to start fp.sh through extra.py on a machine that is up.  On a machine whose
# driver had already finished and was held open (state "hold"), the saved state is put back when fp.sh
# ends, so that the collector then stops the machine.
import os, subprocess, sys
K, ROLE = "/content/k", "@ROLE@"
if os.path.exists(K + "/logs/fp_driver.log"):
    print("ALREADY STARTED")
else:
    for f in ("fp.sh", "export_fingerprint.py"):
        os.chown(f"{K}/{f}", 0, 0); os.chmod(f"{K}/{f}", 0o755 if f.endswith(".sh") else 0o644)
    after = f"; [ -e {K}/state.done.json ] && cp {K}/state.done.json {K}/state.json.part && mv {K}/state.json.part {K}/state.json"
    p = subprocess.Popen(["/bin/sh", "-c", f"{sys.executable} -u {K}/extra.py {ROLE} fp.sh 14400{after}"],
                         stdout=open(K + "/logs/fp_driver.log", "a"), stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, start_new_session=True, cwd=K)
    print("STARTED fp", ROLE, p.pid)
print(subprocess.run(f"cat {K}/state.json; echo; ls -la {K}/fp.sh {K}/export_fingerprint.py; free -g | head -2", shell=True, capture_output=True, text=True).stdout)
