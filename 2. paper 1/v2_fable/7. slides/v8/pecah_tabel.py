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

# D223: Indonesian number format for the slides (decimal comma, thousands point); values come unchanged from r06.
import re  # noqa: E402
out = []
for line in Path("angka_v8.tex").read_text().splitlines():
    m = re.match(r"(\\newcommand\{\\V[A-Za-z]+\}\{)(.*)(\})$", line)
    if not m:
        out.append(line)
        continue
    v = re.sub(r"(\d),(\d{3})(?!\d)", r"\1@\2", m.group(2))
    v = re.sub(r"(\d)\.(\d)", r"\1{,}\2", v).replace("@", ".")
    out.append(m.group(1) + v + m.group(3))
Path("angka_id.tex").write_text("\n".join(out) + "\n")
print("angka_id.tex", len(out))

# D223: decorative seismograph trace for the title, section and closing slides (deterministic, no data).
import numpy as np  # noqa: E402
x = np.linspace(0, 16, 700)
amp = (0.05 + 1.15 * np.exp(-((x - 10.4) ** 2) / 0.35) + 0.55 * np.exp(-((x - 11.6) ** 2) / 0.9)
       + 0.25 * np.exp(-((x - 13.4) ** 2) / 1.6) + 0.18 * np.exp(-((x - 4.2) ** 2) / 0.25))
rng = np.random.default_rng(7)
y = amp * np.sin(x * 71.6) * np.cos(x * 22.7) * (0.75 + 0.25 * rng.random(len(x)))
Path("seismograf.tex").write_text("\\def\\seisplot{" + " ".join(f"({a:.3f},{b:.3f})" for a, b in zip(x, y)) + "}\n")
print("seismograf.tex", len(x))
