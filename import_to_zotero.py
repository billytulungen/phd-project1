#!/usr/bin/env python3
"""
Import PDFs dari PhD Project/5. main literature ke Zotero.
- Skip PDF yang judulnya sudah ada di Zotero (fuzzy match)
- Tambah yang belum ada via connector/saveItems
- Laporan duplikat di Zotero (hapus manual via Zotero UI)
"""

import os
import re
import json
import time
import urllib.request
import urllib.error
from pathlib import Path
from difflib import SequenceMatcher

ZOTERO_LOCAL = "http://localhost:23119"
FOLDER = "/Users/billytulungen/Downloads/PhD Project/5. main literature"

# ─── Helpers ─────────────────────────────────────────────────────────────────

def normalize(s):
    s = s.lower()
    s = re.sub(r'[^a-z0-9\s]', '', s)
    return re.sub(r'\s+', ' ', s).strip()

def similar(a, b):
    return SequenceMatcher(None, a, b).ratio()

def zotero_get(path, params=None):
    url = f"{ZOTERO_LOCAL}/api/users/0{path}"
    if params:
        query = '&'.join(f"{k}={v}" for k, v in params.items())
        url += f"?{query}"
    req = urllib.request.Request(url, headers={"Zotero-API-Version": "3"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())

def zotero_post_connector(payload_dict):
    data = json.dumps(payload_dict).encode()
    req = urllib.request.Request(
        f"{ZOTERO_LOCAL}/connector/saveItems",
        data=data,
        headers={"Content-Type": "application/json", "X-Zotero-Version": "5.0"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code

# ─── Parse filename ───────────────────────────────────────────────────────────

def parse_filename(filepath):
    name = Path(filepath).stem
    folder_path = str(filepath)
    item_type = "book" if "0. book" in folder_path else "journalArticle"

    # Pattern 1: Author (Year) Title
    m = re.match(r'^(.+?)\s*\((\d{4})\)\s+(.+)$', name)
    if m:
        return {
            "itemType": item_type,
            "title": m.group(3).strip(),
            "date": m.group(2),
            "creators": parse_authors(m.group(1)),
        }

    # Pattern 2: Author - Title - Publisher Year (book)
    m = re.match(r'^(.+?)\s*-\s*(.+?)\s*-\s*.+?\s+(\d{4}).*$', name)
    if m:
        return {
            "itemType": "book",
            "title": m.group(2).strip(),
            "date": m.group(3),
            "creators": parse_authors(m.group(1)),
        }

    # Pattern 3: Author - Title Year
    m = re.match(r'^(.+?)\s*-\s*(.+?)\s+(\d{4}).*$', name)
    if m:
        return {
            "itemType": item_type,
            "title": m.group(2).strip(),
            "date": m.group(3),
            "creators": parse_authors(m.group(1)),
        }

    # Fallback
    return {"itemType": item_type, "title": name, "date": "", "creators": []}

def parse_authors(raw):
    raw = re.sub(r'\s+et\.?\s*al\.?', '', raw, flags=re.IGNORECASE).strip()
    if ' and ' in raw.lower():
        parts = re.split(r'\s+and\s+', raw, flags=re.IGNORECASE)
    elif raw.count(',') > 1:
        parts = [p.strip() for p in raw.split(',')]
    else:
        parts = [raw]

    creators = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        words = p.split()
        if len(words) >= 2:
            creators.append({"firstName": " ".join(words[:-1]),
                             "lastName": words[-1], "creatorType": "author"})
        elif words:
            creators.append({"name": words[0], "creatorType": "author"})
    return creators

# ─── Fetch existing Zotero data ───────────────────────────────────────────────

def fetch_all_top_items():
    print("Mengambil semua item dari Zotero...", flush=True)
    items = []
    start = 0
    while True:
        batch = zotero_get("/items/top", {"limit": "100", "start": str(start)})
        if not batch:
            break
        items.extend(batch)
        print(f"  {len(items)} items...", end='\r', flush=True)
        if len(batch) < 100:
            break
        start += 100
    print(f"\n  Total: {len(items)} top-level items di Zotero.")
    return items

# ─── Main ────────────────────────────────────────────────────────────────────

def main():
    # ── 1. Collect PDFs ──────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("STEP 1: Mengumpulkan PDF dari folder...")
    all_pdfs = []
    for root, _, files in os.walk(FOLDER):
        for f in sorted(files):
            if f.lower().endswith('.pdf'):
                all_pdfs.append(os.path.join(root, f))
    print(f"Ditemukan {len(all_pdfs)} PDF.")

    # Skip non-academic files
    SKIP_PATTERNS = ['proposal', 'disertasi', 'survey', 'ppt', 'slides',
                     'menulis', 'writing', 'result-id', 'sciencedirect']
    filtered_pdfs = []
    skipped_non_academic = []
    for p in all_pdfs:
        fname = Path(p).name.lower()
        if any(pat in fname for pat in SKIP_PATTERNS):
            skipped_non_academic.append(Path(p).name)
        else:
            filtered_pdfs.append(p)
    print(f"  {len(filtered_pdfs)} PDF akademik (skip {len(skipped_non_academic)} non-akademik)")

    # ── 2. Fetch Zotero items ────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("STEP 2: Mengambil item dari Zotero...")
    existing_items = fetch_all_top_items()
    existing_norm = {normalize(item['data'].get('title', '')): item['key']
                     for item in existing_items if item['data'].get('title')}

    # ── 3. Find duplicates in Zotero (by title) ───────────────────────────────
    print(f"\n{'='*60}")
    print("STEP 3: Mencari duplikat di Zotero...")
    seen_titles = {}
    dup_keys = []
    for item in existing_items:
        t = normalize(item['data'].get('title', ''))
        if not t:
            continue
        if t in seen_titles:
            dup_keys.append(item['key'])
        else:
            seen_titles[t] = item['key']

    if dup_keys:
        print(f"  DITEMUKAN {len(dup_keys)} item duplikat di Zotero.")
        print("  Keys duplikat (hapus manual di Zotero):")
        for k in dup_keys:
            print(f"    {k}")
    else:
        print("  Tidak ada duplikat di Zotero.")

    # ── 4. Import new PDFs ───────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("STEP 4: Mengimpor PDF baru ke Zotero...")
    added = 0
    skipped = 0
    session_counter = 1000

    for i, pdf_path in enumerate(filtered_pdfs, 1):
        meta = parse_filename(pdf_path)
        title = meta['title']
        title_norm = normalize(title)

        # Exact match check
        if title_norm in existing_norm:
            skipped += 1
            continue

        # Fuzzy match check (>88% similarity)
        is_dup = False
        if len(title_norm) > 15:
            for et in existing_norm:
                if len(et) > 15 and similar(title_norm, et) > 0.88:
                    is_dup = True
                    break
        if is_dup:
            skipped += 1
            continue

        # Add to Zotero
        print(f"  [{i}/{len(filtered_pdfs)}] + {title[:70]}")
        item_payload = {
            "itemType": meta["itemType"],
            "title": meta["title"],
            "creators": meta["creators"],
            "url": f"file://{pdf_path}",
        }
        if meta.get("date"):
            item_payload["date"] = meta["date"]

        payload = {
            "sessionID": f"import_session_{session_counter}",
            "items": [item_payload]
        }
        session_counter += 1

        status = zotero_post_connector(payload)
        if status in (200, 201):
            added += 1
            existing_norm[title_norm] = "NEW"
        else:
            print(f"    ERROR status {status}")
        time.sleep(0.3)

    # ── Summary ──────────────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("SELESAI!")
    print(f"  Ditambahkan  : {added} item baru ke Zotero")
    print(f"  Sudah ada    : {skipped} PDF (skip)")
    print(f"  Non-akademik : {len(skipped_non_academic)} PDF (skip)")
    if dup_keys:
        print(f"\n  AKSI DIPERLUKAN - Duplikat di Zotero ({len(dup_keys)} item):")
        print("  Buka Zotero → klik kanan pada item → Delete (atau pakai")
        print("  Edit > Find Duplicates untuk merge otomatis)")
        print("  Keys:", ', '.join(dup_keys[:10]))
    print()

    # Cleanup notice for test items
    print("  NOTE: Ada 2 test item yang perlu dihapus manual di Zotero:")
    print("    - '__TEST_ITEM_DO_NOT_KEEP__' (key: KGJ4G57G)")
    print("    - '__TEST_WITH_ATTACHMENT__'  (key: 97D26ZEK)")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
