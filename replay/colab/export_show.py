#!/usr/bin/env python3
"""Print the type of named constants from a lean4export file (format 3.x), with every binder's name
and annotation, so that two exports that differ "only in bound-variable names" can be read side by side.
Reads the export as data; runs nothing from it.

    export_show.py EXPORT NAME [NAME...]

Terms are kept as their raw lines (about 100 bytes each), so an export of 15 million terms takes a
few GB.  A term is printed as an S-expression, at most 4,000 characters of it.
"""
import json
import sys


def main(src, wanted):
    names = {0: ""}
    levels = {}
    terms = {}
    found = {}
    with open(src, "rb") as f:
        for line in f:
            r = json.loads(line)
            if "ie" in r:                      # the keys of a record are in alphabetical order, so "ie" is not always first
                terms[r["ie"]] = line
            elif "in" in r:
                if "str" in r:
                    p = r["str"]; pre, c = names[p["pre"]], p["str"]
                else:
                    p = r["num"]; pre, c = names[p["pre"]], str(p["i"])
                names[r["in"]] = pre + "." + c if pre else c
            elif "il" in r:
                levels[r["il"]] = r
            elif "inductive" in r:
                b = r["inductive"]
                for kind in ("types", "ctors", "recs"):
                    for d in b[kind]:
                        if names[d["name"]] in wanted:
                            found[names[d["name"]]] = (kind, d)
            elif "meta" not in r:
                for kind, d in r.items():
                    if isinstance(d, dict) and "name" in d and names[d["name"]] in wanted:
                        found[names[d["name"]]] = (kind, d)

    def lvl(i):
        if i == 0:
            return "0"
        r = levels[i]
        if "succ" in r:
            return "(succ %s)" % lvl(r["succ"])
        if "max" in r:
            return "(max %s %s)" % tuple(lvl(x) for x in r["max"])
        if "imax" in r:
            return "(imax %s %s)" % tuple(lvl(x) for x in r["imax"])
        return names[r["param"]]

    def show(i, depth=0):
        r = json.loads(terms[i])
        if depth > 60:
            return "…"
        if "app" in r:
            return "(%s %s)" % (show(r["app"]["fn"], depth + 1), show(r["app"]["arg"], depth + 1))
        if "const" in r:
            us = r["const"]["us"]
            return names[r["const"]["name"]] + (".{%s}" % ",".join(lvl(u) for u in us) if us else "")
        if "bvar" in r:
            return "#%d" % r["bvar"]
        if "lam" in r or "forallE" in r:
            k = "lam" if "lam" in r else "forallE"
            b = r[k]
            return "(%s [%s:%s] %s %s)" % ("λ" if k == "lam" else "Π", names[b["name"]], b["binderInfo"],
                                           show(b["type"], depth + 1), show(b["body"], depth + 1))
        if "letE" in r:
            b = r["letE"]
            return "(let [%s] %s %s %s)" % (names[b["name"]], show(b["type"], depth + 1), show(b["value"], depth + 1),
                                            show(b["body"], depth + 1))
        if "sort" in r:
            return "Sort(%s)" % lvl(r["sort"])
        if "proj" in r:
            return "(proj %s %d %s)" % (names[r["proj"]["typeName"]], r["proj"]["idx"], show(r["proj"]["struct"], depth + 1))
        if "mdata" in r:
            return "(mdata %s %s)" % (json.dumps(r["mdata"]["data"], sort_keys=True), show(r["mdata"]["expr"], depth + 1))
        return json.dumps({k: v for k, v in r.items() if k != "ie"}, ensure_ascii=False)

    for n in wanted:
        if n not in found:
            print(f"{n}: not in this export")
            continue
        kind, d = found[n]
        print(f"{kind} {n} : {show(d['type'])[:4000]}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.setrecursionlimit(100000)
    main(sys.argv[1], set(sys.argv[2:]))
