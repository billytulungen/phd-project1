from __future__ import annotations

import html
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle


ROOT = Path("/Users/billytulungen/PhD Project")
FIGDIR = ROOT / "2. paper 1/5. output/figures"
PPT_TEMPLATE = FIGDIR / "toc_transmission_mmi_conflict_mechanisms_podes_susenas_editable.pptx"
PNG_OUT = FIGDIR / "fig_toc_transmission_mmi_conflict_mechanisms_podes_susenas.png"
PDF_OUT = FIGDIR / "fig_toc_transmission_mmi_conflict_mechanisms_podes_susenas.pdf"
PPT_OUT = FIGDIR / "toc_transmission_mmi_conflict_mechanisms_podes_susenas_editable.pptx"

COL = {
    "navy": "#0B1F33",
    "muted": "#40516B",
    "line": "#C9D4E2",
    "soft": "#F7FAFC",
    "bluefill": "#EAF4F8",
    "blue": "#0E6E88",
    "orange": "#C95B0C",
    "green": "#118C66",
    "purple": "#6750C9",
    "red": "#A50E3A",
    "tan": "#FFF4E9",
}


def add_round(ax, x, y, w, h, fc="#FFFFFF", ec="#C9D4E2", lw=1.1, radius=0.10):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
    )
    ax.add_patch(patch)
    return patch


def add_pill(ax, x, y, w, h, text, color, fs=7.4):
    add_round(ax, x, y, w, h, fc=color, ec=color, lw=0, radius=0.05)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color="white", fontsize=fs, fontweight="bold")


def add_card(ax, i, y, color, title, source, body, expect):
    x, w, h = 4.05, 7.35, 0.98
    add_round(ax, x, y, w, h, fc="#FFFFFF", ec=COL["line"], lw=1.05, radius=0.10)
    ax.text(x + 0.22, y + 0.27, str(i), ha="center", va="center", fontsize=8.5, color="white", fontweight="bold",
            bbox=dict(boxstyle="circle,pad=0.35", fc=color, ec=color, lw=0))
    ax.text(x + 0.62, y + 0.23, title, ha="left", va="center", fontsize=10.4, color=COL["navy"], fontweight="bold")
    ax.text(x + 0.24, y + 0.55, body, ha="left", va="top", fontsize=7.7, color="#28374D")
    add_pill(ax, x + 0.24, y + h - 0.25, 1.45, 0.20, source, color, fs=6.6)
    ax.text(x + w - 0.24, y + h - 0.15, expect, ha="right", va="center", fontsize=6.8, color=color, fontweight="bold")


def arrow(ax, x1, y1, x2, y2, lw=1.1):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13, color="#25344A", lw=lw))


