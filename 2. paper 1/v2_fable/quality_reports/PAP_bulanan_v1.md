# PAP desain bulanan (gempa dan konflik bertanggal), versi 1

Ditulis dan dikunci 13 November 2026, sebelum luaran SNPK atau ACLED dipasangkan dengan paparan gempa. Dasarnya permintaan Billy pada 13 Nov ("coba mana yang bisa kausal"), sesudah kisi PODES (D4–D5) tidak menghasilkan sel yang memenuhi syarat. PAP ini dikunci atas delegasi dan bisa ditinjau Billy. Hash SHA-256 berkas ini dicatat di `PAP_bulanan_v1.sha256` sebelum estimasi.

Yang sudah terlihat sebelum penguncian:
- seluruh hasil PODES (PAP v3, D3–D7);
- jumlah kejadian SNPK per provinsi × tahun, tanpa paparan;
- jumlah episode per sumber dan ambang;
- kecocokan kode kecamatan SNPK dengan PODES (83–90%).

Tidak ada luaran yang dipasangkan dengan paparan.

## 1. Pertanyaan dan estimand

Apa yang terjadi pada kejadian konflik di kecamatan pada bulan-bulan sesudah guncangan gempa yang kuat, dibanding kecamatan di provinsi yang sama yang hanya merasakannya ringan?

Estimand utamanya adalah rata-rata bobot sama atas episode gempa dari τ_e. Untuk satu episode e, τ_e adalah selisih T−C dalam perubahan peluang bulanan sebuah kecamatan mencatat sekurang-kurangnya satu kejadian konflik, dari 12 bulan sebelum gempa ke 12 bulan pertama sesudah gempa.

Ada dua estimand sekunder:
- τ_e(12–23), untuk bulan ke-12 sampai ke-23 sesudah gempa;
- versi dengan bobot jumlah kecamatan T.

Pembandingnya adalah kecamatan yang merasakan guncangan ringan (IV–V). Karena itu τ adalah kontras dosis, dan dibaca sebagai efek guncangan kuat dibanding guncangan ringan di bawah tren paralel kuat (Baker et al. 2026).

## 2. Unit, paparan, waktu

- **Unit**: kecamatan, dengan kode BPS 7 digit pada gelombang PODES yang pencacahannya terakhir sebelum gempa. Satuan desa (CAS26-R) dipetakan ke kecamatan melalui kode desanya pada gelombang itu.
- **Paparan kecamatan per episode**: rata-rata MMI satuan desa anggotanya. MMI desa adalah MMI rata-rata tertimbang luas, maksimum atas gempa anggota episode (`d01_satuan_episode_v3`).
  - T: MMI kecamatan ≥ 6.
  - C: 4 ≤ MMI kecamatan < 5, di provinsi yang memuat sekurang-kurangnya satu kecamatan T episode itu.
  - Pita 5–6 dikeluarkan.
- **Waktu**: tanggal gempa utama episode. Bulan relatif m = floor((tanggal kejadian − tanggal gempa utama) / 30,4375 hari). m = 0 adalah 30 hari pertama sesudah gempa. Jendela m ∈ [−24, 23].
- **Pencemaran**: kecamatan dibuang dari episode e bila episode lain mengguncangnya MMI ≥ 6 (rata-rata kecamatan) dengan gempa utama dalam [−24, +23] bulan dari gempa utama e.

## 3. Luaran dan sumber

**Era SNPK** (gempa utama Juni 2005 – Desember 2014; jendela −24 sampai +23 harus seluruhnya berada di 2005–2014):
- hanya provinsi yang dicakup SNPK sepanjang jendela: 11, 12, 18, 31, 32, 35, 36, 52, 53, 61, 62, 71, 72, 73, 81, 82, 91, 94;
- provinsi lain hanya bila seluruh jendela jatuh di 2014, dan karena itu praktis tidak ada.

Luaran utamanya `jenis_kek` = 1 (Konflik): sumber daya, tata kelola, pemilihan, identitas, main hakim sendiri, separatisme, lainnya. Lokasinya `kodebpskec1`. Kejadian dengan kode kecamatan yang tidak cocok dengan kecamatan episode dibuang, dan pangsanya dilaporkan.

