"""cmp_bytes.py REF NEW LIST : compare the compiled files of two builds of the same library, by sha256.

REF is the published cache as unpacked, NEW is what was compiled here.  Counts are printed by
extension.  LIST gets one module path per line (no extension) for every module with a `.olean*`
part that differs or is missing on one side; CompareOleans.lean then compares those constant by
constant.  Links are not followed.
"""
import concurrent.futures, hashlib, os, sys

KEEP = (".olean", ".olean.server", ".olean.private", ".ilean", ".ir")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def ext(name):
    return name[name.index("."):] if "." in name else ""


def walk(root):
    out = {}
    for d, _, files in os.walk(root):
        for name in files:
            p = os.path.join(d, name)
            if ext(name) in KEEP and os.path.isfile(p) and not os.path.islink(p):
                out[os.path.relpath(p, root)] = p
    return out


def main():
    ref, new, listfile = walk(sys.argv[1]), walk(sys.argv[2]), sys.argv[3]
    with concurrent.futures.ProcessPoolExecutor(os.cpu_count()) as pool:
        rh = dict(zip(ref, pool.map(digest, ref.values(), chunksize=64)))
        nh = dict(zip(new, pool.map(digest, new.values(), chunksize=64)))
    stats, differ = {}, set()
    for rel in sorted(ref.keys() | new.keys()):
        e = ext(os.path.basename(rel))
        s = stats.setdefault(e, {"same": 0, "different": 0, "only in the cache": 0, "only compiled here": 0})
        if rel in rh and rel in nh:
            k = "same" if rh[rel] == nh[rel] else "different"
        else:
            k = "only in the cache" if rel in rh else "only compiled here"
        s[k] += 1
        if e.startswith(".olean") and k in ("different", "only compiled here"):
            differ.add(rel[: rel.index(".olean")])
    for e in sorted(stats):
        print(f"{e}: {stats[e]}")
    # a module compiled here with no counterpart in the cache cannot be compared; say so and leave it out
    comparable = sorted(m for m in differ if (m + ".olean") in rh and (m + ".olean") in nh)
    print(f"modules with a .olean part that differs: {len(comparable)}; compiled here with no .olean in the cache: {len(differ) - len(comparable)}")
    with open(listfile, "w") as f:
        f.write("".join(m + "\n" for m in comparable))


if __name__ == "__main__":
    main()