def draw_png_pdf():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=220)
    ax.set_xlim(0, 16)
    ax.set_ylim(9, 0)
    ax.axis("off")
    fig.patch.set_facecolor(COL["soft"])
    ax.add_patch(Rectangle((0, 0), 16, 9, facecolor=COL["soft"], edgecolor="none"))

    ax.text(0.55, 0.42, "Theory of Change: Gempa, Mekanisme Transmisi, dan Konflik",
            fontsize=18.5, color=COL["navy"], fontweight="bold", ha="left")
    ax.text(0.55, 0.73,
            "MMI memengaruhi konflik melalui perubahan kesempatan bertemu, koordinasi sosial, opportunity cost, dan tekanan sumber daya",
            fontsize=10.8, color=COL["muted"], ha="left")
    ax.plot([0.5, 15.5], [0.98, 0.98], color=COL["navy"], lw=2.0)

    add_round(ax, 0.6, 2.25, 2.55, 1.75, fc="#FFFFFF", ec=COL["line"], lw=1.2, radius=0.14)
    ax.add_patch(Rectangle((0.6, 2.25), 2.55, 0.09, facecolor=COL["orange"], edgecolor="none"))
    ax.text(0.86, 2.61, "TREATMENT", color=COL["orange"], fontsize=8, fontweight="bold")
    ax.text(0.86, 3.03, "Earthquake\nexposure", color=COL["navy"], fontsize=14, fontweight="bold", va="top")
    ax.text(0.86, 3.60, "MMI intensity / MMI >= VI\nin inter-PODES interval", color="#28374D", fontsize=8.5, va="top")
    add_pill(ax, 0.82, 4.07, 1.74, 0.26, "Data: ShakeMap MMI", COL["orange"], fs=7.2)

    add_round(ax, 4.60, 1.24, 5.25, 0.52, fc=COL["bluefill"], ec="#A9C5D5", lw=1, radius=0.09)
    ax.text(7.225, 1.50, "Transmission mechanism variables regressed on earthquake exposure",
            ha="center", va="center", fontsize=10.9, color=COL["navy"], fontweight="bold")

    cards = [
        (1, 2.06, COL["green"], "Short-run disruption reduces conflict opportunities", "PODES + Susenas",
         "Mobility, work/school routines, markets, and gatherings fall; contact intensity declines.",
         "Expected: conflict down"),
        (2, 3.25, COL["green"], "Coordination, monitoring, and emergency response suppress escalation", "PODES",
         "Response raises monitoring, coordination, mediation, and village/security presence.",
         "Expected: conflict down"),
        (3, 4.44, COL["purple"], "Welfare and opportunity-cost channel is ambiguous", "Susenas + PODES",
         "Income/services/assets may fall; opportunity cost and realized interaction move differently.",
         "Expected: ambiguous; test by horizon"),
        (4, 5.63, COL["red"], "Delayed resource stress can increase conflict risk", "Susenas + PODES",
         "Reconstruction frictions, asset loss, food insecurity, or credit constraints create grievances.",
         "Expected: later conflict up if stress dominates"),
    ]
    for card in cards:
        add_card(ax, *card)

    add_round(ax, 12.85, 2.52, 2.65, 1.55, fc="#FFFFFF", ec=COL["line"], lw=1.25, radius=0.14)
    ax.add_patch(Rectangle((12.85, 2.52), 2.65, 0.09, facecolor=COL["red"], edgecolor="none"))
    ax.text(13.12, 2.89, "OUTCOME", color=COL["red"], fontsize=8, fontweight="bold")
    ax.text(13.12, 3.25, "Mass fighting", color=COL["navy"], fontsize=14, fontweight="bold", va="top")
    ax.text(13.12, 3.74, "PODES perkelahian massal\n/ conflict_any", color="#28374D", fontsize=8.7, va="top")
    add_pill(ax, 13.10, 4.12, 1.82, 0.26, "Data: PODES", COL["red"], fs=7.2)

    start = (3.15, 3.12)
    for _, y, *_ in cards:
        arrow(ax, start[0], start[1], 4.05, y + 0.59, lw=1.15)
        arrow(ax, 11.40, y + 0.59, 12.85, 3.30, lw=1.15)

    add_round(ax, 12.45, 5.18, 3.10, 1.10, fc=COL["tan"], ec="#F4A261", lw=1.0, radius=0.12)
    ax.text(12.68, 5.50, "Empirical pattern from current results", color="#9A3412", fontsize=9.2, fontweight="bold")
    ax.text(12.68, 5.82,
            "TWFE/dCdH: MMI >= VI lowers conflict in b2003 and nb2005.\nBJS b2003: possible delayed rebound at tau2-tau3.",
            color="#8A2D10", fontsize=7.6, va="top", linespacing=1.35)

    add_round(ax, 4.05, 6.92, 11.45, 0.62, fc="#FFFFFF", ec=COL["line"], lw=1.0, radius=0.10)
    ax.text(4.32, 7.16, "Short term", fontsize=8.1, fontweight="bold", color=COL["navy"])
    ax.text(4.32, 7.39, "Conflict falls if disruption/coordination dominates", fontsize=7.0, color=COL["green"])
    ax.text(7.20, 7.16, "Medium term", fontsize=8.1, fontweight="bold", color=COL["navy"])
    ax.text(7.20, 7.39, "Effects persist or attenuate as recovery begins", fontsize=7.0, color="#28374D")
    ax.text(10.40, 7.16, "Longer term", fontsize=8.1, fontweight="bold", color=COL["navy"])
    ax.text(10.40, 7.39, "Resilience lowers risk; grievances can raise risk", fontsize=7.0, color=COL["purple"])

    add_round(ax, 0.6, 8.03, 14.9, 0.65, fc=COL["bluefill"], ec="#A9C5D5", lw=1.0, radius=0.10)
    ax.text(0.86, 8.31, "DATA", color=COL["blue"], fontsize=8.2, fontweight="bold")
    ax.text(1.55, 8.22, "MMI / ShakeMap: treatment exposure\nD_interval = any MMI >= VI", fontsize=6.5, color="#28374D")
    ax.text(5.10, 8.22, "PODES: conflict + village mechanisms\nb2003: 2003-2024; nb2005: 2005-2024", fontsize=6.5, color="#28374D")
    ax.text(9.60, 8.22, "Susenas Kor + Consumption: mechanisms\nLayout found 2003, 2005, 2008, 2014, 2018, 2021, 2023", fontsize=6.5, color="#28374D")
    ax.text(0.65, 8.93, "Note: Susenas 2024 layout was not found in the current questionnaire folder; use 2023 as nearest pre-2024 proxy unless 2024 Susenas is added.",
            fontsize=5.8, color="#5B6B84")

    fig.savefig(PNG_OUT, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(PDF_OUT, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


EMU = 914400


def emu(v: float) -> str:
    return str(int(round(v * EMU)))


def color(hex_color: str) -> str:
    return hex_color.replace("#", "")


def text_runs(text: str, size=10, bold=False, fill=COL["navy"]):
    paras = []
    for line in text.split("\n"):
        paras.append(
            f'<a:p><a:r><a:rPr lang="en-US" sz="{int(size * 100)}" b="{1 if bold else 0}">'
            f'<a:solidFill><a:srgbClr val="{color(fill)}"/></a:solidFill></a:rPr>'
            f"<a:t>{html.escape(line)}</a:t></a:r></a:p>"
        )
    return "".join(paras)


def shape_xml(shape_id, x, y, w, h, text="", fc="#FFFFFF", ec="#C9D4E2", lw=1.0, radius="roundRect",
              fs=10, bold=False, fill_text=COL["navy"], margin=0.09):
    line = f'<a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="{color(ec)}"/></a:solidFill></a:ln>' if ec else "<a:ln><a:noFill/></a:ln>"
    fill = f'<a:solidFill><a:srgbClr val="{color(fc)}"/></a:solidFill>' if fc else "<a:noFill/>"
    tx = ""
    if text:
        mar = int(margin * EMU)
        tx = (
            f'<p:txBody><a:bodyPr wrap="square" lIns="{mar}" tIns="{mar}" rIns="{mar}" bIns="{mar}"/>'
            f'<a:lstStyle/>{text_runs(text, fs, bold, fill_text)}</p:txBody>'
        )
    return f"""
<p:sp>
  <p:nvSpPr><p:cNvPr id="{shape_id}" name="Shape {shape_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>
  <a:prstGeom prst="{radius}"><a:avLst/></a:prstGeom>{fill}{line}</p:spPr>
  {tx}
</p:sp>"""


def line_xml(shape_id, x1, y1, x2, y2, lw=1.0):
    x, y = min(x1, x2), min(y1, y2)
    w, h = abs(x2 - x1), abs(y2 - y1)
    flip_h = ' flipH="1"' if x2 < x1 else ""
    flip_v = ' flipV="1"' if y2 < y1 else ""
    return f"""
<p:sp>
  <p:nvSpPr><p:cNvPr id="{shape_id}" name="Arrow {shape_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr><a:xfrm{flip_h}{flip_v}><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>
  <a:prstGeom prst="line"><a:avLst/></a:prstGeom>
  <a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="25344A"/></a:solidFill><a:tailEnd type="none"/><a:headEnd type="triangle"/></a:ln></p:spPr>
</p:sp>"""


def make_slide_xml():
    sid = 10
    parts = []

    def add(*args, **kwargs):
        nonlocal sid
        parts.append(shape_xml(sid, *args, **kwargs))
        sid += 1

    def addline(*args, **kwargs):
        nonlocal sid
        parts.append(line_xml(sid, *args, **kwargs))
        sid += 1

    add(0, 0, 16, 9, fc=COL["soft"], ec=None, radius="rect")
    add(0.55, 0.30, 12.0, 0.36, "Theory of Change: Gempa, Mekanisme Transmisi, dan Konflik", fc=None, ec=None, fs=19, bold=True)
    add(0.55, 0.70, 13.6, 0.25, "MMI memengaruhi konflik melalui perubahan kesempatan bertemu, koordinasi sosial, opportunity cost, dan tekanan sumber daya", fc=None, ec=None, fs=9.5, fill_text=COL["muted"])
    add(0.50, 0.98, 15.0, 0.03, fc=COL["navy"], ec=COL["navy"], radius="rect")

    add(0.60, 2.25, 2.55, 1.75, fc="#FFFFFF", ec=COL["line"])
    add(0.60, 2.25, 2.55, 0.09, fc=COL["orange"], ec=COL["orange"], radius="rect")
    add(0.82, 2.50, 1.50, 0.24, "TREATMENT", fc=None, ec=None, fs=8, bold=True, fill_text=COL["orange"])
    add(0.82, 2.86, 2.05, 0.55, "Earthquake\nexposure", fc=None, ec=None, fs=15, bold=True)
    add(0.82, 3.52, 2.05, 0.35, "MMI intensity / MMI >= VI\nin inter-PODES interval", fc=None, ec=None, fs=8.3, fill_text="#28374D")
    add(0.82, 4.07, 1.74, 0.26, "Data: ShakeMap MMI", fc=COL["orange"], ec=COL["orange"], fs=7.2, bold=True, fill_text="#FFFFFF")

    add(4.60, 1.24, 5.25, 0.52, "Transmission mechanism variables regressed on earthquake exposure", fc=COL["bluefill"], ec="#A9C5D5", fs=10.4, bold=True)

    cards = [
        (1, 2.06, COL["green"], "Short-run disruption reduces conflict opportunities", "PODES + Susenas",
         "Mobility, work/school routines, markets, and gatherings fall; contact intensity declines.",
         "Expected: conflict down"),
        (2, 3.25, COL["green"], "Coordination, monitoring, and emergency response suppress escalation", "PODES",
         "Response raises monitoring, coordination, mediation, and village/security presence.",
         "Expected: conflict down"),
        (3, 4.44, COL["purple"], "Welfare and opportunity-cost channel is ambiguous", "Susenas + PODES",
         "Income/services/assets may fall; opportunity cost and realized interaction move differently.",
         "Expected: ambiguous; test by horizon"),
        (4, 5.63, COL["red"], "Delayed resource stress can increase conflict risk", "Susenas + PODES",
         "Reconstruction frictions, asset loss, food insecurity, or credit constraints create grievances.",
         "Expected: later conflict up if stress dominates"),
    ]
    for i, y, c, title, src, body, exp in cards:
        add(4.05, y, 7.35, 0.98, fc="#FFFFFF", ec=COL["line"])
        add(4.18, y + 0.17, 0.40, 0.31, str(i), fc=c, ec=c, fs=8.5, bold=True, fill_text="#FFFFFF")
        add(4.62, y + 0.13, 5.90, 0.26, title, fc=None, ec=None, fs=10.4, bold=True)
        add(4.24, y + 0.48, 6.60, 0.22, body, fc=None, ec=None, fs=7.4, fill_text="#28374D")
        add(4.24, y + 0.73, 1.45, 0.20, src, fc=c, ec=c, fs=6.5, bold=True, fill_text="#FFFFFF")
        add(8.35, y + 0.73, 2.80, 0.20, exp, fc=None, ec=None, fs=6.5, bold=True, fill_text=c)

    add(12.85, 2.52, 2.65, 1.55, fc="#FFFFFF", ec=COL["line"])
    add(12.85, 2.52, 2.65, 0.09, fc=COL["red"], ec=COL["red"], radius="rect")
    add(13.05, 2.78, 1.30, 0.23, "OUTCOME", fc=None, ec=None, fs=8, bold=True, fill_text=COL["red"])
    add(13.05, 3.12, 1.80, 0.31, "Mass fighting", fc=None, ec=None, fs=15, bold=True)
    add(13.05, 3.63, 1.95, 0.38, "PODES perkelahian massal\n/ conflict_any", fc=None, ec=None, fs=8.2, fill_text="#28374D")
    add(13.10, 4.12, 1.82, 0.26, "Data: PODES", fc=COL["red"], ec=COL["red"], fs=7.2, bold=True, fill_text="#FFFFFF")

    for _, y, *_ in cards:
        addline(3.15, 3.12, 4.05, y + 0.59, lw=1.05)
        addline(11.40, y + 0.59, 12.85, 3.30, lw=1.05)

    add(12.45, 5.18, 3.10, 1.10, fc=COL["tan"], ec="#F4A261")
    add(12.64, 5.38, 2.55, 0.20, "Empirical pattern from current results", fc=None, ec=None, fs=8.6, bold=True, fill_text="#9A3412")
    add(12.64, 5.72, 2.65, 0.42, "TWFE/dCdH: MMI >= VI lowers conflict in b2003 and nb2005.\nBJS b2003: possible delayed rebound at tau2-tau3.", fc=None, ec=None, fs=7.0, fill_text="#8A2D10")

    add(4.05, 6.92, 11.45, 0.62, fc="#FFFFFF", ec=COL["line"])
    add(4.26, 7.07, 2.20, 0.20, "Short term", fc=None, ec=None, fs=7.8, bold=True)
    add(4.26, 7.32, 2.95, 0.18, "Conflict falls if disruption/coordination dominates", fc=None, ec=None, fs=6.4, fill_text=COL["green"])
    add(7.18, 7.07, 2.20, 0.20, "Medium term", fc=None, ec=None, fs=7.8, bold=True)
    add(7.18, 7.32, 3.00, 0.18, "Effects persist or attenuate as recovery begins", fc=None, ec=None, fs=6.4, fill_text="#28374D")
    add(10.38, 7.07, 2.20, 0.20, "Longer term", fc=None, ec=None, fs=7.8, bold=True)
    add(10.38, 7.32, 4.00, 0.18, "Resilience lowers risk; grievances can raise risk", fc=None, ec=None, fs=6.4, fill_text=COL["purple"])

    add(0.60, 8.03, 14.90, 0.65, fc=COL["bluefill"], ec="#A9C5D5")
    add(0.82, 8.25, 0.55, 0.17, "DATA", fc=None, ec=None, fs=8.0, bold=True, fill_text=COL["blue"])
    add(1.55, 8.17, 3.40, 0.34, "MMI / ShakeMap: treatment exposure\nD_interval = any MMI >= VI", fc=None, ec=None, fs=6.1, fill_text="#28374D")
    add(5.20, 8.17, 4.50, 0.34, "PODES: conflict + village mechanisms\nb2003: 2003-2024; nb2005: 2005-2024", fc=None, ec=None, fs=6.1, fill_text="#28374D")
    add(9.85, 8.17, 5.30, 0.34, "Susenas Kor + Consumption: mechanisms\nLayout found 2003, 2005, 2008, 2014, 2018, 2021, 2023", fc=None, ec=None, fs=6.1, fill_text="#28374D")
    add(0.60, 8.82, 13.80, 0.12, "Note: Susenas 2024 layout was not found in the current questionnaire folder; use 2023 as nearest pre-2024 proxy unless 2024 Susenas is added.", fc=None, ec=None, fs=5.4, fill_text="#5B6B84")

    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
    {''.join(parts)}
  </p:spTree></p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def draw_pptx():
    xml = make_slide_xml().encode("utf-8")
    tmp = PPT_OUT.with_suffix(".tmp.pptx")
    with zipfile.ZipFile(PPT_TEMPLATE, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = xml if item.filename == "ppt/slides/slide1.xml" else zin.read(item.filename)
            zout.writestr(item, data)
    tmp.replace(PPT_OUT)


if __name__ == "__main__":
    draw_png_pdf()
    draw_pptx()
    with zipfile.ZipFile(PPT_OUT, "r") as zf:
        bad = zf.testzip()
    if bad:
        raise RuntimeError(f"Bad PPTX zip member: {bad}")
    print(PNG_OUT)
    print(PDF_OUT)
    print(PPT_OUT)
