# Variabel lingkungan untuk replikasi

Ditambahkan 2026-08-25. Sebelumnya 229 do-file dan 58 skrip Python memuat jalur
absolut milik penulis, sehingga replikator harus menyunting ratusan berkas.

Sekarang cukup menyetel tiga variabel. **Kalau tidak disetel, perilakunya persis
seperti sebelumnya**, jadi tidak ada yang berubah bagi penulis.

| Variabel | Isi | Dipakai oleh |
|---|---|---|
| `PROJECT_ROOT` | akar `2. paper 1` | seluruh do-file dan skrip Python |
| `SHAKEMAP_ROOT` | folder arsip ShakeMap USGS | pipeline GIS, zonal statistics |
| `KRB_ROOT` | folder peta KRB PVMBG | join zona bahaya seismik |

## Contoh

```bash
export PROJECT_ROOT="/path/ke/2. paper 1"
export SHAKEMAP_ROOT="/path/ke/gempa bumi exposure"
export KRB_ROOT="/path/ke/kawasan rawan gempa"
```

## Catatan Stata

Stata membaca variabel lingkungan lewat `: environment NAMA`, **bukan** lewat
`$NAMA`. Yang terakhir adalah makro global Stata dan akan selalu kosong. Pola
yang dipakai di seluruh do-file:

```stata
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
```

## Arsip di drive eksternal

Pada mesin penulis, `0. dataset/gis/gempa bumi/gempa bumi exposure` adalah
symlink ke `/Volumes/BILLY/PhD-Archive/...`. Replikator tidak perlu meniru
symlink itu; cukup arahkan `SHAKEMAP_ROOT` ke lokasi arsipnya sendiri.

Arsip ShakeMap tidak ikut dalam paket replikasi karena ukurannya, dan karena
raster USGS dapat diunduh ulang; lihat `DATA_AVAILABILITY.md`.
