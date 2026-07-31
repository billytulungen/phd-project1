"""
99_cleanup_temp.py
------------------
Purge `3. temp/` after a successful pipeline run, without destroying the
intermediates the pipeline cannot cheaply rebuild.

`3. temp/` is not a scratch directory despite the name. It holds two very
different kinds of file mixed together:

  DURABLE  produced by Tier A and consumed across sessions. Rebuilding means
           re-running `clean_podes_0024.do` (~45 min), the ShakeMap spatial join
           (~47 min), or the boundary build. Never delete automatically.
  SCRATCH  written by one pipeline step and read by the next inside the same
           run. A full master run recreates them.

Because `3. temp/` is gitignored, a deletion cannot be undone with git. So the
script never guesses: DURABLE is an explicit curated whitelist, and everything
else is classified by scanning the actual script corpus for its filename.

  regenerable   some LIVE script mentions it -> safe to purge, will come back
  archive-only  only a retired do-file in `1. dofiles/_archive/` mentions it
                -> purging is a one-way decision, needs --include-archive
  orphan        nothing mentions it at all -> needs --include-archive too

Default is a DRY RUN. Nothing is deleted unless --apply is passed.

    python3 "1. dofiles/99_cleanup_temp.py"                    # report only
    python3 "1. dofiles/99_cleanup_temp.py" --apply            # purge regenerable
    python3 "1. dofiles/99_cleanup_temp.py" --apply --include-archive

Log: 2. log/99_cleanup_temp.log
"""

import argparse
import datetime
import logging
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
TEMP = PROJECT_ROOT / "3. temp"
LOG_FILE = PROJECT_ROOT / "2. log/99_cleanup_temp.log"

# ── Curated whitelist: expensive to rebuild, consumed across sessions ─────────
DURABLE = {
    # boundary geometry (needs the raw BPS shapefiles to rebuild)
    "peta_desa_2005.gpkg",
    "peta_desa_2003.gpkg",
    "peta_desa_2005_OLD_2011shp.gpkg.bak",      # L2 source for build_peta_2005
    # raw PODES -> pre-aggregate (clean_podes_0024.do, ~45 min)
    "podes_full_preaggregate.dta",
    # crosswalks
    "chain_crosswalk_to_2003.csv",
    "chain_crosswalk_to_2005.csv",
    "chain_crosswalk_nb2005.csv",
    "chain_crosswalk_b2003.csv",
    "crosswalk_b2003.csv",
    "crosswalk_all_waves_to_2003.dta",
    "crosswalk_2005_2014_to_2003.dta",
    "crosswalk_2018_2024_to_2003.dta",
    "manual_corrections_to_2003.csv",
    # ShakeMap spatial join (~47 min)
    "mmi_annual_raster_native_b2005.csv",
    "mmi_event_native_b2005.csv",
    # M1 drop-in inputs, and the *_B2003BAK guards M1 asserts on
    "exposure_windowed_p2005.csv",
    "mech_fresh_p2005.csv",
    "firstexp_windowed_p2005.dta",
    "exposure_windowed_nb2005_B2003BAK.csv",
    "mech_fresh_nb2005_B2003BAK.csv",
    "firstexp_windowed_nb2005_B2003BAK.dta",
    # village centroids
    "village_centroids_p2005.csv",
    "village_centroids_2003.csv",
}

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()


def script_corpus():
    """Return (live_text, archive_text). The replication package counts as live:
    a file it reads is part of the deliverable, not scratch."""
    def collect(base, exclude=None):
        out = []
        for p in Path(base).rglob("*"):
            if p.is_file() and p.suffix.lower() in (".do", ".py", ".r"):
                if exclude and exclude in str(p):
                    continue
                out.append(p)
        return out

    live = (collect(PROJECT_ROOT / "1. dofiles", exclude="_archive")
            + collect(PROJECT_ROOT / "replication_package")
            + collect(PROJECT_ROOT / "replication-template-master"))
    arch = collect(PROJECT_ROOT / "1. dofiles/_archive")

    def blob(ps):
        out = []
        for p in ps:
            try:
                out.append(p.read_text(errors="ignore"))
            except Exception:                                   # noqa: BLE001
                pass
        return "\n".join(out)

    log.info(f"  script corpus: {len(live)} live, {len(arch)} archived")
    return blob(live), blob(arch)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true",
                    help="actually delete (default is a dry run)")
    ap.add_argument("--include-archive", action="store_true",
                    help="also purge files only a retired do-file can rebuild")
    a = ap.parse_args()

    log.info("=" * 72)
    log.info(f"99_cleanup_temp.py  {'APPLY' if a.apply else 'DRY RUN'}  "
             f"{datetime.date.today().isoformat()}")
    log.info("=" * 72)

    live, arch = script_corpus()
    files = [f for f in TEMP.iterdir() if f.is_file() and not f.name.startswith(".")]

    durable = set(DURABLE)
    for f in files:                       # a referenced .shp needs its sidecars
        if f.suffix.lower() == ".shp" and (f.name in live or f.name in durable):
            durable.update(g.name for g in files if g.stem == f.stem)

    buckets: dict[str, list[Path]] = {"durable": [], "regenerable": [],
                                      "archive_only": [], "orphan": []}
    for f in files:
        if f.name in durable:
            buckets["durable"].append(f)
        elif f.name in live:
            buckets["regenerable"].append(f)
        elif f.name in arch:
            buckets["archive_only"].append(f)
        else:
            buckets["orphan"].append(f)

    def mb(ps):
        return sum(p.stat().st_size for p in ps) / 1e6

    log.info("")
    for k in ("durable", "regenerable", "archive_only", "orphan"):
        log.info(f"  {k:13s} {len(buckets[k]):3d} file  {mb(buckets[k]):8.0f} MB")

    targets = list(buckets["regenerable"])
    if a.include_archive:
        targets += buckets["archive_only"] + buckets["orphan"]
    else:
        if buckets["archive_only"] or buckets["orphan"]:
            log.info("")
            log.info(f"  NOT touching {len(buckets['archive_only'])} archive-only and "
                     f"{len(buckets['orphan'])} orphan files "
                     f"({mb(buckets['archive_only'] + buckets['orphan']):.0f} MB).")
            log.info("  No live script rebuilds them; pass --include-archive to purge.")

    log.info("")
    log.info(f"  targeted: {len(targets)} file, {mb(targets):.0f} MB")
    for p in sorted(targets, key=lambda x: -x.stat().st_size)[:15]:
        log.info(f"    {p.stat().st_size/1e6:8.1f} MB  {p.name}")

    if not a.apply:
        log.info("")
        log.info("  DRY RUN, nothing deleted. Re-run with --apply to purge.")
        return 0

    freed = mb(targets)
    for p in targets:
        os.remove(p)
    log.info("")
    log.info(f"  deleted {len(targets)} file, {freed:.0f} MB freed")
    log.info("  NOTE: a subsequent Tier B run must start from master step B0.0 "
             "(M1_dropin_2005_inputs.do) so the drop-in inputs are rewritten.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
