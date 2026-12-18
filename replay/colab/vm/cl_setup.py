"""cl_setup.py : root, with the network.  Puts on the machine what the con-leche steps need: the Lean
toolchain v4.36.0 (through elan, like v4.33.1) and the source of leanprover/con-leche at the two commits
that Sutherland's record of the checking of the November proof names (master cd2eceab, branch compare
5dc36dc1), as plain trees with no .git.  Nothing is built or run here: the build is nobody's, under
the network filter (cl_lib.sh).  The last thing it does is write /opt/cl/ready.
"""
import os, subprocess, sys

ENV = {"HOME": "/root", "PATH": "/usr/bin:/bin", "ELAN_HOME": "/opt/garden/elan", "LANG": "C.UTF-8",
       "GIT_TERMINAL_PROMPT": "0"}
TC = "/opt/garden/elan/toolchains/leanprover--lean4---v4.36.0"
COMMITS = {"master": "cd2eceab", "compare": "5dc36dc1"}


def run(cmd):
    print("==", cmd, flush=True)
    subprocess.run(cmd, shell=True, env=ENV, check=True, stdin=subprocess.DEVNULL, stdout=sys.stdout, stderr=subprocess.STDOUT)


if not os.path.exists(TC + "/bin/lean"):
    run("/opt/garden/elan/bin/elan toolchain install leanprover/lean4:v4.36.0")
if not os.path.exists("/opt/lean436"):
    os.symlink(TC, "/opt/lean436")
run("/opt/lean436/bin/lean --version")
os.makedirs("/opt/cl", exist_ok=True)
if not os.path.exists("/opt/cl/git"):
    run("git clone -q https://github.com/leanprover/con-leche /opt/cl/git")
for name, rev in COMMITS.items():
    if not os.path.exists(f"/opt/cl/{name}"):
        run(f"git -C /opt/cl/git rev-parse {rev}^{{commit}} | tee /opt/cl/{name}.commit")
        run(f"git -C /opt/cl/git archive --format=tar --prefix={name}/ {rev} | tar -x -C /opt/cl")
        run(f"cat /opt/cl/{name}/lean-toolchain; cat /opt/cl/{name}/lake-manifest.json; du -sh /opt/cl/{name}")
run("chmod -R a+rX /opt/cl /opt/garden")
open("/opt/cl/ready", "w").write("ok\n")
print("ready", flush=True)
