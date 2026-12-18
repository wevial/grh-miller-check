"""driver.py ROLE : runs detached on one Colab machine as root; the third-party code never does.

Order:
  1. /work is made for nobody (uid 65534).  The kit, at /content/k, is root's and nobody cannot write it.
  2. The proof of the fence, as in runner/colab/vm_driver.py: as nobody under the seccomp filter of
     nonet.py, pypi.org must be out of reach.  If it is not, nothing third-party is compiled.
  3. Root installs what is trusted here, with the network: the Lean toolchain (through elan) and
     lean4export at its pinned commit, with MainFile.lean added.  nanoda_bin came with the kit.
  4. fetch_ROLE.sh, as nobody, with the network: git clones at pinned commits and the published caches
     of compiled files.  The only third-party programs that run here are the ones named in that script.
  5. work_ROLE.sh, as nobody, under the filter for its whole length: every compile of third-party
     source and every load of a downloaded compiled file happens with no network.
  6. Every process nobody still owns is killed.

Root never opens a path under /work.  Logs are root's files in /content/k/logs, written through file
descriptors that root opened; results leave through collect_cell.py, which reads /work/out as nobody.
"""
import hashlib, json, os, shutil, subprocess, sys, time

K = "/content/k"
sys.path.insert(0, K)
import nonet  # noqa: E402

ROLE = sys.argv[1]
NOBODY = 65534
LEAN = "leanprover/lean4:v4.33.1"
TC = "/opt/garden/elan/toolchains/leanprover--lean4---v4.33.1"
L4E_REV = "15f6055e299ad5b89345e533cc2192f4cc00f659"
NANODA_SHA = "cbf13950fc4a48f635a0beceeb5ed32dd82568b870cfd081b6391c1f2cf02ba5"
LIMITS = {"cond": (2 * 3600, 22 * 3600), "src": (2 * 3600, 9 * 3600), "uncond": (4 * 3600, 16 * 3600),
          "export": (3 * 3600, 8 * 3600), "smoke": (600, 600)}
TOOLS = {t: shutil.which(t, path="/usr/bin:/bin:/usr/sbin:/sbin") for t in ("setpriv", "timeout", "bash", "pkill", "git", "curl")}
PY = os.path.realpath(sys.executable)
state = {"role": ROLE}
os.makedirs(K + "/logs", exist_ok=True)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def save(**kw):
    state.update(kw, updated=now())
    with open(K + "/state.json.part", "w") as f:
        json.dump(state, f)
    os.replace(K + "/state.json.part", K + "/state.json")


def finish(rc, note=""):
    if TOOLS["pkill"]:
        subprocess.run([TOOLS["pkill"], "-KILL", "-u", str(NOBODY)])
    save(phase="done", rc=rc, ended=now(), note=note)
    sys.exit(0)


def ok(cmd, fence=False):
    try:
        return subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=60, preexec_fn=nonet.apply if fence else None).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def root_step(name, cmd, env=None, cwd=None, secs=3600):
    with open(f"{K}/logs/base.log", "ab") as log:
        log.write(f"== {now()} {name}: {cmd if isinstance(cmd, str) else ' '.join(cmd)}\n".encode())
        log.flush()
        rc = subprocess.run(cmd, shell=isinstance(cmd, str), env=env, cwd=cwd, stdin=subprocess.DEVNULL, stdout=log,
                            stderr=subprocess.STDOUT, timeout=secs).returncode
        log.write(f"== exit {rc}\n".encode())
    if rc:
        finish(-6, f"root's setup step failed: {name}")


save(phase="setup", started=now(), python=sys.version.split()[0], nproc=os.cpu_count(), euid=os.geteuid(),
     mem_gb=round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 1),
     disk_free_gb=round(shutil.disk_usage("/").free / 2**30))
if missing := [t for t, p in TOOLS.items() if not p]:
    finish(-5, f"missing on the machine: {missing}")
st = os.stat("/content")
if st.st_uid == 0 and st.st_mode & 0o022:
    os.chmod("/content", st.st_mode & ~0o022)
for d, _, files in os.walk(K):
    os.chmod(d, 0o755)
    for f in files:
        p = os.path.join(d, f)
        os.chmod(p, 0o755 if (f in ("nanoda_bin", "elan") or f.endswith(".sh")) else 0o644)
if not os.path.exists(K + "/bin/python3"):   # the kernel's Python, which is newer than the system's, under the name scripts ask for
    os.symlink(PY, K + "/bin/python3")
os.makedirs("/work", mode=0o755, exist_ok=True)
os.chown("/work", NOBODY, NOBODY)
DROP = [TOOLS["setpriv"], f"--reuid={NOBODY}", f"--regid={NOBODY}", "--clear-groups", "--no-new-privs", "--"]
if os.geteuid() != 0 or not ok(DROP + ["true"]):
    finish(-5, "could not run as nobody, so nothing was run")
