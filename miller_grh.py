#!/usr/bin/env python3
"""Miller's primality test, deterministic, and correct if GRH holds.

    n is prime  <=>  n passes the strong test to every prime base a <= B(n)

The strong test to base a: write n - 1 = 2^s * d with d odd; n passes if
a^d = 1 (mod n), or a^(2^r * d) = -1 (mod n) for some 0 <= r < s.
Every prime passes for every base. A composite n can pass for some bases
("liars"). If n is not squarefree, some small prime base fails with no
hypothesis at all (Lenstra, IPL 8 (1979), Theorem 2). If it is, the liars all
sit where one quadratic character modulo n is +1, and GRH for that character's
L-function forces some small prime where it is -1. How small is the whole
content of the test:

    rule "bach":     B(n) = 2 (ln n)^2    Bach, Math. Comp. 55 (1990), Theorem 2
    rule "lls":      B(n) =   (ln n)^2    Lamzouri-Li-Soundararajan, Math. Comp.
                                          84 (2015), Theorem 1.1(2)
    rule "claimed":  B(n) = max(2, 0.27006127589021 (ln n)^2)
                                          stated in Lean by the project
                                          mizar/PseudoPrimeLean (December 2026).
                                          Not refereed, and I found no build or
                                          check of it by anyone but its author.
                                          Here to be counted and timed, not to be
                                          relied on.

The derivation, and the direct check of small n, are in README.md. Bases are
also kept below n, which matters only for n = 5, 7, 11 and 13 under "bach".

Standard library only. Usage:

    python3 miller_grh.py N [--rule bach|lls|claimed]
"""
import math
import sys
import time

RULES = {"bach": 2.0, "lls": 1.0, "claimed": 0.27006127589021}
IF = {
    "bach": "if GRH holds",
    "lls": "if GRH holds",
    "claimed": "if GRH holds and the unaudited 0.27 criterion is right",
}


def base_limit(n, rule="bach"):
    """The limit on the bases: c * (ln n)^2 rounded down, in floating point.

    Too high a limit is harmless (a few bases too many); too low would not
    be. So the product is nudged up by one part in 2^40 before the floor.
    That keeps the result at or above the true floor as long as math.log is
    right to four parts in 10^13 (squaring doubles its error), and C libraries are right to about one part
    in 10^15. It can therefore be above the true floor: by at most 1 while
    the limit is below 10^12 (n up to about a million bits), and beyond that
    by about a 10^12th of the limit. test_miller_grh.py compares it with an
    exact computation. (Integers only, if that is wanted: bits^2 // 2 is
    always at least (ln n)^2, and 4% to 8% larger from 64 bits up.)
    """
    L = math.log(n)
    limit = math.floor(RULES[rule] * L * L * (1 + 2.0 ** -40))
    return max(2, limit) if rule == "claimed" else limit


def primes_upto(m):
    """All primes <= m, by the sieve of Eratosthenes."""
    if m < 2:
        return []
    sieve = bytearray([1]) * (m + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, math.isqrt(m) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytes(len(range(i * i, m + 1, i)))
    return [i for i in range(2, m + 1) if sieve[i]]


def split(n):
    """n - 1 = 2^s * d with d odd; returns (d, s)."""
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    return d, s


def passes(n, a, d, s):
    """The strong test: does odd n > 2 look prime to base a (1 < a < n)?"""
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
        if x == 1:  # reached 1 without passing through -1
            return False
    return False


def miller(n, rule="bach"):
    """Returns (is_prime, bases_tried, witness).

    witness is the first prime base n failed for, or None when n is prime
    (or when n is settled without any base: n < 4 or n even).
    """
    if n < 2:
        return False, 0, None
    if n < 4:
        return True, 0, None
    if n % 2 == 0:
        return False, 0, None
    d, s = split(n)
    tried = 0
    for a in primes_upto(min(n - 1, base_limit(n, rule))):
        tried += 1
        if not passes(n, a, d, s):
            return False, tried, a
    return True, tried, None


def is_prime(n, rule="bach"):
    return miller(n, rule)[0]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    rule = "bach"
    if "--rule" in argv:
        rule = argv[argv.index("--rule") + 1]
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)  # Python refuses decimal strings past 4300 digits by default
    n = int(argv[1])
    if n < 2:
        print(f"NOT PRIME: {n} is below 2, so it is neither prime nor composite")
        return 0
    t = time.perf_counter()
    prime, tried, witness = miller(n, rule)
    dt = time.perf_counter() - t
    print(f"{n.bit_length()}-bit input, rule {rule}: base limit {base_limit(n, rule)}")
    if prime and not tried:
        print("PRIME (unconditionally): 2 and 3 need no test")
    elif prime:
        print(f"PRIME ({IF[rule]}): passed all {tried} prime bases in {dt:.3f} s")
    else:
        why = f"fails for base {witness}" if witness else "even"
        print(f"COMPOSITE (unconditionally): {why}, after {tried} base(s), {dt:.3f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
