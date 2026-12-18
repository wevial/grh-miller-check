"""Deterministic Miller test under Dirichlet GRH. Python 3, standard library."""
from decimal import Decimal, localcontext, ROUND_CEILING
from math import gcd, isqrt
from sys import argv
from time import perf_counter


def primes(m):
    sieve = bytearray(b'\x01') * (m + 1)
    for i in range(2, isqrt(m) + 1):
        if sieve[i]:
            sieve[i*i::i] = bytes((m - i*i)//i + 1)
    return [i for i in range(2, m + 1) if sieve[i]]


def cutoff(n, c):
    if c not in (1, 2):
        raise ValueError("choose 1 (LLS) or 2 (Bach)")
    with localcontext() as ctx:
        ctx.prec = 48
        # ln is correctly rounded to nearest. Enclose it from above.
        x = Decimal(n).ln().next_plus()
        ctx.rounding = ROUND_CEILING
        return min(n - 2, int(c * x * x))


def perfect_power(n):
    bits = n.bit_length()
    for e in primes(bits - 1):
        lo, hi = 2, 1 << ((bits + e - 1) // e)
        while lo <= hi:
            m = (lo + hi) // 2
            v = m ** e
            if v == n:
                return True
            if v < n:
                lo = m + 1
            else:
                hi = m - 1
    return False


def passes(n, a, d, s):
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
        if x == 1:
            return False
    return False


def prepare(n, c):
    s = ((n - 1) & (1 - n)).bit_length() - 1
    return (n - 1) >> s, s, primes(cutoff(n, c))


def miller(n, c=1):
    """Return (is_prime, bases_tried, first_failing_base_or_None)."""
    if n < 5 or n % 2 == 0:
        return n in (2, 3), 0, None
    if perfect_power(n):
        return False, 0, None
    d, s, bases = prepare(n, c)
    for i, a in enumerate(bases, 1):
        if not passes(n, a, d, s):
            return False, i, a
    return True, len(bases), None


# Each q = 2**r - 1 is a known Mersenne prime.
DATA = [(64, 31, 194), (256, 127, 302), (1024, 521, 2266), (4096, 2203, 1574)]


def certified(b, r, j):
    q = (1 << r) - 1
    k = (1 << (b - r)) - j
    n = k*q + 1
    # Every prime divisor must be 1 mod 2q, hence exceed sqrt(n).
    assert n.bit_length() == b and (2*q + 1)**2 > n
    assert pow(2, n - 1, n) == 1 and gcd(pow(2, k, n) - 1, n) == 1
    return n


def test():
    for c in (1, 2):
        expected = set(primes(10000))
        for n in range(-3, 10001):
            assert miller(n, c)[0] == (n in expected), (c, n)
        for n in [65537, 2**31 - 1, 2**61 - 1, 2**127 - 1]:
            assert miller(n, c)[0]
        print(c, "sieve -3..10000 and four larger primes OK")
    for n in [561, 1105, 1729, 2465, 2821, 6601, 2047, 1373653, 25326001,
              3215031751, 341550071728321, 3825123056546413051,
              318665857834031151167461, 3317044064679887385961981]:
        ok, count, a = miller(n)
        assert not ok and a and miller(n, 2) == (ok, count, a)
        print(n, count, a)
    for b, r, j in DATA:
        certified(b, r, j)
    print("four input certificates OK")


def bench(c):
    print("bits cap total tried setup_s rounds_s ms/base full_s kind")
    for b, r, j in DATA:
        n = certified(b, r, j)
        start = perf_counter()
        if perfect_power(n):
            raise ValueError(n)
        d, s, bases = prepare(n, c)
        ready = perf_counter()
        total = len(bases)
        sample = b == 4096
        run = [bases[i*(total-1)//63] for i in range(64)] if sample else bases
        for a in run:
            if not passes(n, a, d, s):
                raise ValueError((n, a))
        elapsed = perf_counter() - ready
        setup = ready - start
        per = elapsed / len(run)
        print(b, cutoff(n, c), total, len(run), f"{setup:.6f} {elapsed:.6f}",
              f"{1000*per:.6f} {setup + total*per:.6f}",
              "estimate" if sample else "measured", flush=True)


if __name__ == "__main__":
    if argv[1:] == ["--test"]:
        test()
    elif argv[1:2] == ["--bench"]:
        bench(int(argv[2]))
    else:
        for arg in argv[1:]:
            print(arg, miller(int(arg)))
