#!/usr/bin/env python3
"""Tests for miller_grh.py.

    python3 test_miller_grh.py | tee test_miller_grh.out        (about a minute)

Sections 1 to 3 check the implementation against known answers. Sections 4 and
5 check, by brute force, the parts of the correctness argument in README.md
that can be checked without any hypothesis. Section 6 checks the limit on the
bases, and the number of primes below it, against a second computation of
each that shares no code with miller_grh.py.

The rule "claimed" is run through sections 1 to 3 with the other two. That
shows it gives no wrong answer on these inputs. It cannot show the claim is
true: apart from n = 9, no input here comes anywhere near any of the three
limits.
"""
import functools
import math
import random
import sys
import time
from decimal import ROUND_FLOOR, Decimal, localcontext

import vectors as V
from miller_grh import RULES, base_limit, miller, passes, primes_upto, split

T0 = time.perf_counter()
FAILED = []


def check(name, ok, detail=""):
    print(f"  {'ok  ' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")
    if not ok:
        FAILED.append(name)


def strong(n, a):
    return passes(n, a, *split(n))


def jacobi(a, n):
    """Jacobi symbol (a/n) for odd n > 0."""
    a %= n
    r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            r = -r
        a %= n
    return r if n == 1 else 0


EXACT_C = {"bach": "2", "lls": "1", "claimed": "0.27006127589021"}  # the constants, as decimals


@functools.lru_cache(maxsize=None)
def ln80(n):
    with localcontext() as ctx:
        ctx.prec = 80
        return Decimal(n).ln()


def exact_limit(n, rule):
    """floor(c (ln n)^2), with the rule's max(2, .), in 80-digit decimal arithmetic.

    rule is one of the three rules, or a constant c written as a decimal string.

    Shares nothing with base_limit. The value is right to a few parts in 10^79.
    Returns None if it is within a part in 10^70 of a whole number, where that
    might not be enough to say which side it is on (it never happens below).
    """
    with localcontext() as ctx:
        ctx.prec = 80
        v = Decimal(EXACT_C.get(rule, rule)) * ln80(n) * ln80(n)
        f = v.to_integral_value(ROUND_FLOOR)
        if min(v - f, f + 1 - v) < Decimal(10) ** (v.adjusted() - 70):
            return None
    return max(2, int(f)) if rule == "claimed" else int(f)


