# Sourced by the cl_ROLE.sh scripts and by work_export.sh.  con-leche (leanprover/con-leche, "an external
# lean checker with a proof of consistency", by J. Breitner at the Lean FRO) is a third kernel, written in
# Lean with its own term representation.  It reads lean4export's format, and it reads compiled files
# directly.  It is built here from the source cl_setup.py fetched, as nobody, under the filter, with
# Lean v4.36.0; its package has no dependency.
. "$K/lib.sh"
CORE=/opt/lean/lib/lean                     # the compiled core library of Lean v4.33.1, which Mathlib's files import
cl_ready() { for i in $(seq 1 240); do [ -e /opt/cl/ready ] && return 0; sleep 30; done; return 1; }
cl_build() {                                # $1: master or compare
  mkdir -p /work/cl
  [ -d "/work/cl/$1" ] || cp -R "/opt/cl/$1" "/work/cl/$1" || return 1
  ( cd "/work/cl/$1" && step "cl_build_$1" 21600 env PATH=/opt/lean436/bin:/usr/bin:/bin lake build con-leche )
}
CLB=/work/cl/master/.lake/build/bin/con-leche
CLC=/work/cl/compare/.lake/build/bin/con-leche
export CLB CLC
ulimit -c 0                                 # an abort at this size would write a core file of tens of GB
cl_control() {                              # it must accept a true theorem and reject a false one
  mkdir -p "$H/clctl"; cp "$K"/study/CtlGood.lean "$K"/study/CtlBad.lean "$H/clctl/"
  step cl_control 3600 bash "$K/cl_control.sh"
}
