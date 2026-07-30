#!/usr/bin/env python3
"""
verif_D3_match_claims.py
------------------------
Cocokkan setiap klaim numerik main.tex terhadap nilai yang benar-benar muncul di
log Stata dan tabel yang diregenerasi, lalu laporkan status per klaim beserta
tingkat kesalahan positif yang terukur.

Rantai:
  verif_D_extract_claims.py   -> claim_inventory.csv  (824 klaim dari main.tex)
  verif_D2_build_value_index  -> value_index.csv      (nilai dari log + tabel)
  verif_D3_match_claims.py    -> reconciliation.csv   <- ini

===========================================================================
MENGAPA PENCOCOKAN NILAI TUNGGAL DITOLAK (diukur, bukan diduga, 2026-07-30)
===========================================================================
Rancangan pertama skrip ini mencari tiap nilai klaim di seluruh index. Uji
placebo, yaitu mengambil nilai 4-desimal acak yang plausibel namun BUKAN dari
paper lalu menghitung berapa yang tetap menemukan "sumber":

    nilai tunggal, index penuh, 4-desimal          32.8% cocok kebetulan
    nilai tunggal, index penuh, 3-desimal          85.4%
    nilai tunggal, hanya sel tabel, 4-desimal      15.8%
    GABUNGAN koef+SE, jendela 25 baris, non-master  1.5%

Sebabnya kepadatan: index memuat 518 koefisien unik dalam ~1.200 slot 4-desimal
di rentang khas paper ini, okupansi 43%. Pada kepadatan itu "MATCHED" dari
pencarian nilai tunggal nyaris tidak membawa informasi, dan mencari EXACT lebih
dulu tidak menolong karena justru klaim 3-desimal yang paling gampang cocok
kebetulan. Membatasi ke sel tabel saja juga tidak cukup (15.8%).

Yang membuatnya valid adalah PENCOCOKAN GABUNGAN: klaim baru dianggap
terkonfirmasi bila ia DAN sekurang-kurangnya satu angka pendamping dari kalimat
yang sama ditemukan di satu jendela sumber yang sama. Sebuah koefisien yang
kebetulan cocok tidak akan membawa SE atau p-value yang benar di sebelahnya.
93% dari 824 klaim punya pendamping semacam itu.

SELURUH LOG AGREGATOR DIKELUARKAN, bukan hanya log master. Log master
(`00_master*.log`) mengagregasi output seluruh anaknya sehingga satu berkas memuat
1.418 nilai unik, dan "jendela yang sama" di dalamnya nyaris bukan batasan. Sifat
itu bukan milik master saja: batch runner ad-hoc (`_run_*_batch.log`) melakukan hal
yang sama untuk beberapa do-file sekaligus. Ditemukan 2026-07-30 saat rescreen,
ketika `_run_migrated_batch.log` (4 do-file) dan `_run_nocontrol_batch.log` (2
do-file) masuk index dan lolos pengecualian yang hanya mencocokkan `00_master`.
Membuang keduanya tidak menghilangkan nilai apa pun, karena setiap anak menulis
log sendiri lewat `log using`-nya masing-masing.

KONSEKUENSINYA UNTUK PEMBACAAN HASIL
  CONFIRMED   klaim + pendamping cocok di satu jendela. Kesalahan positif ~1.5%.
  WEAK        hanya nilainya sendiri yang ditemukan. INI BUKAN KONFIRMASI:
              kesalahan positif 16-33%. Perlu dibaca manusia.
  UNMATCHED   tidak ditemukan sama sekali.
  DERIVED     angka turunan (mis. rasio); verifikasi aritmetikanya, bukan
              keberadaannya di log.
  AMBIGUOUS   beberapa nilai sumber berbeda jatuh dalam toleransi.

Input:  quality_reports/*_claim_inventory.csv  (TERBARU; lihat latest_claims())
        quality_reports/YYYY-MM-DD_value_index.csv
Output: quality_reports/YYYY-MM-DD_reconciliation.csv
"""

import argparse
import csv
import random
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
QR = PROJECT_ROOT / "quality_reports"
MAIN_TEX = PROJECT_ROOT / "6. paper" / "main.tex"


