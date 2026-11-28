# Rencana: digitasi ulang Peta Hazard Gempa Indonesia 2010 sepresisi mungkin (q12b; DRAF)

Permintaan Billy (28 Nov): "digitasi sepresisi mungkin". Tanpa luaran konflik.

## Goal
Membangun ulang PGA PU 2010 (10% dalam 50 tahun, batuan S_B) per desa dan satuan dengan galat digitasi
sekecil mungkin, mengukur galat itu, dan menyediakan nilai PGA kontinu di samping kelas.

## Sumber (dicek 28 Nov)
| Sumber | Bentuk | Resolusi | Tanggal | Catatan |
|---|---|---|---|---|
| Pedoman PU 2010 (`sumber/peta_gempa_indonesia_2010.pdf`, Gambar 3 hlm 14) | PNG tanpa kompresi | 2.788 × 1.633 px, 200 dpi (≈2,06 km/px) | dibuat 14 Sep 2010, diubah 20 Jun 2012 | sumber q12 sekarang; TERBAIK yang ditemukan |
| Ringkasan Tim Revisi, Juli 2010 (UNISDR 14654_AIFDR.pdf, Gambar 20 hlm 30) | 3 strip JPEG raster | ≈1.420 px lebar | dibuat 11 Jul 2010, diubah 19 Jul 2010 | lebih kasar, tetapi rendering independen dan pasti edisi Juli 2010 |
| Ringkasan edisi 2 (20 Mei 2011) | — | — | SESUDAH awal PODES 2011 | tidak dipakai (tidak predetermined) |
| Grid asli / poster A0 | tidak ditemukan daring | — | — | hanya bisa diminta ke PuSGeN/PU |

## Steps
1. Entri log deviasi D141 sebelum kode.
2. Georeferensi halus: selain tick, cocokkan garis pantai BPS 2011 (sub-piksel, afin; uji Mercator vs plate carrée);
   laporkan residu dan IoU sebelum/sesudah.
3. Rekonstruksi kelas: piksel kontur/label/simbol kota diisi dengan modus kelas tetangga yang dibatasi garis kontur
   (bukan sekadar terdekat ≤4 px); piksel dicatat sebagai "terisi".
4. PGA kontinu: kontur adalah batas kelas (0,05; 0,10; …; 0,60 g). Untuk tiap piksel, interpolasi linear antara batas
   bawah dan atas kelasnya menurut jarak ke kedua batas (kelas tepi <0,05 dan >0,6 g tetap tersensor).
5. Desa: pangsa luas tiap kelas dan rata-rata PGA kontinu dari raster yang di-supersample 4× (bukan pusat piksel);
   desa kecil mendapat pangsa fraksional, bukan titik/terdekat. Satuan: aturan mayoritas q06 tidak diubah, ditambah
   PGA kontinu satuan.
6. Validasi galat:
   a. digitasi kedua dari Gambar 20 UNISDR (Juli 2010) dengan prosedur yang sama; kesepakatan kelas desa antara dua
      rendering = ukuran galat digitasi, sekaligus cek bahwa Pedoman (diubah 2012) memuat peta edisi Juli 2010;
   b. kesepakatan dengan q12 lama;
   c. jumlah satuan pada ambang 0,20/0,25/0,30/0,40 g lama vs baru, dan satuan yang berpindah status.
7. Bila populasi PU040 berubah, q18/q21 memakai versi baru; perubahan dicatat sebagai deviasi, tanpa melihat luaran.

## Verification
Log bersih; residu georeferensi < 0,5 px; IoU garis pantai ≥ q12; kesepakatan dua rendering dilaporkan per kelas.

## Risks
- Gambar 2.788 px tetap membatasi presisi (~2 km); interpolasi kontinu adalah aproksimasi di dalam kelas.
- Perubahan populasi PU040 mengubah semua angka q18 (harus diperlakukan sebagai deviasi, bukan pilihan menurut hasil).
