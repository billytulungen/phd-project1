# Brief: penyisiran literatur (read-only)

## Konteks
Paper 1 (disertasi ekonomi, sasaran jurnal top field) mengestimasi efek gempa terhadap perkelahian massal di satuan desa Indonesia, PODES 2011-2024. Desain: paparan guncangan gempa terekentering (Borusyak & Hull 2023), identifikasi dari waktu gempa sesudah 2011 yang dipermutasi di dalam zona tektonik; inferensi randomisasi (RI) dari 2.000 permutasi. Hasil utama: reduced form -2,79 per SD (SE 2,62), p RI 0,534; tanda berbalik bila gelombang 2021 (COVID) dibuang (+1,80) atau bila gempa Palu 2018 (yang memegang 25% variasi pengidentifikasi; ~10,7 rangkaian efektif) dipegang tetap (+1,08). Uji keseimbangan, plasebo lead, dan uji proses lolos. Efek terkecil yang terdeteksi pada daya 80%: 11,5 (rata-rata luaran 4,23).

Aturan baca yang ditulis sebelum melihat hasil: "Klaim kausal hanya bila RF utama punya p RI < 0,05 DAN tandanya sama tanpa 2021 dan tanpa Palu." Pertanyaannya: apa kata literatur di folder ini tentang aturan semacam itu? Cari bukti yang MENDUKUNG maupun yang MENENTANG; jangan berasumsi jawabannya.

## Pertanyaan
- Q1 Kausal vs signifikansi: syarat menafsirkan estimasi sebagai kausal - asumsi desain/identifikasi, signifikansi statistik, atau keduanya? Pernyataan eksplisit bahwa signifikansi perlu / tidak perlu untuk klaim kausal.
- Q2 Hasil tak presisi atau nol: cara melaporkan dan menafsirkan (selang kepercayaan, daya, MDE, bahasa "tidak ada efek", uji ekuivalensi, "absence of evidence").
- Q3 Sedikit guncangan / dominasi satu peristiwa: inferensi dengan sedikit guncangan atau klaster efektif; RI/permutasi; rekentering paparan; leave-one-out, membuang satu peristiwa atau periode berpengaruh; cara membaca hasil yang berbalik tanda bila satu peristiwa dibuang.
- Q4 Guncangan bersamaan (misal COVID): membuang periode itu sebagai uji ketahanan atau sebagai syarat.
- Q5 PAP / aturan baca: aturan keputusan/penafsiran yang ditetapkan lebih dulu, hipotesis utama vs sekunder, pengujian berganda, mengubah aturan sesudah melihat hasil.
- Q6 Praktik empiris (untuk makalah terapan): bagaimana makalah di folder ini (khususnya bencana/gempa dan konflik) merumuskan klaim kausal, memperlakukan hasil tak signifikan, dan dominasi satu peristiwa besar; apakah bahasa kausal mereka dikaitkan dengan signifikansi. Beri contoh konkret.
- R Rujukan: apakah ada berkas yang mengutip (di daftar pustaka) Wasserstein & Lazar 2016 (ASA statement), Imbens 2021 (JEP, "Statistical significance, p-values, and the reporting of uncertainty"), Amrhein, Greenland & McShane 2019 (Nature), Young 2019 (QJE, "Channeling Fisher"), Borusyak, Hull & Jaravel 2022 (REStud, shift-share), Olken 2015 (JEP, pre-analysis plans), Abadie 2020 (AER: Insights, "Statistical nonsignificance in empirical economics"), McCloskey & Ziliak? Laporkan berkas dan apa yang dikutip.

## Cara kerja (wajib)
- Korpus: teks hasil pdftotext di folder littext (satu .txt per PDF; karakter form feed \f = batas halaman, jadi nomor halaman PDF = jumlah \f sebelum posisi + 1). Daftar berkas Anda ada di berkas daftar yang disebut di tugas. PDF asli di "/Users/billytulungen/PhD Project/5. main literature/" (path = nama berkas dengan "__" diganti "/" dan tanpa ".txt").
- SETIAP berkas di daftar Anda harus disaring, tanpa kecuali: minimal grep kata kunci per pertanyaan, dan baca bagian yang relevan secara utuh (bukan hanya baris hit). Untuk buku besar, cari indeks/bab yang relevan.
- Tulis dua berkas keluaran di folder litout:
  1. <KODE>_ledger.tsv: satu baris per berkas di daftar Anda: berkas, relevan (Y/N), pertanyaan yang tersentuh (Q1..Q6,R), catatan singkat.
  2. <KODE>_temuan.md: temuan per pertanyaan. Setiap temuan: penulis (tahun), berkas, halaman PDF, kutipan verbatim pendek (maks ~3 kalimat, bahasa asli), dan tafsiran satu kalimat dalam bahasa Indonesia. Tandai apakah temuan mendukung, menentang, atau memperumit aturan di atas.
- Jangan mengarang kutipan atau halaman. Bila ragu, tulis BELUM TERVERIFIKASI.
- Batas: read-only terhadap folder literatur dan proyek; tulis hanya ke folder litout. Jangan buka folder lain di luar literatur. Tanpa akses jaringan. Literatur ini tidak rahasia.
- Laporan akhir ke saya (maks ~700 kata, bahasa Indonesia): jumlah berkas disaring dan yang relevan, temuan terkuat per pertanyaan dengan kutipan dan halaman, dan apa pun yang menentang pandangan umum.
