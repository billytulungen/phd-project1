"""Prepare main.tex for pandoc -> docx: inline tables, resolve refs from main.aux, number captions,
move table/figure notes out of floats, swap PDF figures for PNG, tikz figure for a pre-rendered PNG."""
import re
import sys
from pathlib import Path

SRC = Path(sys.argv[1])          # v4_craft folder
OUT = Path(sys.argv[2])          # work folder
name = sys.argv[3] if len(sys.argv) > 3 else "main"
tex = (SRC / f"{name}.tex").read_text()
aux = (SRC / f"{name}.aux").read_text()
for extra in sys.argv[4:]:  # other documents whose labels are referenced (xr)
    aux += (SRC / f"{extra}.aux").read_text()

# 1. inline \input{tables/...}
def inl(m):
    p = SRC / (m.group(1) if m.group(1).endswith(".tex") else m.group(1) + ".tex")
    return p.read_text()
tex = re.sub(r"\\input\{(tables/[^}]+)\}", inl, tex)

# 2. label numbers
lab = {}
for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux):
    lab[m.group(1)] = m.group(2)

# 3. floats
FLOAT = re.compile(r"\\begin\{(table|figure|sidewaystable)\}(\[[^\]]*\])?(.*?)\\end\{\1\}", re.S)
figs = []


def grab_env(body, env):
    return re.findall(r"\\begin\{%s\}.*?\\end\{%s\}" % (env, env), body, re.S)


def balanced(s, start):
    """return content of {...} starting at index of '{'."""
    d = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0:
                return s[start + 1:i], i
    raise ValueError


def fl(m):
    kind, body = m.group(1), m.group(3)
    kind = "table" if kind == "sidewaystable" else kind
    lm = re.search(r"\\label\{([^}]+)\}", body)
    num = lab.get(lm.group(1), "?") if lm else "?"
    ci = body.find("\\caption{")
    cap = balanced(body, ci + 8)[0] if ci >= 0 else ""
    word = "Table" if kind == "table" else "Figure"
    notes = []
    for tn in grab_env(body, "tablenotes"):
        t = re.sub(r"\\(begin|end)\{tablenotes\}(\[[^\]]*\])?", "", tn)
        t = t.replace("\\footnotesize", "").replace("\\item", "")
        notes.append(t.strip())
    for mp in grab_env(body, "minipage"):
        t = re.sub(r"\\begin\{minipage\}\{[^}]*\}|\\end\{minipage\}", "", mp).replace("\\footnotesize", "")
        notes.append(t.strip())
    # footnotesize notes written as plain paragraphs after the tabular (no tablenotes/minipage)
    if kind == "table" and not notes:
        tail = body.split("\\end{tabular}")[-1]
        tail = re.sub(r"\\end\{threeparttable\}|\\footnotesize|\\label\{[^}]*\}|\\caption\{.*", "", tail, flags=re.S)
        if tail.strip():
            notes.append(tail.strip())
    out = [f"\\begin{{{kind}}}", f"\\caption{{{word} {num}: {cap}}}"]
    if kind == "table":
        tabs = grab_env(body, "tabular")
        out += tabs
    else:
        if "tikzpicture" in body:
            out.append("\\includegraphics{fig_tikz_timeline.png}")
        for g in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body):
            png = Path(g).stem + ".png"
            figs.append(g)
            out.append(f"\\includegraphics{{{png}}}")
    out.append(f"\\end{{{kind}}}")
    note = "\n\n".join(notes)
    return "\n".join(out) + (f"\n\n{{\\small {note}}}\n" if note else "\n")


tex = FLOAT.sub(fl, tex)

# 4. refs
def rf(m):
    return lab.get(m.group(2), "??") if m.group(1) == "ref" else "(" + lab.get(m.group(2), "??") + ")"
tex = re.sub(r"\\(ref|eqref)\{([^}]+)\}", rf, tex)
# equation numbers: tag each labelled equation with its LaTeX number
def eqn(m):
    body = m.group(1)
    lm = re.search(r"\\label\{(eq:[^}]+)\}", body)
    if not lm:
        return m.group(0)
    body = body.replace(lm.group(0), "").rstrip()
    return "\\begin{equation*}" + body + "\\qquad\\qquad(" + lab.get(lm.group(1), "") + ")\n\\end{equation*}"
tex = re.sub(r"\\begin\{equation\}(.*?)\\end\{equation\}", eqn, tex, flags=re.S)

# 5. cleanup of layout-only commands
for pat in [r"\\cmidrule(\([a-z]*\))?\{[^}]*\}", r"\\addlinespace(\[[^\]]*\])?", r"\\setlength\{\\tabcolsep\}\{[^}]*\}", r"\\FloatBarrier",
            r"\\clearpage", r"\\newpage", r"\\(begin|end)\{threeparttable\}", r"\\tnote\{([^}]*)\}",
            r"\\renewcommand\{\\arraystretch\}\{[^}]*\}", r"\\medskip", r"\\noindent", r"\\raggedright",
            r">\{[^{}]*(\{[^{}]*\}[^{}]*)*\}"]:
    tex = re.sub(pat, lambda m: f"$^{{{m.group(1)}}}$" if pat.startswith(r"\\tnote") else "", tex)
tex = tex.replace("p{", "l{") if False else tex
(OUT / f"{name}_pandoc.tex").write_text(tex)
(OUT / "figs.txt").write_text("\n".join(sorted(set(figs))))
unres = re.findall(r"\?\?", tex)
print("floats done; figures", len(set(figs)), "unresolved refs", len(unres))
