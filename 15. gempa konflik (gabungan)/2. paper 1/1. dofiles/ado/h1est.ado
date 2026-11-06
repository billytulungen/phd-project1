*! h1est.ado: stacked event-study estimator of PAP v3 (Paper 1), shared by 82_, 85_ and 86_.
*! Bins grp x event time k (k != -1) x stack (sidx), one reghdfe regression with unit x stack FE (us) and the given time
*! FE, district clusters (kab4; option cl() for another cluster variable); lincom aggregates over stacks: n-weighted and equal-weighted k = 0, horizon subsets
*! (uses globals hle12_<sidx>), k = 1, k = -2, k = -3; joint pre-trend test. A stack enters only if grp units have the
*! outcome at k = -1 and k = 0. Requires variables sidx, unit, k, us, kab4 in memory.
*! 2026-10-19 (post-freeze bug fix): a bin whose SE is below 1e-8 (not identified, e.g. no comparison unit or a single
*! cluster in the stack) is excluded from the aggregates; before, only an SE of exactly zero was excluded.
program define h1est, rclass
    * y = outcome; grp = 0/1 group whose event-time bins are estimated; fe = time FE group; touse = sample;
    * pfx = bin prefix. A stack enters only if grp units have y at k = -1 and k = 0 (PAP v3 section 6 rule).
    syntax varname, grp(varname) fe(varname) touse(varname) pfx(name) [cl(varname)]
    if "`cl'" == "" local cl kab4
    local y `varlist'
    tempvar am1 a0 sm1 s0 es tg
    quietly {
        gen byte `am1' = `grp' == 1 & k == -1 & !missing(`y') & `touse'
        gen byte `a0' = `grp' == 1 & k == 0 & !missing(`y') & `touse'
        bys sidx: egen byte `sm1' = max(`am1')
        bys sidx: egen byte `s0' = max(`a0')
        gen byte `es' = `touse' & `sm1' & `s0' & !missing(`y')
        egen byte `tg' = tag(sidx unit) if `es' & `grp' == 1
        levelsof sidx if `es', local(J)
        local regs ""
        local ntot = 0
        foreach j of local J {
            count if `tg' == 1 & sidx == `j'
            local n`j' = r(N)
            local ntot = `ntot' + r(N)
            foreach kk in -3 -2 0 1 2 {
                local kn = cond(`kk' < 0, "m" + string(abs(`kk')), string(`kk'))
                count if `es' & `grp' == 1 & sidx == `j' & k == `kk'
                if r(N) > 0 {
                    capture drop `pfx'`j'_`kn'
                    gen byte `pfx'`j'_`kn' = `es' & `grp' == 1 & sidx == `j' & k == `kk'
                    local regs "`regs' `pfx'`j'_`kn'"
                }
            }
        }
    }
    local nJ : word count `J'
    if `nJ' == 0 | "`regs'" == "" {
        di as error "h1est: no stack has `grp' units with `y' at k = -1 and k = 0; specification skipped"
        return scalar nJ = 0
        exit
    }
    reghdfe `y' `regs' if `es', absorb(us `fe') vce(cluster `cl')
    return scalar N = e(N)
    return scalar nJ = `nJ'
    return scalar ntreat = `ntot'
    return local J "`J'"
    return local regs "`regs'"
    foreach j of local J {
        return scalar n`j' = `n`j''
    }
    * aggregates: n-weighted and equal-weighted k = 0; horizon subsets; k = 1; k = -2
    foreach agg in b0w b0eq b0le12 b0gt12 b1w bm2w bm3w {
        local kn = cond(inlist("`agg'", "b1w"), "1", cond("`agg'" == "bm2w", "m2", cond("`agg'" == "bm3w", "m3", "0")))
        local den = 0
        local cnt = 0
        foreach j of local J {
            local inc = 1
            if "`agg'" == "b0le12" local inc = (${hle12_`j'} == 1)
            if "`agg'" == "b0gt12" local inc = (${hle12_`j'} == 0)
            capture confirm variable `pfx'`j'_`kn'
            if _rc local inc = 0
            if `inc' {
                capture local tmp = _se[`pfx'`j'_`kn']
                if _rc local inc = 0
                else if `tmp' < 1e-8 local inc = 0
            }
            if `inc' {
                local den = `den' + `n`j''
                local cnt = `cnt' + 1
            }
        }
        if `cnt' == 0 continue
        local expr ""
        foreach j of local J {
            local inc = 1
            if "`agg'" == "b0le12" local inc = (${hle12_`j'} == 1)
            if "`agg'" == "b0gt12" local inc = (${hle12_`j'} == 0)
            capture confirm variable `pfx'`j'_`kn'
            if _rc local inc = 0
            if `inc' {
                capture local tmp = _se[`pfx'`j'_`kn']
                if _rc local inc = 0
                else if `tmp' < 1e-8 local inc = 0
            }
            if `inc' {
                local wj = cond("`agg'" == "b0eq", 1 / `cnt', `n`j'' / `den')
                local expr "`expr' + `wj' * `pfx'`j'_`kn'"
            }
        }
        quietly lincom `expr'
        return scalar `agg'_b = r(estimate)
        return scalar `agg'_se = r(se)
        return scalar `agg'_lo = r(lb)
        return scalar `agg'_hi = r(ub)
        return scalar `agg'_p = r(p)
        return scalar `agg'_n = `cnt'
        return local `agg'_expr "`expr'"
    }
    * joint pre-trend test over all pre-period bins
    local pre ""
    foreach v of local regs {
        if strpos("`v'", "_m") local pre "`pre' `v'"
    }
    if "`pre'" != "" {
        quietly test `pre'
        return scalar pre_p = r(p)
        return scalar pre_df = r(df)
    }
end
