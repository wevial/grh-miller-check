# Sourced by the work scripts.  K is the kit (root's), OUT is where results go (nobody's).
set -u
K=${K:-/content/k}; O=${OUT:-/work/out}; H=/work/home; X=$H/x
E=/opt/l4e/.lake/build/bin; N=$K/nanoda_bin
TH=${NPROC:-8}
mkdir -p "$O" "$X"
step() { python3 -I "$K/rt.py" "$@"; }
note() { echo "[$(date -u +%FT%TZ)] $*"; }
# A nanoda configuration for an export: the three standard axioms only, all threads, no statements printed.
cfg() { printf '{"use_stdin":false,"export_file_path":"%s","permitted_axioms":["propext","Quot.sound","Classical.choice"],"unpermitted_axiom_hard_error":true,"nat_extension":true,"string_extension":true,"num_threads":%s,"pp_declars":[],"pp_to_stdout":true,"print_success_message":true}' "$1" "$TH"; }
DETPRIM=06b967aa93bd631fcca4d02b411e4459b2375a16
