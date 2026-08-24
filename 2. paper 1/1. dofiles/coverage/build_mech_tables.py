"""Dua tabel mekanisme apendiks, dari log 8 Agu 2026.
Menggantikan tabel ketik-tangan yang terjangkar pada vintage lebih awal:
mis. light_street pre-mean tertulis 0,616 padahal log memberi 0,714, dan
CS ATT-nya +0,0612 padahal +0,0458.
"""
R='/Users/billytulungen/PhD Project/2. paper 1'
st=lambda p:'^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
def build(rows, fn, note):
    L=[r'% Auto-generated dari log 8 Agu 2026 — jangan diedit tangan.',
       r'\begin{tabular}{lccccc}',r'\toprule',
       r'Outcome & Treated & CS(2021) & (SE) & $p$ & Pre\_avg \\',
       r' & pre-mean & ATT & & & ($p$) \\',r'\midrule']
    for lab,pm,b,se,p,pa,pap in rows:
        pmS='---' if pm is None else (f'{pm:.3f}' if pm<10 else f'{pm:.2f}')
        L.append(f'{lab} & {pmS} & ${b:+.4f}{st(p)}$ & ({se:.4f}) & {p:.3f} & ${pa:+.4f}$ ({pap:.3f}) \\\\')
    L+=[r'\bottomrule', r'\multicolumn{6}{p{0.92\textwidth}}{\footnotesize '+note+r'}\\', r'\end{tabular}']
    open(f'{R}/6. paper/tables/{fn}','w').write('\n'.join(L)+'\n')
    print(fn); print('\n'.join(L[5:5+len(rows)+1]))

build([('No mobile signal',      0.1136, -0.0003, 0.0064, 0.9644, 0.0268, 0.0000),
       ('Any street lighting',   0.7142,  0.0458, 0.0086, 0.0000, 0.0057, 0.4874)],
      'tab_mech_mobilization_nb2005.tex',
      r'No mobile signal is the indicator that a village has no mobile-phone '
      r'reception. Street lighting is built from PODES items r502a and r502b, whose '
      r'2018 redesign produces a level break; its own pre-treatment aggregate is '
      r'insignificant. Callaway--Sant\'{}Anna, doubly-robust, not-yet-treated '
      r'controls, no covariates. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.')

build([('Sports-activity group (any)',  0.9432,  0.0003, 0.0049, 0.9494, 0.0002, 0.9499),
       ('Sports groups (count)',        3.7175,  0.1044, 0.0455, 0.0218, 0.1133, 0.0001),
       ('Karang taruna (any)',          0.8570,  0.0006, 0.0114, 0.9555,-0.0100, 0.1152),
       ('Village institutions (ihs)',   None,   -0.0077, 0.0244, 0.7507, 0.2106, 0.0008)],
      'tab_mech_socialcapital_nb2005.tex',
      r'Social-capital outcomes from PODES. The sports-group count and the village-'
      r'institution index both fail their own pre-treatment test, so neither is read '
      r'as evidence either way; they are reported because the mechanism discussion '
      r'refers to them. Callaway--Sant\'{}Anna, doubly-robust, not-yet-treated '
      r'controls, no covariates. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.')
