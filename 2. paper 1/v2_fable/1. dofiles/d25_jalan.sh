#!/bin/zsh
# d25_jalan.sh (v2_fable, deviation D9e): runs d25_tren_bersyarat_v3.do on the full sample and on every
# leave-one-earthquake-out replicate (KRB 3-4, >= VI), NPAR Stata batches in parallel (default 3).
set -o pipefail
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
STATA=/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp
NPAR=${NPAR:-3}
TMPD=$(mktemp -d)
cd "$V2"
JOBS=("fe 0" "ab 0")
for d in fe ab; do
  for e in $(/Users/billytulungen/gis-env/bin/python3 -I "$V2/1. dofiles/d21c_daftar_episode.py" $d krb 6); do JOBS+=("$d $e"); done
done
echo "jobs: ${#JOBS[@]}"
run1() {
  local d="$TMPD/${1}_${2}"
  mkdir -p "$d"
  printf 'do "%s" %s %s\n' "$V2/1. dofiles/d25_tren_bersyarat_v3.do" "$1" "$2" > "$d/w.do"
  (cd "$d" && $STATA -b do w.do)
  local lg="$V2/2. log/d25/d25_${1}_${2}.log"
  echo "$(date +%H:%M:%S) done $1 $2  r()-lines=$(grep -c '^r([0-9]*);' "$lg")  GAGAL=$(grep -c 'GAGAL_rc' "$V2/2. log/d25/d25_${1}_${2}.log")"
}
i=0
for j in "${JOBS[@]}"; do
  run1 ${=j} &
  i=$((i + 1))
  if [ $((i % NPAR)) -eq 0 ]; then wait; fi
done
wait
rm -rf "$TMPD"
echo "all done"
