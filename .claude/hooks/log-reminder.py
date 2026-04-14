#!/usr/bin/env python3
"""
Stop hook: tracks response count and reminds about session logs.
Counter is date-scoped (resets daily) to avoid cross-session noise.
Fires every 8 responses within the day.
"""
import sys
from pathlib import Path
from datetime import date

TODAY = date.today().isoformat()
COUNTER_FILE = Path.home() / ".claude" / f"phd_log_counter_{TODAY}.txt"
REMIND_EVERY = 8

def main():
    try:
        count = int(COUNTER_FILE.read_text().strip()) if COUNTER_FILE.exists() else 0
    except Exception:
        count = 0

    count += 1
    try:
        COUNTER_FILE.write_text(str(count))
    except Exception:
        pass

    if count % REMIND_EVERY == 0:
        print(
            f"\n[SESSION LOG REMINDER — response #{count} today]\n"
            "Have you updated quality_reports/session_logs/ recently?\n"
            "If a key decision was made this session, append it now before context compresses.\n",
            file=sys.stderr
        )

    sys.exit(0)

if __name__ == "__main__":
    main()