probe = 'import socket; socket.create_connection(("pypi.org", 443), 5)'
open_net = ok(DROP + [PY, "-c", probe])
net_blocked = ok(DROP + ["true"], fence=True) and not ok(DROP + [PY, "-c", probe], fence=True)
save(user="nobody", reaches_pypi_without_the_filter=open_net, network_under_the_filter="off" if net_blocked else "ON")
if not net_blocked:
    finish(-4, "could not take the network away, so nothing third-party was run")

# 3. what is trusted here
if hashlib.sha256(open(K + "/nanoda_bin", "rb").read()).hexdigest() != NANODA_SHA:
    finish(-6, "nanoda_bin is not the file that was sent")
renv = {"HOME": "/root", "PATH": "/usr/bin:/bin", "ELAN_HOME": "/opt/garden/elan", "LANG": "C.UTF-8"}
if not os.path.exists(TC + "/bin/lean"):
    root_step("elan-init.sh", [TOOLS["curl"], "-sSfL", "--retry", "5", "-o", K + "/elan-init.sh", "https://elan.lean-lang.org/elan-init.sh"])
    root_step("elan", ["/bin/sh", K + "/elan-init.sh", "-y", "--no-modify-path", "--default-toolchain", "none"], env=renv)
    root_step("toolchain", ["/opt/garden/elan/bin/elan", "toolchain", "install", LEAN], env=renv)   # elan alone installs it only on first use
if not os.path.exists("/opt/lean"):
    os.symlink(TC, "/opt/lean")
lenv = {"HOME": "/root", "PATH": "/opt/lean/bin:/usr/bin:/bin", "LANG": "C.UTF-8"}
if not os.path.exists("/opt/l4e/.lake/build/bin/lean4export-file"):
    root_step("clone lean4export", f"rm -rf /opt/l4e && git clone -q https://github.com/leanprover/lean4export /opt/l4e && git -C /opt/l4e checkout -q {L4E_REV} && git -C /opt/l4e rev-parse HEAD", env=lenv)
    root_step("add MainFile", f"cp {K}/MainFile.lean /opt/l4e/MainFile.lean && printf '\\n[[lean_exe]]\\nname = \"lean4export-file\"\\nroot = \"MainFile\"\\nsupportInterpreter = true\\n' >> /opt/l4e/lakefile.toml", env=lenv)
    root_step("build lean4export", "lake build lean4export lean4export-file", env=lenv, cwd="/opt/l4e")
root_step("versions", f"lean --version; lake --version; ldd {K}/nanoda_bin; git --version; python3 --version; nproc; free -g | head -2; df -h / | tail -1; uname -r; chmod -R a+rX /opt/garden /opt/l4e", env=lenv)

if ROLE == "export":   # a third checker's source, and the tool that unpacks the published export; see cl_setup.py
    aenv = {"HOME": "/root", "PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "DEBIAN_FRONTEND": "noninteractive", "LANG": "C.UTF-8"}
    root_step("zstd", "command -v zstd || { apt-get update -qq; apt-get install -y -qq --no-install-recommends zstd; }; zstd --version", env=aenv, secs=1200)
    root_step("con-leche's source and Lean v4.36.0", [PY, K + "/cl_setup.py"], secs=1800)

ENV = {"HOME": "/work/home", "PATH": f"{K}/bin:/opt/lean/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "K": K, "ROLE": ROLE,
       "OUT": "/work/out", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "NPROC": str(os.cpu_count())}
subprocess.run(DROP + ["/bin/sh", "-c", "mkdir -p /work/home /work/out"], stdin=subprocess.DEVNULL, preexec_fn=nonet.apply)


def phase(name, script, secs, fence):
    save(phase=name, **{name + "_started": now()})
    t = time.time()
    with open(f"{K}/logs/{name}.log", "ab") as log:
        rc = subprocess.run(DROP + [TOOLS["timeout"], "--kill-after=120", str(secs), TOOLS["bash"], script], cwd="/work",
                            env=ENV, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                            preexec_fn=nonet.apply if fence else None).returncode
    save(**{name + "_rc": rc, name + "_seconds": round(time.time() - t)})
    return rc


fetch_secs, work_secs = LIMITS[ROLE]
if phase("fetch", f"{K}/fetch_{ROLE}.sh", fetch_secs, fence=False):
    finish(-3, "the fetch failed; see logs/fetch.log")
subprocess.run([TOOLS["pkill"], "-KILL", "-u", str(NOBODY)])   # nothing started with the network outlives the fetch
rc = phase("work", f"{K}/work_{ROLE}.sh", work_secs, fence=True)
finish(rc, "hit its time limit" if rc in (124, 137) else "")
