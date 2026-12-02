"""pecah_tabel.py: split tab_v8_utama.tex (r06) into Panel A and Panel B slide tables; no number is typed here (D210)."""
from pathlib import Path
L = Path("tab_v8_utama.tex").read_text().splitlines()
head_end = next(i for i, l in enumerate(L) if "Panel A." in l)
pb = next(i for i, l in enumerate(L) if "Panel B." in l)
foot = next(i for i, l in enumerate(L) if l.strip() == "\\midrule" and i > pb)
head, A, B, F = L[:head_end], L[head_end:pb], L[pb:foot], L[foot:]
for nm, body in (("A", A), ("B", B)):
    Path(f"tab_utama_{nm}.tex").write_text("\n".join(head + body + F) + "\n")
print("split", len(A), len(B), len(F))
