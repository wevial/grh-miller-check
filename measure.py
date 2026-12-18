#!/usr/bin/env python3
"""How many bases, and how long, at 64, 256, 1024 and 4096 bits. One core.

    python3 measure.py | tee measure.out        (about 6 minutes)

The input at each size is a published prime (vectors.BY_BITS), because a prime
is the worst case: every base has to be run. A composite stops at its first
witness, which is almost always base 2.

The rule "claimed" is timed like the other two; see miller_grh.py for what it
is and why it is not to be relied on.

"measured" means the whole test was run and timed. Anything that takes under
a second is run five times and the best time kept; the slowest of the five is
kept too (measure.json, and the last table) so that the noise can be seen.
Anything that takes a second or more is timed once. At 4096 bits a whole run
on one core is hours, so this script times a sample of bases spread evenly
over the range and multiplies; full_run.py does the whole run on several cores.

The output of the first run, three days earlier and with an earlier version of
this script, is kept as measure_2026-12-13.out and .json.
"""
import json
import math
import platform
import random
import sys
import time

import gmp_backend
import vectors as V
from miller_grh import RULES, base_limit, miller, passes, primes_upto, split

SAMPLE = {"python": 60, "gmp": 400}  # bases timed at 4096 bits
ROUNDS = 40  # random-base Miller-Rabin rounds, for comparison
GMP_REPS = 50  # mpz_probab_prime_p(n, 50): Baillie-PSW plus 26 random rounds


def spread(xs, k):
    """k elements of xs, evenly spaced."""
    return [xs[i * (len(xs) - 1) // (k - 1)] for i in range(k)]


def cpu_model():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def timed(fn):
    """fn's result and its running times: five runs if each is under a second, else one."""
    times = []
    for _ in range(5):
        t = time.perf_counter()
        out = fn()
        times.append(time.perf_counter() - t)
        if times[-1] >= 1:
            break
    return out, times


lib = gmp_backend.load()
print(f"machine: {cpu_model()}; Python {platform.python_version()}; "
      f"GMP {gmp_backend.version(lib) if lib else 'not found'}; one core")
print()
rows = []
for bits, n in V.BY_BITS.items():
    d, s = split(n)
    L = math.log(n)
    tests = {"python": lambda a: passes(n, a, d, s)}
    if lib:
        tests["gmp"] = gmp_backend.make_passes(lib, n, d, s)
    for rule in RULES:
        limit = base_limit(n, rule)
        bases = primes_upto(limit)
        row = {"bits": bits, "rule": rule, "ln_n": L, "limit": limit,
               "integer_bases": limit - 1, "prime_bases": len(bases)}
        for backend, test in tests.items():
            if bits <= 1024:
                ok, ts = timed(lambda: all(test(a) for a in bases))
                row[backend] = {"seconds": min(ts), "how": "measured", "ms_per_base": 1e3 * min(ts) / len(bases),
                                "runs": ts}
            else:
                sample = spread(bases, SAMPLE[backend])
                ok, ts = timed(lambda: all(test(a) for a in sample))
                per = min(ts) / len(sample)
                row[backend] = {"seconds": per * len(bases), "how": f"extrapolated from {len(sample)} bases",
                                "ms_per_base": 1e3 * per, "runs": ts}
            assert ok, (bits, rule, backend)
        rows.append(row)
    # comparison: what people actually run, and a composite of the same size
    rng = random.Random(bits)
    picks = [rng.randrange(2, n - 1) for _ in range(ROUNDS)]
    mr = {b: timed(lambda: all(test(a) for a in picks))[1] for b, test in tests.items()}
    own = None
    if lib:  # the test GMP ships: trial division, Baillie-PSW, then reps - 24 random rounds
        res, own = timed(lambda: gmp_backend.probab_prime(lib, n, GMP_REPS))
        assert res in (1, 2)
    # a composite of the same size: the whole reference test (which builds its
    # list of bases first), and with GMP the one base that settles it
    (verdict, tried, w), comp = timed(lambda: miller(n + 2))
    assert not verdict and tried == 1
    comp_gmp = None
    if lib:
        fails = gmp_backend.make_passes(lib, n + 2, *split(n + 2))
        res, comp_gmp = timed(lambda: fails(w))
        assert not res
    rows.append({"bits": bits, "rule": f"random-base Miller-Rabin, {ROUNDS} rounds", "mr_runs": mr,
                 f"gmp_probab_prime_p_{GMP_REPS}_runs": own,
                 "composite_n_plus_2": {"first_witness": w, "reference_runs": comp, "gmp_one_base_runs": comp_gmp}})


def fmt(sec):
    if sec < 1e-3:
        return f"{sec * 1e6:.0f} us"
    if sec < 1:
        return f"{sec * 1e3:.1f} ms"
    if sec < 120:
        return f"{sec:.1f} s"
    if sec < 7200:
        return f"{sec / 60:.1f} min"
    return f"{sec / 3600:.1f} h"


print(f"{'bits':>5} {'rule':>8} {'limit':>10} {'integers':>10} {'primes':>9}   "
      f"{'pure Python':>24}   {'GMP':>24}")
for r in rows:
    if "limit" not in r:
        continue
    cells = []
    for b in ("python", "gmp"):
        c = r.get(b)
        cells.append(f"{fmt(c['seconds']):>9} {'(measured)' if c['how'] == 'measured' else '(extrap.) ':>11}" if c else "-")
    print(f"{r['bits']:>5} {r['rule']:>8} {r['limit']:>10,} {r['integer_bases']:>10,} {r['prime_bases']:>9,}   "
          f"{cells[0]:>24}   {cells[1]:>24}")
print()


def span(ts):
    """Best time, and the slowest of the runs when there was more than one."""
    if ts is None:
        return "-"
    return fmt(min(ts)) + (f" (to {fmt(max(ts))})" if len(ts) > 1 else "")


print("Each cell: the best run, and in brackets the slowest of the five when there were five.")
print(f"{'bits':>5}   {'ms per base':>19}   {f'{ROUNDS} random-base rounds':>44}   "
      f"{f'mpz_probab_prime_p(n, {GMP_REPS})':>26}   n+2, a composite")
print(f"{'':>5}   {'Python':>9} {'GMP':>9}   {'Python':>21} {'GMP':>22}   {'':>26}   "
      f"first witness; reference test, sieve included; GMP, that one base")
for r in rows:
    if "limit" in r:
        if r["rule"] == "bach":
            per = (r["python"]["ms_per_base"], r.get("gmp", {}).get("ms_per_base", float("nan")))
        continue
    c = r["composite_n_plus_2"]
    print(f"{r['bits']:>5}   {per[0]:>9.4f} {per[1]:>9.4f}   "
          f"{span(r['mr_runs']['python']):>21} {span(r['mr_runs'].get('gmp')):>22}   "
          f"{span(r[f'gmp_probab_prime_p_{GMP_REPS}_runs']):>26}   "
          f"{c['first_witness']}; {span(c['reference_runs'])}; {span(c['gmp_one_base_runs'])}")
json.dump(rows, open("measure.json", "w"), indent=1)
print("\nrows saved to measure.json", file=sys.stderr)