def latest_claims() -> Path:
    """Inventory klaim terbaru menurut tanggal di nama berkasnya.

    Sebelumnya nilai ini di-hardcode ke `2026-07-27_claim_inventory.csv`. Ketika
    `verif_D_extract_claims.py` diperluas 2026-07-30 (pola `sample_size` menerima
    bentuk LaTeX `{,}`) ia mulai menulis inventory bertanggal baru, dan D3 diam-diam
    terus menyaring yang lama. Akibatnya 20 klaim N yang justru menjadi alasan
    perluasan itu tidak pernah dicocokkan, termasuk `222{,}335`, N TWFE yang dikutip
    di badan utama. Kegagalan itu tanpa gejala: skrip tetap rc=0 dan tetap mencetak
    ringkasan yang terlihat wajar. Karena itu berkasnya dipilih, bukan ditulis tetap.
    """
    found = sorted(QR.glob("*_claim_inventory.csv"))
    if not found:
        raise SystemExit(
            f"BERHENTI: tidak ada *_claim_inventory.csv di {QR}. "
            "Jalankan verif_D_extract_claims.py lebih dulu."
        )
    return found[-1]

WINDOW_LINES = 25    # tinggi jendela kedekatan di log; satu blok output regresi
COMPANION_CHARS = 150  # jarak maksimum sebuah pendamping dalam kalimat
N_NEAREST = 3
PLACEBO_DRAWS = 4000