**Era ACLED** (gempa utama 2015–2024, jendela sampai November 2025):
- luaran utama: kejadian dengan `disorder_type` memuat "Political violence";
- lokasi: titik kejadian dengan `geo_precision` 1 atau 2, dipasangkan ke titik satuan desa terdekat dalam 25 km, lalu ke kecamatan satuan itu pada gelombang pra.

Variabel luaran: Y_km = 1 bila kecamatan k mencatat ≥ 1 kejadian pada bulan relatif m. Kosong tidak ada: SNPK dan ACLED adalah daftar kejadian, sehingga bulan tanpa kejadian bernilai 0 di wilayah dan periode yang dicakup.

## 4. Episode

Episode masuk bila:
- gempa utamanya jatuh di era sumber sesuai §3;
- jendelanya tercakup sumber itu;
- sesudah pencemaran, ada sekurang-kurangnya 5 kecamatan T dan 5 kecamatan C.

Ambang utama VI. Ambang VII adalah ketahanan, karena episodenya sedikit.

## 5. Estimator

Per episode:

τ_e = [Ȳ_T(0..11) − Ȳ_T(−12..−1)] − [Ȳ_C(0..11) − Ȳ_C(−12..−1)]

Ȳ adalah rata-rata atas kecamatan dan bulan. τ = rata-rata bobot sama atas episode.

Plasebo (uji pra-tren dengan panjang jendela sama):

π_e = [Ȳ_T(−12..−1) − Ȳ_T(−24..−13)] − [Ȳ_C(−12..−1) − Ȳ_C(−24..−13)]

Studi peristiwa dalam bin 6 bulan, dengan acuan bin [−6, −1].

## 6. Inferensi

Jackknife buang-satu-episode (CV3), t(E−1). Jumlah episode dan jumlah kecamatan T dan C dilaporkan. Analisis dilakukan untuk gabungan kedua sumber dan untuk tiap sumber terpisah. Gabungan adalah estimand utama.

## 7. Aturan baca (dipatok)

Efek kausal dinyatakan hanya bila kelima syarat ini terpenuhi:
1. selang 95% τ tidak memuat nol;
2. plasebo π tidak berbeda dari nol (p > 0,10);
3. batas ekuivalensi plasebo θ* = |π| + t₀,₉₅·SE lebih kecil dari |τ|. Artinya data menyingkirkan tren pra yang sebesar efeknya, sehingga uji pra-tren punya daya yang relevan;
4. tanda τ tetap ketika episode mana pun dibuang;
5. tanda τ sama di kedua sumber, atau sumber yang berbeda tandanya punya selang yang memuat τ gabungan.

Bila syarat 1 terpenuhi tetapi ada syarat lain yang gagal, hasilnya dilaporkan sebagai bukti awal, dengan syarat yang gagal disebut. Bila syarat 1 gagal, laporkan rentang efek yang tersingkir.

## 8. Ketahanan (semua dilaporkan)

- R1: ambang VII.
- R2: luaran jumlah kejadian (bukan indikator).
- R3: luaran luas: semua kejadian SNPK, dan semua kejadian ACLED kecuali "Strategic developments".
- R4: SNPK tanpa kriminalitas dan KDRT, hanya konflik identitas, sumber daya, dan main hakim sendiri (konflik komunal sempit).
- R5: bobot jumlah kecamatan T.
- R6: horizon 12–23 bulan.
- R7: pembanding seluruh jejak (tanpa syarat provinsi).
- R8: jendela pencemaran ±12 bulan.

## 9. Ancaman yang diketahui

- **Liputan.** SNPK dan ACLED bersumber dari media. Gempa bisa menaikkan liputan di wilayah terdampak (bias naik) atau menyedot perhatian media dari konflik (bias turun). Ini tidak bisa dipisahkan dari efek. Luaran R3 dan plasebo luaran tidak menyelesaikannya.
- **Kode kecamatan.** Pemetaan kecamatan berbeda vintage; sekitar 10–17% kejadian SNPK tidak tertaut.
- **Kontras dosis.** Lihat §1.
