- [21:xx] Wajib-5 + Rec-6 + Rec-7 DONE (user authorized Rec-6 after necessity check):
  Wajib-5: "Online Appendix" divider page added before \appendix.
  Rec-7: external-validity para +1 sentence (mechanism matters where violence
    needs local assembly/contact/comms; less where armed groups w/ central
    command or infra quickly restored).
  Rec-6 NECESSITY VERDICT: NOT strictly necessary (confound biases conservative;
    already covered 3x) BUT valuable JDE insurance -> closes "level-balancing
    can't remove differential slope" gap directly. ebalance/cem unavailable ->
    feasible substitute = add pre-treatment growth SLOPES (dln pop, dln hh
    2005-2008) as explicit CS covariates. 08_slopebalance_nb2005.do (had 2 bugs:
    ${ctrl_main} undefined then nested-macro fail; FIXED with explicit branch).
    VERIFIED CSV: confound REAL but small (ever-treated dln pop 7.3% vs 6.3%
    never; dln hh 11.5 vs 10.4); slope-balanced ATT -0.0292*** (Pre .63 clean)
    vs headline -0.0288*** -> growth does NOT drive result. tab:slopebalance in
    app:robust_detail + pointer in covtrends. Compile 91pp 0 err/undef.
