#!/usr/bin/env python3
"""
Stop hook: tracks response count per session and reminds about session logs.
Fires after every response. Reminder every 8 responses.
"""
import sys
import json
from pathlib import Path

COUNTER_FILE = Path.home() / ".claude" / "phd_session_counter.txt"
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
        msg = (
            f"\n[SESSION LOG REMINDER — response #{count}]\n"
            "Have you updated quality_reports/session_logs/ recently?\n"
            "If a key decision was made this session, append it now before context compresses.\n"
        )
        print(msg, file=sys.stderr)

    sys.exit(0)

if __name__ == "__main__":
    main()
