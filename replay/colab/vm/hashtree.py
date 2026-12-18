"""hashtree.py DIR OUT : sha256 of every regular file under DIR, as `<hash>  ./<path>` lines sorted by path.

Prints the counts by extension, the total size and the sha256 of the list itself.  Links are not followed.
"""
import concurrent.futures, hashlib, os, sys


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def main():
    root, out = sys.argv[1], sys.argv[2]
    paths, size, exts = [], 0, {}
    for d, _, files in os.walk(root):
        for name in files:
            p = os.path.join(d, name)
            if os.path.islink(p) or not os.path.isfile(p):
                continue
            paths.append(p)
            size += os.path.getsize(p)
            ext = name[name.index("."):] if "." in name else ""
            exts[ext] = exts.get(ext, 0) + 1
    paths.sort()
    with concurrent.futures.ProcessPoolExecutor(os.cpu_count()) as pool:
        hashes = list(pool.map(digest, paths, chunksize=64))
    with open(out, "w") as f:
        for p, h in zip(paths, hashes):
            f.write(f"{h}  ./{os.path.relpath(p, root)}\n")
    print(f"{len(paths)} files, {size} bytes; by extension: {dict(sorted(exts.items()))}")
    print(f"sha256 of the list: {digest(out)}")


if __name__ == "__main__":
    main()
