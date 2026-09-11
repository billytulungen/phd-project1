"""Pindai perintah Stata untuk pola yang salah secara diam-diam.

Setiap pola di bawah pernah benar-benar terjadi di proyek ini dan lolos karena
do-filenya tetap keluar rc=0. Yang dicari bukan sintaks yang gagal, melainkan
sintaks yang berhasil sambil menghasilkan angka yang salah.
"""
import re, sys, pathlib

ROOT = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
SKIP = ("_archive", "promoter_report", ".bak")

def lines_of(p):
    txt = p.read_text(encoding="utf-8", errors="ignore").split("\n")
    return [(i + 1, l) for i, l in enumerate(txt)]

EST = (r"(reghdfe|regress|areg|xtreg|csdid|csdid_estat|ppmlhdfe|poisson|logit"
       r"|xtlogit|clogit|ivreghdfe|boottest|honestdid|eventstudyinteract"
       r"|estat|margins)")
findings = []

def add(sev, code, p, ln, msg):
    findings.append((sev, code, str(p).split("1. dofiles/")[-1], ln, msg))

for p in sorted(ROOT.rglob("*.do")):
    if any(s in str(p) for s in SKIP):
        continue
    L = lines_of(p)
    for k, (ln, raw) in enumerate(L):
        s = raw.strip()
        if s.startswith("*") or s.startswith("//"):
            continue

        # 1. capture <estimasi> lalu pakai _b[] tanpa memeriksa _rc lebih dulu
        # `capture noisily <est>` adalah ejaan yang PALING SERING dipakai di
        # proyek ini, 187 kemunculan di do-file hidup, dan versi pertama pola
        # ini tidak mengenalinya sama sekali. Akibatnya satu cacat nyata lolos:
        # 29_covtrends_nb2005.do memanggil `capture noisily csdid_estat event`
        # lalu membaca r(table) tanpa cek _rc, sehingga kegagalan satu luaran
        # akan mem-post matriks luaran SEBELUMNYA dengan nama yang baru.
        if re.match(r"^cap(ture)?\s+(noi(sily)?\s+)?(qui(etly)?\s+)?"
                    r"(noi(sily)?\s+)?" + EST, s):
            checked = False
            for ln2, r2 in L[k + 1:k + 9]:
                t = r2.strip()
                # Baris komentar harus dilewati. Tanpa ini, komentar yang MENYEBUT
                # r(table) terdeteksi sebagai pemakaian r(table); persis terjadi
                # ketika catatan penjelas ditambahkan di 29_covtrends.
                if t.startswith("*") or t.startswith("//"):
                    continue
                if re.search(r"_rc", t):
                    checked = True
                    break
                if re.search(r"_b\[|_se\[|e\(N\)|r\(table\)", t):
                    add("TINGGI", "A", p, ln2,
                        "pakai _b[]/_se[] sesudah `capture` estimasi tanpa cek _rc: "
                        "kalau gagal, nilainya dari estimasi SEBELUMNYA")
                    break
            del checked

        # 2. estimates restore lalu r(table) -> r(table) kosong sesudah restore
        if re.match(r"^(est|estimates)\s+restore", s):
            for ln2, r2 in L[k + 1:k + 4]:
                if "r(table)" in r2:
                    add("TINGGI", "B", p, ln2,
                        "r(table) sesudah `estimates restore` mengembalikan matriks kosong")
                    break

        # 3. _rc dipakai sesudah perintah yang TIDAK di-capture -> _rc warisan
        #
        # Versi pertama membaca baris tepat sebelumnya dan itu keliru: perintah
        # Stata sering dipecah dengan `///`, sehingga baris sebelumnya adalah
        # SAMBUNGAN, bukan awal perintah. Diukur 2026-09-10: 117 temuan, hampir
        # semuanya positif palsu jenis itu. Sekarang penelusuran mundur melewati
        # setiap baris yang merupakan sambungan sampai menemukan awal perintah.
        if re.search(r"_rc\s*==\s*0|if\s+!_rc|if\s+_rc", s):
            prev = None
            j = k - 1
            while j >= 0:
                t = L[j][1].strip()
                if not t or t.startswith("*") or t.startswith("//"):
                    j -= 1
                    continue
                # kalau baris SEBELUM t berakhir "///", maka t hanya sambungan
                m2 = j - 1
                while m2 >= 0 and (not L[m2][1].strip() or L[m2][1].strip().startswith("*")):
                    m2 -= 1
                # `///` boleh diikuti komentar sebaris, jadi jangan pakai endswith
                if m2 >= 0 and "///" in L[m2][1]:
                    j -= 1
                    continue
                prev = t
                break
            # awalan `qui:` / `quietly:` / `qui ` sah mendahului `capture`
            prefix = r"^(qui(etly)?\s*:?\s*)*"
            if prev and not re.match(prefix + r"cap(ture)?\b", prev):
                if not re.search(r"^\}|^\{|^else|^if\b|^local|^scalar|^di\b|^display", prev):
                    add("SEDANG", "C", p, ln,
                        f"_rc dibaca sesudah perintah tanpa `capture` (`{prev[:44]}`): nilainya warisan")

        # 4. capture drop dengan >1 variabel -> gagal semua kalau satu tak ada
        # Komentar sebaris `//` harus dibuang dulu: tanpa itu setiap kata di
        # komentar terhitung sebagai nama variabel. Diukur 2026-09-10: satu dari
        # empat sisa temuan adalah `cap drop lag_frame  // drop the frlink ...`
        # yang dilaporkan sebagai tujuh variabel.
        s_nc = re.split(r"\s//+", s)[0].strip()
        m = re.match(r"^cap(ture)?\s+drop\s+(.+)$", s_nc)
        if m:
            body = m.group(2)
            vs = [v for v in body.split() if not v.startswith("_all")]
            if len(vs) > 1 and "*" not in body and "///" not in body:
                add("RENDAH", "D", p, ln,
                    f"`capture drop` {len(vs)} variabel sekaligus ({' '.join(vs[:4])}...): "
                    "kalau satu tak ada, TIDAK ADA yang terbuang")

        # 5. reghdfe tanpa vce()
        if re.match(r"^(qui(etly)?\s+)?(cap(ture)?\s+)?(qui(etly)?\s+)?reghdfe\b", s):
            blk = s
            j = k
            while blk.rstrip().endswith("///") and j + 1 < len(L):
                j += 1
                blk += " " + L[j][1].strip()
            # Hanya bermasalah kalau SE-nya BENAR-BENAR dipakai. Pola sah yang
            # sering muncul: `reghdfe D ..., residuals()` semata untuk mengukur
            # sisa varians perlakuan, dan regresi di dalam loop permutasi yang
            # hanya mengambil titik estimasi. Diukur 2026-09-10: dari 28 temuan
            # versi pertama, 24 adalah dua pola itu.
            if "vce(" not in blk and "cluster(" not in blk:
                uses_se = False
                if "residuals(" not in blk:
                    for _, r3 in L[j + 1:j + 8]:
                        t3 = r3.strip()
                        if re.match(r"^(qui(etly)?\s+)?(cap(ture)?\s+)?" + EST, t3):
                            break
                        if re.search(r"_se\[|esttab|eststo|estadd|r\(table\)", t3):
                            uses_se = True
                            break
                if uses_se:
                    add("TINGGI", "E", p, ln,
                        "reghdfe tanpa vce()/cluster() dan SE-nya dipakai: default homoskedastik")

        # 6. lag PODES lewat operator deret waktu (gelombang tidak berjarak sama)
        if re.search(r"(?<![A-Za-z0-9_])L[0-9]*\.[a-z_]+", s) and not s.startswith("local"):
            add("TINGGI", "F", p, ln, "operator lag L. pada data PODES: gelombang tidak berjarak sama")

        # 7. mmi_mean masuk regresi tanpa lag
        if re.match(r"^(qui(etly)?\s+)?(cap(ture)?\s+)?" + EST, s) and re.search(r"\bmmi_mean\b", s):
            add("TINGGI", "G", p, ln, "mmi_mean masuk estimasi tanpa lag")

