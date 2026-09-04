# Theory of Change — Paper 1
**Earthquakes and Communal Conflict: Village-Level Evidence from Indonesia**

Disusun 5 September 2026, mencerminkan `main.tex` versi 1 September 2026.
Menggantikan bagian 4–7 `stage7_promoter_report_theory_of_change_data_suitability.tex` (13 Juli 2026), yang memetakan sembilan jalur kandidat sebelum estimasi dan menyatakan sendiri bahwa jalur-jalur itu *"belum diperlakukan sebagai hasil empiris."*

---

## 1. Inti argumennya

Gempa menggerakkan dua gaya yang **mendorong konflik komunal ke arah berlawanan**. Ia menaikkan motif dengan menghancurkan pendapatan, dan ia merusak kapasitas kolektif yang dibutuhkan untuk mengorganisasi kekerasan.

**Tanda bersih pada konflik komunal karena itu tidak ditentukan di muka.** Ia bergantung pada seberapa banyak kapasitas mobilisasi yang dimiliki desa untuk hilang.

Pada pencurian, kedua gaya mendorong ke arah yang **sama** — pencurian tidak butuh organisasi, dan kapasitas yang seharusnya menghalanginya justru kapasitas yang sedang rusak. Pencurian tegas di mana konflik komunal tidak, dan asimetri itulah yang dieksploitasi paper.

---

## 2. Rantai sebab

