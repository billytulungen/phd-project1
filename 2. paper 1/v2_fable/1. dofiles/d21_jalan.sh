#!/bin/zsh
# d21_jalan.sh (v2_fable, deviation D8): runs d21_estimator_lengkap_v3.do on the full sample and on every
# leave-one-earthquake-out replicate (episodes = defining first shocks in d10), four Stata batches in parallel.
# Usage: SMP=all|krb zsh "1. dofiles/d21_jalan.sh" [jobs...]   (job = "<des> <ep>"; default = all 23 jobs)
set -o pipefail
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
STATA=/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp
NPAR=${NPAR:-4}
SMP=${SMP:-all}
THR=${THR:-7}
SFX=""; [ "$SMP" = "krb" ] && SFX="_krb"; [ "$THR" = "6" ] && SFX="${SFX}_vi"
TMPD=$(mktemp -d)
cd "$V2"
if [ $# -gt 0 ]; then JOBS=("$@"); else
  JOBS=("fe 0" "ab 0")
  for d in fe ab; do   # leave-one-out replicates: defining episodes with treated units in the sample
    for e in $(/Users/billytulungen/gis-env/bin/python3 -I "$V2/1. dofiles/d21c_daftar_episode.py" $d $SMP $THR); do JOBS+=("$d $e"); done
  done
fi
echo "jobs: ${#JOBS[@]}"
run1() {   # batch Stata needs a wrapper because the path contains spaces; one temp dir per job
  local des=$1 ep=$2 d="$TMPD/${1}_${2}${SFX}"
  mkdir -p "$d"
  printf 'do "%s" %s %s %s %s\n' "$V2/1. dofiles/d21_estimator_lengkap_v3.do" "$des" "$ep" "$SMP" "$THR" > "$d/w.do"
  (cd "$d" && $STATA -b do w.do)
  local lg="$V2/2. log/d21/d21_${des}_${ep}${SFX}.log"
  local nerr=$(grep -c "^r([0-9]*);" "$lg")
  local nfail=$(grep -c "FAILED:" "$lg")
  echo "$(date +%H:%M:%S) done $des $ep $SMP thr$THR  r()-lines=$nerr  FAILED=$nfail"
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
