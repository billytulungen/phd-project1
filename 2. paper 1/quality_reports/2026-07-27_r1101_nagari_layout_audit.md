# Layout Audit: PODES 2011 nagari/jorong `r1101` conflict block

Date: 2026-07-27
Question: does the West Sumatra questionnaire support the same
warga / desa / suku harmonisation as the desa `r1301` block?
**Answer: yes, fully, and BPS states the crosswalk itself.**

Sources: `00. rawdata/PODES/PODES 2011/PODES 2011 Jorong/Layout Podes 2011 desa jorong nagari.xlsx`
(sheets `Jorong2011_d1_d2`, `Nagari2011_d2`), plus a live read of the DBFs.
Log: `2. log/audit_r1101_nagari.log`. Do-file: `1. dofiles/audit_r1101_nagari.do`.

---

## 1. The block lives in the JORONG file, not the nagari file

The cleaner was looking in the right place. `podes_jorong_2011_d2.dbf`
(3,631 jorong records) carries a gate plus **seven** sub-type counts, exactly
mirroring the desa `r1301` structure.

The BPS layout workbook carries an explicit desa-equivalent column. This is not
inference:

| jorong var | BPS-stated desa equivalent | label (verbatim) | harmonised to |
|---|---|---|---|
| `r1101a` | `1301a` | Keberadaan Kejadian perkelahian massal | gate |
| `r1101bak2` | `1301b1k2` | Jumlah perkelahian antar kelompok warga | **`conflict_warga`** |
| `r1101bbk2` | `1301b2k2` | Jumlah perkelahian antar warga antar nagari | **`conflict_desa`** |
| `r1101bck2` | `1301b3k2` | Jumlah perkelahian antar warga dengan aparat keamanan | skip (not communal) |
| `r1101bdk2` | `1301b4k2` | Jumlah perkelahian antar warga dengan aparat pemerintah | skip (not communal) |
| `r1101bek2` | `1301b5k2` | Jumlah perkelahian antar pelajar/mahasiswa | skip |
| `r1101bfk2` | `1301b6k2` | Jumlah perkelahian antar suku | **`conflict_suku`** |
| `r1101bgk2` | `1301b7k2` | Jumlah perkelahian lainnya | skip |

Note `1301b2` is "antar desa/kelurahan" in the desa questionnaire and "antar
warga antar **nagari**" in the jorong one. Same concept, adapted to the West
Sumatra administrative unit, so `conflict_desa` is the correct target.

The existing cleaner code was reaching for `r1101bck2` and `r1101bdk2` for
`fight_sec` / `fight_state`. Those two assignments are **semantically correct**
(aparat keamanan / aparat pemerintah). What was missing is that the three
communal types (a, b, f) were never built, which is why
`conflict_intergroup` stayed `.`.

## 2. Structural checks pass

Verified against the raw DBF:

- Gate `r1101a`: 60 of 3,631 jorong = **1.65%** report a mass brawl.
- Sub-type counts are non-missing **only** when the gate is 1 (60/60), and
  `r1101b{s}k2 > 0 while gate != 1` returns **0** for all seven types.
- Gate == 1 with no positive sub-type: **0 of 60**. The block is internally
  consistent, so `max` over (a, b, f) is a safe construction.
- Positives by type: a=24, b=34, c=0, d=1, e=6, f=0, g=2.

The desa reference block behaves identically: gate 2,522 of 77,961 (3.23%), all
seven sub-types non-missing exactly on the 2,522 gated records. Relative
frequencies are consistent across the two instruments (types 1 and 2 dominate;
3, 4 and 6 are rarest). The two zero cells in the jorong data (c and f) are
expected at n=60 given the desa rates of 4.8% and 4.0%.

## 3. The nagari file asks the same gate, without the decomposition

`podes_nagari_2011_d2.dbf` (648 nagari) also carries `r1101a`, verbatim
*"Apakah ada perkelahian massal setahun terakhir?"* — the same question at the
nagari level. Its follow-ups are different: `r1101b` = whether the most frequent
brawl could be resolved, `r1101c` = who mediated. **No 7-type decomposition.**