order = {"TINGGI": 0, "SEDANG": 1, "RENDAH": 2}
findings.sort(key=lambda f: (order[f[0]], f[1], f[2], f[3]))
by = {}
for sev, code, f, ln, msg in findings:
    by.setdefault((sev, code), []).append((f, ln, msg))
NAMES = {"A": "_b[] sesudah capture tanpa cek _rc", "B": "r(table) sesudah estimates restore",
         "C": "_rc warisan", "D": "capture drop jamak", "E": "reghdfe tanpa vce()",
         "F": "operator lag L. pada PODES", "G": "mmi_mean tanpa lag"}
print("=" * 78)
print("PINDAI PERINTAH STATA")
print("=" * 78)
for (sev, code), rows in by.items():
    print(f"\n[{sev}] {code}. {NAMES[code]}  ({len(rows)})")
    for f, ln, msg in rows[:14]:
        print(f"   {f}:{ln}")
        print(f"      {msg}")
    if len(rows) > 14:
        print(f"   ... dan {len(rows)-14} lagi")
print("\n" + "-" * 78)
hi = sum(len(v) for (s, _), v in by.items() if s == "TINGGI")
print(f"TINGGI={hi}  total={len(findings)}")
if hi:
    print("\nGERBANG GAGAL: perbaiki temuan TINGGI sebelum mempercayai tabel mana pun.")
# Hanya TINGGI yang menjatuhkan run. SEDANG dan RENDAH adalah bahaya laten:
# nyata, tetapi tidak mengubah angka selama variabelnya memang ada.
#
# JANGAN perbaiki temuan D secara membabi buta. Kalau `capture drop a b c`
# selama ini GAGAL seluruhnya karena satu variabel tidak ada, maka a dan c
# selamat, dan kode di hilirnya mungkin bergantung pada keduanya selamat.
# Memecah baris itu membuat a dan c benar-benar terbuang, yaitu MENGUBAH
# perilaku, bukan memperbaikinya. Periksa dulu apakah variabelnya memang ada
# di titik itu; kalau ada, pemecahan aman dan setara.
sys.exit(1 if hi else 0)
