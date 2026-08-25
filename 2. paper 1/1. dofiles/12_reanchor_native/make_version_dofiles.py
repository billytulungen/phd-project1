#!/usr/bin/env python3
"""
make_version_dofiles.py
-----------------------
Generate a baseline version's Tier-B do-files from the canonical nb2005 originals.

Usage:
    python3 "1. dofiles/12_reanchor_native/make_version_dofiles.py" 2008 [--all]
    (valid anchor: 2003, 2008, 2011; 2005 IS the canonical set and is never
     regenerated)

WHY THIS EXISTS. The four-version design needs the same ~70-step Tier-B battery
run against four different anchor years. Hand-editing that many files four times
is not reviewable. This generator applies one explicit, ordered transformation
and writes every result to disk next to a unified diff, so each change can be
read rather than trusted.

WHERE THE OUTPUT GOES. Not into a separate version tree. Every Tier-A artifact is
already year-suffixed (podes_mmi_p2008_b2008.dta, peta_desa_2008.gpkg, ...) and
every Tier-B output gets a _v<year> suffix here, so all four versions coexist in
the canonical folders with no path rewrites, no duplicated shared inputs, and no
`cd` juggling. Generated do-files live in 1. dofiles/versions/v<year>/ but still
run with the project root as the working directory.

THE FOUR STRUCTURAL EDITS (everything else is token renaming):

 1. wave_num. The originals build it from a hardcoded 2005-2024 list, which is
    wrong for every other anchor. The block becomes: take wave_num from the
    version analysis panel if it is there, otherwise rebuild it from THIS
    version's wave list. The fallback matters because several Tier-B files load
    the raw MMI panel rather than the analysis panel.
 2. g_wave. Same shape: use the panel's cohort if present, otherwise merge the
    version's own firstexp file on the anchor key.
 3. D_treat. Derived from the two above, with the same take-or-rebuild pattern.
 4. $ctrl_bxw. The originals hardcode 42 baseline-x-wave variable names ending
    at wave 8. A version with 5 or 6 waves has fewer, so the list is rebuilt at
    run time with `unab` from whatever bxw_* the panel actually carries.
"""
import os
import argparse
import difflib
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
SRC = ROOT / "1. dofiles"

# The DiD core the four-version comparison rests on. --all extends to every
# nb2005 Tier-B file.
# NOTE: 10_eventstudy_estcomp_figs_nb2005.do is deliberately NOT generated. It
# does not estimate anything: it `input`s a hardcoded matrix of nb2005
# conflict_any results and plots them. Token-renamed, it would export those same
# numbers as fig_estimator_comparison_v<year>.pdf captioned "v<year> baseline",
# i.e. one version's figure showing another version's estimates of another
# outcome. It has to be rewritten to read each version's saved estimates before
# it can join the battery.
CORE_FILES = [
    "06_analysis_main_windowed_nb2005.do",
    "08_analysis_csdid_nb2005.do",
    "08_analysis_sunab_nb2005.do",
    "08_dcdh_absorbing_nb2005.do",
    "13_stacked_event_nb2005.do",
    "34_pretrends_power_nb2005.do",
    "35_honestdid_csdid_nb2005.do",
    "08_honestdid_sa_nb2005.do",
    "11_export_staggered_windowed_nb2005.do",
]

# ── structural edits ─────────────────────────────────────────────────────────

WAVE_NUM_BLOCK = re.compile(
    r"^[ \t]*gen[ \t]+(?:byte[ \t]+|int[ \t]+)?wave_num[ \t]*=[ \t]*\.[ \t]*$"
    r"(?:\n[ \t]*replace[ \t]+wave_num[ \t]*=[ \t]*\d+[ \t]+if[ \t]+year_podes[ \t]*==[ \t]*\d+.*$)+"
    r"(?:\n[ \t]*(?:la|label)[ \t]+var[ \t]+wave_num.*$)?",
    re.MULTILINE,
)
# Wave LABELS as the analysis panels carry them: the first wave is 2003, the BPS
# release label, even though it was fielded in August 2002. podes_panel_harmonized
# labels the same wave 2002; the panels built by 12a do not. Verified 2026-08-11.
ALL_WAVES = [2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024]


