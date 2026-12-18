"""nonet.py — a seccomp filter that takes the network away from a process and everything it starts.

`unshare --net` is refused on Colab's machines (tested 2026-12-17, research/colab/2026-12-17-1550-broker-selftest), and the
job runs as nobody, so no firewall rule can be set for it either. seccomp needs no privilege once no_new_privs is set,
is inherited across fork and exec, and cannot be removed. The filter lets socket() through for AF_UNIX only (pipes and
multiprocessing keep working) and makes every other family fail with EACCES; io_uring, which can open sockets without
socket(), fails with EPERM; any other syscall ABI than x86-64 kills the process. Used as subprocess's preexec_fn.
"""
import ctypes, struct

_LD, _JEQ, _JGE, _RET = 0x20, 0x15, 0x35, 0x06
_ARCH_X86_64, _X32_BIT = 0xC000003E, 0x40000000
_SYS_SOCKET, _SYS_IO_URING_SETUP, _AF_UNIX = 41, 425, 1
_ALLOW, _KILL = 0x7FFF0000, 0x80000000
_EACCES, _EPERM = 0x00050000 | 13, 0x00050000 | 1
# (code, jt, jf, k); jumps count instructions after the next one.
_PROG = [
    (_LD, 0, 0, 4),                        # 0 arch
    (_JEQ, 0, 9, _ARCH_X86_64),            # 1 not x86-64 -> 11 kill
    (_LD, 0, 0, 0),                        # 2 syscall number
    (_JGE, 7, 0, _X32_BIT),                # 3 x32 ABI -> 11 kill
    (_JEQ, 5, 0, _SYS_IO_URING_SETUP),     # 4 -> 10 EPERM
    (_JEQ, 0, 2, _SYS_SOCKET),             # 5 not socket() -> 8 allow
    (_LD, 0, 0, 16),                       # 6 low 32 bits of the first argument: the address family
    (_JEQ, 0, 1, _AF_UNIX),                # 7 AF_UNIX -> 8 allow, else -> 9 EACCES
    (_RET, 0, 0, _ALLOW),                  # 8
    (_RET, 0, 0, _EACCES),                 # 9
    (_RET, 0, 0, _EPERM),                  # 10
    (_RET, 0, 0, _KILL),                   # 11
]


class _Prog(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.c_void_p)]


def apply():
    raw = b"".join(struct.pack("=HBBI", *ins) for ins in _PROG)
    buf = ctypes.create_string_buffer(raw, len(raw))
    prog = _Prog(len(_PROG), ctypes.cast(buf, ctypes.c_void_p))
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0):                               # PR_SET_NO_NEW_PRIVS
        raise OSError(ctypes.get_errno(), "no_new_privs")
    if libc.prctl(22, 2, ctypes.byref(prog), 0, 0):              # PR_SET_SECCOMP, SECCOMP_MODE_FILTER
        raise OSError(ctypes.get_errno(), "seccomp")
