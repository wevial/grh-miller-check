"""unpack.py TARBALL DIR : unpack what came back from a Colab machine as data, into a fresh DIR.

The tarball was written on the machine by the job's user.  Python's "data" filter refuses links that
point outside, absolute paths, devices and set-id bits; the old DIR is replaced only when it all unpacked.
"""
import os, shutil, sys, tarfile

src, dst = sys.argv[1], sys.argv[2]
tmp = dst + ".new"
shutil.rmtree(tmp, ignore_errors=True)
os.makedirs(tmp)
with tarfile.open(src, "r:gz") as t:
    t.extractall(tmp, filter="data")
shutil.rmtree(dst, ignore_errors=True)
os.rename(tmp, dst)
print(sum(len(f) for _, _, f in os.walk(dst)), "files")