def version_waves(year: str) -> list:
    return [w for w in ALL_WAVES if w >= int(year)]


def wave_num_repl(year: str) -> str:
    """Take wave_num from the panel; rebuild it if this file loaded something else.

    Not every Tier-B file loads the analysis panel: several load the raw MMI panel
    (podes_mmi_p<Y>_b<Y>.dta), which carries no wave arithmetic. A bare `confirm`
    kills those files, so the fallback rebuilds the index with THIS version's wave
    list rather than the 2005 one.
    """
    lines = [
        "* [version build] wave_num comes from the version analysis panel when that",
        "* is what was loaded; rebuilt here from this version's wave list otherwise.",
        "capture confirm variable wave_num",
        "if _rc {",
        "    gen wave_num = .",
    ]
    waves = version_waves(year)
    for i, w in enumerate(waves, start=2):
        lines.append(f"    replace wave_num = {i} if year_podes == {w}")
    lines.append(f'    label var wave_num "PODES wave index (2 = {waves[0]} ... '
                 f'{len(waves) + 1} = 2024)"')
    lines.append("}")
    return "\n".join(lines)

# A SECOND spelling of the same construction. 35_honestdid_csdid builds wave_num
# with a loop over a wave-list local instead of literal replace lines, so the
# pattern above misses it entirely, no guard is injected, and the file dies with
# r(110) the moment it loads a panel that already carries wave_num.
WAVE_NUM_LOOP = re.compile(
    r"^[ \t]*gen[ \t]+(?:byte[ \t]+|int[ \t]+)?wave_num[ \t]*=[ \t]*\.[ \t]*$\n"
    r"[ \t]*local[ \t]+\w+[ \t]+\"[\d ]+\"[ \t]*$\n"
    r"[ \t]*forvalues[ \t]+\w+[ \t]*=[ \t]*\d+/\d+[ \t]*\{[ \t]*$\n"
    r"(?:[^\n]*\n)*?"
    r"[ \t]*\}[ \t]*$",
    re.MULTILINE,
)

D_TREAT_BLOCK = re.compile(
    r"^[ \t]*gen[ \t]+(?:byte[ \t]+)?D_treat[ \t]*=[ \t]*\(wave_num[ \t]*>=[ \t]*g_wave.*$"
    r"(?:\n[ \t]*(?:la|label)[ \t]+var[ \t]+D_treat.*$)?",
    re.MULTILINE,
)
D_TREAT_REPL = (
    "* [version build] D_treat is precomputed in the version analysis panel;\n"
    "* rebuilt here for files that loaded the raw MMI panel instead.\n"
    "capture confirm variable D_treat\n"
    "if _rc gen byte D_treat = (wave_num >= g_wave & g_wave > 0)"
)

GWAVE_MERGE_START = re.compile(
    r"^[ \t]*merge[ \t]+m:1[ \t]+id_parent_\d+[ \t]+using[ \t]+\"[^\"]*firstexp_windowed[^\"]*\"")
GWAVE_TRAILER = re.compile(
    r"^[ \t]*(?:replace[ \t]+g_wave[ \t]*=[ \t]*0[ \t]+if[ \t]+missing\(g_wave\)"
    r"|(?:la|label)[ \t]+var[ \t]+g_wave)")
def gwave_repl(year: str) -> str:
    """00b already merged the cohort into the analysis panel; files that load the
    raw MMI panel still need the merge, and it must use the anchor key, since the
    version's firstexp file is keyed on id_parent_<anchor>."""
    return (
        "* [version build] g_wave is already in the version analysis panel; files\n"
        "* that loaded the raw MMI panel still need the merge, on the anchor key.\n"
        "capture confirm variable g_wave\n"
        "if _rc {\n"
        f"    merge m:1 id_parent_{year} using \"3. temp/firstexp_windowed_p{year}.dta\", ///\n"
        "        keepusing(g_wave) keep(master match) nogenerate\n"
        "    replace g_wave = 0 if missing(g_wave)\n"
        "}"
    )


