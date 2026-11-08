#!/bin/bash
# 00_jalankan_indonesia.sh
# Menjalankan rantai data desa Indonesia (pindahan proyek 12, versi CW2 "induk2005") dari data mentah di 00. input:
# crosswalk desa (01), pembersihan PODES (02), peta satuan (03), MMI per satuan per gempa (04b), episode dan
# jadwal pencacahan (04d). Berhenti di 04d. Tidak ada langkah yang memasangkan luaran konflik PODES dengan paparan.
#
# Pemakaian:  bash "1. dofiles/indonesia/00_jalankan_indonesia.sh" [langkah_awal]
#   langkah_awal (opsional) = nama langkah di daftar bawah (mis. 01h_isi_celah) untuk melanjutkan dari situ.
#
# Dua masukan belum dibangun dari data mentah (lihat README.md dan quality_reports/qa/g1_indonesia_replikasi.md):
#   (1) suara crosswalk lain di 01h/01h2/01i (proyek 13, 14, Cassidy, a3) dibaca dari arsip (konstanta ARS di skrip);
#   (2) keluaran 01g (tautan PODES 2000/2003) disalin dari arsip bertanggal 28 Okt 2026, persis seperti CW2 arsip,
#       karena 01g kehabisan memori di Mac 8 GB dan kode 01g sekarang tidak menghasilkan berkas 28 Okt itu.
set -euo pipefail
ROOT="/Users/billytulungen/PhD Project/2. paper 1"
C="$ROOT/1. dofiles/indonesia"
ARS="$ROOT/00. input/hulu_crosswalk_beku/12. paper 1 baru"   # 8 Nov 2026: salinan beku (SHA-256 identik dengan arsip)
PY="$HOME/gis-env/bin/python3 -I"
L="$ROOT/2. log/00_jalankan_indonesia.log"
MULAI="${1:-}"
cd /private/tmp
jalan=0
[ -z "$MULAI" ] && jalan=1

run() {  # run <nama_langkah> <perintah...>
    local nama="$1"; shift
    [ "$nama" = "$MULAI" ] && jalan=1
    [ "$jalan" = 1 ] || { echo "$(date '+%F %T') LEWATI $nama" >> "$L"; return 0; }
    echo "$(date '+%F %T') MULAI $nama" >> "$L"
    local t0=$SECONDS
    if "$@" > "$ROOT/2. log/${nama}.stdout" 2> "$ROOT/2. log/${nama}.stderr"; then
        echo "$(date '+%F %T') SELESAI $nama ($((SECONDS - t0)) s)" >> "$L"
    else
        echo "$(date '+%F %T') GAGAL $nama ($((SECONDS - t0)) s); lihat 2. log/${nama}.stderr" >> "$L"; exit 1
    fi
}

pdf_ke_teks() {  # Lampiran B Kepmendagri 050-145/2022 -> teks (masukan 01f); pdftotext -layout = berkas arsip
    local S="$ROOT/00. input/wilayah_ref/repo/docs/lamp/kepmendagri.050-145.th2022"
    mkdir -p "$ROOT/3. temp/wref"
    for f in "$S"/lamp.kepmendagri.050-145.th.2022.lamp.b.*.pdf; do
        pdftotext -layout "$f" "$ROOT/3. temp/wref/$(basename "${f%.pdf}").txt"
    done
}

salin_01g_beku() {  # keluaran 01g 28 Okt 2026 dari arsip (lihat catatan di atas)
    cp -p "$ARS/4. cleandata/crosswalk_unit_2000_2003.parquet" "$ROOT/4. cleandata/"
    cp -p "$ARS/4. cleandata/podes_satuan_2000_2003.parquet" "$ROOT/4. cleandata/"
    shasum -a 256 "$ROOT/4. cleandata/crosswalk_unit_2000_2003.parquet" "$ROOT/4. cleandata/podes_satuan_2000_2003.parquet"
}

[ -z "$MULAI" ] && : > "$L"
echo "$(date '+%F %T') rantai Indonesia, mulai dari: ${MULAI:-awal}" >> "$L"
mkdir -p "$ROOT/3. temp/cw" "$ROOT/3. temp/wref"
run 01a_graf_garis_keturunan  $PY "$C/01_crosswalk/01a_graf_garis_keturunan.py"
run 01b_kunci_podes_vintage   $PY "$C/01_crosswalk/01b_kunci_podes_vintage.py"
run 01f0_pdftotext            pdf_ke_teks
# 01c membaca induk_kemendagri_2022 (01f) bila ada, dan 01f membaca crosswalk_unit (01c). Kolom yang dipakai 01c
# (note, child_bps, parent_bps) tidak bergantung pada 01c, jadi urutannya 01c -> 01f -> 01c -> 01f.
# 01c memakai ±13 GB memori (fallback nama); di Mac 8 GB tiap lintasan 7–13 mnt + beberapa menit keluar.
run 01c_satuan_stabil_awal    bash -c "rm -f '$ROOT/3. temp/wref/induk_kemendagri_2022.parquet'; $PY '$C/01_crosswalk/01c_satuan_stabil.py'"
run 01f_uji_induk_kemendagri_awal $PY "$C/01_crosswalk/01f_uji_induk_kemendagri.py"
run 01c_satuan_stabil         $PY "$C/01_crosswalk/01c_satuan_stabil.py"
# 01f sekali lagi pada 01c final: kolom QA (new_child, new_same) dan QA 01f sama dengan arsip (5 Nov 17:33)
run 01f_uji_induk_kemendagri  $PY "$C/01_crosswalk/01f_uji_induk_kemendagri.py"
run 01d_banding_crosswalk_lama $PY "$C/01_crosswalk/01d_banding_crosswalk_lama.py"
run 01e_sampel_bersilang      $PY "$C/01_crosswalk/01e_sampel_bersilang.py"
run 02a_bersih_podes          $PY "$C/02_podes/02a_bersih_podes.py"
run 01g_salin_beku            salin_01g_beku
run 01h_isi_celah             $PY "$C/01_crosswalk/01h_isi_celah.py"
run 01h2_kemendagri_mutu      $PY "$C/01_crosswalk/01h2_kemendagri_mutu.py"
run 01i_dua_versi_induk       env PYTHONHASHSEED=0 $PY "$C/01_crosswalk/01i_dua_versi_induk.py"
run 01j_crosswalk_analisis    $PY "$C/01_crosswalk/01j_crosswalk_analisis.py"
run 02c_bersih_podes_tambahan $PY "$C/02_podes/02c_bersih_podes_tambahan.py"
run 02b_agregasi_satuan       $PY "$C/02_podes/02b_agregasi_satuan.py"
run 03a_peta_satuan           $PY "$C/03_peta/03a_peta_satuan.py"
run 03b_validasi_bps2014      $PY "$C/03_peta/03b_validasi_bps2014.py"
# 04b melanjutkan dari potongan per tahun di 3. temp/mmi_parts bila ada; dihapus supaya dihitung dari peta 03a ini
run 04b_mmi_satuan            bash -c "rm -rf '$ROOT/3. temp/mmi_parts'; : > '$ROOT/2. log/04b_mmi_satuan.log'; $PY '$C/04_paparan/04b_mmi_satuan.py'"
run 04d_episode_waktu         $PY "$C/04_paparan/04d_episode_waktu.py"
run 99_banding_arsip          $PY "$C/99_banding_arsip.py"
echo "$(date '+%F %T') SEMUA SELESAI" >> "$L"
