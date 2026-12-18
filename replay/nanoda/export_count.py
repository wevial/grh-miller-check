"""Count the constants in lean4export files (format 3.1.0) by kind, and list their axioms.

usage: python3 -I export_count.py EXPORT_FILE...

An "inductive" record holds a whole block.  Its types, their constructors and their recursors are counted
one by one here, because each is a constant of its own to a checker.
"""
import collections, json, re, sys

for path in sys.argv[1:]:
    names, count, axioms = {0: ""}, collections.Counter(), []
    with open(path, "rb") as f:
        for line in f:
            key = re.match(rb'\{"([A-Za-z]+)"', line).group(1).decode()
            if b'"in":' in line[:14] or b'"in":' in line[-14:]:
                d = json.loads(line)
                if "str" in d or "num" in d:          # a name: its prefix and one more component
                    part = d["str"] if "str" in d else d["num"]
                    leaf = part["str"] if "str" in d else str(part["i"])
                    names[d["in"]] = (names[part["pre"]] + "." if names[part["pre"]] else "") + leaf
            elif key in ("thm", "def", "opaque", "quot"):
                count[key] += 1
            elif key == "axiom":
                count[key] += 1
                axioms.append(names[json.loads(line)[key]["name"]])
            elif key == "inductive":
                d = json.loads(line)[key]
                count["inductive block"] += 1
                count["inductive type"] += len(d["types"])
                count["constructor"] += len(d["ctors"])
                count["recursor"] += len(d["recs"])
    kinds = ("thm", "def", "opaque", "axiom", "quot", "inductive type", "constructor", "recursor")
    print(f"{path.rsplit('/', 1)[-1]}: {sum(count[k] for k in kinds)} constants: "
          + ", ".join(f"{k} {count[k]}" for k in kinds)
          + f" ({count['inductive block']} inductive blocks); axioms: {', '.join(sorted(axioms))}")