def count_primes(m):
    """pi(m) by a sieve over the odd numbers only: a second implementation, to check primes_upto."""
    if m < 2:
        return 0
    odd = bytearray([1]) * ((m + 1) // 2)  # odd[i] stands for 2 i + 1
    odd[0] = 0  # 1 is not a prime
    for i in range(1, math.isqrt(m) // 2 + 1):
        if odd[i]:
            q = 2 * i + 1
            odd[q * q // 2 :: q] = bytes(len(range(q * q // 2, len(odd), q)))
    return 1 + sum(odd)  # the 1 is for the prime 2


def odd_prime_factors(n):
    """Distinct prime factors, by trial division. Only ever called on n < 10^4."""
    out, p = [], 3
    while p * p <= n:
        if n % p == 0:
            out.append(p)
            while n % p == 0:
                n //= p
        p += 2
    if n > 1:
        out.append(n)
    return out


# ---------------------------------------------------------------- section 1
N = 10**6
print(f"1. Every n < {N:,} against a sieve, all three rules")
SMALL = primes_upto(N)
is_p = bytearray(N)
for p in SMALL:
    is_p[p] = 1
for rule in RULES:
    t = time.perf_counter()
    wrong, worst, worst_n, worst_ratio, worst_ratio_n = 0, 0, 0, 0.0, 0
    for n in range(N):
        verdict, _, w = miller(n, rule)
        if verdict != bool(is_p[n]):
            wrong += 1
        if w:
            if w > worst:
                worst, worst_n = w, n
            ratio = w / math.log(n) ** 2
            if ratio > worst_ratio:
                worst_ratio, worst_ratio_n = ratio, n
    check(
        f"rule {rule}: {wrong} wrong verdicts",
        wrong == 0,
        f"largest first witness {worst} (n = {worst_n}); largest witness/(ln n)^2 = "
        f"{worst_ratio:.3f} (n = {worst_ratio_n}); {time.perf_counter() - t:.0f} s",
    )

# ---------------------------------------------------------------- section 2
print("2. Published pseudoprimes")
ok = all(
    not is_p[n] and all(pow(a, n - 1, n) == 1 for a in range(2, n) if math.gcd(a, n) == 1)
    for n in V.CARMICHAEL
)
check(f"the {len(V.CARMICHAEL)} listed numbers are Carmichael numbers (by definition: composite by the sieve, "
      "and a^(n-1) = 1 for every a coprime to n)", ok)
for rule in RULES:
    res = [miller(n, rule) for n in V.CARMICHAEL]
    check(
        f"rule {rule}: all found composite",
        not any(r[0] for r in res),
        f"largest first witness {max(r[2] for r in res)}",
    )

FIRST = primes_upto(41)
for k, n in V.PSI.items():
    fools = all(strong(n, a) for a in FIRST[:k])
    verdict, tried, w = miller(n)
    check(
        f"psi_{k} = {n}",
        fools and not verdict and w == miller(n, "lls")[2] == miller(n, "claimed")[2],
        f"passes the first {k} primes, fails for {w}; limits "
        + ", ".join(f"{base_limit(n, r)} ({r})" for r in RULES),
    )
# Below psi_13 no hypothesis is needed for any of the rules, given the published
# minimality of psi_1..psi_13: a composite n < psi_k fails for one of the first k
# primes, and from psi_(k-1) on each rule's limit already reaches the k-th prime.
KTH = primes_upto(41)
for rule in RULES:
    starts = [9] + [V.PSI[k] for k in range(1, 13)]  # psi_0 = 9, the first odd composite
    check(
        f"rule {rule}: includes the first k primes from psi_(k-1) on, k = 1..13",
        all(min(starts[k - 1] - 1, base_limit(starts[k - 1], rule)) >= KTH[k - 1] for k in range(1, 14)),
        f"so no wrong verdict below psi_13 = {V.PSI[13]:.3e}, with no hypothesis",
    )

n = V.ARNAULT
p1, p2, p3 = V.ARNAULT_P1, V.ARNAULT_P2, V.ARNAULT_P3
check("Arnault: 397 digits", len(str(n)) == 397)
check(
    "Arnault: the three factors are prime (rule lls)",
    all(miller(p, "lls")[0] for p in (p1, p2, p3)),
    f"{p1.bit_length()}, {p2.bit_length()}, {p3.bit_length()} bits",
)
check("Arnault: Korselt's criterion, so a Carmichael number", all((n - 1) % (p - 1) == 0 for p in (p1, p2, p3)))
below307 = primes_upto(306)
check(f"Arnault: passes the strong test for all {len(below307)} primes below 307", all(strong(n, a) for a in below307))
for rule in RULES:
    verdict, tried, w = miller(n, rule)
    check(
        f"Arnault, rule {rule}: found composite at the 63rd base",
        not verdict and w == 307 and tried == 63,
        f"first witness {w}, base number {tried}; limit {base_limit(n, rule):,}",
    )

# ---------------------------------------------------------------- section 3
print("3. Published primes (PRIME, and only after every prime up to the limit, counted by a second sieve), "
      "and products of them")
for name, p in V.KNOWN_PRIMES.items():
    t = time.perf_counter()
    res = {r: miller(p, r) for r in RULES}
    # PRIME, and after exactly as many bases as there are primes up to the exact limit
    # (or one more, if the floating-point limit is one above the exact one and is itself prime)
    full = all(0 <= tried - count_primes(min(p - 1, exact_limit(p, r))) <= 1 for r, (_, tried, _) in res.items())
    check(name, all(v for v, _, _ in res.values()) and full,
          f"{p.bit_length()} bits; bases " + ", ".join(f"{t} ({r})" for r, (_, t, _) in res.items())
          + f"; {time.perf_counter() - t:.2f} s")
for name, c in V.BUILT_COMPOSITES.items():
    res = [miller(c, r) for r in RULES]
    check(name, not any(v for v, _, _ in res) and len({w for _, _, w in res}) == 1,
          f"{c.bit_length()} bits; first witness {res[0][2]}")

# ---------------------------------------------------------------- section 4
M = 6000
print(f"4. Where the liars live: statements (a) and (b) of README.md, for every odd composite n < {M}")
t = time.perf_counter()
v2 = lambda x: (x & -x).bit_length() - 1  # the power of 2 in x
A, B_UNEQUAL, B_EQUAL = "(a) p^2 | n", "(b) unequal powers of 2, symbol (a/q)", "(b) equal powers of 2, symbol (a/pq)"
kinds = {A: 0, B_UNEQUAL: 0, B_EQUAL: 0}
bad = cases = 0
worst = worst_loose = (0, 0)  # the largest "first prime outside the subgroup", and its n
differ = 0
for n in range(9, M, 2):
    if is_p[n]:
        continue
    cases += 1
    ps = odd_prime_factors(n)
    d, s = split(n)
    liars = [a for a in range(1, n) if passes(n, a, d, s)]
    fermat = [a for a in range(1, n) if pow(a, n - 1, n) == 1]
    bad += not set(liars) <= set(fermat)  # a base that passes has a^(n-1) = 1
    # Every set the two statements say the liars lie in. Each is a subgroup of
    # the residues coprime to n, so an integer that shares a factor with n is
    # outside it, as in README.md and in the theorems of Bach and of LLS.
    subgroups = []
    for p in ps:
        if n % (p * p) == 0:
            kinds[A] += 1
            inside = lambda a, p=p, n=n: math.gcd(a, n) == 1 and pow(a, p - 1, p * p) == 1
            subgroups.append((inside, lambda a, p=p: pow(a, p - 1, p * p) == 1))
            bad += sum(1 for a in fermat if not inside(a))  # (a) holds for these too
    for i, p in enumerate(ps):
        for q in ps[i + 1 :]:
            lo, hi = sorted((p, q), key=lambda r: v2(r - 1))
            if v2(lo - 1) < v2(hi - 1):
                kinds[B_UNEQUAL] += 1
                m = hi
            else:
                kinds[B_EQUAL] += 1
                m = p * q
            bad += m % 4 != 1
            subgroups.append((lambda a, m=m, n=n: math.gcd(a, n) == 1 and jacobi(a, m) == 1,
                              lambda a, m=m: jacobi(a, m) == 1))
    witness = miller(n)[2]
    for inside, symbol_only in subgroups:
        bad += sum(1 for a in liars if not inside(a))
        least = next(a for a in range(1, n + 1) if not inside(a))
        bad += not is_p[least]  # the least integer outside a proper subgroup is a prime
        outside = next(a for a in SMALL if not inside(a))
        bad += outside != least
        bad += witness > outside  # a prime outside the subgroup is not a liar
        if outside > worst[0]:
            worst = (outside, n)
        # the same, counting only the condition on a (so a prime factor of n may count as inside)
        loose = next(a for a in SMALL if not symbol_only(a))
        bad += witness > loose
        differ += loose != outside
        if loose > worst_loose[0]:
            worst_loose = (loose, n)
check(
    f"{cases} composites, {sum(kinds.values())} subgroups: every liar is inside (for (a), every a with a^(n-1) = 1), "
    "the least integer outside is a prime, and the first witness is at most that prime",
    bad == 0,
    f"{kinds}; largest 'first prime outside' is {worst[0]} at n = {worst[1]}; ignoring common factors with n it is "
    f"{worst_loose[0]} at n = {worst_loose[1]}, a different prime in {differ} of the subgroups; "
    f"{time.perf_counter() - t:.0f} s",
)
# ---------------------------------------------------------------- section 5
D = 3000
print(f"5. Rule lls below {D}, where the theorem it rests on does not apply")
ok = all(min(odd_prime_factors(n)) <= base_limit(n, "lls") for n in range(9, D, 2) if not is_p[n])
check(f"every odd composite n < {D} has a prime factor <= (ln n)^2, which is a base that fails", ok)
# A second route, not needed by the argument in README.md: apply the theorem to
# the modulus d of the character (a prime q or a product pq) instead of to n.
# Then the moduli below 3000 have to be done by hand, which is this:
worst, worst_d, count = 0, 0, 0
for d in range(5, D, 4):
    ps = odd_prime_factors(d)
    squarefree = all(d % (p * p) for p in ps)
    if not (squarefree and len(ps) in (1, 2)):
        continue
    count += 1
    least = next(l for l in SMALL if jacobi(l, d) != 1)
    if least > worst:
        worst, worst_d = least, d
need = math.exp(math.sqrt(worst))
check(
    f"second route: {count} moduli d = 1 mod 4 that are p or pq",
    need < N,
    f"largest least prime l with (l/d) != 1 is {worst} (d = {worst_d}); rule lls reaches it once n >= {need:.0f}, and section 1 covers n < {N:,}",
)

# ---------------------------------------------------------------- section 6
print("6. The limit on the bases and the number of primes below it, against second computations")
t = time.perf_counter()
check("the rules' constants are the decimals 2, 1 and 0.27006127589021",
      set(EXACT_C) == set(RULES) and all(float(EXACT_C[r]) == RULES[r] for r in RULES))
# the numbers in README.md's tables: limit and number of prime bases at the four sizes, and Arnault's limits
TABLE = {
    64: {"bach": (3935, 546), "lls": (1967, 297), "claimed": (531, 99)},
    256: {"bach": (62973, 6316), "lls": (31486, 3388), "claimed": (8503, 1060)},
    1024: {"bach": (1007582, 79060), "lls": (503791, 41816), "claimed": (136054, 12669)},
    4096: {"bach": (16121327, 1038400), "lls": (8060663, 543589), "claimed": (2176873, 161109)},
}
ok = all(
    base_limit(V.BY_BITS[bits], r) == exact_limit(V.BY_BITS[bits], r) == limit
    and len(primes_upto(limit)) == count_primes(limit) == count
    for bits, row in TABLE.items()
    for r, (limit, count) in row.items()
)
check("README's table of limits and prime bases at 64, 256, 1024 and 4096 bits: "
      "base_limit, the exact limit, primes_upto and the second sieve all give it", ok)
# two more sets of numbers that README.md quotes
spread = [tuple(count_primes(exact_limit(n, "lls")) for n in ((1 << (bits - 1)) + 1, (1 << bits) - 1)) for bits in TABLE]
check("rule lls, fewest and most prime bases among the odd n of 64, 256, 1024 and 4096 bits "
      "(the limit depends on n, not only on its length)",
      spread == [(291, 297), (3366, 3388), (41747, 41816), (543342, 543589)], f"{spread}")
seven = [exact_limit(V.BY_BITS[bits], "0.7") for bits in TABLE]
check("prime bases up to 0.7 (ln n)^2 at the four sizes, a limit claimed elsewhere and not implemented here",
      [count_primes(m) for m in seven] == [len(primes_upto(m)) for m in seven] == [220, 2470, 30189, 389903],
      f"{[count_primes(m) for m in seven]} primes, limits {seven}")
# Bach 1990, Table 1, the column "-1 in G" (the subgroups used here contain -1): for m >= m0 = 10^e the least
# integer outside G is at most (C1 ln m + C2)^2. Rows are (e, x0 as printed, C1, C2). README.md says where
# that is smaller than (ln m)^2, so the arithmetic is done here.
BACH_TABLE_1 = [(3, 31, 1.415, -4.123), (4, 57, 1.336, -4.729), (5, 92, 1.284, -5.168), (6, 137, 1.248, -5.500),
                (8, 259, 1.200, -5.994), (10, 423, 1.170, -6.364), (15, 1020, 1.128, -7.011),
                (20, 1887, 1.105, -7.453), (50, 12778, 1.059, -8.847), (100, 52564, 1.038, -9.846),
                (200, 212956, 1.025, -10.733), (500, 1337754, 1.015, -11.477), (1000, 5350275, 1.009, -11.307)]
LN10 = math.log(10)
spans = []  # in powers of ten: the stretches on which some row is below (ln m)^2
for e, x0, c1, c2 in BACH_TABLE_1:
    end = -c2 / (c1 - 1) / LN10  # this row is below (ln m)^2 from 10^e up to 10^end, if end > e
    if end > e and spans and e <= spans[-1][1]:
        spans[-1][1] = max(spans[-1][1], end)
    elif end > e:
        spans.append([e, end])
ln64 = math.log(V.BY_BITS[64])
check("Bach's Table 1 (column -1 in G) as copied reproduces its printed x0 to 0.1%, and is below (ln m)^2 "
      "exactly from 10^3 to 10^30.8, from 10^50 to 10^65.1 and from 10^100 to 10^112.5",
      all(abs((c1 * e * LN10 + c2) ** 2 - x0) < max(1, x0 / 1000) for e, x0, c1, c2 in BACH_TABLE_1)
      and [(a, round(b, 1)) for a, b in spans] == [(3, 30.8), (50, 65.1), (100, 112.5)]
      and [math.floor((e * LN10) ** 2) for e in (20, 50, 100, 200)] == [2120, 13254, 53018, 212075]
      and (math.floor((1.128 * ln64 - 7.011) ** 2), exact_limit(V.BY_BITS[64], "lls")) == (1851, 1967),
      "printed 1,887, 12,778, 52,564 and 212,956 at 10^20, 10^50, 10^100 and 10^200, where (ln m)^2 is "
      "2,120, 13,254, 53,018 and 212,075; at 2^64 - 59 the row from 10^15 gives 1,851 against 1,967")
# Wedeniwski's bound for quadratic characters, as LLS quote it: (3/2) L^2 - (44/5) L + 13 with L = ln q
half_width = math.sqrt(8.8 ** 2 - 26)
check("Wedeniwski's expression as LLS quote it: below (ln q)^2 only for 5 < q < 8,642,206, and at q = 13 "
      "below the least non-residue, 2, so it cannot hold there as quoted",
      (math.ceil(math.exp(8.8 - half_width)), math.ceil(math.exp(8.8 + half_width))) == (6, 8642206)
      and 1.5 * math.log(13) ** 2 - 8.8 * math.log(13) + 13 < 0.3
      and 2 not in {a * a % 13 for a in range(1, 13)},
      f"0.297 at q = 13; {1.5 * math.log(9973) ** 2 - 8.8 * math.log(9973) + 13:.1f} against "
      f"{math.log(9973) ** 2:.1f} at q = 9973")
check("Arnault's limits in README.md",
      [exact_limit(V.ARNAULT, r) for r in ("claimed", "lls", "bach")] == [225057, 833357, 1666714]
      and all(base_limit(V.ARNAULT, r) == exact_limit(V.ARNAULT, r) for r in RULES))
check("published values of pi(x): 78,498 at 10^6, 664,579 at 10^7, 1,077,871 at 2^24, by both sieves",
      [len(primes_upto(x)) for x in (10**6, 10**7, 2**24)]
      == [count_primes(x) for x in (10**6, 10**7, 2**24)]
      == [78498, 664579, 1077871])

# base_limit against the exact limit: never below it, at most one above it
inputs = {r: set(range(4, 50_000)) for r in RULES}
fixed = (list(V.BY_BITS.values()) + list(V.KNOWN_PRIMES.values()) + list(V.PSI.values()) + V.CARMICHAEL
         + list(V.BUILT_COMPOSITES.values()) + [V.ARNAULT, 111377891467])
rng = random.Random(20261216)
fixed += [rng.getrandbits(rng.randrange(8, 8193)) | 9 for _ in range(2000)]
crossings = 0
with localcontext() as ctx:
    ctx.prec = 80
    for r in RULES:
        inputs[r].update(fixed)
        for k in range(3, 4001):  # the first n at which c (ln n)^2 reaches k, and the n before it
            n = int((Decimal(k) / Decimal(EXACT_C[r])).sqrt().exp().to_integral_value(ROUND_FLOOR)) + 1
            at, before = exact_limit(n, r), exact_limit(n - 1, r)
            crossings += None not in (at, before) and at >= k > before
            inputs[r].update((n - 1, n))
undecided = below = above = one_above = total = 0
largest = 0
for r in RULES:
    for n in inputs[r]:
        exact, got = exact_limit(n, r), base_limit(n, r)
        total += 1
        largest = max(largest, n.bit_length())
        if exact is None:
            undecided += 1
        elif got < exact:
            below += 1
        elif got > exact + 1:
            above += 1
        else:
            one_above += got == exact + 1
check(f"the {3 * 3998:,} crossings are where they should be (the n tested is the first with c (ln n)^2 >= k, "
      "k = 3..4000, three rules)", crossings == 3 * 3998)
check(f"base_limit on {total:,} inputs of up to {largest} bits (every n below 50,000, both sides of every crossing, "
      "the test vectors, 2,000 random): never below the exact limit, never more than one above it",
      undecided == below == above == 0,
      f"one above the exact limit {one_above:,} times; {time.perf_counter() - t:.0f} s")
n = 111377891467
check("README's example: (ln n)^2 just below 647, and base_limit gives 647",
      exact_limit(n, "lls") == 646 and base_limit(n, "lls") == 647 and is_p[647])

print(f"\n{'ALL PASSED' if not FAILED else 'FAILED: ' + ', '.join(FAILED)} in {time.perf_counter() - T0:.0f} s")
sys.exit(1 if FAILED else 0)
