#!/usr/bin/env python3
"""Fingerprints of the constants in a lean4export file (format 3.x), so that two exports can be compared
constant by constant when their bytes differ.  Reads the export as data; runs nothing from it.

    export_fingerprint.py table EXPORT OUT.tsv     one line for each constant, in the file's order
    export_fingerprint.py diff A.tsv B.tsv [N]     what differs between two tables (N names a list, 40)

A line of the table:  kind, name, universe parameters, type, type*, value, value*, rest.
`type` and `value` are hashes of the whole term, with constants by name, so they do not depend on the
numbering in the file.  The starred ones leave out bound-variable names and binder annotations (the
things Lean's own `==` on terms ignores).  `rest` is a hash of the other fields of the record.
For a recursor `value` covers its rules.  `-` where a kind has no value.
"""
import hashlib
import json
import sys

N = 16          # bytes of a hash kept in memory
SHOW = 20       # hex digits written to the table


def h(b):
    return hashlib.blake2b(b, digest_size=N).digest()


class Table:
    """Hashes by index in one growing bytearray: an export has millions of terms."""

    def __init__(self):
        self.b = bytearray()

    def put(self, i, v):
        need = (i + 1) * N - len(self.b)
        if need > 0:
            self.b.extend(bytes(max(need, 1 << 20)))
        self.b[i * N:(i + 1) * N] = v

    def get(self, i):
        return bytes(self.b[i * N:(i + 1) * N])


def comp(s):
    return "«%s»" % s if (not s or s.isdigit() or "." in s) else s


def table(src, dst):
    names = {0: ""}
    levels = {0: h(b"Z")}
    strict, loose = Table(), Table()
    count = {}
    n_expr = 0

    def lv(i):
        return levels[i]

    def nm(i):
        return names[i]

    def nml(lst):
        return ",".join(names[i] for i in lst)

    def hx(b):
        return b.hex()[:SHOW]

    def rest(d, skip):
        keep = {}
        for k, v in d.items():
            if k in skip:
                continue
            if k in ("all", "ctors"):
                v = [names[i] for i in v]
            elif k == "induct":
                v = names[v]
            keep[k] = v
        return hx(h(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()))

    with open(src, "rb") as f, open(dst, "w", encoding="utf-8") as out:
        def row(kind, d, vs, va, skip):
            count[kind] = count.get(kind, 0) + 1
            t = d["type"]
            out.write("\t".join((kind, nm(d["name"]), nml(d["levelParams"]), hx(strict.get(t)), hx(loose.get(t)),
                                 vs, va, rest(d, skip))) + "\n")

        base = ("name", "levelParams", "type", "value", "rules")
        for line in f:
            r = json.loads(line)
            if "ie" in r:
                i = r["ie"]
                n_expr += 1
                if "app" in r:
                    a = r["app"]
                    s = h(b"a" + strict.get(a["fn"]) + strict.get(a["arg"]))
                    l = h(b"a" + loose.get(a["fn"]) + loose.get(a["arg"]))
                elif "const" in r:
                    c = r["const"]
                    s = l = h(b"c" + b"".join(lv(u) for u in c["us"]) + nm(c["name"]).encode())
                elif "bvar" in r:
                    s = l = h(b"v%d" % r["bvar"])
                elif "lam" in r or "forallE" in r:
                    tag = b"L" if "lam" in r else b"P"
                    b = r["lam"] if "lam" in r else r["forallE"]
                    s = h(tag + strict.get(b["type"]) + strict.get(b["body"]) + json.dumps(b["binderInfo"]).encode()
                          + b"\0" + nm(b["name"]).encode())
                    l = h(tag + loose.get(b["type"]) + loose.get(b["body"]))
                elif "letE" in r:
                    b = r["letE"]
                    s = h(b"l" + strict.get(b["type"]) + strict.get(b["value"]) + strict.get(b["body"])
                          + json.dumps(b.get("nondep")).encode() + b"\0" + nm(b["name"]).encode())
                    l = h(b"l" + loose.get(b["type"]) + loose.get(b["value"]) + loose.get(b["body"]))
                elif "sort" in r:
                    s = l = h(b"s" + lv(r["sort"]))
                elif "proj" in r:
                    p = r["proj"]
                    s = h(b"p" + strict.get(p["struct"]) + b"%d\0" % p["idx"] + nm(p["typeName"]).encode())
                    l = h(b"p" + loose.get(p["struct"]) + b"%d\0" % p["idx"] + nm(p["typeName"]).encode())
                elif "natVal" in r:
                    s = l = h(b"n" + str(r["natVal"]).encode())
                elif "strVal" in r:
                    s = l = h(b"t" + r["strVal"].encode("utf-8", "surrogatepass"))
                elif "mdata" in r:
                    m = r["mdata"]
                    s = h(b"m" + strict.get(m["expr"]) + json.dumps(m["data"], sort_keys=True).encode())
                    l = loose.get(m["expr"])
                else:
                    raise SystemExit("a term of a kind this script does not know: " + line[:200].decode("utf-8", "replace"))
                strict.put(i, s)
                loose.put(i, l)
            elif "in" in r:
                if "str" in r:
                    p = r["str"]
                    pre, c = names[p["pre"]], comp(p["str"])
                else:
                    p = r["num"]
                    pre, c = names[p["pre"]], str(p["i"])
                names[r["in"]] = pre + "." + c if pre else c
            elif "il" in r:
                if "succ" in r:
                    v = h(b"S" + lv(r["succ"]))
                elif "max" in r:
                    v = h(b"M" + lv(r["max"][0]) + lv(r["max"][1]))
                elif "imax" in r:
                    v = h(b"I" + lv(r["imax"][0]) + lv(r["imax"][1]))
                elif "param" in r:
                    v = h(b"U" + nm(r["param"]).encode())
                else:
                    raise SystemExit("a universe level of a kind this script does not know: " + line[:200].decode("utf-8", "replace"))
                levels[r["il"]] = v
            elif "meta" in r:
                print("meta:", json.dumps(r["meta"], sort_keys=True))
            elif "inductive" in r:
                b = r["inductive"]
                for d in b["types"]:
                    row("induct", d, "-", "-", base)
                for d in b["ctors"]:
                    row("ctor", d, "-", "-", base)
                for d in b["recs"]:
                    vs = h(b"".join(nm(x["ctor"]).encode() + b"\0%d\0" % x["nfields"] + strict.get(x["rhs"]) for x in d["rules"]))
                    va = h(b"".join(nm(x["ctor"]).encode() + b"\0%d\0" % x["nfields"] + loose.get(x["rhs"]) for x in d["rules"]))
                    row("rec", d, hx(vs), hx(va), base)
            else:
                kinds = [k for k in ("def", "thm", "opaque", "axiom", "quot") if k in r]
                if len(kinds) != 1:
                    raise SystemExit("a line of a kind this script does not know: " + line[:200].decode("utf-8", "replace"))
                d = r[kinds[0]]
                if "value" in d:
                    row(kinds[0], d, hx(strict.get(d["value"])), hx(loose.get(d["value"])), base)
                else:
                    row(kinds[0], d, "-", "-", base)
    total = sum(count.values())
    print(f"names {len(names) - 1}, universe levels {len(levels) - 1}, terms {n_expr}, constants {total}")
    print("by kind:", ", ".join(f"{k} {v}" for k, v in sorted(count.items())))
    summary(dst)


