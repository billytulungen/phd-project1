#!/bin/zsh
# p05_jalan.sh (deviation D45): runs p05_estimator_ide3.do for B05, B08, B11 as parallel Stata batches.
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
STATA=/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp
TMPD=$(mktemp -d)
SETS=("$@"); [ ${#SETS[@]} -eq 0 ] && SETS=(B05 B08 B11)
for s in "${SETS[@]}"; do
  ( d="$TMPD/${TR:-ide3}_$s"; mkdir -p "$d"
    printf 'do "%s" %s %s\n' "$V2/1. dofiles/p05_estimator_ide3.do" "$s" "${TR:-ide3}" > "$d/w.do"
    cd "$d" && $STATA -b do w.do
    TG=""; [ "${TR:-ide3}" != "ide3" ] && TG="${TR}_"; lg="$V2/2. log/p05/p05_${TG}${s}.log"
    echo "$(date +%H:%M:%S) done $s r()-lines=$(grep -c '^r([0-9]*);' "$lg") FAILED=$(grep -c 'FAILED:' "$lg")" ) &
done
wait
rm -rf "$TMPD"
