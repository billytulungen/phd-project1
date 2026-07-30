#!/usr/bin/env python3
"""
verif_D3_match_claims.py
------------------------
Cocokkan setiap klaim numerik main.tex terhadap nilai yang benar-benar muncul di
log Stata dan tabel yang diregenerasi. Keluarannya adalah daftar kerja: klaim mana
yang punya sumber, klaim mana yang tidak, dan untuk yang tidak, nilai terverifikasi
mana yang paling mungkin menjadi penggantinya.

Rantai:
  verif_D_extract_claims.py   -> claim_inventory.csv   (824 klaim dari main.tex)
  verif_D2_build_value_index  -> value_index.csv       (nilai dari log + tabel)
  verif_D3_match_claims.py    -> reconciliation.csv    <- ini

MENGAPA MEKANIS. Kebiasaan paling mahal dalam pekerjaan paper ini, tercatat tiga
kali dalam satu hari di quality_reports/2026-07-29_exporter_verification.md, adalah
memperbaiki satu instansi sebuah cacat dan meninggalkan saudaranya. 824 angka
melampaui kapasitas pemeriksaan mata. Skrip ini menyapu seluruh ruang nilai supaya
tidak ada instansi yang tertinggal.

TIGA KELAS PENCOCOKAN YANG TIDAK BOLEH DISAMAKAN
------------------------------------------------
1. EXACT      -- bentuk kanonik klaim identik dengan bentuk kanonik sumber.
2. ROUNDED    -- klaim adalah pembulatan sumber. Paper menulis 3-4 angka penting,
                 log lebih presisi: -0.0115 adalah pembulatan sah dari -0.011503.
                 Toleransi = setengah unit terakhir yang ditampilkan, bukan epsilon
                 sembarang, supaya -0.0115 TIDAK cocok dengan -0.0121.
3. VARIANT    -- cocok hanya setelah transformasi yang sah namun perlu dilihat
                 mata: skala persen (1.1 percent <-> -0.0115) atau tanda dibuang
                 (paper kadang menulis magnitudo). Ini TIDAK dilaporkan sebagai
                 MATCHED biasa. Ia diberi label sendiri justru supaya kelihatan.

Toleransi pembulatan adalah tempat false match paling mungkin lahir, karena itu
EXACT dicari lebih dulu dan AMBIGUOUS dilaporkan terpisah alih-alih dianggap cocok.

Input:  quality_reports/2026-07-27_claim_inventory.csv
        quality_reports/YYYY-MM-DD_value_index.csv
Output: quality_reports/YYYY-MM-DD_reconciliation.csv
"""

import argparse
import csv
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
QR = PROJECT_ROOT / "quality_reports"
DEFAULT_CLAIMS = QR / "2026-07-27_claim_inventory.csv"

# Berapa kandidat terdekat ditampilkan untuk klaim tanpa sumber. Prinsip
# "cetak state sebelum menambal": jangan menduga penggantinya dari pesan error,
# tampilkan nilai terverifikasi yang ada beserta asalnya.
N_NEAREST = 3


def to_float(norm: str):
    try:
        return float(norm)
    except (TypeError, ValueError):
        return None


def displayed_decimals(raw: str) -> int:
    """Jumlah desimal yang BENAR-BENAR ditulis paper, penentu toleransi."""
    m = re.search(r"\.(\d+)", raw.replace("$", ""))
    return len(m.group(1)) if m else 0


def tolerance(raw: str, kind: str) -> float:
    """Setengah unit terakhir yang ditampilkan.

    -0.0115 (4 desimal) -> 0.00005, jadi ia cocok dengan -0.011503 tetapi tidak
    dengan -0.0121. Untuk N tidak ada toleransi: jumlah observasi harus persis.
    """
    if kind == "sample_size":
        return 0.0
    d = displayed_decimals(raw)
    return 0.5 * (10 ** -d) if d else 0.5


