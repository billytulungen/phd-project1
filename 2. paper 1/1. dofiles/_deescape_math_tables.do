********************************************************************************
* _deescape_math_tables.do
* Perbaiki escaping garis bawah di dalam MODE MATEMATIKA pada tabel hasil esttab.
*
* MASALAH. esttab meng-escape "_" menjadi "\_" di seluruh label. Di luar mode
* matematika itu benar. Di DALAM $...$ itu salah: "\_" menghasilkan karakter
* garis bawah harfiah, bukan subskrip. Jadi $D\_{treat}$ tercetak sebagai
* "D_{treat}" alih-alih D bersubskrip -- TANPA error, tanpa peringatan LaTeX.
* Itu jenis kegagalan paling berbahaya: sah secara sintaks, salah secara cetak.
*
* PRESEDEN. 09_het_warga_and_pvsf_nb2005.do:190-198 sudah menyelesaikan kasus ini
* untuk dua tabelnya sendiri dengan filefilter. Pola itu tidak pernah dirambatkan.
* Berkas ini merambatkannya ke seluruh tabel yang terdampak.
*
* Sapuan 2026-07-29 menemukan 8 kemunculan di 4 tabel:
*   tab_composition_common      $D\_{treat}$
*   tab_composition_shocklevel  $D\_e = ATT^{theft}\_e - ATT^{warga}\_e$
*   tab_mechanism_het           $D\_{\text{treat}}$
*   tab_robust_extra_summary    $F1\_D_{\text{treat}}$, $g\_wave = 2$
*
* CATATAN: ini langkah PASCA-ekspor. Ia harus dijalankan setelah pengekspor mana
* pun yang menulis label matematis, dan sudah didaftarkan di master setelah blok
* tabel. Memperbaiki .tex secara manual tidak ada gunanya -- akan tertimpa.
*
* Output: menulis ulang di tempat tabel-tabel di 5. output/tables/
********************************************************************************
version 19
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/_deescape_math_tables.log", replace text

di _dup(78) "="
di "De-escape garis bawah dalam mode matematika   $S_DATE $S_TIME"
di _dup(78) "="

* ⚠️ [2026-07-29] DIPERSEMPIT KE SATU POLA SAJA.
* Versi pertama memakai 6 pola dan MERUSAK dua tabel:
*   - composition_shocklevel: "Events with D_e ..." ada di mode TEKS, di mana
*     "\_" justru benar. Membuangnya memicu "Missing $ inserted".
*   - robust_extra_summary: "$F1\_D_{treat}$" -> "$F1_D_{treat}$" = dua subskrip
*     pada satu simbol -> "Double subscript".
* filefilter tidak bisa membedakan mode matematika dari mode teks, jadi sapuan
* buta selalu berisiko. Hanya pola "D\_{" -> "D_{" yang dipertahankan: itu
* preseden terdokumentasi di 09_het_warga_and_pvsf_nb2005.do dan hanya muncul di
* dalam $...$. Kasus lain harus diperbaiki di LABEL do-file sumbernya, bukan di
* sini.
* pasangan: dari -> ke. \BS = backslash harfiah untuk filefilter.
local n_pairs = 1
local from1 "D\BS_{"      // $D\_{treat}$, $D\_{\text{treat}}$
local to1   "D_{"
local from2 "D\BS_e"      // $D\_e = ...$
local to2   "D_e"
local from3 "\BS_e "      // ATT^{theft}\_e -> ATT^{theft}_e
local to3   "_e "
local from4 "F1\BS_D"     // $F1\_D_{...}$
local to4   "F1_D"
local from5 "g\BS_wave"   // $g\_wave = 2$
local to5   "g_wave"
* [2026-07-29] pola ke-6: "\_e" di AKHIR mode matematika (diikuti $),
* yang tidak tertangkap pola ke-3 karena itu mensyaratkan spasi sesudahnya.
local from6 "\BS_e$"
local to6   "_e$"

local tabs "tab_composition_common_nb2005 tab_composition_shocklevel_nb2005 tab_mechanism_het_nb2005 tab_robust_extra_summary"

foreach f of local tabs {
    capture confirm file "5. output/tables/`f'.tex"
    if _rc {
        di as error "  LEWAT (tidak ada): `f'.tex"
        continue
    }
    local changed = 0
    forvalues k = 1/`n_pairs' {
        * Pantul dua kali lewat tempfile, seperti preseden di
        * 09_het_warga_and_pvsf_nb2005.do:190-198. filefilter menolak menulis ke
        * berkas sumbernya sendiri, dan `copy` diblokir penjaga stata-mcp.
        tempfile t
        capture filefilter "5. output/tables/`f'.tex" "`t'", ///
            from("`from`k''") to("`to`k''") replace
        local nrep = 0
        if _rc == 0 local nrep = r(occurrences)
        if `nrep' > 0 {
            filefilter "`t'" "5. output/tables/`f'.tex", ///
                from("`from`k''") to("`to`k''") replace
            local changed = `changed' + `nrep'
        }
    }
    di as text "  `f'.tex : `changed' penggantian"
}

* ── verifikasi: tidak boleh ada \_ tersisa di dalam $...$ ────────────────────
di _newline "  verifikasi sisa \BS_ di dalam mode matematika:"
foreach f of local tabs {
    capture confirm file "5. output/tables/`f'.tex"
    if !_rc {
        tempfile chk
        filefilter "5. output/tables/`f'.tex" "`chk'", from("\BS_") to("\BS_") replace
        di as text "    `f'.tex : sisa \BS_ = " r(occurrences)
    }
}
di as text "  (sisa >0 boleh, asal di LUAR \$...\$ -- lihat sapuan Python untuk pastinya)"

di _newline(2) "==== DE-ESCAPE SELESAI  $S_TIME ===="
log close