def strip_gwave_merge(text: str, repl_line: str) -> tuple:
    """Drop the firstexp merge, its `///` continuation lines, and its trailers.

    A regex cannot do this safely: the merge is written across two physical lines
    joined by `///`, and a pattern that treats the continuation as optional
    silently leaves the second line orphaned, which Stata then reads as a
    command of its own (r(101)).
    """
    lines = text.split("\n")
    out, i, n_hits = [], 0, 0
    while i < len(lines):
        if GWAVE_MERGE_START.match(lines[i]):
            n_hits += 1
            # consume the logical line: keep going while it continues with ///
            while i < len(lines) and lines[i].rstrip().endswith("///"):
                i += 1
            i += 1                       # the final physical line of the merge
            while i < len(lines) and GWAVE_TRAILER.match(lines[i]):
                i += 1
            out.append(repl_line)
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out), n_hits

# Both names occur: some files call the hardcoded 42-name list ctrl_bxw, others
# ctrl_base. A version with 5 or 6 waves has fewer bxw_* variables and the last
# indices do not exist, so either spelling must be rebuilt at run time.
CTRL_BXW_GLOBAL = re.compile(
    r"^[ \t]*global[ \t]+(ctrl_bxw|ctrl_base)[ \t]+\"bxw_[^\"]*\"[ \t]*$", re.MULTILINE
)


def _ctrl_repl(m: "re.Match") -> str:
    name = m.group(1)
    # The list cannot be built here: these globals are set at the top of the file,
    # before any `use`, and `unab` needs variables in memory. The real assignment
    # is injected immediately after the panel load (see PANEL_LOAD below).
    return (
        "* [version build] the baseline-x-wave list has as many entries as this\n"
        f"* version has waves, so {name} is filled in right after the panel loads,\n"
        "* with `unab`, instead of being hardcoded to the 8-wave 2005 names.\n"
        f"global {name} \"\""
    )


CTRL_BXW_REPL = _ctrl_repl

# The windowed exposure columns are already merged into the version panel by 00b,
# and the version's own CSV is keyed on id_parent_<anchor> rather than the
# id_parent_2003 alias, so re-merging it here fails on the using file and would
# collide on mmi_w*/d6_w* even if it did not. Drop the import and the merge.
EXPO_IMPORT = re.compile(
    r"^[ \t]*import[ \t]+delimited[ \t]+\"3\. temp/exposure_windowed[^\"]*\"[^\n]*\n"
    r"(?:[ \t]*tempfile[ \t]+expo[^\n]*\n)?"
    r"(?:[ \t]*(?:qui[ \t]+|quietly[ \t]+)?save[ \t]+`expo'[^\n]*\n)?",
    re.MULTILINE,
)
EXPO_IMPORT_REPL = (
    "* [version build] windowed exposure is already in the version analysis panel\n"
)

EXPO_MERGE = re.compile(
    r"^[ \t]*merge[ \t]+m:1[ \t]+id_parent_\d+[ \t]+year_podes[ \t]+using[ \t]+`expo'[^\n]*\n"
    r"(?:[ \t]*foreach[ \t]+v[ \t]+of[ \t]+varlist[ \t]+mmi_w0[^\n]*\{\n"
    r"(?:[^\n]*\n)*?"
    r"[ \t]*\}\n)?",
    re.MULTILINE,
)
EXPO_MERGE_REPL = (
    "* [version build] exposure columns come from the panel; zero-filled there\n"
    "confirm variable d6_w1\n"
)

# Injected after the line that loads the analysis panel.
PANEL_LOAD = re.compile(
    r"^([ \t]*use[ \t]+\"4\. cleandata/(?:analysis_panel_nb2005|podes_mmi_native_b2005)\.dta\"[^\n]*)$",
    re.MULTILINE,
)
PANEL_LOAD_REPL = (
    r"\1\n"
    "* [version build] build the baseline-x-wave control list from what this\n"
    "* version's panel actually carries (7 controls x however many waves).\n"
    "capture unab _bxw_list : bxw_*\n"
    "if _rc == 0 {\n"
    "    if \"$ctrl_bxw\"  == \"\" global ctrl_bxw  \"`_bxw_list'\"\n"
    "    if \"$ctrl_base\" == \"\" global ctrl_base \"`_bxw_list'\"\n"
    "}\n"
    "di as text \"[version build] baseline x wave controls: \" wordcount(\"$ctrl_bxw\")"
)