Decisive cross-validation: the nagari-level gate rate and the max-over-jorong
aggregate agree exactly.

| | rate |
|---|---|
| nagari file `r1101a == 1` | 40/648 = **0.0617** |
| max over jorong `r1101a` within nagari | **0.0617** |

So the two instruments are mutually consistent, and the nagari-level variable is
available as an independent validation of the aggregated gate.

## 4. Bonus find: the West Sumatra crime block is also available

`r1102{01..10}k2` in the nagari file is **not** part of the conflict block. It is
the crime grid, the nagari counterpart of desa `r1302`:

`01` pencurian, `02` pencurian dengan kekerasan, `03` penipuan/penggelapan,
`04` penganiayaan, `05` pembakaran, `06` perkosaan/tindak asusila,
`07` narkoba, `08` perjudian, `09` pembunuhan, `10` (…), each with a `k3`
trend-vs-last-year follow-up.

This matters because theft is a live mechanism outcome in the paper. West
Sumatra's theft data exists and is currently unused. Worth folding in when the
mechanism panel is next rebuilt.

## 5. Recommended construction (ready to apply)

In the jorong block of `clean_podes_0024.do`, alongside the existing
`fight_sec` / `fight_state`, and before the jorong→nagari aggregation:

```stata
cap destring r1101a, replace
foreach s in a b f {
    cap destring r1101b`s'k2, replace
}
gen conflict_warga = 0
replace conflict_warga = 1 if r1101a == 1 & r1101bak2 > 0 & !mi(r1101bak2)
replace conflict_warga = . if mi(r1101a)

gen conflict_desa = 0
replace conflict_desa = 1 if r1101a == 1 & r1101bbk2 > 0 & !mi(r1101bbk2)
replace conflict_desa = . if mi(r1101a)

gen conflict_suku = 0
replace conflict_suku = 1 if r1101a == 1 & r1101bfk2 > 0 & !mi(r1101bfk2)
replace conflict_suku = . if mi(r1101a)

gen conflict_intergroup = max(conflict_warga, conflict_desa, conflict_suku)
replace conflict_intergroup = . if mi(r1101a)
```

The existing `by codes: egen temp = max(...)` aggregation already covers
`fight_*`; the conflict variables must be added to that varlist so a nagari is
coded conflicted if any of its jorong reports.

Validation to run after building it: the aggregated `r1101a` gate must reproduce
the nagari file's own `r1101a` at 0.0617. That is a genuine independent check,
not a tautology, because the two come from different questionnaires.

## 6. One caveat that must be disclosed, not silently absorbed

A nagari contains a **median of 5 jorong (mean 5.6, max 28)**. Under `max`
aggregation the nagari-level rate is 6.17% against 3.23% for desa elsewhere,
roughly 1.9×. That is not a coding error, it is the unit of observation: a
nagari is a larger settlement than a desa.

Village fixed effects absorb the level, so this does not by itself bias the
within-village estimate. But two things follow:

1. West Sumatra villages will enter with a visibly higher baseline conflict rate.
   The descriptive table needs a footnote, otherwise it reads as a data error.
2. Recovering these villages interacts with the pemekaran `(max)`-collapse
   artifact documented in the pipeline audit (§C2 of
   `2026-07-27_clean2005_pipeline_audit.md`). Re-run that contamination test
   after the recovery, since West Sumatra adds ~457 villages whose measured
   conflict is a union over ~5.6 sub-units.

Also note `police` is unharmonised for nagari (0/657 non-missing), so recovered
villages carry a missing `L_police` at wave 2014 and those cells drop from the
controlled specification.

---

## Verdict

The `r1101` layout audit is **closed**. The block fully supports the desa-level
harmonisation, the mapping is documented by BPS rather than inferred, and the
nagari-level gate provides an exact independent validation. The remaining work is
implementation plus the two disclosures in §6, not further investigation.
