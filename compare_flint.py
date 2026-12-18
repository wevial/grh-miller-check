#!/usr/bin/env python3
"""A prover people actually use, timed against Miller's test on the same primes. Optional.

    python -m venv V && V/bin/pip install python-flint==0.9.0
    V/bin/python compare_flint.py | tee compare_flint.out        (about 25 minutes, one core)

Nothing else in this folder needs python-flint. Version 0.9.0 bundles FLINT
3.6.0, whose fmpz_is_prime (src/fmpz/is_prime.c) assumes no hypothesis. A
64-bit input goes to a word-sized routine. Anything larger gets trial
division, one base-2 strong test, the classical n-1 and n+1 tests when n-1 or
n+1 happens to have enough small prime factors, and otherwise the APR-CL test.
fmpz.is_probable_prime() is the Baillie-PSW probable-prime test.

How long that takes can depend on the shape of n, so each size is timed on
four primes: the published one from vectors.py, and three found here, each the
first probable prime at or after a random odd number of that size (fixed seed,
so every run uses the same ones). Miller's test (rule lls, GMP) is timed on the
same four: the whole test up to 1024 bits, and at 4096 bits a sample of 400
bases multiplied up, as in measure.py. Anything under a second is run five
times and the best time kept; anything longer is timed once.
"""
import random
import sys
import time

import gmp_backend
import vectors as V
from miller_grh import base_limit, primes_upto, split

try:
    import flint
except ImportError:
    sys.exit("python-flint is not installed; see the top of this file")

RANDOM_PER_SIZE = 3
SAMPLE = 400  # bases timed at 4096 bits


def timed(fn):
    """fn's result and its best running time: of five runs if each is under a second, else of one."""
    best = None
    for _ in range(5):
        t = time.perf_counter()
        out = fn()
        dt = time.perf_counter() - t
        best = dt if best is None else min(best, dt)
        if dt >= 1:
            break
    return out, best


def random_prime(bits, rng):
    """The first probable prime at or after a random odd number of exactly this many bits."""
    c = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
    while not flint.fmpz(c).is_probable_prime():
        c += 2
    assert c.bit_length() == bits
    return c


def fmt(sec):
    if sec < 1e-3:
        return f"{sec * 1e6:.1f} us"
    if sec < 1:
        return f"{sec * 1e3:.2f} ms"
    if sec < 120:
        return f"{sec:.2f} s"
    return f"{sec / 60:.2f} min"


lib = gmp_backend.load()
if lib is None:
    sys.exit("libgmp not found")
print(f"python-flint {flint.__version__}, FLINT {flint.__FLINT_VERSION__}, GMP {gmp_backend.version(lib)}, "
      f"Python {sys.version.split()[0]}; one core")
print(f"{'bits':>5}  {'prime':<34} {'FLINT is_prime':>15} {'Baillie-PSW':>12} "
      f"{'bases':>8} {'Miller, lls, GMP':>26} {'Miller / FLINT':>15}")
for bits, published in V.BY_BITS.items():
    rng = random.Random(f"compare_flint {bits}")
    inputs = [("published (vectors.py)", published)]
    inputs += [(f"random {i + 1}", random_prime(bits, rng)) for i in range(RANDOM_PER_SIZE)]
    for name, n in inputs:
        x = flint.fmpz(n)
        proved, t_proof = timed(x.is_prime)
        probable, t_bpsw = timed(x.is_probable_prime)
        assert proved and probable
        passes = gmp_backend.make_passes(lib, n, *split(n))
        bases = primes_upto(base_limit(n, "lls"))
        if bits <= 1024:
            ok, t_miller = timed(lambda: all(passes(a) for a in bases))
            how = "measured"
        else:
            sample = [bases[i * (len(bases) - 1) // (SAMPLE - 1)] for i in range(SAMPLE)]
            ok, t = timed(lambda: all(passes(a) for a in sample))
            t_miller = t / SAMPLE * len(bases)
            how = "extrap."
        assert ok
        label = name if name.startswith("published") else f"{name}: {hex(n)[:12]}...{hex(n)[-8:]}"
        print(f"{bits:>5}  {label:<34} {fmt(t_proof):>15} {fmt(t_bpsw):>12} "
              f"{len(bases):>8,} {fmt(t_miller):>15} {'(' + how + ')':>10} {t_miller / t_proof:>15.2f}", flush=True)