# ── token renaming, longest and most specific first ──────────────────────────

def token_map(y: str) -> list:
    return [
        ("analysis_panel_nb2005", f"analysis_panel_v{y}"),
        ("firstexp_windowed_nb2005", f"firstexp_windowed_p{y}"),
        ("firstexp_windowed_p2005", f"firstexp_windowed_p{y}"),
        ("exposure_windowed_nb2005", f"exposure_windowed_p{y}"),
        ("exposure_windowed_p2005", f"exposure_windowed_p{y}"),
        ("podes_mmi_native_b2005", f"podes_mmi_p{y}_b{y}"),
        ("podes_mmi_p2005_b2005", f"podes_mmi_p{y}_b{y}"),
        ("podes_panel_p2005", f"podes_panel_p{y}"),
        ("mmi_annual_raster_native_b2005", f"mmi_annual_raster_native_b{y}"),
        ("mmi_event_native_b2005", f"mmi_event_native_b{y}"),
        ("krb_flag_native_b2005", f"krb_flag_native_b{y}"),
        ("chain_crosswalk_to_2005", f"chain_crosswalk_to_{y}"),
        ("chain_crosswalk_nb2005", f"chain_crosswalk_to_{y}"),
        ("peta_desa_2005", f"peta_desa_{y}"),
        ("id_parent_2005", f"id_parent_{y}"),
        ("prov_id_2005", f"prov_id_{y}"),
        # Intermediates that carry NO year token in the original. Left alone they
        # would be read and written by every version in turn, so version N would
        # silently consume version N-1's stacked-event inputs. Suffix them.
        ("3. temp/stacked_event_specific.dta", f"3. temp/stacked_event_specific_v{y}.dta"),
        ("3. temp/stacked_event_xwalk.csv", f"3. temp/stacked_event_xwalk_v{y}.csv"),
        ("3. temp/warga_event_specific.dta", f"3. temp/warga_event_specific_v{y}.dta"),
        ("3. temp/tab_evinf_panelA_stacked.dta", f"3. temp/tab_evinf_panelA_stacked_v{y}.dta"),
        # catch-alls last
        # Use the NATIVE key, not the id_parent_2003 alias. The alias exists only
        # on the analysis panels; the raw native panels (podes_mmi_p<Y>_b<Y>.dta)
        # carry id_parent_<Y> alone, so alias-based merges in the files that load
        # them died with r(111). The native key is present in BOTH, so this is
        # safe everywhere and removes the dependency on the alias entirely.
        ("id_parent_2003", f"id_parent_{y}"),
        ("nb2005", f"v{y}"),
        ("p2005", f"p{y}"),
        ("b2005", f"b{y}"),
    ]


BANNER = """********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/{src}
* Generator: 1. dofiles/12_reanchor_native/make_version_dofiles.py
* Version  : baseline anchor {year} (waves {waves})
*
* wave_num, g_wave and D_treat are NOT rebuilt here: they are carried by
* 4. cleandata/analysis_panel_v{year}.dta, which is the only artifact that knows
* this version's anchor year. $ctrl_bxw is read off the panel with `unab`.
*
* The merge key is still named id_parent_2003 for compatibility with the 2005-era
* battery, but it HOLDS {year} values. Check anchor_year, never the variable name.
*
* OUTCOMES: this version estimates conflict_communal (primary) and conflict_gate,
* replacing the source file's conflict_warga and conflict_any. Some inherited
* prose may still read as if describing the old pair.
********************************************************************************
"""

WAVES = {
    "2003": "2003 2005 2008 2011 2014 2018 2021 2024",
    "2005": "2005 2008 2011 2014 2018 2021 2024",
    "2008": "2008 2011 2014 2018 2021 2024",
    "2011": "2011 2014 2018 2021 2024",
}


