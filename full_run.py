#!/usr/bin/env python3
"""The whole test, every prime base up to Bach's limit, on several cores.

    python3 full_run.py BITS [WORKERS] | tee full_run_BITS.out

BITS is 64, 256, 1024 or 4096 (the published prime of that size in vectors.py).
Uses GMP when the system has it. Reports wall time and the CPU time summed
over the workers, for both rules: the bases up to (ln n)^2 are a prefix of the
bases up to 2 (ln n)^2, so one run gives both.
"""
import multiprocessing as mp
import os
import platform
import sys
import time

import gmp_backend
import vectors as V
from miller_grh import base_limit, passes, primes_upto, split

CHUNK = 1000
_test = None


def _init(n):
    global _test
    os.nice(19)
    d, s = split(n)
    lib = gmp_backend.load()
    _test = gmp_backend.make_passes(lib, n, d, s) if lib else (lambda a: passes(n, a, d, s))


def _run(chunk):
    c0, w0 = time.process_time(), time.perf_counter()
    failed = [a for a in chunk if not _test(a)]
    return chunk[0], len(chunk), failed, time.process_time() - c0, time.perf_counter() - w0


def main():
    bits = int(sys.argv[1])
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    n = V.BY_BITS[bits]
    lim_bach, lim_lls = base_limit(n, "bach"), base_limit(n, "lls")
    bases = primes_upto(lim_bach)
    n_lls = sum(1 for a in bases if a <= lim_lls)
    lib = gmp_backend.load()
    print(f"{bits}-bit prime from vectors.py; {len(bases):,} prime bases <= {lim_bach:,} (bach), "
          f"of which {n_lls:,} are <= {lim_lls:,} (lls)")
    print(f"{workers} workers at nice 19; backend {'GMP ' + gmp_backend.version(lib) if lib else 'pure Python'}; "
          f"Python {platform.python_version()}; started {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}",
          flush=True)
    chunks = [bases[i : i + CHUNK] for i in range(0, len(bases), CHUNK)]
    t0 = time.perf_counter()
    done = cpu = cpu_lls = 0.0
    failed, last = [], t0
    with mp.Pool(workers, _init, (n,)) as pool:
        for first, count, bad, c, _w in pool.imap_unordered(_run, chunks):
            done += count
            cpu += c
            if first <= lim_lls:  # chunk boundaries blur this by at most one chunk
                cpu_lls += c
            failed += bad
            now = time.perf_counter()
            if now - last > 300:
                last = now
                print(f"  {done:>9,.0f} bases done, {now - t0:6.0f} s wall, {cpu / 3600:.2f} CPU-hours", flush=True)
    wall = time.perf_counter() - t0
    print(f"finished {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}")
    print(f"bases that failed: {failed if failed else 'none'}")
    print(f"verdict: {'PRIME (if GRH holds)' if not failed else 'COMPOSITE'}")
    print(f"bach: {len(bases):,} bases, {cpu:,.0f} CPU-seconds ({cpu / 3600:.2f} CPU-hours), "
          f"{1e3 * cpu / len(bases):.3f} ms per base; wall {wall:,.0f} s on {workers} workers")
    print(f"lls:  {n_lls:,} bases, about {cpu_lls:,.0f} CPU-seconds ({cpu_lls / 3600:.2f} CPU-hours)")


if __name__ == "__main__":
    main()
