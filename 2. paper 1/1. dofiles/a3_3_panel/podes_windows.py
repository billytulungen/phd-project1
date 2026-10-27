"""
podes_windows.py
----------------
Shared PODES timing constants for the a3 chain (imported, not run).

ENUM : first day of enumeration per wave (2011 and 2014 April from the enumerator manual and form; 2021 June; 2018 and
       2024 May; 2005 and 2008 May assumed, undocumented). Same values as 25_episode_window_a3.py:36-37.
WIN  : first day of the 12-month recall window (ENUM minus 12 months).
WIDX : wave order 0..6; wave_num in the panel is WIDX + 2.
"""
import pandas as pd

ENUM = {y: pd.Timestamp(v) for y, v in {2005: "2005-05-01", 2008: "2008-05-01", 2011: "2011-04-01",
                                         2014: "2014-04-01", 2018: "2018-05-01", 2021: "2021-06-01",
                                         2024: "2024-05-01"}.items()}
WIN = {y: v - pd.DateOffset(months=12) for y, v in ENUM.items()}
WAVES = sorted(ENUM)
WIDX = {y: i for i, y in enumerate(WAVES)}
BUF = pd.Timedelta(days=30)


def ym(ts: pd.Timestamp) -> int:
    """Months since Jan 1960 (Stata %tm)."""
    return (ts.year - 1960) * 12 + ts.month - 1


def window_months(year: int) -> list[int]:
    """Stata %tm months fully inside the recall window of a wave: [WIN, ENUM)."""
    return list(range(ym(WIN[year]), ym(ENUM[year])))