```mermaid
flowchart TD
    A["Gempa MMI ≥ VI"] --> B["Kerusakan fisik"]
    B --> C["<b>Motif naik</b><br/>pendapatan hancur"]
    B --> D["<b>Kapasitas turun</b><br/>ronda, gotong royong, venue"]

    C -->|"+"| E["<b>Pencurian</b><br/>tak butuh organisasi"]
    C -->|"+ motif naik"| F["<b>Konflik komunal</b><br/>butuh organisasi"]
    D -->|"+ penjagaan hilang"| E
    D -->|"− tak bisa mengorganisasi"| F

    E --> G["Kedua gaya searah<br/><b>naik, tegas</b>"]
    F --> H["Gaya berlawanan<br/><b>tanda bergantung</b><br/><b>kapasitas pra-guncangan</b>"]

    style C fill:#fff4e6,stroke:#d97706
    style D fill:#e6f0ff,stroke:#2563eb
    style H fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Yang menentukan adalah persilangan di tengah.** Kedua gaya menjangkau kedua outcome, tapi dengan tanda berbeda. Pada pencurian keduanya sepakat, jadi prediksinya tajam. Pada konflik komunal keduanya berlawanan, jadi prediksinya bersyarat.

Inilah sebabnya paper **tidak bisa** mengklaim gempa menurunkan konflik komunal. Yang bisa diklaim: gempa menggeser komposisi kekacauan, dan respons konflik mestinya bervariasi sistematis menurut apa yang dimiliki desa untuk hilang.

---

## 3. Prediksi tanda — hanya satu yang tajam

| Outcome | Motif | Kapasitas | Prediksi bersih | Hasil | |
|---|---|---|---|---|---|
| Pencurian | + | + | **naik** | +0,0576 | tajam |
| Konflik komunal | + | − | **ambigu** | −0,0152 | bersyarat |
| Perampokan | + | + | naik | −0,0137 | **gagal** |
| Penganiayaan | + | ≈ 0 | naik | −0,0035 | **gagal** |

Hanya pencurian yang prediksinya tajam, dan itu terpenuhi. Divergensi terhadap *warga*: 0,095, SE bootstrap gempa 0,034.

Perampokan dan penganiayaan justru tempat kerangkanya **diuji**, bukan dikonfirmasi. Motif murni memprediksi keduanya ikut naik bersama pencurian. Keduanya tidak. Itulah yang menyingkirkan opportunity cost murni dan menyisakan lengan kapasitas bekerja.

## 3b. Tanda pada konflik berbalik — dan itu prediksinya

Karena kedua gaya berlawanan pada konflik komunal, **rata-rata menyembunyikan strukturnya**. Kerangka memprediksi tanda bersih bergantung pada seberapa banyak kapasitas yang dimiliki desa untuk hilang.

Datanya menunjukkan persis pembelahan itu. Penurunan menumpuk pada minoritas desa yang sudah pernah melaporkan konflik. Di sekitar **sembilan dari sepuluh desa terpapar tanpa riwayat konflik, keterpaparan justru menaikkan onset** 0,70 poin terhadap laju kontrafaktual 2,1 persen. Desa dengan gotong royong tinggi — yang punya lebih banyak untuk hilang — menunjukkan penurunan lebih tajam (−0,0324).

**Jadi judul yang jujur bukan "gempa menurunkan konflik komunal".** Di mayoritas desa terpapar, gempa menaikkannya. Yang turun adalah konflik di tempat yang memang sudah terorganisasi untuknya, dan rata-rata negatif karena penurunan itu besar.

Ini mengubah heterogenitas dari catatan robustness menjadi **uji utamanya**. Kalau respons konflik ternyata tidak menurun dalam kapasitas pra-guncangan, kerangkanya salah.

## 4. Bagaimana pola itu menyingkirkan penjelasan saingan

| Penjelasan saingan | Prediksinya | Kenapa gugur |
|---|---|---|
| **Motif murni** (opportunity cost saja) | pencurian **dan** perampokan naik bersama | perampokan tidak naik (CS −0,0032, p = 0,46) |
| **Ketertiban membaik secara umum** | semua kekacauan turun | pencurian naik tajam |
| **Depopulasi / pengungsian** | semua kategori turun | pencurian naik; log populasi hanya −0,0121 (SE 0,0055) |
| **Guncangan pelaporan** | proporsional terhadap level tiap item | batas ekuivalensi pada *warga* menutup lonjakan proporsional sebesar itu |
| **Polisi masuk** | kehadiran polisi naik | kehadiran pos polisi tidak naik |

---

## 5. Di mana kerangka ini patah — dan ini harus dinyatakan

Uji paling tajam yang dimungkinkan data justru **melawan** bacaan dwiguna.

Kalau kenaikan pencurian bekerja lewat ronda yang lumpuh, ia mestinya terkonsentrasi di desa **yang punya ronda untuk hilang**. Interaksi dengan keberadaan poskamling pada gelombang pra-keterpaparan terakhir — moderator yang sudah ditentukan sebelum guncangan:

- pencurian naik **7,2 poin** di desa **tanpa** pos
- pencurian naik **2,5 poin** di desa **yang punya** pos
- interaksi **−0,046**, p = 0,008, N = 14.380 pada 2.907 desa terpapar
- penurunan konflik komunal **tidak** bervariasi menurut penjagaan sebelumnya (p = 0,22)

**Arahnya terbalik dari prediksi.**

Dua tafsir tersisa dan data tidak memisahkannya: desa dengan pos memang lebih tangguh di setiap margin, **atau** kenaikan pencurian digerakkan pengungsian dan motif, bukan penjagaan yang ditarik.

Dua catatan melekat: ujinya teridentifikasi hanya dari desa terpapar (moderatornya tidak terdefinisi di desa lain), dan *poskamling* adalah program terkoordinasi negara sekaligus institusi desa (Barker 1998), sehingga keberadaannya memproksi penetrasi negara sekaligus kapasitas kolektif.

**Proksi kapasitas langsung juga lemah:** gotong royong tercatat hanya sejak 2018, kehadiran polisi tidak bergerak, dan pos keamanan menunjukkan tren sepanjang panel. Masing-masing pendek, datar, atau terkonfusi.

---

## 6. Status setiap klaim

| Klaim | Status |
|---|---|
| Guncangan merusak fisik dan menaikkan tekanan ekonomi | wajar secara teori, **tidak diukur langsung** di paper ini |
| Konflik komunal turun setelah keterpaparan | **teridentifikasi**, lolos uji tren paralel bersyarat |
| Pencurian naik pada desa dan gelombang yang sama | **teridentifikasi**, bertahan pada inferensi tingkat gempa |
| Komposisi bergeser, bukan tingkat | **teridentifikasi** — ini yang membawa paper |
| Penyebabnya kapasitas kolektif yang rusak | **belum teridentifikasi** — bacaan paling konsisten dengan komposisi, bukan channel yang terbukti |
| Motif ekonomi naik | **belum diuji** — Podes tidak mengamati ekonomi rumah tangga |

Rumusan `main.tex` sendiri: *"we report guardianship as the reading most consistent with the composition of crime, not as a channel we have identified."*

---

## 7. Heterogenitas yang sudah terlihat

Penurunan menumpuk pada minoritas desa yang sudah pernah melaporkan konflik. Di sekitar sembilan dari sepuluh desa terpapar tanpa riwayat konflik, keterpaparan justru **menaikkan** onset sebesar 0,70 poin terhadap laju kontrafaktual 2,1 persen.

Desa dengan partisipasi gotong royong tinggi menunjukkan penurunan konflik lebih tajam (−0,0324 pada FE provinsi×gelombang, rata-rata 0,863) — searah dengan bacaan kapasitas, dan salah satu dari sedikit bukti yang mendukungnya.

---

## 8. Apa yang akan menutup celahnya

Dua hal, dan keduanya belum dikerjakan.

**Sisi motif.** Butuh data rumah tangga: konsumsi, status kerja, pangsa pangan. Podes tidak mengamatinya. Tanpa ini, kenaikan motif tetap asumsi.

**Sisi kapasitas.** Butuh uji yang tidak bergantung pada proksi yang pendek, datar, atau tertren — moderator pra-guncangan yang lebih bersih daripada poskamling, yang tidak sekaligus memproksi penetrasi negara.

Sampai keduanya ada, klaim yang bisa dipertahankan adalah: **komposisi kekacauan bergeser, dan pergeserannya konsisten dengan input dwiguna yang rusak.** Bukan lebih dari itu.
