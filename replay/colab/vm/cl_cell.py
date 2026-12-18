# Run once as a cell (root) on a machine that is already at work: start cl_setup.py in a session of its
# own (the toolchain and con-leche's source, from the network), and put one line at the end of the
# running work script so that cl_ROLE.sh is the last thing it does.
import os, subprocess, sys
K, ROLE = "/content/k", "@ROLE@"
if os.path.exists(K + "/logs/cl_setup.log"):
    print("ALREADY STARTED")
else:
    with open(f"{K}/work_{ROLE}.sh", "a") as f:
        f.write(f'\n# --- appended on 18 December while this script was running: a third checker (see cl_{ROLE}.sh)\nbash "$K/cl_{ROLE}.sh"\n')
    p = subprocess.Popen([sys.executable, "-u", K + "/cl_setup.py"], stdout=open(K + "/logs/cl_setup.log", "a"),
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, cwd=K)
    print("STARTED cl_setup", ROLE, p.pid)
    print(subprocess.run(f"tail -6 {K}/work_{ROLE}.sh; ls -la {K}/cl_*", shell=True, capture_output=True, text=True).stdout)
