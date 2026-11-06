#!/bin/bash
#
# Auto-commit + push untuk PhD Project.
#
# Dijalankan oleh launchd (com.phd.autocommit), BUKAN cron.
# Cron tidak punya akses ke login keychain, sehingga `git push` selalu gagal
# dengan "could not read Username" — 1.598 kali berturut-turut, 0 berhasil,
# antara 2026-04-10 dan 2026-08-14. LaunchAgent berjalan di sesi GUI user,
# jadi osxkeychain bisa diakses.

set -uo pipefail

REPO="/Users/billytulungen/PhD Project"
cd "$REPO" || exit 1

# launchd tidak mewarisi PATH login shell; git & gh harus bisa ditemukan.
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

# Path yang di-commit. Dipakai untuk pengecekan DAN untuk staging, supaya
# trigger tidak pernah menyala karena file di luar daftar ini.
PATHS=(
    "1. data management/1. do/"
    "15. gempa konflik (gabungan)/2. paper 1/1. dofiles/"
    "15. gempa konflik (gabungan)/2. paper 1/6. paper/"
    "15. gempa konflik (gabungan)/2. paper 1/CLAUDE.md"
    "CLAUDE.md"
    ".gitignore"
)

ts() { date '+%Y-%m-%d %H:%M:%S'; }

# --- 1. Ada perubahan di path yang kita urus? -------------------------------
# Sebelumnya ini mengecek SELURUH tree, sehingga menyala terus-menerus gara-gara
# noise di luar daftar (dulu: flag dirty submodule yang tak pernah bisa hilang),
# lalu `git commit` gagal dengan "no changes added to commit".
#
# Path yang sudah tidak ada dan tidak dilacak git dibuang dulu: satu pathspec
# yang tak cocok membuat `git add` gagal total. Itu yang terjadi setelah
# "2. paper 1/PIPELINE.md" dipindah ke arsip 2z (1 Okt 2026): tidak ada commit
# sama sekali sampai 27 Okt, tanpa jejak di log karena stderr dibuang.
LIVE=()
for p in "${PATHS[@]}"; do
    if [[ -e "$p" ]] || [[ -n $(git ls-files -- "$p" 2>/dev/null) ]]; then
        LIVE+=("$p")
    fi
done

if [[ -n $(git status --porcelain -- "${LIVE[@]}" 2>/dev/null) ]]; then
    if ! git add -- "${LIVE[@]}"; then
        echo "[$(ts)] ERROR: git add gagal" >&2
    fi

    # Commit hanya kalau benar-benar ada yang ter-stage.
    if ! git diff --cached --quiet; then
        if git commit -q -m "auto: sync $(date '+%Y-%m-%d %H:%M')"; then
            echo "[$(ts)] commit OK"
        else
            echo "[$(ts)] ERROR: commit gagal" >&2
        fi
    fi
fi

# --- 2. Push kalau lokal lebih maju dari origin -----------------------------
# Di luar blok if, supaya commit yang tertinggal dari run-run sebelumnya yang
# push-nya gagal tetap terkirim.
git fetch -q origin main 2>/dev/null
AHEAD=$(git rev-list --count origin/main..main 2>/dev/null || echo 0)

if [[ "$AHEAD" -gt 0 ]]; then
    if git push -q origin main; then
        echo "[$(ts)] push OK ($AHEAD commit)"
    else
        echo "[$(ts)] ERROR: push gagal ($AHEAD commit tertahan)" >&2
    fi
fi
