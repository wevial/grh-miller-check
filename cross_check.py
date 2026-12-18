#!/usr/bin/env python3
"""Three implementations written independently, run on the same inputs.

    python3 cross_check.py | tee cross_check.out        (about 30 s)

miller_grh.py is this folder's implementation. helpers/astra_miller.py and
helpers/neon_miller_grh.py were written by two other models from the same
question, before either had seen this folder; they are copied here unchanged.
The three differ in how they compute the limit (float with a guard, Decimal
rounded up, Decimal with an exact floor) and in whether they reject perfect
powers before the loop (only Astra's does).

Compared: the verdict on every input; the limit; and, where the designs make
them comparable, the first base that fails and the number of bases tried.

One caution for anyone reusing helpers/neon_miller_grh.py. Its
is_prime_miller_grh takes an optional primes_cache, and an empty list is
accepted as a cache that covers every limit: no base is tried and 9, 15, 25,
49 and 2047 come back PRIME. This script never passes a cache in the
comparisons, so they are not affected. The file is kept as the helper wrote
it, and the last line of the output shows the defect.
"""
import importlib.util
import math
import os
import random
import sys

import miller_grh as mine
import vectors as V

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


astra = load("astra_miller", "helpers/astra_miller.py")
neon = load("neon_miller_grh", "helpers/neon_miller_grh.py")

RULES = {"lls": (1, "lls_prime"), "bach": (2, "bach_prime")}
bad = []


def iroot(n, e):
    """floor(n ** (1/e)), exactly."""
    lo, hi = 1, 1 << (n.bit_length() // e + 1)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid**e <= n:
            lo = mid
        else:
            hi = mid - 1
    return lo


def perfect_power(n):
    return any(iroot(n, e) ** e == n for e in range(2, n.bit_length() + 1))


def compare(n, counts):
    for rule, (c, mode) in RULES.items():
        m_ok, m_tried, m_wit = mine.miller(n, rule)
        a_ok, a_tried, a_wit = astra.miller(n, c)
        n_ok, n_wit, n_tried = neon.is_prime_miller_grh(n, mode)
        counts["inputs"] += 1
        if not (m_ok == a_ok == n_ok):
            bad.append(("verdict", n, rule, m_ok, a_ok, n_ok))
            continue
        if n < 5 or n % 2 == 0:
            continue
        # limits: mine may include one base more (float guard); never fewer
        lm, la, ln_ = min(n - 2, mine.base_limit(n, rule)), astra.cutoff(n, c), neon.base_limit(n, mode)
        if la != ln_ or lm not in (ln_, ln_ + 1):
            bad.append(("limit", n, rule, lm, la, ln_))
            continue
        if lm != ln_:
            counts["limit differs by one"] += 1
            continue
        if (m_wit, m_tried) != (n_wit, n_tried):
            bad.append(("witness mine/neon", n, rule, (m_wit, m_tried), (n_wit, n_tried)))
        if not m_ok and perfect_power(n):
            counts["perfect powers (Astra stops before the loop)"] += 1
        elif (m_wit, m_tried) != (a_wit, a_tried):
            bad.append(("witness mine/astra", n, rule, (m_wit, m_tried), (a_wit, a_tried)))


def section(title, inputs):
    counts = {"inputs": 0, "limit differs by one": 0, "perfect powers (Astra stops before the loop)": 0}
    before = len(bad)
    for n in inputs:
        compare(n, counts)
    extra = "; ".join(f"{v} {k}" for k, v in counts.items() if k != "inputs" and v)
    print(f"{title}: {counts['inputs']} comparisons, {len(bad) - before} disagreements"
          + (f" ({extra})" if extra else ""), flush=True)


rng = random.Random(20261213)
section("every n from -3 to 30000", range(-3, 30001))
section("published primes up to 256 bits", [p for p in V.KNOWN_PRIMES.values() if p.bit_length() <= 256])
section("Carmichael numbers, psi_1..psi_13, Arnault", V.CARMICHAEL + sorted(set(V.PSI.values())) + [V.ARNAULT])
section("built composites up to 5120 bits", list(V.BUILT_COMPOSITES.values()))
section("prime powers p^k (k = 2, 3, 5; odd p < 4000, which takes in 1093 and 3511; and (2^61 - 1)^2)",
        [p**k for p in mine.primes_upto(4000) if p > 2 for k in (2, 3, 5)] + [(2**61 - 1) ** 2])
for bits in (40, 64, 128, 256):
    section(f"random odd {bits}-bit numbers", [rng.getrandbits(bits) | (1 << (bits - 1)) | 1 for _ in range(300)])
section("random 64-bit primes (picked with this folder's test)", [
    n for n in (rng.getrandbits(64) | (1 << 63) | 1 for _ in range(3000)) if mine.is_prime(n, "bach")][:40])

print()
if bad:
    for b in bad[:40]:
        print("DISAGREE", b)
    sys.exit(1)
print("no disagreement")

# The caution in the docstring, shown and not only stated. If the helper file is ever changed,
# this line changes with it.
SMALL = (9, 15, 25, 49, 2047)
with_empty = [neon.is_prime_miller_grh(n, "lls_prime", primes_cache=[]) for n in SMALL]
fooled = [n for n, (verdict, _, _) in zip(SMALL, with_empty) if verdict]
tried = sorted({count for _, _, count in with_empty})
right = [n for n in SMALL if not neon.is_prime_miller_grh(n, "lls_prime")[0]]
print(f"Neon's helper as written: given an empty primes_cache it calls {fooled} prime (bases tried: {tried}); "
      f"given no cache it calls {right} composite. No comparison above passes a cache.")
if right != list(SMALL):
    sys.exit(1)
