# Sourced by the fetch scripts.  Everything here runs as nobody, with the network.
set -u
cache_get() {   # cache_get TRIES, in a checkout
  local i
  for i in $(seq 1 "$1"); do lake exe cache get && return 0; echo "cache get failed ($i of $1)"; sleep 15; done
  return 1
}
clone() {       # clone URL DIR COMMIT
  [ -d "$2/.git" ] || git clone -q "$1" "$2" || return 1
  git -C "$2" -c advice.detachedHead=false checkout -q "$3" && [ "$(git -C "$2" rev-parse HEAD)" = "$3" ] && echo "$2 at $3"
}
DETPRIM=06b967aa93bd631fcca4d02b411e4459b2375a16
