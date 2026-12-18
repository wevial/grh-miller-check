"""cmp_manifest.py THEIRS OURS : compare two `<hash>  ./<path>` lists on the paths that end in .olean.

THEIRS is A. V. Sutherland's published list for his own build of the November proof.  OURS is the
community repository's cache as restored here.  The community's notes say its files were normalized
(package metadata), and Sutherland's say most hashes depend on the build directory, so few matches,
or none, would not show that the two builds differ in content; many matches would show they agree.
"""
import sys


def load(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            h, _, p = line.rstrip("\n").partition("  ")
            if p.endswith(".olean"):
                out[p] = h
    return out


theirs, ours = load(sys.argv[1]), load(sys.argv[2])
both = sorted(theirs.keys() & ours.keys())
same = [p for p in both if theirs[p] == ours[p]]
print(f"their list: {len(theirs)} .olean files; restored here: {len(ours)}")
print(f"paths in both: {len(both)}; only in theirs: {len(theirs.keys() - ours.keys())}; only here: {len(ours.keys() - theirs.keys())}")
print(f"same bytes: {len(same)}; different bytes: {len(both) - len(same)}")
tops = {}
for p in both:
    top = p.split("/")[1]
    a = tops.setdefault(top, [0, 0])
    a[theirs[p] == ours[p]] += 1
for top, (diff, eq) in sorted(tops.items()):
    print(f"  {top}: {eq} same, {diff} different")
for label, items in (("same", same), ("different", [p for p in both if theirs[p] != ours[p]]),
                     ("only in theirs", sorted(theirs.keys() - ours.keys())), ("only here", sorted(ours.keys() - theirs.keys()))):
    print(f"first of '{label}': {items[:5]}")
for p in ("./Main.olean", "./Statements.olean"):
    print(p, "theirs", theirs.get(p), "here", ours.get(p))