# ---------------------------------------------------------------------------
# normalisasi (harus sepadan dengan verif_D2_build_value_index.py)
# ---------------------------------------------------------------------------
def to_float(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def norm_claim(raw: str, kind: str) -> str:
    s = raw.strip().replace("$", "").replace("−", "-").replace("\\%", "%")
    s = re.sub(r"\s+", "", s)
    if kind == "sample_size":
        return re.sub(r"[^\d]", "", s)
    m = re.search(r"-?[\d.]+", s)
    if not m:
        return s
    v = to_float(m.group(0))
    if v is None:
        return s
    out = f"{v:.10f}".rstrip("0").rstrip(".")
    return out if out not in ("", "-") else "0"


def displayed_decimals(raw: str) -> int:
    m = re.search(r"\.(\d+)", raw.replace("$", ""))
    return len(m.group(1)) if m else 0


def tolerance(raw: str, kind: str) -> float:
    """Setengah unit terakhir yang ditampilkan paper.

    -0.0115 (4 desimal) -> 0.00005: cocok dengan -0.011503, tidak dengan -0.0121.
    N harus persis; tidak ada toleransi untuk jumlah observasi.
    """
    if kind == "sample_size":
        return 0.0
    d = displayed_decimals(raw)
    return 0.5 * (10 ** -d) if d else 0.5


def candidates(raw: str, kind: str):
    """Nilai numerik yang sah untuk sebuah klaim: (nilai, skala_toleransi, label).

    Klaim persen adalah alasan utama fungsi ini ada: "1.1 percent" dan koefisien
    -0.0115 di log adalah besaran yang sama dan tak akan pernah cocok tanpa
    penskalaan.

    SKALA TOLERANSI IKUT DITRANSFORMASI. Ini bukan hiasan. Pada versi pertama,
    kandidat 0.048 (dari "4.8 percent") diuji dengan toleransi 0.05, yang berasal
    dari satu desimal pada angka 4.8. Jendelanya menjadi +-0.05 di sekitar 0.048,
    sehingga hampir setiap koefisien di index masuk dan 86 klaim dilaporkan
    AMBIGUOUS tanpa sebab. Toleransi harus diskalakan bersama nilainya.
    """
    v = to_float(norm_claim(raw, kind))
    if v is None:
        return []
    out = [(v, 1.0, "")]
    if kind == "percent":
        out += [(v / 100.0, 0.01, "percent/100"),
                (-v / 100.0, 0.01, "-percent/100")]
    out.append((-v, 1.0, "sign"))
    return out


def round_prose_tol(raw: str, kind: str) -> float:
    """Toleransi tambahan untuk angka bulat dalam prosa.

    "approximately 68,000 villages" adalah pembulatan sah dari 67,932, bukan klaim
    stale. Tanpa aturan ini setiap angka bulat dalam prosa masuk daftar kerja dan
    menenggelamkan cacat yang sungguhan. Hanya berlaku bila angkanya memang ditulis
    bulat (berakhir >=2 nol), dan hanya sampai setengah unit pembulatannya.
    """
    if kind != "sample_size":
        return 0.0
    digits = re.sub(r"[^\d]", "", raw)
    m = re.search(r"(0{2,})$", digits)
    if not m:
        return 0.0
    return 0.5 * (10 ** len(m.group(1)))


# ---------------------------------------------------------------------------
def is_aggregator(src: str) -> bool:
    """Berkas yang menampung output banyak do-file sekaligus.

    Bukan hanya master: batch runner ad-hoc `_run_*_batch.do` memakai satu
    `log using` untuk seluruh anaknya, sehingga jendela kedekatan di dalamnya
    tidak lagi berarti "dilaporkan bersama". Anaknya punya log sendiri, jadi
    tidak ada nilai yang hilang.
    """
    return src.startswith("00_master") or (
        src.startswith("_run_") and src.endswith("_batch.log")
    )


def build_windows(index_rows):
    """Kelompokkan nilai sumber menjadi jendela kedekatan.

    Log: (berkas, blok WINDOW_LINES baris). Tabel .tex: satu berkas satu jendela,
    karena tabel memang kecil dan seluruh selnya memang dilaporkan bersama.
    Log agregator dibuang; lihat catatan di docstring.
    """
    win = defaultdict(list)
    for r in index_rows:
        src = r["source_file"]
        if is_aggregator(src):
            continue
        v = to_float(r["value_norm"])
        if v is None:
            continue
        if src.endswith(".tex"):
            key = (src, -1)
        else:
            key = (src, int(r["source_line"]) // WINDOW_LINES)
        win[key].append((v, r))
    return win


def eff_tol(raw: str, kind: str, scale: float) -> float:
    """Toleransi efektif sebuah kandidat, sudah diskalakan bersama nilainya."""
    base = max(tolerance(raw, kind), round_prose_tol(raw, kind))
    return base * abs(scale)


def source_half_unit(value_raw: str) -> float:
    """Setengah unit terakhir yang ditampilkan SUMBER.

    Diperlukan karena presisi tampilan kedua sisi bisa berbeda, dan toleransi harus
    memakai yang lebih kasar. Log Stata sering mencetak 3 desimal (%8.3f) sementara
    paper menulis 4. Sumber "-0.034" sesungguhnya berarti rentang [-0.0345, -0.0335],
    yang MEMUAT klaim -0.0339: keduanya angka yang sama pada presisi berbeda.

    Tanpa aturan ini, 20 dari 26 klaim "tanpa sumber" pada run pertama 2026-07-30
    sesungguhnya cocok dan hanya berbeda digit terakhir (-0.0161 vs -0.0160,
    -0.0191 vs -0.019, 0.0612 vs 0.061). Melaporkannya sebagai stale akan menjadi
    temuan palsu, yang lebih merugikan daripada tidak memeriksa.
    """
    m = re.search(r"\.(\d+)", value_raw.replace("$", ""))
    return 0.5 * (10 ** -len(m.group(1))) if m else 0.5


def hits_in(window_vals, target: float, tol: float, loose: bool = False):
    """Cocokkan nilai dalam satu jendela.

    loose=False  toleransi HANYA dari presisi klaim. Standar konfirmasi; ketat.
    loose=True   toleransi memakai yang lebih kasar dari kedua sisi, sehingga
                 sumber 3-desimal "-0.034" menerima klaim 4-desimal "-0.0339".

    Kedua jalur dipakai berurutan, tidak dilebur. Melebur keduanya pernah dicoba
    2026-07-30 dan menaikkan konfirmasi ke 78% sambil menaikkan kesalahan positif
    dari 2.2% ke 23%: labelnya jadi hampir tanpa isi. Dipisah, klaim yang cocok
    ketat tetap bernilai 2.2%, dan klaim yang hanya cocok pada presisi sumber
    dilaporkan sendiri dengan angka placebo-nya sendiri.
    """
    if not loose:
        return [r for v, r in window_vals if abs(v - target) <= tol]
    return [r for v, r in window_vals
            if abs(v - target) <= max(tol, source_half_unit(r["value_raw"]))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", required=True)
    ap.add_argument("--claims", default=None,
                    help="Inventory klaim. Kosong = yang terbaru di quality_reports/.")
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-placebo", action="store_true",
                    help="Lewati uji placebo. Tidak disarankan: tanpa angka itu "
                         "pembaca tidak tahu arti 'CONFIRMED'.")
    args = ap.parse_args()

    claims_path = Path(args.claims) if args.claims else latest_claims()

    # Inventory yang lebih tua daripada main.tex berarti klaim yang baru ditulis
    # atau disunting tidak ikut disaring, dan itu tidak terlihat dari hasilnya.
    if MAIN_TEX.exists() and claims_path.stat().st_mtime < MAIN_TEX.stat().st_mtime:
        raise SystemExit(
            f"BERHENTI: {claims_path.name} lebih tua daripada main.tex "
            f"({datetime.fromtimestamp(claims_path.stat().st_mtime):%Y-%m-%d %H:%M} "
            f"< {datetime.fromtimestamp(MAIN_TEX.stat().st_mtime):%Y-%m-%d %H:%M}). "
            "Klaim yang disunting setelah ekstraksi tidak akan disaring. "
            "Jalankan verif_D_extract_claims.py lebih dulu."
        )

    print(f"inventory klaim   : {claims_path.name}")
    claims = list(csv.DictReader(open(claims_path, encoding="utf-8")))
    index = list(csv.DictReader(open(args.index, encoding="utf-8")))
    if not index:
        raise SystemExit(
            "BERHENTI: value_index kosong. Setiap klaim akan tampak tanpa sumber, "
            "dan itu hasil palsu, bukan temuan."
        )

    windows = build_windows(index)
    all_numeric = [(v, r) for vals in windows.values() for v, r in vals]

    # pendamping: klaim lain di kalimat yang sama, dalam jarak COMPANION_CHARS
    by_sentence = defaultdict(list)
    for c in claims:
        by_sentence[c["sentence"]].append(c)

    def companions_of(c):
        """Klaim lain di kalimat yang sama, dalam jarak COMPANION_CHARS.

        CACAT YANG DIPERBAIKI 2026-07-30 (ditemukan audit adversarial). Versi
        sebelumnya berbunyi `if pos < 0 or opos < 0 or abs(...) <= N`. Ketika posisi
        tidak ditemukan, `pos < 0` membuat syarat itu SELALU benar, sehingga SETIAP
        klaim lain di blok yang sama diterima sebagai pendamping.

        Itu bukan kasus langka. `verif_D_extract_claims.py` memotong kalimat di 400
        karakter dan pemisah kalimatnya hanya memecah di `[.!?]\\s+[A-Z\\\\$]`, pola
        yang nyaris tidak pernah muncul di dalam blok `\\begin{table}`. Akibatnya satu
        blok tabel LaTeX menjadi satu "kalimat" raksasa, dan nilai yang letaknya
        melewati karakter ke-400 mendapat pos = -1.

        Terukur: 261 dari 824 klaim (31,7%) mengalaminya, rata-rata pendampingnya
        22,9 lawan 2,7 pada klaim yang posisinya ketemu, dan 206 konfirmasi bersandar
        pada lebih dari 10 pendamping. Satu cocok palsu terverifikasi: klaim #384
        (`0.090`, p-value baris kohort G7 pada tabel ATT kelompok) "dikonfirmasi"
        lewat 47 pendamping dari `08_sutva_estimate_nb2005.log`, do-file yang sama
        sekali tidak memproduksi tabel itu.

        Sekarang posisi yang tidak diketahui berarti TIDAK ADA pendamping, bukan
        semua pendamping. Klaim yang kehilangan konfirmasi karenanya turun ke WEAK
        dan masuk daftar baca manusia, dan itu memang jawaban yang benar: konfirmasi
        yang tidak bisa didukung tidak boleh diklaim.
        """
        sent = c["sentence"]
        pos = sent.find(c["value"])
        if pos < 0:
            return []
        out = []
        for o in by_sentence[sent]:
            if o["id"] == c["id"]:
                continue
            opos = sent.find(o["value"])
            if opos >= 0 and abs(opos - pos) <= COMPANION_CHARS:
                out.append(o)
        return out

    def in_table_block(c):
        """Apakah 'kalimat' klaim ini sebenarnya potongan blok tabel LaTeX.

        Untuk klaim semacam ini, kedekatan karakter di dalam blok bukan bukti bahwa
        dua angka memang dilaporkan bersama, karena sel-sel tabel yang berjauhan
        secara logis bisa berdekatan secara tekstual. Ditandai agar pembaca laporan
        bisa memisahkannya, bukan dibuang diam-diam.
        """
        s = c["sentence"]
        return int(any(t in s for t in
                       (r"\begin{table}", r"\begin{tabular}", r"\caption{", r"\label{tab:")))

    rows = []
    for c in claims:
        raw, kind = c["value"], c["kind"]
        cands = candidates(raw, kind)
        comps = companions_of(c)

        best = None       # (n_companion_hits, key, label, hits, distinct)
        weak = None       # (key, label, hits, distinct)
        loose_used = False

        # Jalur 1 ketat, lalu jalur 2 yang menghormati presisi sumber. Berurutan,
        # supaya konfirmasi kuat tidak tercampur dengan yang hanya kompatibel.
        for loose in (False, True):
            for target, tscale, label in cands:
                tol = eff_tol(raw, kind, tscale)
                for key, vals in windows.items():
                    hits = hits_in(vals, target, tol, loose)
                    if not hits:
                        continue
                    distinct = {r["value_norm"] for r in hits}
                    # berapa pendamping juga hadir di jendela yang sama
                    n_comp = 0
                    for o in comps:
                        if any(hits_in(vals, ov, eff_tol(o["value"], o["kind"], os_), loose)
                               for ov, os_, _ in candidates(o["value"], o["kind"])):
                            n_comp += 1
                    if n_comp and (best is None or n_comp > best[0]):
                        best = (n_comp, key, label, hits, distinct)
                    if weak is None:
                        weak = (key, label, hits, distinct)
            if best:
                loose_used = loose
                break          # jalur ketat sudah cukup; jangan longgarkan

        if best:
            n_comp, key, label, hits, distinct = best
            if loose_used:
                status = "CONFIRMED_PRECISION"
            else:
                status = "CONFIRMED" if not label else "CONFIRMED_VARIANT"
            if len(distinct) > 1:
                status = "AMBIGUOUS"
            how = f"joint({n_comp} pendamping)" + (f"+{label}" if label else "") \
                  + ("+presisi-sumber" if loose_used else "")
            src = f"{key[0]}" + (f":~{key[1] * WINDOW_LINES}" if key[1] >= 0 else "")
            note = "" if len(distinct) == 1 else \
                f"{len(distinct)} nilai sumber berbeda dalam toleransi: {', '.join(sorted(distinct)[:5])}"
            n_src = len(hits)
        elif weak:
            key, label, hits, distinct = weak
            status = "WEAK"
            how = "nilai-tunggal" + (f"+{label}" if label else "")
            src = f"{key[0]}" + (f":~{key[1] * WINDOW_LINES}" if key[1] >= 0 else "")
            note = "BUKAN konfirmasi: tanpa pendamping, kesalahan positif 16-33%"
            n_src = len(hits)
        else:
            status, how, src, note, n_src = "UNMATCHED", "", "", "", 0

        # Tandai kecocokan yang bergantung pada pembulatan prosa, supaya tetap
        # kelihatan bahwa yang cocok adalah angka bulatnya, bukan nilai persisnya.
        if round_prose_tol(raw, kind) > 0 and status.startswith("CONFIRMED"):
            note = (note + "; " if note else "") + \
                "angka bulat prosa, cocok dalam setengah unit pembulatan"

        # angka turunan: persen tanpa sumber langsung tapi kalimatnya punya >=2 klaim lain
        if status == "UNMATCHED" and kind == "percent" and len(comps) >= 2:
            status = "DERIVED"
            note = "kandidat rasio turunan; verifikasi aritmetikanya, bukan keberadaannya di log"

        nearest = ""
        if status in ("UNMATCHED", "AMBIGUOUS", "WEAK"):
            cv = to_float(norm_claim(raw, kind))
            if cv is not None:
                near = sorted(all_numeric, key=lambda t: abs(t[0] - cv))[:N_NEAREST]
                nearest = " | ".join(
                    f"{r['value_raw']} <- {r['source_file']}:{r['source_line']}"
                    for _, r in near
                )

        rows.append({
            "id": c["id"], "kind": kind, "value": raw,
            "status": status, "match_type": how,
            "n_companions": len(comps), "n_source_hits": n_src,
            "source": src, "nearest_verified": nearest, "note": note,
            "in_table_block": in_table_block(c),
            "in_appendix": c["in_appendix"], "sentence": c["sentence"][:300],
        })

    dest = Path(args.out) if args.out else QR / f"{datetime.now():%Y-%m-%d}_reconciliation.csv"
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # ---- ringkasan ----
    tally = defaultdict(int)
    for r in rows:
        tally[r["status"]] += 1
    total = len(rows)
    print(f"klaim diperiksa   : {total:,}")
    for st in ("CONFIRMED", "CONFIRMED_VARIANT", "CONFIRMED_PRECISION",
               "DERIVED", "WEAK", "AMBIGUOUS", "UNMATCHED"):
        if tally[st]:
            print(f"  {st:20s}: {tally[st]:>4}  ({tally[st] / total:5.1%})")
    print(f"\njendela sumber    : {len(windows):,} (log agregator dikecualikan)")

    # rows masih di memori, jadi nilainya int 1, bukan string "1" seperti di CSV.
    intab = sum(1 for r in rows if r["in_table_block"] == 1)
    print(f"klaim yang 'kalimat'-nya blok tabel LaTeX, bukan prosa: {intab} "
          f"({intab / total:.1%}) -- kedekatan teks di sini bukan bukti dilaporkan bersama")

    if not args.no_placebo:
        pl = placebo(windows)
        print(f"\nUJI PLACEBO per bucket presisi (nilai acak yang BUKAN dari paper):")
        print(f"  {'desimal':>8}  {'CONFIRMED':>10}  {'…_PRECISION':>12}  {'WEAK':>8}")
        for dec in (4, 3, 2):
            j, l, s = pl[dec]
            print(f"  {dec:>8}  {j:>10.1%}  {l:>12.1%}  {s:>8.1%}")
        print("  Bucket yang berlaku untuk sebuah klaim = jumlah desimal yang ditulis")
        print("  paper. Hanya 43% klaim koefisien dan 2% p-value yang ditulis 4 desimal.")

    todo = [r for r in rows if r["status"] in ("UNMATCHED", "AMBIGUOUS", "WEAK")]
    print(f"\nPERLU DIBACA MANUSIA (Fase 4): {len(todo)}")
    for r in todo[:40]:
        loc = "app" if r["in_appendix"] == "1" else "main"
        print(f"  #{r['id']:>4} [{loc}] {r['status']:9s} {r['kind']:11s} {r['value']}")
        if r["nearest_verified"]:
            print(f"        terdekat: {r['nearest_verified']}")
    if len(todo) > 40:
        print(f"  ... dan {len(todo) - 40} lagi, lihat CSV")
    print(f"\ntersimpan         : {dest}")


def placebo(windows):
    """Ukur kesalahan positif dengan nilai acak yang bukan dari paper.

    Angka ini yang memberi arti pada label CONFIRMED dan WEAK. Dihitung ulang
    setiap kali, bukan dihardcode, karena kepadatan index berubah tiap run.

    Diukur PER BUCKET PRESISI, karena toleransi bergantung pada berapa desimal yang
    ditulis klaim: 4 desimal -> 0.00005, 3 -> 0.0005, 2 -> 0.005. Versi pertama skrip
    ini hanya mengundi 4 desimal dan melaporkan satu angka, padahal hanya 43% klaim
    koefisien dan 2% p-value yang ditulis 4 desimal. Audit adversarial 2026-07-30
    menunjukkan angka tunggal itu menggambarkan kasus paling sempit dan paling aman,
    bukan mayoritas pencocokan yang sungguh terjadi.

    Undian juga mencakup koefisien POSITIF (40% klaim nyata positif) dan rentang SE
    yang sesungguhnya, bukan hanya [0.002, 0.012].
    """
    random.seed(20260730)
    vals = list(windows.values())
    flat = [(v, r) for w in vals for v, r in w if -0.06 <= v <= 0.06]

    out = {}
    for dec in (4, 3, 2):
        tol = 0.5 * (10 ** -dec)
        hj = hl = hs = 0
        for _ in range(PLACEBO_DRAWS):
            a = round(random.uniform(-0.05, 0.05), dec)      # kedua tanda
            b = round(random.uniform(0.001, 0.05), dec)      # rentang SE nyata
            if any(hits_in(w, a, tol) and hits_in(w, b, tol) for w in vals):
                hj += 1
            if any(hits_in(w, a, tol, True) and hits_in(w, b, tol, True) for w in vals):
                hl += 1
            if hits_in(flat, a, tol):
                hs += 1
        n = PLACEBO_DRAWS
        out[dec] = (hj / n, hl / n, hs / n)
    return out


if __name__ == "__main__":
    main()
