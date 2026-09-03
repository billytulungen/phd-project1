version 19
clear all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/52b_spatial_divergence_recentred.log", replace text
use "3. temp/spatial_divergence_coefs.dta", clear
local d_actual = 0.0630
quietly summarize d_placebo
local m = r(mean)
local s = r(sd)
local B = r(N)
gen double dev_pl = abs(d_placebo - `m')
local dev_ac = abs(`d_actual' - `m')
quietly count if dev_pl >= `dev_ac'
local ge2 = r(N)
di _n "  aktual                    : " %8.4f `d_actual'
di "  rata-rata null placebo    : " %8.4f `m'  "   sd " %8.4f `s'
di "  jarak aktual dari pusat   : " %6.2f (`d_actual'-`m')/`s' " sd"
di "  p dua sisi (dipusatkan)   : " %6.4f (`ge2'+1)/(`B'+1)
quietly summarize d_placebo, detail
di "  persentil placebo  p5=" %7.4f r(p5) "  p50=" %7.4f r(p50) "  p95=" %7.4f r(p95)
quietly count if d_placebo > 0
di "  placebo positif           : " r(N) " dari " `B'
log close