def transform(text: str, year: str, src_name: str, legacy_outcomes: bool = False) -> tuple:
    """Return (new_text, list_of_applied_edit_names)."""
    applied = []
    for name, pat, repl in [
        ("wave_num", WAVE_NUM_BLOCK, "@@WAVENUM_FALLBACK@@"),
        ("wave_num loop", WAVE_NUM_LOOP, "@@WAVENUM_FALLBACK@@"),
        ("D_treat", D_TREAT_BLOCK, D_TREAT_REPL),
        ("ctrl_bxw", CTRL_BXW_GLOBAL, CTRL_BXW_REPL),
        ("expo import", EXPO_IMPORT, EXPO_IMPORT_REPL),
        ("expo merge", EXPO_MERGE, EXPO_MERGE_REPL),
        ("panel-load hook", PANEL_LOAD, PANEL_LOAD_REPL),
    ]:
        text, n = pat.subn(repl, text)
        if n:
            applied.append(f"{name}x{n}")

    # The stacked design hardcodes the 2005-era wave grid (onset 3..8). A version
    # with a longer grid silently drops its last cohort: v2003 runs 2..9, so every
    # earthquake whose onset is the 2024 wave was excluded from its stacked event
    # set while its own event producer counted them as usable.
    last_idx = len(version_waves(year)) + 1
    text, n_on = re.subn(r"own_onset[ \t]*>=[ \t]*3[ \t]*&[ \t]*own_onset[ \t]*<=[ \t]*8",
                         f"own_onset >= 3 & own_onset <= {last_idx}", text)
    if n_on:
        applied.append(f"onset windowx{n_on}")

    text, n = strip_gwave_merge(text, gwave_repl(year))
    if n:
        applied.append(f"g_wave mergex{n}")

    # OUTCOME SWAP. The 2005-era battery estimates the pair
    # (conflict_any, conflict_warga). The four-version design estimates
    # (conflict_gate, conflict_communal) instead, because conflict_any is not
    # what its label claims: from 2008 it is the union of communal SUBTYPES,
    # while at the 2005 anchor wave it is the bare gate, so the series is broad
    # at the anchor and narrow afterwards. Measured on the same villages,
    # conflict_any FALLS 22% across the panel while the stable gate RISES 18% --
    # the trend reverses once the definition stops moving. conflict_communal
    # (antar warga or antar suku) is the concept that survives every wave,
    # including 2002. Both replacements keep the primary/secondary slots, so no
    # structural edit is needed.
    if not legacy_outcomes:
        # `\b` is the wrong boundary here: `_` is a word character, so
        # \bconflict_any\b does NOT match inside `cs_att_conflict_any`. That
        # renamed every producer (`local cs_att_conflict_gate`) while leaving the
        # consumers (`cs_att_conflict_any`) dangling, and the staggered export
        # crashed on undefined locals in all three versions. Match on
        # non-alphanumeric boundaries instead so embedded identifiers are caught,
        # but refuse a trailing underscore so conflict_*_wide survives.
        _L, _R = r"(?<![A-Za-z0-9])", r"(?![A-Za-z0-9_])"
        text, n1 = re.subn(_L + r"conflict_any" + _R, "conflict_gate", text)
        text, n2 = re.subn(_L + r"conflict_warga" + _R, "conflict_communal", text)
        # descriptors inherited from the source described the OLD pair and would
        # now be false; fix the ones that name the concept rather than the variable
        text = text.replace('"(composite)"', '"(gate)"')
        text = text.replace("(definition changes at 2008; comparability caveat)",
                            "(bare mass-brawl gate; missing at wave 2002)")
        text = text.replace("= composite (", "= mass-brawl gate (")
        if n1 or n2:
            applied.append(f"outcome swap(any->gate x{n1}, warga->communal x{n2})")

    # In the nb2005 battery `year_podes == 2005` always denotes the FIRST panel
    # wave (diagnostic counts of the always-treated cohort). Every version numbers
    # its first panel wave 2, so this is the faithful, version-agnostic rendering.
    text, n = re.subn(r"year_podes[ \t]*==[ \t]*2005", "wave_num == 2", text)
    if n:
        applied.append(f"first-wave literalx{n}")

    for old, new in token_map(year):
        text = text.replace(old, new)

    # Substitute the generated wave_num fallback LAST. It contains literal
    # `year_podes == <wave>` comparisons, and one of the rewrites above turns
    # `year_podes == 2005` into `wave_num == 2`. Injecting earlier produced
    # `replace wave_num = 3 if wave_num == 2` in every v2003 file, which renumbered
    # the anchor wave to 3 and left the 2005 wave with a missing index.
    text = text.replace("@@WAVENUM_FALLBACK@@", wave_num_repl(year))

    # Exhibit text that the outcome swap made FALSE. These strings are printed
    # into .tex table headers and figure captions, so a stale one becomes a false
    # claim in the paper rather than a stale comment in a do-file.
    prewave = {"2003": "its own first wave (2003, enumerated August 2002)",
               "2005": "PODES 2003 (enumerated August 2002)",
               "2008": "PODES 2005",
               "2011": "PODES 2008"}[year]
    predisc = {"2003": "contemporaneous with the first sample wave, so it is NOT "
                       "pre-treatment for villages exposed before August 2002",
               "2005": "before the sample period, so it cannot itself respond to exposure",
               "2008": "inside the earthquake history; see the b0_contaminated flag",
               "2011": "inside the earthquake history; see the b0_contaminated flag"}[year]
    for old, new in [
        ("Outcome: any communal conflict (binary)",
         "Outcome: mass brawl, gate item (binary)"),
        # The note is written across two `///`-continued string literals in the
        # source, so it has to be matched line by line, not as one sentence.
        ("Baseline values are taken from PODES 2003 (enumerated August 2002), before the sample period,",
         f"Baseline values are taken from {prewave}, which is"),
        ("so they cannot themselves respond to exposure. Lagged rather than baseline covariates would be",
         f"{predisc}. Lagged rather than baseline covariates would be"),
        ("Warga conflict (consistent def.)", "Communal conflict (warga or suku)"),
        ("Any communal conflict (composite)", "Mass brawl (gate item)"),
        ("outcome = warga conflict", "outcome = communal conflict (warga or suku)"),
        ("Effect on P(any communal conflict)", "Effect on P(mass brawl, gate)"),
        ("dCdH Event Study: Composite Communal Conflict",
         "dCdH Event Study: Mass Brawl (gate item)"),
        ("ATT on P(any communal conflict)", "ATT on P(mass brawl, gate)"),
        ("[warga] ", "[communal] "),
    ]:
        text = text.replace(old, new)

    text = BANNER.format(src=src_name, year=year, waves=WAVES[year]) + text
    return text, applied


