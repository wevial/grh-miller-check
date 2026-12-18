# Run once as a cell (root): unpack the kit, which is this repository's own files, and start the driver
# in a session of its own, so it does not depend on any connection staying open.
import os, subprocess, sys
K, ROLE = "/content/k", "@ROLE@"
if os.path.exists(K + "/state.json"):
    print("ALREADY STARTED", open(K + "/state.json").read())
else:
    subprocess.run(["tar", "xzf", K + "/kit.tgz", "-C", K, "--no-same-owner"], check=True)   # root's files, whoever packed them
    os.makedirs(K + "/logs", exist_ok=True)
    p = subprocess.Popen([sys.executable, "-u", K + "/driver.py", ROLE], stdout=open(K + "/logs/driver.log", "a"),
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, cwd=K)
    print("STARTED", ROLE, p.pid, os.cpu_count(), sys.version.split()[0])
