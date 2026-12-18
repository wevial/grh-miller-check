"""The same strong test with the modular exponentiation done by GMP.

Used only for timing: what the test costs with a serious bignum library
instead of CPython's built-in pow. It calls the system's libgmp through
ctypes, so nothing is installed and nothing is compiled. If libgmp is not
there, load() returns None and the callers fall back to pure Python.
"""
import ctypes
import ctypes.util
import weakref


class Mpz(ctypes.Structure):
    _fields_ = [("alloc", ctypes.c_int), ("size", ctypes.c_int), ("d", ctypes.c_void_p)]


def load():
    name = ctypes.util.find_library("gmp")
    if not name:
        return None
    try:
        lib = ctypes.CDLL(name)
    except OSError:
        return None
    P, UL = ctypes.POINTER(Mpz), ctypes.c_ulong
    for fn, args, res in [
        ("__gmpz_init", [P], None),
        ("__gmpz_clear", [P], None),
        ("__gmpz_set_str", [P, ctypes.c_char_p, ctypes.c_int], ctypes.c_int),
        ("__gmpz_set_ui", [P, UL], None),
        ("__gmpz_powm", [P, P, P, P], None),
        ("__gmpz_powm_ui", [P, P, UL, P], None),
        ("__gmpz_cmp", [P, P], ctypes.c_int),
        ("__gmpz_cmp_ui", [P, UL], ctypes.c_int),
        ("__gmpz_probab_prime_p", [P, ctypes.c_int], ctypes.c_int),
    ]:
        f = getattr(lib, fn)
        f.argtypes, f.restype = args, res
    return lib


def version(lib):
    return ctypes.c_char_p.in_dll(lib, "__gmp_version").value.decode()


def _clear(lib, zs):
    for z in zs:
        lib.__gmpz_clear(z)


def make_passes(lib, n, d, s):
    """Returns passes(a) for fixed odd n, with n - 1 = 2^s * d.

    The five GMP integers it works in are freed when the returned function is
    garbage-collected.
    """
    N, D, NM1, A, X = zs = tuple(Mpz() for _ in range(5))
    for z in zs:
        lib.__gmpz_init(z)
    lib.__gmpz_set_str(N, b"%x" % n, 16)
    lib.__gmpz_set_str(D, b"%x" % d, 16)
    lib.__gmpz_set_str(NM1, b"%x" % (n - 1), 16)
    set_ui, powm, powm_ui = lib.__gmpz_set_ui, lib.__gmpz_powm, lib.__gmpz_powm_ui
    cmp_, cmp_ui = lib.__gmpz_cmp, lib.__gmpz_cmp_ui

    def passes(a):
        if a >> 32:  # too big for an unsigned long everywhere; ctypes would truncate it silently
            lib.__gmpz_set_str(A, b"%x" % a, 16)
        else:
            set_ui(A, a)
        powm(X, A, D, N)
        if cmp_ui(X, 1) == 0 or cmp_(X, NM1) == 0:
            return True
        for _ in range(s - 1):
            powm_ui(X, X, 2, N)
            if cmp_(X, NM1) == 0:
                return True
            if cmp_ui(X, 1) == 0:
                return False
        return False

    weakref.finalize(passes, _clear, lib, zs)
    return passes


def probab_prime(lib, n, reps):
    """GMP's own mpz_probab_prime_p: 2 = certainly prime, 1 = probably prime, 0 = composite."""
    N = Mpz()
    lib.__gmpz_init(N)
    try:
        lib.__gmpz_set_str(N, b"%x" % n, 16)
        return lib.__gmpz_probab_prime_p(N, reps)
    finally:
        lib.__gmpz_clear(N)