def main() -> int:
    ap = argparse.ArgumentParser()
    # 2005 is allowed even though it is the canonical baseline: running it through
    # the same generator is what makes the four columns comparable. It picks up
    # the outcome swap and the take-or-rebuild wave arithmetic, so v2005 is
    # estimated by the same code path as the other three rather than by its own.
    ap.add_argument("year", choices=["2003", "2005", "2008", "2011"])
    ap.add_argument("--all", action="store_true",
                    help="transform every *_nb2005.do, not just the DiD core")
    ap.add_argument("--clean", action="store_true",
                    help="delete the version folder first")
    ap.add_argument("--legacy-outcomes", action="store_true",
                    help="keep (conflict_any, conflict_warga) instead of "
                         "(conflict_gate, conflict_communal)")
    args = ap.parse_args()
    y = args.year

    out_dir = SRC / "versions" / f"v{y}"
    if args.clean and out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    diff_path = out_dir / f"_TRANSFORM_DIFF_v{y}.txt"

    if args.all:
        files = sorted(p.name for p in SRC.glob("*_nb2005.do"))
    else:
        files = CORE_FILES

    diffs = []
    n_ok = 0
    for fname in files:
        src_path = SRC / fname
        if not src_path.exists():
            print(f"  SKIP (missing): {fname}")
            continue
        original = src_path.read_text(encoding="utf-8")
        new_text, applied = transform(original, y, fname, args.legacy_outcomes)
        new_name = fname.replace("nb2005", f"v{y}")
        (out_dir / new_name).write_text(new_text, encoding="utf-8")
        n_ok += 1
        print(f"  {fname}  ->  {new_name}   edits: {', '.join(applied) or 'tokens only'}")
        diffs.extend(difflib.unified_diff(
            original.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=f"a/{fname}", tofile=f"b/{new_name}", n=2))

    diff_path.write_text("".join(diffs), encoding="utf-8")
    print(f"\n  {n_ok} file(s) written to {out_dir}")
    print(f"  unified diff: {diff_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
