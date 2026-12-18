"""Recompute the one table that the hypothesis-free step of the proof leans on.

Lenstra 1979, Theorem 3: for every odd prime p there is a prime a < 4 (ln p)^2
with a^(p-1) != 1 (mod p^2).  Theorem 2 (a number that passes Fermat's test for
every prime a < (ln n)^2 is squarefree) follows from it, and that is what lets
Miller's test skip the perfect-power check.  The proof of Theorem 3 opens with
"By [1], we may assume that p > 3 * 10^9", where [1] is the 1971 table of
Brillhart, Tonascia and Weinberger: no prime p <= 3 * 10^9 has both
2^(p-1) = 1 and 3^(p-1) = 1 (mod p^2).

This script recomputes that range: for every odd prime p <= LIMIT it checks
base 2, and base 3 wherever base 2 fails to separate.

    python3 lenstra_table.py [LIMIT] [WORKERS] | tee lenstra_table.out

Default LIMIT 3 * 10^9, 8 workers at low priority: about a minute.
Exit status 0 only if the self-test passes and no prime fails both bases.
Standard library only.
"""

import math
import os
import sys
import time
from multiprocessing import Pool

SEGMENT = 1 << 25  # integers per segment; half as many flags, odd numbers only


def odd_primes_upto(m):
    flags = bytearray([1]) * (m + 1)
    flags[0:2] = b"\x00\x00"
    for q in range(2, math.isqrt(m) + 1):
        if flags[q]:
            flags[q * q :: q] = bytes(len(range(q * q, m + 1, q)))
    return [q for q in range(3, m + 1) if flags[q]]


def segment(job):
    """Odd primes p with lo <= p < hi (lo odd): count them, and return the
    ones with 2^(p-1) = 1 mod p^2, each with whether 3^(p-1) = 1 mod p^2."""
    lo, hi, base = job
    cpu0 = time.process_time()
    size = (hi - lo + 1) // 2  # flag i stands for lo + 2 i
    flags = bytearray([1]) * size
    for q in base:
        if q * q >= hi:
            break
        start = max(q * q, -(-lo // q) * q)
        if start % 2 == 0:
            start += q
        first = (start - lo) // 2
        if first < size:
            flags[first::q] = bytes(len(range(first, size, q)))
    count = 0
    hits = []
    i = flags.find(1)
    while i >= 0:
        p = lo + 2 * i
        count += 1
        if pow(2, p - 1, p * p) == 1:
            hits.append((p, pow(3, p - 1, p * p) == 1))
        i = flags.find(1, i + 1)
    return count, hits, time.process_time() - cpu0


def self_test():
    """The segmented sieve against a plain one below 2,000,000, in four pieces,
    with its own sieving primes (so it does not depend on LIMIT), and the two
    primes it must find there: 1093 and 3511, neither of them for base 3."""
    plain = odd_primes_upto(2_000_000)
    base = odd_primes_upto(math.isqrt(2_000_000) + 1)
    count = 0
    hits = []
    for lo in range(3, 2_000_000, 500_000):
        c, h, _ = segment((lo if lo % 2 else lo + 1, min(lo + 500_000, 2_000_001), base))
        count += c
        hits += h
    return count == len(plain) and sorted(hits) == [(1093, False), (3511, False)]


def main():
    limit = int(float(sys.argv[1])) if len(sys.argv) > 1 else 3_000_000_000
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    if not self_test():
        print("self-test below 2,000,000 FAILED; nothing else was run")
        return 1
    print("self-test below 2,000,000 (the count of primes against a plain sieve; 1093 and 3511 found): ok")
    base = odd_primes_upto(math.isqrt(limit) + 1)
    jobs = []
    lo = 3
    while lo <= limit:
        hi = min(lo + SEGMENT, limit + 1)
        jobs.append((lo, hi, base))
        lo = hi if hi % 2 else hi + 1
    t0 = time.time()
    count = 0
    cpu = 0.0
    hits = []
    with Pool(workers, os.nice, (19,)) as pool:
        for c, h, t in pool.imap_unordered(segment, jobs):
            count += c
            cpu += t
            hits.extend(h)
    hits.sort()
    print("odd primes p <= %s checked: %s" % (f"{limit:,}", f"{count:,}"))
    print("primes with 2^(p-1) = 1 mod p^2: %s" % ([p for p, _ in hits] or "none"))
    print("of those, with 3^(p-1) = 1 mod p^2 as well: %s"
          % ([p for p, both in hits if both] or "none"))
    ok = not any(both for _, both in hits)
    print("so for every odd prime p <= %s the base 2 or the base 3 has "
          "a^(p-1) != 1 mod p^2: %s" % (f"{limit:,}", "yes" if ok else "NO"))
    print("(3 < 4 (ln p)^2 for every p >= 3, so this is Lenstra's Theorem 3 on that range)")
    print("%.0f s wall, %.1f CPU-minutes, %d workers" % (time.time() - t0, cpu / 60, workers))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
