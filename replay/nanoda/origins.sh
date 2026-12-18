set -u
X=/work/home/x
cd /work/repo/lean; LP=$(lake env printenv LEAN_PATH); cd "$X"
LEAN_PATH="$LP:$X" /usr/bin/time -f 'wall %E' lean Origins.lean 2>&1
echo "exit $?"
