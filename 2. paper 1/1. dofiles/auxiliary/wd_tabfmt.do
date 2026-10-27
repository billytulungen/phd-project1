********************************************************************************
* wd_tabfmt.do   (new, 2026-09-27)
* Number-formatting programs for the WD manuscript tables, following top
* economics journal convention: three decimals, math minus sign (LaTeX $-$),
* no "-0.000". Load with: do "1. dofiles/auxiliary/wd_tabfmt.do"
*   wdnum x [d]  -> r(s): x with d decimals (default 3)
*   wdse  x [d]  -> r(s): "(x)" for standard errors
* Output: none
********************************************************************************
capture program drop wdnum
program define wdnum, rclass
    args x d
    if "`d'" == "" local d 3
    if missing(`x') {
        return local s ""
        exit
    }
    local v = round(`x', 10^(-`d'))
    if abs(`v') < 10^(-`d') / 2 local v = 0
    local a = strtrim(string(abs(`v'), "%18.`d'f"))
    if `v' < 0 return local s = char(36) + "-" + "`a'" + char(36)
    else return local s = "`a'"
end

capture program drop wdse
program define wdse, rclass
    args x d
    if "`d'" == "" local d 3
    if missing(`x') {
        return local s ""
        exit
    }
    local a = strtrim(string(`x', "%18.`d'f"))
    return local s = "(" + "`a'" + ")"
end
