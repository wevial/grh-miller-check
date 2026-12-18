# Run once as a cell (root) on a machine that is already at work, to add steps to it: put a wait at the
# end of the running work script (bash reads a script as it goes, so lines added at the end are run),
# then start extra_ROLE.sh through extra.py in a session of its own.  The wait is there because the
# driver kills whatever nobody still runs when the work script ends.
import os, subprocess, sys
K, ROLE = "/content/k", "@ROLE@"
TAIL = '''
# --- appended on 18 December while this script was running: wait for extra_ROLE.sh (see that file)
for i in $(seq 1 1080); do [ -e "$O/extra.done" ] && break; sleep 30; done
note "waited for extra: $(ls "$O/extra.done" 2>&1)"
'''
if os.path.exists(K + "/logs/extra.log"):
    print("ALREADY STARTED")
else:
    for f in os.listdir(K):
        if f.startswith(("extra", "CompareOleans")):
            os.chown(f"{K}/{f}", 0, 0); os.chmod(f"{K}/{f}", 0o755 if f.endswith(".sh") else 0o644)
    with open(f"{K}/work_{ROLE}.sh", "a") as f:
        f.write(TAIL)
    open(K + "/logs/extra.log", "ab").close()
    p = subprocess.Popen([sys.executable, "-u", K + "/extra.py", ROLE, f"extra_{ROLE}.sh", "30000"],
                         stdout=open(K + "/logs/extra_driver.log", "a"), stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, start_new_session=True, cwd=K)
    print("STARTED extra", ROLE, p.pid)
    print(subprocess.run(f"tail -4 {K}/work_{ROLE}.sh; ls -la {K}/extra* {K}/Compare*; free -g | head -2", shell=True, capture_output=True, text=True).stdout)
