#!/usr/bin/env python3
"""Deterministic Miller primality test under GRH (standard library only).

Implements three GRH-conditional deterministic variants:
  - bach_int   : all integers 2 <= a <= min(n - 2, floor(2 * (ln n)^2))
                 [Bach 1990, Theorem 2]
  - bach_prime : all primes   p <= min(n - 2, floor(2 * (ln n)^2))
                 [Bach 1990, Theorem 2 + subgroup minimality]
  - lls_prime  : all primes   p <= min(n - 2, floor((ln n)^2))
                 [Lamzouri-Li-Soundararajan 2015, Theorem 1.1(2) for n >= 3000;
                  unconditional for n < 3000 since psi_2 = 1,373,653 > 3000]
"""

from __future__ import annotations

import argparse
import decimal
import math
import time
from typing import Iterable


def exact_floor_c_ln_sq(n: int, coeff: int) -> int:
    """Compute floor(coeff * (ln n)^2) safely without IEEE-754 underflow/rounding bugs."""
    if n < 2:
        return 0
    prec = 50
    while True:
        with decimal.localcontext() as ctx:
            ctx.prec = prec
            ln_n = decimal.Decimal(n).ln()
            val = decimal.Decimal(coeff) * ln_n * ln_n
            # Check distance to nearest integer; raise precision if suspiciously close.
            fl = int(val.to_integral_value(rounding=decimal.ROUND_FLOOR))
            frac = val - fl
            eps = decimal.Decimal(10) ** (-(prec - 10))
            if frac > eps and (1 - frac) > eps:
                return fl
        prec *= 2


