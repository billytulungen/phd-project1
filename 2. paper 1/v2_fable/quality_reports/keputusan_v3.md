# Keputusan menuju PAP v3

## 2026-11-13 04:59 — Keputusan Billy: CAS26 jadi crosswalk utama
Billy (13 Nov 2026): "CAS26 jadi crosswalk utama. ikuti caranya dalam melakukan crosswalk. nanti kita sebutkan bahwa kita pakai caranya cassidy dalam crosswalk pada paper yang kita punya.. cek lagi estimatornya, lakukan secara deep".

Dasar: evaluasi A2 (aturan Tahap A yang dipatok sebelum dihitung): CAS26 atrisi kumulatif 0,31% vs CW2 0,45% (basis mutakhir 69.957), lolos pagar uji nama (99,68/0,32/0,25), lebih halus (satuan terbesar 10 vs 67 desa basis), terbit terbuka (Zenodo 10.5281/zenodo.24172713, CC BY 4.0).

Yang sudah terlihat sebelum keputusan ini (wajib diungkap di PAP v3 §0): τ pada CAS26 = −0,23 [−2,97; 2,93], dasar 3,11; τ^A −1,69 [−3,01; 0,42]; lead −2 +1,84 (A3_tau_cas26.md). Keputusan memakai CAS26 diambil sesudah hasil itu terlihat; alasannya kualitas crosswalk (atrisi, penggabungan, keterbukaan), yang ditetapkan oleh aturan Tahap A sebelum hasil τ mana pun dihitung pada CAS26.

Langkah:
1. Jalur crosswalk: jalankan ulang pipeline Cassidy (do-file mereka, tanpa diubah selain path) pada PODES mentah kita; bandingkan dengan lineage terbitan; satuan analisis = lineage Cassidy yang digabung menjadi satuan berjangkar 2005 bila baris berbagi rekaman (agar rekaman tidak terhitung ganda).
2. Jalur estimator: audit mendalam independen (implementasi ulang dari nol, cek estimand–estimator, RI, inversi Fisher, HonestDiD, boottest, pengapit ANCOVA, estimator DiD alternatif).
3. PAP v3 = PAP v2 + crosswalk CAS26 + perbaikan bug dari audit (bukan perubahan spesifikasi pilihan), dibekukan sebelum run final.
4. Naskah: bagian data menyebut crosswalk mengikuti metode dan lineage Cassidy et al. (2026); angka utama diperbarui.
- 2026-11-13 05:01 Billy menyetujui Pilihan 1: menjalankan pipeline Stata Cassidy (path saja diubah, reclink2 dm0082 dari Stata Journal) pada PODES mentah kita, di v2_fable/v3_kerja/cassidy_run. Sebelumnya do-file dipindai Claude: tanpa shell/erase; satu-satunya akses jaringan net install dm0082 (master.do:50).

## 2026-11-13 05:21 — Hasil audit estimator (Z_audit_estimator.md), dicek Claude dari CSV
Angka titik benar (77/77 besaran direproduksi independen). Masalah ada di inferensi: selang Fisher RI plasebo-waktu cakupannya 0,77 (data nyata, efek ditanam +2 pp) dan 0,84–0,87 (simulasi), karena hanya 4–5 sel plasebo per episode; CV3 t(6) 0,947. BUG B1–B5 tidak mengubah τ/τ^A (kovarians RI lead, aturan lead lebih longgar dari §7, R3 meminjam sebaran τ, riwayat() kosong→0, undian vs enumerasi). τ^A bukan pengapit di data ini.
Usulan masuk PAP v3 (berdasar sel plasebo, simulasi, aljabar — bukan kontras aktual; melebarkan selang, berlawanan dengan kepentingan klaim): inferensi utama CV3 t(E−1) + WCR-C; RI enumerasi penuh sebagai acuan dengan angka cakupannya; MDE dihitung ulang; Wald/HonestDiD dengan kovarians jackknife (HonestDiD deskriptif); perbaiki B2–B4; tulis ulang §14.2 (τ^A bukan pengapit).
- 2026-11-13 06:35 PAP v3 DIBEKUKAN Claude atas delegasi: hash 4f318fd54d19…, 5 skrip di PAP_v3_kode.sha256; keputusan §16 ditutup dengan pilihan draf.