def variants(v: float, kind: str):
    """Transformasi sah yang perlu dicoba, dengan labelnya.

    Klaim persen adalah alasan utama fungsi ini ada: "1.1 percent" dan koefisien
    -0.0115 di log adalah nilai yang sama dan tidak akan pernah cocok secara
    numerik tanpa penskalaan.
    """
    out = [(v, "")]
    if kind == "percent":
        out += [(v / 100.0, "percent/100"), (-v / 100.0, "-percent/100")]
    if v > 0:
        out.append((-v, "sign"))
    elif v < 0:
        out.append((abs(v), "sign"))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", required=True, help="value_index.csv dari verif_D2")
    ap.add_argument("--claims", default=str(DEFAULT_CLAIMS))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    claims = list(csv.DictReader(open(args.claims, encoding="utf-8")))
    index = list(csv.DictReader(open(args.index, encoding="utf-8")))
    if not index:
        raise SystemExit(
            "BERHENTI: value_index kosong. Setiap klaim akan tampak tidak punya "
            "sumber, yang merupakan hasil palsu, bukan temuan."
        )

    # Bentuk kanonik -> daftar sumber, dan daftar numerik untuk pencarian toleran.
    by_norm = defaultdict(list)
    numeric = []
    for r in index:
        by_norm[r["value_norm"]].append(r)
        f = to_float(r["value_norm"])
        if f is not None:
            numeric.append((f, r))
    numeric.sort(key=lambda t: t[0])

    # Klaim per kalimat, untuk mendeteksi angka turunan di Fase 4.
    per_sentence = defaultdict(list)
    for c in claims:
        per_sentence[c["sentence"]].append(c)

    rows = []
    for c in claims:
        raw, kind = c["value"], c["kind"]
        norm = _norm_claim(raw, kind)
        cf = to_float(norm)
        tol = tolerance(raw, kind)

        status, how, srcs, note = "UNMATCHED", "", [], ""

        # (1) EXACT
        if norm in by_norm:
            status, how, srcs = "MATCHED", "exact", by_norm[norm]

        # (2) ROUNDED / (3) VARIANT
        elif cf is not None:
            for cand, label in variants(cf, kind):
                hits = [r for f, r in numeric if abs(f - cand) <= tol]
                if not hits:
                    continue
                distinct = {r["value_norm"] for r in hits}
                if len(distinct) > 1:
                    # Tidak bisa ditentukan sumber mana yang dimaksud. Ini
                    # ambiguitas sungguhan, bukan kecocokan.
                    status = "AMBIGUOUS"
                    how = f"tol{'+' + label if label else ''}"
                    srcs = hits
                    note = f"{len(distinct)} nilai sumber berbeda dalam toleransi: " \
                           + ", ".join(sorted(distinct)[:5])
                else:
                    status = "MATCHED" if not label else "VARIANT"
                    how = "rounded" if not label else label
                    srcs = hits
                break

        # Klaim turunan: persen tanpa sumber langsung, tetapi kalimatnya memuat
        # dua klaim lain yang punya sumber (mis. "22 percent" = 0.0115/0.048).
        if status == "UNMATCHED" and kind == "percent":
            sibs = [s for s in per_sentence[c["sentence"]] if s["id"] != c["id"]]
            if len(sibs) >= 2:
                status = "DERIVED"
                note = "kandidat rasio turunan; verifikasi aritmetikanya, " \
                       "bukan keberadaan nilainya di log"

        nearest = ""
        if status in ("UNMATCHED", "AMBIGUOUS") and cf is not None:
            cands = sorted(numeric, key=lambda t: abs(t[0] - cf))[:N_NEAREST]
            nearest = " | ".join(
                f"{r['value_raw']} <- {r['source_file']}:{r['source_line']}"
                for _, r in cands
            )

        files = sorted({r["source_file"] for r in srcs})
        rows.append({
            "id": c["id"],
            "kind": kind,
            "value": raw,
            "value_norm": norm,
            "status": status,
            "match_type": how,
            "n_sources": len(srcs),
            "source_files": ", ".join(files[:4]) + ("  (+%d)" % (len(files) - 4) if len(files) > 4 else ""),
            "nearest_verified": nearest,
            "note": note,
            "in_appendix": c["in_appendix"],
            "sentence": c["sentence"][:300],
        })

    dest = Path(args.out) if args.out else (
        QR / f"{datetime.now():%Y-%m-%d}_reconciliation.csv"
    )
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # ---- ringkasan ----
    tally = defaultdict(int)
    for r in rows:
        tally[r["status"]] += 1
    total = len(rows)
    print(f"klaim diperiksa : {total:,}")
    for st in ("MATCHED", "VARIANT", "DERIVED", "AMBIGUOUS", "UNMATCHED"):
        n = tally[st]
        print(f"  {st:10s}: {n:>4}  ({n / total:5.1%})")
    print()
    mt = defaultdict(int)
    for r in rows:
        if r["match_type"]:
            mt[r["match_type"]] += 1
    if mt:
        print("cara cocok:")
        for k, n in sorted(mt.items(), key=lambda kv: -kv[1]):
            print(f"  {k:16s}: {n:>4}")
    print()
    print("KLAIM TANPA SUMBER (daftar kerja Fase 4):")
    todo = [r for r in rows if r["status"] in ("UNMATCHED", "AMBIGUOUS")]
    for r in todo[:40]:
        loc = "app" if r["in_appendix"] == "1" else "main"
        print(f"  #{r['id']:>4} [{loc}] {r['status']:9s} {r['kind']:11s} {r['value']}")
        if r["nearest_verified"]:
            print(f"        terdekat: {r['nearest_verified']}")
        if r["note"]:
            print(f"        catatan : {r['note']}")
    if len(todo) > 40:
        print(f"  ... dan {len(todo) - 40} lagi, lihat CSV")
    print(f"\ntersimpan       : {dest}")


def _norm_claim(raw: str, kind: str) -> str:
    """Normalisasi klaim dengan aturan yang sama seperti verif_D2 sisi sumber."""
    s = raw.strip().replace("$", "").replace("−", "-").replace("\\%", "%")
    s = re.sub(r"\s+", "", s)
    if kind == "sample_size":
        return re.sub(r"[^\d]", "", s)
    m = re.search(r"-?[\d.]+", s)
    if not m:
        return s
    try:
        v = float(m.group(0))
    except ValueError:
        return s
    out = f"{v:.10f}".rstrip("0").rstrip(".")
    return out if out not in ("", "-") else "0"


if __name__ == "__main__":
    main()
