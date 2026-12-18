"""Compare what Lean printed for Check.lean (check.out) with this folder's Python.

    python3 research/grh-primality/replay/compare_lean.py

check.out is the saved output of `replay.sh audit /work/home/Check.lean`, run on 16 December 2026
against a build of MaxFeldman1/Deterministic-Primality-GRH at commit 06b967a. This script needs no
Lean. It checks four things and exits 1 if any fails:

  1. the axiom lines: every restated theorem rests on Lean's three standard axioms, and the control,
     a theorem the project itself builds on its four `sorry`, is reported with `sorryAx`;
  2. the two lists of disagreements with Mathlib's `Nat.Prime` are empty;
  3. the limits Lean computed are ceil(c * 0.480454 * bits^2), recomputed here exactly;
  4. the Lean program's verdicts equal miller_grh.is_prime on the same numbers.

It also checks that the Lean limit is never below this folder's, and prints how the two loops compare.
"""
import ast
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import miller_grh  # noqa: E402

STANDARD = "[propext, Classical.choice, Quot.sound]"
MUST_BE_STANDARD = [
    "replay_bound", "replay_bound_ge", "replay_bases", "replay_sprp",
    "replay_miller_one", "replay_miller_70", "replay_miller_65",
    "DetPrimality.millerDetBest_correct_of_GRH",
    "DetPrimality.charBound_table_of_GRH", "DetPrimality.charBound_record_tight_of_GRH",
    "DetPrimality.subgroupBound_table_of_GRH", "DetPrimality.subgroupBound_eventually_of_GRH",
]
CONTROL = "DetPrimality.Bach.grh_implies_bach"
LOG2SQ = Fraction(480454, 1000000)

failures = []


def check(ok, what):
    print(("  ok    " if ok else "  FAIL  ") + what)
    if not ok:
        failures.append(what)


lines = (HERE / "check.out").read_text().splitlines()

print("1. axioms")
axioms = {}
for line in lines:
    if "depends on axioms:" in line:
        name, rest = line.split(" depends on axioms: ")
        axioms[name.strip("'")] = rest.strip()
for name in MUST_BE_STANDARD:
    check(axioms.get(name) == STANDARD, f"{name}: {axioms.get(name)}")
check("sorryAx" in axioms.get(CONTROL, ""), f"control {CONTROL}: {axioms.get(CONTROL)}")

# The #eval output is everything after the last axiom line; a value may run over several lines.
last = max(i for i, line in enumerate(lines) if "depends on axioms:" in line)
values, current = [], ""
for line in lines[last + 1:]:
    if line.startswith(" "):
        current += " " + line.strip()
    else:
        if current:
            values.append(current)
        current = line.strip()
if current:
    values.append(current)
values = [ast.literal_eval(v.replace("Bool.true", "True").replace("Bool.false", "False")) for v in values]
check(len(values) == 6, f"six #eval results found ({len(values)})")
wrong_one, wrong_70, table, bases64, composites, primes = values

print("2. against Mathlib's Nat.Prime")
check(wrong_one == [], f"millerDet 1 n differs from Nat.Prime for n < 3000 at: {wrong_one}")
check(wrong_70 == [], f"millerDet (7/10) n differs from Nat.Prime for n < 20000 at: {wrong_70}")

print("3. the limit")
for bits, lean_one, lean_70 in table:
    n = 2 ** bits - 1
    exact_one = math.ceil(LOG2SQ * bits * bits)
    exact_70 = math.ceil(Fraction(7, 10) * LOG2SQ * bits * bits)
    check(n.bit_length() == bits and lean_one == exact_one and lean_70 == exact_70,
          f"{bits} bits: Lean {lean_one} and {lean_70}, exact {exact_one} and {exact_70}")
check(bases64 == math.ceil(LOG2SQ * 64 * 64) - 2, f"bases for a 64-bit input: {bases64}")

print("4. verdicts")
for n, one, best in composites + primes:
    mine = miller_grh.is_prime(n, "lls")
    check(one == best == mine == miller_grh.is_prime(n, "bach"),
          f"{n}: Lean {one} and {best}, miller_grh {mine}")
check(not any(v for _, v, _ in composites) and all(v for _, v, _ in primes),
      "the first list is all composite and the second all prime")

print("5. the Lean limit is never below this folder's")
rows = []
for bits, lean_one, _ in table:
    mine = miller_grh.base_limit(2 ** bits - 1, "lls")
    primes_tried = len(miller_grh.primes_upto(mine))
    check(lean_one >= mine, f"{bits} bits: Lean {lean_one}, this folder {mine}")
    rows.append(f"  {bits:4d}   {lean_one:10,d}   {lean_one - 2:13,d}   {mine:14,d}   {primes_tried:11,d}"
                f"   {(lean_one - 2) / primes_tried:5.1f}")

print("The Lean program's loop against the `lls` rule of this folder, at n = 2^bits - 1:")
print("  bits   Lean limit   integer bases   (ln n)^2 floor   prime bases   ratio")
print("\n".join(rows))

print("FAILED: " + "; ".join(failures) if failures else "all agree")
sys.exit(1 if failures else 0)
