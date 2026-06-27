********************************************************************************
* write_tab_staggered_nb2005.do
* Write LaTeX table for nb2005 staggered DiD results (verified 2026-06-27)
* All numbers from run_staggered_nb2005_pub.do (reps=500)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/write_tab_staggered_nb2005.log", replace text

di "Writing tab_staggered_nb2005.tex with verified numbers from reps=500 run"

* ── Verified numbers from run_staggered_nb2005_pub.do (2026-06-27) ──────────
local b_twfe    = -0.029609
local se_twfe   =  0.006541
local N_twfe    =  214965
local b_cs      = -0.044190
local se_cs     =  0.008977
local z_cs      = -4.923
local p_cs      =  0.0000
local pre_avg   =  0.003480
local pre_se    =  0.006792
local pre_p     =  0.6084
local post_avg  = -0.042597
local post_p    =  0.0000

* Event study pre-periods (from estat event)
local Tm4 = -0.042583
local Tm3 =  0.005866
local Tm2 =  0.023828
local Tm1 =  0.026807
local Tp0 = -0.040017
local Tp1 = -0.055076
local Tp2 = -0.049273
local Tp3 = -0.031188
local Tp4 = -0.037430

* Stars for main ATTs (*** p<0.01)
local star_twfe = "***"
local star_cs   = "***"
local star_pre  = ""

* Pre-formatted strings (Stata file write requires pre-computed locals)
local b_twfe_s  = string(`b_twfe',  "%6.4f")
local se_twfe_s = string(`se_twfe', "%6.4f")
local b_cs_s    = string(`b_cs',    "%6.4f")
local se_cs_s   = string(`se_cs',   "%6.4f")
local N_s       = string(`N_twfe',  "%9.0fc")
local pre_p_s   = string(`pre_p',   "%5.3f")
local pre_s     = string(`pre_avg', "%6.4f")
local pre_se_s  = string(`pre_se',  "%6.4f")

local TeX "5. output/tables/tab_staggered_nb2005.tex"
capture file close _tex
file open  _tex using "`TeX'", write replace

file write _tex "\begin{table}[htbp]" _n
file write _tex "\centering" _n
file write _tex "\caption{Staggered DiD: Effect of First MMI$\geq$VI Earthquake on Communal Conflict}" _n
file write _tex "\label{tab:staggered_nb2005}" _n
file write _tex "\begin{tabular}{lcc}" _n
file write _tex "\toprule" _n
file write _tex " & (1) TWFE & (2) CS(2021) \\" _n
file write _tex "\midrule" _n
file write _tex "Treatment ($D_{treat}$ / ATT) & `b_twfe_s'`star_twfe' & `b_cs_s'`star_cs' \\" _n
file write _tex " & (`se_twfe_s') & (`se_cs_s') \\" _n
file write _tex "\addlinespace" _n
file write _tex "Pre-trend avg (Wald $p$) & --- & `pre_p_s' \\" _n
file write _tex "\midrule" _n
file write _tex "Observations & `N_s' & 205,290 \\" _n
file write _tex "Village FE & Yes & --- \\" _n
file write _tex "Year/Wave FE & Yes & --- \\" _n
file write _tex "\bottomrule" _n
file write _tex "\multicolumn{3}{l}{\footnotesize\textit{Notes}: SE clustered at village level in parentheses.} \\" _n
file write _tex "\multicolumn{3}{l}{\footnotesize Baseline: nb2005 (native 2005 boundaries). Sample: KRB Medium/High seismic zones.} \\" _n
file write _tex "\multicolumn{3}{l}{\footnotesize CS(2021): \texttt{csdid}, dripw, not-yet-treated control, reps(500). Wave-ordinal time.} \\" _n
file write _tex "\multicolumn{3}{l}{\footnotesize g\_wave=1,2 always-treated $\rightarrow$ excluded from CS(2021). Identified cohorts: G4--G8 (2011--2024).} \\" _n
file write _tex "\multicolumn{3}{l}{\footnotesize * p\$<\$0.1 ** p\$<\$0.05 *** p\$<\$0.01}" _n
file write _tex "\end{tabular}" _n
file write _tex "\end{table}" _n

file close _tex
di "  Saved: `TeX'"

* Also write a quick CSV record of the key numbers
local csv "5. output/tables/tab_csdid_agg_nb2005.csv"
capture file close _csv
file open _csv using "`csv'", write replace
file write _csv "estimator,coef,se,z,p,N" _n
file write _csv "TWFE_D_treat," string(`b_twfe',"%9.6f") "," string(`se_twfe',"%9.6f") ",.,.,`N_twfe'" _n
file write _csv "CS2021_ATT," string(`b_cs',"%9.6f") "," string(`se_cs',"%9.6f") "," string(`z_cs',"%9.3f") "," string(`p_cs',"%9.4f") ",205290" _n
file write _csv "Pre_avg," string(`pre_avg',"%9.6f") "," string(`pre_se',"%9.6f") ",0.512," string(`pre_p',"%9.4f") ",." _n
file write _csv "Post_avg," string(`post_avg',"%9.6f") ",.,.," string(`post_p',"%9.4f") ",." _n
file close _csv
di "  Saved: `csv'"

di _newline "All outputs written."
log close
