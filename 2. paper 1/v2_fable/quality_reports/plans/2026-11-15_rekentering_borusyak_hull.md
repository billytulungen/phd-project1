# Rencana: rekentering paparan gempa (Borusyak dan Hull 2023) untuk Paper 1

Tanggal: 15 November 2026. Status: RENCANA, belum dijalankan. Tidak ada luaran yang dipasangkan dengan paparan kontrafaktual.

## Tujuan
Menjawab ancaman 1 (lokasi guncangan tidak acak) dengan desain, bukan dengan pembatasan sampel: bandingkan guncangan yang terjadi dengan guncangan yang diharapkan sebuah satuan dari posisinya terhadap sumber gempa, lalu pakai selisihnya (paparan terekentering) sebagai perlakuan atau instrumen.

## Mengapa tidak dijalankan sesi ini
Mesin GMPE proyek 13/14 (arsip Drive, `14. gempa konflik`, validasi di `gmpe_shakemap_validation.md`) dibangun pada satuan CW2, bukan CAS26-R, dan paparan utama A1 memakai ShakeMap teramati, bukan GMPE seragam. Memakai ulang berarti membangun ulang MMI kontrafaktual per satuan CAS26-R (46.882 satuan × ratusan gempa semu); setengah jalan lebih buruk daripada tidak.

## Langkah
1. Katalog kontrafaktual: untuk setiap gempa penentu (41), tarik lokasi semu di sepanjang zona sumbernya (zona Flinn–Engdahl × kedalaman, atau segmen patahan PuSGeN 2017) dengan magnitudo dan kedalaman tetap; alternatif: permutasi magnitudo dalam zona (sudah pernah dipakai di proyek 12, tahap 5c). Tetapkan aturan SEBELUM melihat luaran.
2. GMPE seragam (yang tervalidasi di proyek 14) → MMI semu per satuan CAS26-R; kalibrasi ke ShakeMap teramati (geser dan sebaran sisa).
3. Harapan paparan μ_i = P(MMI ≥ VI) per satuan per gelombang; paparan terekentering = D_i − μ_i.
4. Estimasi: perubahan luaran pada paparan terekentering, atau D diinstrumenkan dengan D − μ; inferensi randomisasi atas tarikan kontrafaktual (bukan CV3).
5. Diagnostik sebelum luaran: keseimbangan kovariat 2005 dan geografi (jarak patahan, DEM, pesisir) terhadap paparan terekentering; varians terpusat yang tersisa; jumlah guncangan efektif; MDE. Gerbang: bila varians terpusat < ~5% atau MDE > dasar, berhenti dan laporkan (proyek 12 mendapat 1,7–6,9% dan MDE 18–52% dasar).
6. PAP amandemen atau PAP baru sebelum langkah 4.

## Risiko
Daya uji: pengalaman proyek 12/13 menunjukkan varians terpusat kecil. Hasil yang paling mungkin adalah nol berbatas lagi dengan selang lebih lebar; nilainya ada pada kredibilitas identifikasi, bukan presisi.

## Perkiraan
2–3 hari kerja (GIS + validasi), sebagian besar membangun ulang MMI semu pada CAS26-R.