def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) != 8:
                raise SystemExit(f"{path}: a line without 8 fields")
            rows.append(p)
    return rows


def summary(path):
    rows = load(path)
    order = hashlib.sha256("\n".join(r[1] for r in rows).encode()).hexdigest()[:24]
    by = sorted(rows, key=lambda r: (r[1], r[0]))
    exact = hashlib.sha256("\n".join("\t".join(r) for r in by).encode()).hexdigest()[:24]
    loose = hashlib.sha256("\n".join("\t".join((r[0], r[1], r[2], r[4], r[6], r[7])) for r in by).encode()).hexdigest()[:24]
    stmt = hashlib.sha256("\n".join("\t".join((r[0], r[1], r[2], r[4])) for r in by).encode()).hexdigest()[:24]
    print(f"constants {len(rows)}; order of the file {order}; all fields, sorted by name {exact}; "
          f"without bound-variable names {loose}; kinds, names, universe parameters and types only {stmt}")


FIELDS = ("kind", "name", "universe parameters", "type", "type up to bound-variable names", "value",
          "value up to bound-variable names", "another field")


def diff(a, b, limit):
    ra, rb = load(a), load(b)
    da, db = {r[1]: r for r in ra}, {r[1]: r for r in rb}
    if len(da) != len(ra) or len(db) != len(rb):
        print("WARNING: a name appears twice in a table")
    only_a = [n for n in da if n not in db]
    only_b = [n for n in db if n not in da]
    both = [n for n in da if n in db]
    print(f"first: {len(ra)} constants; second: {len(rb)}; in both: {len(both)}; only in the first: {len(only_a)}; "
          f"only in the second: {len(only_b)}")
    same_order = [r[1] for r in ra] == [r[1] for r in rb]
    print("the constants come in the same order:", "yes" if same_order else "no")
    if not same_order and not only_a and not only_b:
        first = next(i for i, (x, y) in enumerate(zip(ra, rb)) if x[1] != y[1])
        print(f"  first place the order differs: line {first + 1}: {ra[first][1]} against {rb[first][1]}")
    kinds = {}
    for n in both:
        x, y = da[n], db[n]
        if x == y:
            continue
        d = tuple(FIELDS[i] for i in (0, 2, 3, 4, 5, 6, 7) if x[i] != y[i])
        kinds.setdefault(d, []).append(n)
    differ = sum(len(v) for v in kinds.values())
    print(f"in both and identical in every field: {len(both) - differ}; in both and not identical: {differ}")
    loose = sum(len(v) for d, v in kinds.items() if set(d) - {"type", "value"})
    print(f"  of those, different beyond bound-variable names and binder annotations: {loose}")
    stmt = sum(len(v) for d, v in kinds.items() if set(d) & {"kind", "universe parameters", "type up to bound-variable names"})
    print(f"  of those, with a different kind, universe parameters or type (beyond bound-variable names): {stmt}")
    for d, v in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
        print(f"differ in [{'; '.join(d)}]: {len(v)}")
        for n in v[:limit]:
            print("    " + n)
        if len(v) > limit:
            print(f"    ... and {len(v) - limit} more")
    for label, lst, src in (("only in the first", only_a, da), ("only in the second", only_b, db)):
        if lst:
            print(f"{label}: {len(lst)}")
            for n in lst[:limit]:
                print(f"    {src[n][0]} {n}")
            if len(lst) > limit:
                print(f"    ... and {len(lst) - limit} more")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3])
    elif len(sys.argv) in (4, 5) and sys.argv[1] == "diff":
        diff(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) == 5 else 40)
    else:
        raise SystemExit(__doc__)
