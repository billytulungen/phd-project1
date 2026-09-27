********************************************************************************
* wd_tabfmt.do   (baru, 2026-09-27)
* Program format angka untuk tabel naskah WD, mengikuti konvensi jurnal
* ekonomi teratas: tiga desimal, tanda minus matematika (LaTeX $-$), tanpa
* "-0.000". Dipanggil dengan: do "1. dofiles/auxiliary/wd_tabfmt.do"
*   wdnum x [d]  -> r(s): angka x dengan d desimal (bawaan 3)
*   wdse  x [d]  -> r(s): "(x)" untuk galat baku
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
