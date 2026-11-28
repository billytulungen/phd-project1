"""Build main_anon.tex and appendix_anon.tex from main.tex / appendix.tex.
Line map: every line of the reference pair (named source, its anonymised version) that differs is replaced;
the appendix title page drops the author; cross-document links point to the anonymous twin."""
import difflib
import sys
from pathlib import Path

ref_src, ref_anon = (Path(a).read_text().split("\n") for a in sys.argv[1:3])
sm = difflib.SequenceMatcher(None, ref_src, ref_anon, autojunk=False)
mp = {}
for t, i1, i2, j1, j2 in sm.get_opcodes():
    if t == "replace" and i2 - i1 == j2 - j1:
        for k in range(i2 - i1):
            mp[ref_src[i1 + k]] = ref_anon[j1 + k]
for name, other in (("main", "appendix"), ("appendix", "main")):
    lines = Path(f"{name}.tex").read_text().split("\n")
    out = [mp.get(l, l) for l in lines]
    txt = "\n".join(out).replace(f"\\externaldocument{{{other}}}", f"\\externaldocument{{{other}_anon}}")
    txt = txt.replace("\\author{Billy Thandy Tulungen}", "\\author{Anonymous submission}")
    assert "Tulungen" not in txt and "author's" not in txt, name
    Path(f"{name}_anon.tex").write_text(txt)
    print(name, "anon lines mapped:", sum(l in mp for l in lines))
