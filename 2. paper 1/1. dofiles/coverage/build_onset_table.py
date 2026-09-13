"""Tabel onset: DiD tercocokkan dalam-gempa, dipecah menurut riwayat konflik.
Sumber angka: log Stata terverifikasi, di-parse (bukan diketik tangan).
  22_local_matched_nb2005.log   -> estimasi DiD tercocokkan
  22b_onset_base_nb2005.log     -> basis onset (rata-rata mentah)
"""
import re

from decimal import Decimal, ROUND_HALF_UP

def _r4(x, signed=True):
    """Bulatkan menjauhi nol seperti %7.4f Stata, TETAPI atas nilai binernya.

    [2026-09-13] Sebelumnya memakai Decimal(str(float(x))), yaitu string desimalnya,
    bukan double yang sebenarnya. Untuk 0.01015 string memberi 0.0102 sementara
    double-nya (0.01014999...) memberi 0.0101, dan itulah sebabnya tab_onset
    mencetak +0.0102 untuk besaran yang tab_onset_inference cetak 0.0101. Sumbernya
    juga dinaikkan ke tujuh desimal di 70_onset_shocklevel, karena membulatkan ulang
    angka yang sudah dibulatkan tidak bisa dibuat konsisten dengan cara apa pun.
    """
    d = Decimal(float(x)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
    return f'{d:+.4f}' if signed else f'{d:.4f}'

R = '/Users/billytulungen/PhD Project/2. paper 1'
def rd(f):
    return re.sub(r'\n> ', '', open(f'{R}/2. log/{f}', errors='ignore').read())

M, B = rd('22_local_matched_nb2005.log'), rd('22b_onset_base_nb2005.log')

def grab(pat, src):
    m = re.search(pat, src)
    if not m: raise SystemExit(f'pola tidak ditemukan: {pat}')
    return m.groups()

D = r'D=\s*(-?[\d.]+)\s*\(SE\s*([\d.]+)\)\s*p=([\d.]+)'
a_v = grab(r'conflict_any \[matched, vclust\]:\s*'+D+r'\s*N=(\d+)', M)
a_e = grab(r'conflict_any \[matched, eclust\]:\s*'+D+r'\s*nclust=(\d+)', M)
w_v = grab(r'conflict_warga \[matched, vclust\]:\s*'+D+r'\s*N=(\d+)', M)
g0  = grab(r'ever_pre==0\]:\s*'+D+r'\s*treated-pre-cells=(\d+)\s*N=(\d+)', M)
g1  = grab(r'ever_pre==1\]:\s*'+D+r'\s*treated-pre-cells=(\d+)\s*N=(\d+)', M)
nev = grab(r'earthquakes with matched support = (\d+)', M)[0]

def mean(lab):
    return grab(lab + r'\s*:\s*([\d.]+)\s*N=(\d+)', B)
c_post, t_pre, t_post = mean(r'kontrol, pasca'), mean(r'terpapar, pra'), mean(r'terpapar, pasca')
hist = mean(r'riwayat konflik, kontrol pasca')

st = lambda p: '^{***}' if float(p) < .01 else '^{**}' if float(p) < .05 else '^{*}' if float(p) < .1 else ''
f4 = lambda x: f'{float(x):+.4f}'
N  = lambda x: f'{int(x):,}'


def _panelC():
    """Panel C: inferensi tingkat gempa, di-parse dari log 70."""
    S = rd('70_onset_shocklevel_nb2005.log')
    def g(p):
        m = re.search(p, S)
        return m.groups() if m else None
    w  = g(r'RESULT onset treated-wtd mean =\s*([\d.]+)')
    se = g(r'RESULT onset bootstrap SE =\s*([\d.]+)')
    ci = g(r'RESULT onset bootstrap 95% CI = \[\s*([\d.]+),\s*([\d.]+)\]')
    pb = g(r'RESULT onset bootstrap two-sided p =\s*([\d.]+)')
    eq = g(r'RESULT onset equal-event mean =\s*([\d.]+)')
    ep = g(r'RESULT onset equal-event p =\s*([\d.]+)')
    lo = g(r'RESULT onset leave-one-out range = \[\s*([\d.]+),\s*([\d.]+)\]')
    ne = g(r'gempa dengan estimasi = (\d+)')
    npos = g(r'gempa dengan efek onset positif =\s*(\d+)/')
    if not (w and se and ci and pb and eq and ep and lo and ne and npos):
        return []
    return [r'\addlinespace', r'\midrule',
      r'\multicolumn{5}{l}{\textit{Panel C. Onset margin at the earthquake level}} \\',
      f'\\quad Treated-village-weighted mean & ${float(w[0]):+.4f}$ & ({float(se[0]):.4f}) & {float(pb[0]):.3f} & {ne[0]} events \\\\',
      f'\\quad\\quad bootstrap 95\\% CI & \\multicolumn{{4}}{{l}}{{$[{float(ci[0]):+.4f},\\ {float(ci[1]):+.4f}]$}} \\\\',
      f'\\quad Equal-event mean & ${_r4(eq[0])}$ & & {float(ep[0]):.3f} & {npos[0]} of {ne[0]} positive \\\\',
      f'\\quad Leave-one-earthquake-out range & \\multicolumn{{4}}{{l}}{{$[{float(lo[0]):+.4f},\\ {float(lo[1]):+.4f}]$}} \\\\']

# [2026-09-13] Dua kalimat di catatan dulu ditulis tangan: "+0.0067" untuk margin
# di bawah sejarah penuh, dan "One of the 24 matched earthquakes ... leaving 23".
# Keduanya sudah tidak benar. Tabel sejarah penuh memuat nilai lain, dan log 70
# melaporkan 23 gempa dalam desain DAN 23 dengan estimasi, jadi tidak ada gempa
# yang hilang di Panel C. Keduanya kini dibaca dari sumbernya.
import re as _re2
# [2026-09-13] Dibaca dari 5. output/tables, BUKAN dari 6. paper/tables. Membaca
# dari folder naskah membuat sync_paper_tables menganggap tabel ini milik
# pembangun dan berhenti menyalinnya, sehingga versi naskah membeku pada nilai
# lama tanpa satu pun langkah gagal. Persis itu yang terjadi hari ini.
_fh = open(f'{R}/5. output/tables/tab_onset_fullhistory_nb2005.tex', errors='ignore').read()
_m = _re2.search(r'First exposure, no prior conflict\s*&\s*(-?[\d.]+)\$\^\{[^}]*\}\$\s*&\s*(-?[\d.]+)', _fh)
if not _m:
    raise SystemExit('tab_onset_fullhistory: baris First exposure tidak terbaca')
_fh_full = f"+{float(_m.group(2)):.4f}" if float(_m.group(2)) >= 0 else f"{float(_m.group(2)):.4f}"

_l70 = open(f'{R}/2. log/70_onset_shocklevel_nb2005.log', errors='ignore').read()
_m2 = _re2.search(r'gempa dengan estimasi = (\d+)', _l70)
if not _m2:
    raise SystemExit('log 70: jumlah gempa dengan estimasi tidak terbaca')
_nev = _m2.group(1)

L = [r'% Auto-generated oleh build_onset_table.py dari 22_local_matched_nb2005.log',
     r'% dan 22b_onset_base_nb2005.log. Jangan diedit tangan.',
     r'\setlength{\tabcolsep}{3pt}\footnotesize', r'\begin{tabular}{@{}p{0.33\textwidth}cccc@{}}', r'\toprule',
     r'& Estimate & (SE) & $p$ & Observations \\', r'\midrule',
     r'\multicolumn{5}{l}{\textit{Panel A. Matched within-earthquake difference-in-differences}} \\']
L += [f'\\quad No prior conflict episode & ${f4(g0[0])}{st(g0[2])}$ & ({float(g0[1]):.4f}) & {float(g0[2]):.4f} & {N(g0[4])} \\\\',
      f'\\quad Prior conflict episode & ${f4(g1[0])}{st(g1[2])}$ & ({float(g1[1]):.4f}) & {float(g1[2]):.4f} & {N(g1[4])} \\\\',
      r'\addlinespace',
      f'\\quad Pooled, village-clustered & ${f4(a_v[0])}{st(a_v[2])}$ & ({float(a_v[1]):.4f}) & {float(a_v[2]):.4f} & {N(a_v[3])} \\\\',
      f'\\quad Pooled, earthquake-clustered & ${f4(a_e[0])}{st(a_e[2])}$ & ({float(a_e[1]):.4f}) & {float(a_e[2]):.4f} & {a_e[3]} events \\\\',
      f'\\quad Pooled, \\emph{{warga}} & ${f4(w_v[0])}{st(w_v[2])}$ & ({float(w_v[1]):.4f}) & {float(w_v[2]):.4f} & {N(w_v[3])} \\\\',
      r'\addlinespace', r'\midrule',
      r'\multicolumn{5}{l}{\textit{Panel B. Onset rates, villages with no pre-exposure conflict}} \\',
      f'\\quad Comparison villages, post & {float(c_post[0]):.4f} & & & {N(c_post[1])} \\\\',
      f'\\quad Treated villages, pre & {float(t_pre[0]):.4f} & & & {N(t_pre[1])} \\\\',
      f'\\quad Treated villages, post & {float(t_post[0]):.4f} & & & {N(t_post[1])} \\\\',
      r'\addlinespace',
      f'\\quad Memo: villages with prior conflict, comparison post & {float(hist[0]):.4f} & & & {N(hist[1])} \\\\',
      *_panelC(),
      r'\bottomrule',
      r'\multicolumn{5}{p{0.94\textwidth}}{\footnotesize Panel A compares villages shaken at '
      r'MMI$\geq$VI with villages that felt the same earthquake at sub-damaging intensity (MMI in $[4,6)$), restricting to cells that '
      f'contain at least one treated and one comparison village; {nev} earthquakes have matched '
      r'support. All specifications absorb stack-by-village and stack-by-wave fixed effects. '
      r'Standard errors are clustered at the village level except in the earthquake-clustered '
      r'row, which clusters on the earthquake and reports the number of clusters in place of '
      r'observations. The split in the first two rows is by whether the village reported a '
      r'communal-conflict episode in the pre-exposure waves inside the matching window, at most '
      rf'six years of look-back rather than a complete history; Table~\ref{{tab:onset_fullhistory}} rebuilds the split from every observed pre-earthquake wave and the margin survives at ${_fh_full}$. The first row is the onset '
      r'margin and the second is the margin on which mean reversion can operate. Panel B '
      r'reports raw rates on the same matched sample and is descriptive. '
      r'Panel C estimates the onset effect separately for each earthquake in the matched '
      r'design and aggregates across them, so the unit of inference is the earthquake '
      rf'rather than the village; the bootstrap resamples whole earthquakes. '
      rf'Panel C rests on {_nev} matched earthquakes, and its matching cell is '
      rf'coarser than that of Panel A: it is the earthquake by last-pre-wave conflict '
      rf'cell only, without the population tercile, road and police strata, so its '
      rf'sample is larger and the two panels are not estimated on identical rows. '
      r'$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
      r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_onset_nb2005.tex', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[6:20]))
