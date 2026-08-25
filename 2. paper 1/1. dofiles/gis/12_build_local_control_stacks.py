#!/usr/bin/env python3
"""
12_build_local_control_stacks.py
--------------------------------
Local-comparison stacks for the event-by-event design (referee P1): for each
earthquake, the control group is the villages that felt the SAME shock at a
sub-damaging intensity (mean MMI in [4,6)), not a broad never-treated set. This
holds the earthquake, region, and hazard fixed and varies only whether shaking
crossed the damage threshold (MMI>=VI).

Treated_e   = villages whose FIRST MMI>=VI exposure is event e (event_assignment).
Control_e   = villages with mean MMI in [4,6) from event e that are NOT yet
              MMI>=VI-treated as of e's onset (own first-VI onset > e's onset, or
              never), so controls are clean felt-but-not-damaged comparisons.

Input:  3. temp/mmi_event_native_b2005.csv (id_parent_2005, event_id, event_date, mmi_mean_event)
        3. temp/event_assignment_nb2005.csv (id_parent_2005, first_event_id, onset_wave)
Output: 3. temp/local_control_stacks.csv
        (event_id, e_onset, id_parent_2003, treated, own_onset)
"""
import os
import logging
from pathlib import Path
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))

ev = pd.read_csv(ROOT / "3. temp" / "mmi_event_native_b2005.csv", dtype={"id_parent_2005": str})
assign = pd.read_csv(ROOT / "3. temp" / "event_assignment_nb2005.csv", dtype={"id_parent_2005": str})
log.info(f"[load] event-village rows={len(ev):,}  assigned villages={len(assign):,}")

# each village's first MMI>=VI onset wave (99 = never)
own = assign[["id_parent_2005", "onset_wave"]].rename(columns={"onset_wave": "own_onset"})
onset_of = dict(zip(assign["first_event_id"], assign["onset_wave"]))  # not per-event unique; recompute below

# per-event onset wave = onset of any village assigned first to it (use event_summary logic)
esum = pd.read_csv(ROOT / "3. temp" / "event_summary_nb2005.csv")
e_onset = dict(zip(esum["event_id"], esum["onset_wave"]))
# usable staggered events (onset 3-8, >=20 first-treated villages)
usable = set(esum[(esum.onset_wave.between(3, 8)) & (esum.n_first_treated >= 20)]["event_id"])
log.info(f"[events] usable staggered events (onset 3-8, >=20 first-treated) = {len(usable)}")

# treated per event = villages whose FIRST VI event is e
treated = assign[assign.first_event_id.isin(usable)][["first_event_id", "id_parent_2005", "onset_wave"]].copy()
treated = treated.rename(columns={"first_event_id": "event_id", "onset_wave": "own_onset"})
treated["treated"] = 1
treated["e_onset"] = treated["event_id"].map(e_onset)

# continuous MMI per (event, village) for the intensity design (felt+ shaking)
mmi_ev = ev[ev.event_id.isin(usable)].groupby(["event_id", "id_parent_2005"], as_index=False)["mmi_mean_event"].max()

# local felt controls per event = villages with MMI in [4,6) from e
felt = ev[(ev.mmi_mean_event >= 4) & (ev.mmi_mean_event < 6) & (ev.event_id.isin(usable))][
    ["event_id", "id_parent_2005"]].drop_duplicates()
felt = felt.merge(own, on="id_parent_2005", how="left")
felt["own_onset"] = felt["own_onset"].fillna(99)
felt["e_onset"] = felt["event_id"].map(e_onset)
# clean controls: not yet VI-treated as of e's onset (own first-VI onset strictly after e, or never)
felt = felt[felt["own_onset"] > felt["e_onset"]].copy()
felt["treated"] = 0
# a felt-control village must not also be in the treated set of the same event
felt = felt.merge(treated[["event_id", "id_parent_2005"]].assign(_t=1),
                  on=["event_id", "id_parent_2005"], how="left")
felt = felt[felt["_t"].isna()].drop(columns="_t")
log.info(f"[sets] treated rows={len(treated):,}  local-felt-control rows={len(felt):,}")

out = pd.concat([treated[["event_id", "e_onset", "id_parent_2005", "treated", "own_onset"]],
                 felt[["event_id", "e_onset", "id_parent_2005", "treated", "own_onset"]]], ignore_index=True)
# attach continuous MMI for each (event, village)
out = out.merge(mmi_ev, on=["event_id", "id_parent_2005"], how="left")
out = out.rename(columns={"id_parent_2005": "id_parent_2003", "mmi_mean_event": "mmi"})
out.to_csv(ROOT / "3. temp" / "local_control_stacks.csv", index=False)
log.info(f"[save] local_control_stacks.csv rows={len(out):,}  mmi non-null={out.mmi.notna().sum():,}")
# per-event control counts summary
cc = out[out.treated == 0].groupby("event_id").size()
tc = out[out.treated == 1].groupby("event_id").size()
log.info(f"[summary] events with >=1 local control: {cc.gt(0).sum()} / {len(usable)}; "
         f"median controls/event={int(cc.median()) if len(cc) else 0}; "
         f"median treated/event={int(tc.median()) if len(tc) else 0}")