def primes_up_to(limit: int) -> list[int]:
    """Return all primes <= limit using a bytearray Sieve of Eratosthenes."""
    if limit < 2:
        return []
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = 0
    sieve[1] = 0
    for p in range(2, math.isqrt(limit) + 1):
        if sieve[p]:
            sieve[p * p : limit + 1 : p] = b"\x00" * ((limit - p * p) // p + 1)
    return [i for i, is_p in enumerate(sieve) if is_p]


def is_strong_probable_prime(n: int, d: int, s: int, a: int) -> bool:
    """Return True iff odd n >= 3 is a strong probable prime to base a (1 < a < n)."""
    if n % a == 0:
        return False
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = (x * x) % n
        if x == n - 1:
            return True
    return False


def _decompose_n_minus_1(n: int) -> tuple[int, int]:
    """Write n - 1 = 2^s * d with d odd."""
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    return d, s


def base_limit(n: int, mode: str) -> int:
    """Return the upper base bound B = min(n - 2, floor(c * (ln n)^2))."""
    if mode in ("bach_int", "bach_prime"):
        coeff = 2
    elif mode == "lls_prime":
        coeff = 1
    else:
        raise ValueError(f"Unknown mode: {mode}")
    return min(n - 2, exact_floor_c_ln_sq(n, coeff))


def is_prime_miller_grh(
    n: int,
    mode: str = "lls_prime",
    primes_cache: list[int] | None = None,
) -> tuple[bool, int | None, int]:
    """Deterministic GRH-conditional Miller primality test.

    Returns (is_prime, witness_or_None, bases_tested).
    """
    if n < 2:
        return False, None, 0
    if n in (2, 3):
        return True, None, 0
    if n % 2 == 0:
        return False, 2, 0

    d, s = _decompose_n_minus_1(n)
    limit = base_limit(n, mode)

    bases: Iterable[int]
    if mode == "bach_int":
        bases = range(2, limit + 1)
    else:
        if primes_cache is not None and (not primes_cache or primes_cache[-1] >= limit):
            bases = (p for p in primes_cache if p <= limit)
        else:
            bases = primes_up_to(limit)

    tested = 0
    for a in bases:
        if a > limit:
            break
        tested += 1
        if not is_strong_probable_prime(n, d, s, a):
            return False, a, tested
    return True, None, tested


# --- Verification & Benchmark Suite ---

BENCHMARK_PRIMES: list[tuple[int, str, int]] = [
    (64, "2^64 - 59", (1 << 64) - 59),
    (256, "2^256 - 189", (1 << 256) - 189),
    (1024, "2^1024 - 105", (1 << 1024) - 105),
    (4096, "2^4096 - 2549", (1 << 4096) - 2549),
]

CARMICHAEL_NUMBERS: list[tuple[str, int]] = [
    ("561 = 3*11*17", 561),
    ("1105 = 5*13*17", 1105),
    ("1729 = 7*13*19", 1729),
    ("2465 = 5*17*29", 2465),
    ("2821 = 7*13*31", 2821),
    ("6601 = 7*23*41", 6601),
    ("8911 = 7*19*67", 8911),
    ("29341 = 13*37*61 (also spsp(2))", 29341),
    ("41041 = 7*11*13*41", 41041),
    ("56052361 = 211*421*631", 56052361),
    (
        "Chernick 64-bit (k=211140)",
        (6 * 211140 + 1) * (12 * 211140 + 1) * (18 * 211140 + 1),
    ),
]

STRONG_PSEUDOPRIMES: list[tuple[str, int, int]] = [
    # (label, n, expected_least_prime_witness)
    ("psi_1 (spsp base 2)", 2047, 3),
    ("psi_2 (spsp bases 2..3)", 1_373_653, 5),
    ("psi_3 (spsp bases 2..5)", 25_326_001, 7),
    ("psi_4 (spsp bases 2..7)", 3_215_031_751, 11),
    ("psi_5 (spsp bases 2..11)", 2_152_302_898_747, 13),
    ("psi_6 (spsp bases 2..13)", 3_474_749_660_383, 17),
    ("psi_7..8 (spsp bases 2..19)", 341_550_071_728_321, 23),
    ("psi_9..11 (spsp bases 2..31)", 3_825_123_056_546_413_051, 37),
    ("psi_12 (spsp bases 2..37, SW15)", 318_665_857_834_031_151_167_461, 41),
    ("psi_13 (spsp bases 2..41, SW15)", 3_317_044_064_679_887_385_961_981, 43),
]

PRIME_POWERS: list[tuple[str, int]] = [
    ("3^2", 9),
    ("5^2", 25),
    ("11^2", 121),
    ("1093^2 (Wieferich spsp(2))", 1093 * 1093),
    ("3511^2 (Wieferich spsp(2))", 3511 * 3511),
    ("(2^31 - 1)^2", ((1 << 31) - 1) ** 2),
    ("(2^61 - 1)^2", ((1 << 61) - 1) ** 2),
]

KNOWN_PRIMES: list[tuple[str, int]] = [
    ("2", 2),
    ("3", 3),
    ("5", 5),
    ("7", 7),
    ("2999", 2999),
    ("3001", 3001),
    ("M_31 = 2^31 - 1", (1 << 31) - 1),
    ("M_61 = 2^61 - 1", (1 << 61) - 1),
    ("M_89 = 2^89 - 1", (1 << 89) - 1),
    ("M_107 = 2^107 - 1", (1 << 107) - 1),
    ("M_127 = 2^127 - 1", (1 << 127) - 1),
    ("2^64 - 59", (1 << 64) - 59),
    ("2^256 - 189", (1 << 256) - 189),
]


def run_tests() -> None:
    print("=== 1. Exhaustive verification against sieve for 0 <= n <= 100,000 ===")
    n_max = 100_000
    sieve_primes = set(primes_up_to(n_max))
    small_cache = primes_up_to(exact_floor_c_ln_sq(n_max, 2) + 10)
    t0 = time.perf_counter()
    for mode in ("bach_int", "bach_prime", "lls_prime"):
        for n in range(0, n_max + 1):
            got, _, _ = is_prime_miller_grh(n, mode=mode, primes_cache=small_cache)
            exp = n in sieve_primes
            assert got == exp, f"Mismatch at n={n}, mode={mode}: got={got}, exp={exp}"
    print(f"PASS: all 3 modes match sieve on 0..{n_max} ({time.perf_counter() - t0:.2f}s)\n")

    print("=== 2. Known primes (all 3 modes) ===")
    cache_256 = primes_up_to(exact_floor_c_ln_sq((1 << 256) - 189, 2))
    print(f"{'Prime':<22} {'bits':>4} {'bach_int':>10} {'bach_prime':>10} {'lls_prime':>10}")
    for label, p in KNOWN_PRIMES:
        counts = []
        for mode in ("bach_int", "bach_prime", "lls_prime"):
            ok, wit, cnt = is_prime_miller_grh(p, mode=mode, primes_cache=cache_256)
            assert ok and wit is None, f"False composite on {label} ({mode}), wit={wit}"
            counts.append(cnt)
        print(f"{label:<22} {p.bit_length():>4} {counts[0]:>10} {counts[1]:>10} {counts[2]:>10}")
    print()

    print("=== 3. Carmichael numbers (Fermat liars for every coprime base) ===")
    print(f"{'Carmichael':<34} {'bits':>4} {'witness(lls)':>12} {'bases(lls)':>10} {'fermat(2)':>10}")
    for label, c in CARMICHAEL_NUMBERS:
        # Confirm it fools Fermat's test for all coprime bases in {2, 3, 5, 7, 11, 13}
        fermat_all = all(pow(b, c - 1, c) == 1 for b in (2, 3, 5, 7, 11, 13) if math.gcd(b, c) == 1)
        assert fermat_all, f"{label} did not pass Fermat test!"
        for mode in ("bach_int", "bach_prime", "lls_prime"):
            ok, wit, cnt = is_prime_miller_grh(c, mode=mode, primes_cache=cache_256)
            assert not ok and wit is not None, f"Missed Carmichael {label} in {mode}!"
            if mode == "lls_prime":
                lls_wit, lls_cnt = wit, cnt
        print(f"{label:<34} {c.bit_length():>4} {lls_wit:>12} {lls_cnt:>10} {str(fermat_all):>10}")
    print()

    print("=== 4. Record strong pseudoprimes psi_1 .. psi_13 ===")
    print(
        f"{'Record spsp':<32} {'bits':>4} {'wit(lls)':>8} {'bases(lls)':>10} "
        f"{'limit(lls)':>10} {'limit(bach)':>11}"
    )
    for label, n, exp_wit in STRONG_PSEUDOPRIMES:
        for mode in ("bach_int", "bach_prime", "lls_prime"):
            ok, wit, cnt = is_prime_miller_grh(n, mode=mode, primes_cache=cache_256)
            assert not ok, f"Missed strong pseudoprime {label} ({n}) in {mode}!"
            if mode == "lls_prime":
                assert wit == exp_wit, f"{label}: expected witness {exp_wit}, got {wit}"
                lls_wit, lls_cnt = wit, cnt
        print(
            f"{label:<32} {n.bit_length():>4} {lls_wit:>8} {lls_cnt:>10} "
            f"{base_limit(n, 'lls_prime'):>10} {base_limit(n, 'bach_prime'):>11}"
        )
    print()

    print("=== 5. Prime powers (including Wieferich prime squares) ===")
    print(f"{'Prime power':<30} {'bits':>4} {'spsp(2)':>8} {'wit(lls)':>8} {'bases(lls)':>10}")
    for label, n in PRIME_POWERS:
        d, s = _decompose_n_minus_1(n)
        spsp2 = is_strong_probable_prime(n, d, s, 2)
        for mode in ("bach_int", "bach_prime", "lls_prime"):
            ok, wit, cnt = is_prime_miller_grh(n, mode=mode, primes_cache=cache_256)
            assert not ok, f"Missed prime power {label} in {mode}!"
            if mode == "lls_prime":
                lls_wit, lls_cnt = wit, cnt
        print(f"{label:<30} {n.bit_length():>4} {str(spsp2):>8} {lls_wit:>8} {lls_cnt:>10}")
    print()

    print("=== 6. Large composites (1024-bit and 4096-bit semiprimes) ===")
    p512 = (1 << 512) - 569
    q512 = (1 << 512) - 965
    p2048 = (1 << 2048) - 1942289
    q2048 = (1 << 2048) - 1942577
    # Ensure factors are odd composite-free primes? Even if composite, product is composite!
    for label, comp in [
        ("1024-bit semiprime", p512 * q512),
        ("4096-bit composite", p2048 * q2048),
    ]:
        t1 = time.perf_counter()
        ok, wit, cnt = is_prime_miller_grh(comp, mode="lls_prime", primes_cache=cache_256)
        dt = (time.perf_counter() - t1) * 1e3
        assert not ok
        print(f"{label:<22} bits={comp.bit_length()} witness={wit} bases={cnt} time={dt:.2f} ms")
    print()


def _stratified_sample_time(
    n: int,
    bases_list: list[int] | range,
    sample_size: int,
) -> tuple[float, float, float, float]:
    """Measure mean per-base time across evenly spaced bases in bases_list.

    Returns (mean_sec, small_sec, mid_sec, large_sec) to expose any base-size dependence.
    """
    d, s = _decompose_n_minus_1(n)
    total = len(bases_list)
    idxs = [int(i * (total - 1) / (sample_size - 1)) for i in range(sample_size)]
    sampled = [bases_list[i] for i in idxs]

    t0 = time.perf_counter()
    for a in sampled:
        assert is_strong_probable_prime(n, d, s, a)
    mean_sec = (time.perf_counter() - t0) / sample_size

    # Also measure 3 buckets (first k, middle k, last k) to check base-size effect
    k = min(15, sample_size // 3)
    mid_start = sample_size // 2 - k // 2
    buckets = [sampled[:k], sampled[mid_start : mid_start + k], sampled[-k:]]
    b_times = []
    for b in buckets:
        tb0 = time.perf_counter()
        for a in b:
            is_strong_probable_prime(n, d, s, a)
        b_times.append((time.perf_counter() - tb0) / len(b))
    return mean_sec, b_times[0], b_times[1], b_times[2]


def run_benchmarks() -> None:
    print("=== Benchmarks on known primes at 64, 256, 1024, and 4096 bits ===")
    print("Single-threaded Python 3 stdlib (1 CPU core).\n")

    # Pre-measure sieve time for each bound separately so sieve and modexp are distinct.
    sieve_times: dict[int, tuple[float, list[int]]] = {}
    for bits, label, n in BENCHMARK_PRIMES:
        for coeff in (1, 2):
            lim = min(n - 2, exact_floor_c_ln_sq(n, coeff))
            if lim not in sieve_times:
                ts0 = time.perf_counter()
                ps = primes_up_to(lim)
                ts1 = time.perf_counter() - ts0
                sieve_times[lim] = (ts1, ps)

    header = (
        f"{'Bits':>4} {'Prime':<15} {'Mode':<11} {'Upper B':>10} {'Bases':>10} "
        f"{'Sieve(s)':>9} {'PerBase(ms)':>11} {'ModExp(s)':>11} {'Status':<13}"
    )
    print(header)
    print("-" * len(header))

    # Full run policy:
    # - 64b & 256b: full measured run for ALL 3 modes
    # - 1024b: full measured run for lls_prime (+ sample calibration check);
    #          stratified sample extrapolation for bach_prime and bach_int
    # - 4096b: stratified sample (120 bases) + extrapolation for ALL 3 modes
    for bits, label, n in BENCHMARK_PRIMES:
        for mode in ("bach_int", "bach_prime", "lls_prime"):
            lim = base_limit(n, mode)
            if mode == "bach_int":
                sieve_s = 0.0
                base_count = lim - 1
                bases_seq: list[int] | range = range(2, lim + 1)
            else:
                sieve_s, ps = sieve_times[lim]
                base_count = len(ps)
                bases_seq = ps

            do_full = (bits in (64, 256)) or (bits == 1024 and mode == "lls_prime")

            if do_full:
                cal_note = ""
                if bits == 1024 and mode == "lls_prime":
                    est_mean, _, _, _ = _stratified_sample_time(n, bases_seq, 400)
                    est_total = est_mean * base_count
                    cal_note = f"     └─ calibration: 400-base sample predicted {est_total:.2f}s"

                reps = 20 if bits == 64 else 1
                t0 = time.perf_counter()
                for _ in range(reps):
                    ok, wit, cnt = is_prime_miller_grh(
                        n, mode=mode, primes_cache=(bases_seq if mode != "bach_int" else None)
                    )
                    assert ok and wit is None and cnt == base_count
                modexp_s = (time.perf_counter() - t0) / reps
                per_base_ms = (modexp_s / base_count) * 1e3
                status = "MEASURED"
            else:
                sample_n = 400 if bits == 1024 else 120
                mean_s, small_s, mid_s, large_s = _stratified_sample_time(n, bases_seq, sample_n)
                modexp_s = mean_s * base_count
                per_base_ms = mean_s * 1e3
                status = f"EXTRAP({sample_n})"
                cal_note = ""

            print(
                f"{bits:>4} {label:<15} {mode:<11} {lim:>10,} {base_count:>10,} "
                f"{sieve_s:>9.3f} {per_base_ms:>11.4f} {modexp_s:>11.3f} {status:<13}"
            )
            if cal_note:
                err_pct = 100.0 * (est_total - modexp_s) / modexp_s
                print(f"{cal_note} vs actual {modexp_s:.2f}s ({err_pct:+.2f}%)")
            elif not do_full:
                print(
                    f"     └─ base-size check (ms/base): "
                    f"small={small_s*1e3:.3f}, mid={mid_s*1e3:.3f}, large={large_s*1e3:.3f}; "
                    f"extrap total={modexp_s/3600:.2f} h ({modexp_s/86400:.2f} d)"
                )

    print("\n=== Baseline comparison: 40-round Miller-Rabin (first 40 primes, error <= 4^-40 < 2^-80) ===")
    first40 = primes_up_to(200)[:40]
    print(f"{'Bits':>4} {'Prime':<15} {'Bases':>6} {'Time(ms)':>10} {'Status':<10}")
    for bits, label, n in BENCHMARK_PRIMES:
        d, s = _decompose_n_minus_1(n)
        reps = 50 if bits <= 256 else (5 if bits == 1024 else 1)
        t0 = time.perf_counter()
        for _ in range(reps):
            for a in first40:
                assert is_strong_probable_prime(n, d, s, a)
        dt_ms = ((time.perf_counter() - t0) / reps) * 1e3
        print(f"{bits:>4} {label:<15} {len(first40):>6} {dt_ms:>10.2f} {'MEASURED':<10}")


def main() -> None:
    parser = argparse.ArgumentParser(description="GRH-conditional deterministic Miller primality test")
    parser.add_argument("--test", action="store_true", help="Run correctness test suite")
    parser.add_argument("--bench", action="store_true", help="Run 64/256/1024/4096-bit benchmarks")
    parser.add_argument("--check", type=int, help="Check primality of a specific integer")
    parser.add_argument(
        "--mode",
        choices=("bach_int", "bach_prime", "lls_prime"),
        default="lls_prime",
        help="Bound mode for --check (default: lls_prime)",
    )
    args = parser.parse_args()

    if args.check is not None:
        t0 = time.perf_counter()
        ok, wit, cnt = is_prime_miller_grh(args.check, mode=args.mode)
        dt = time.perf_counter() - t0
        print(f"n={args.check} ({args.check.bit_length()} bits) mode={args.mode} "
              f"prime={ok} witness={wit} bases={cnt} time={dt:.6f}s")
        return

    if not args.test and not args.bench:
        args.test = True
        args.bench = True

    if args.test:
        run_tests()
    if args.bench:
        run_benchmarks()


if __name__ == "__main__":
    main()
