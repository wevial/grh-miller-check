set -u
X=/work/home/x; E=/work/home/lean4export/.lake/build/bin/lean4export; N=/work/home/nanoda_bin
cd /work/repo/lean; LP=$(lake env printenv LEAN_PATH); cd "$X"
for s in audit sorry; do
  echo "== lean4export DetPrimality Check -- $(wc -l < names_$s.txt) names ($s)"
  LEAN_PATH="$LP:$X" "$E" DetPrimality Check -- $(cat names_$s.txt) > $s.export 2> $s.export.err; echo "exit $?"
  head -c 300 $s.export.err
  echo "export: $(stat -c %s $s.export) bytes, $(wc -l < $s.export) lines"
done
