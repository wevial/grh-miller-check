"""Test inputs with known answers, and where each answer comes from.

Nothing here is computed by the test under test. Primes are published primes;
composites are published pseudoprimes or products of published primes.
"""


def pi_floor(k):
    """floor(pi * 2^k), by Machin's formula in integer arithmetic."""
    g = k + 64  # guard bits

    def atan_inv(x):
        t = (1 << g) // x
        s, x2, i = t, x * x, 1
        while t:
            t //= x2
            i += 2
            s += -(t // i) if (i // 2) % 2 else t // i
        return s

    return (16 * atan_inv(5) - 4 * atan_inv(239)) >> 64


def modp(bits, c):
    """The IKE "MODP" primes: 2^b - 2^(b-64) - 1 + 2^64 * (floor(2^(b-130) pi) + c).

    Checked on 2026-12-13 against the hexadecimal values printed in RFC 2409
    section 6.2 (1024 bits) and RFC 3526 sections 2 to 6 (1536 to 6144 bits):
    the formula reproduces every one of them exactly.
    """
    return 2**bits - 2 ** (bits - 64) - 1 + 2**64 * (pi_floor(bits - 130) + c)


P64 = 2**64 - 59  # largest prime below 2^64
P256 = 2**256 - 189  # largest prime below 2^256
P1024 = modp(1024, 129093)  # RFC 2409, Second Oakley Group
P4096 = modp(4096, 240904)  # RFC 3526, group 16

# One known prime per size asked about.
BY_BITS = {64: P64, 256: P256, 1024: P1024, 4096: P4096}

KNOWN_PRIMES = {
    "2^31-1 (Mersenne)": 2**31 - 1,
    "2^61-1 (Mersenne)": 2**61 - 1,
    "2^64-59": P64,
    "2^89-1 (Mersenne)": 2**89 - 1,
    "2^127-1 (Mersenne)": 2**127 - 1,
    "2^255-19 (Curve25519 field)": 2**255 - 19,
    "2^256-189": P256,
    "2^256-2^32-977 (secp256k1 field)": 2**256 - 2**32 - 977,
    "2^256-2^224+2^192+2^96-1 (NIST P-256 field)": 2**256 - 2**224 + 2**192 + 2**96 - 1,
    "2^384-2^128-2^96+2^32-1 (NIST P-384 field)": 2**384 - 2**128 - 2**96 + 2**32 - 1,
    "2^521-1 (Mersenne, NIST P-521 field)": 2**521 - 1,
}

# Carmichael numbers below 520,000 (OEIS A002997). Each fools the plain Fermat
# test for every base coprime to it; the test file re-checks that by definition.
CARMICHAEL = [
    561, 1105, 1729, 2465, 2821, 6601, 8911, 10585, 15841, 29341, 41041, 46657,
    52633, 62745, 63973, 75361, 101101, 115921, 126217, 162401, 172081, 188461,
    252601, 278545, 294409, 314821, 334153, 340561, 399001, 410041, 449065,
    488881, 512461,
]  # fmt: skip

# psi_k: the smallest composite that passes the strong test for each of the
# first k primes (OEIS A014233; Pomerance-Selfridge-Wagstaff 1980, Jaeschke
# 1993, Jiang-Deng 2014, Sorenson-Webster 2017). The test file re-checks that
# each one passes for the first k primes; minimality is taken from the papers.
PSI = {
    1: 2047,
    2: 1373653,
    3: 25326001,
    4: 3215031751,
    5: 2152302898747,
    6: 3474749660383,
    7: 341550071728321,
    8: 341550071728321,
    9: 3825123056546413051,
    10: 3825123056546413051,
    11: 3825123056546413051,
    12: 318665857834031151167461,
    13: 3317044064679887385961981,
}

# Arnault's number (J. Symbolic Comput. 20 (1995) 151-161): a 397-digit
# Carmichael number p1 * p2 * p3 that passes the strong test for every prime
# base below 307. The digits of p1 are from memory, so the test file checks
# every one of the stated properties instead of trusting them.
ARNAULT_P1 = int(
    "29674495668685510550154174642905332730771991799853043350995075531276838"
    "753171770199594238596428121188033664754218345562493168782883"
)
ARNAULT_P2 = 313 * (ARNAULT_P1 - 1) + 1
ARNAULT_P3 = 353 * (ARNAULT_P1 - 1) + 1
ARNAULT = ARNAULT_P1 * ARNAULT_P2 * ARNAULT_P3

# Composites built by multiplying published primes together.
BUILT_COMPOSITES = {
    "(2^61-1)^2": (2**61 - 1) ** 2,
    "(2^61-1)(2^89-1)": (2**61 - 1) * (2**89 - 1),
    "(2^127-1)^2": (2**127 - 1) ** 2,
    "(2^127-1)(2^255-19)": (2**127 - 1) * (2**255 - 19),
    "(2^255-19)(2^256-189)": (2**255 - 19) * (2**256 - 189),
    "(2^521-1)^2": (2**521 - 1) ** 2,
    "(2^521-1)(2^607-1)": (2**521 - 1) * (2**607 - 1),
    "(2^2203-1)(2^2281-1)": (2**2203 - 1) * (2**2281 - 1),
    "P1024 * P4096": P1024 * P4096,
}
