#!/usr/bin/env python3
"""
PostToolUse[Edit|Write] hook: reminds to run Stata and check log
after editing a .do file. Prints to stderr (shown as hook feedback).
"""
import sys
import json

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "") or tool_input.get("path", "")

    if file_path.endswith(".do"):
        dofile = file_path.split("/")[-1]
        logfile = dofile.replace(".do", ".log")
        msg = (
            f"\n[VERIFY REMINDER]\n"
            f"You edited: {dofile}\n"
            f"Before reporting done: run it in Stata and read 2. log/{logfile} for errors.\n"
            f"Search for 'r(' or 'error' in the log. Check output files were created.\n"
        )
        print(msg, file=sys.stderr)

    sys.exit(0)

if __name__ == "__main__":
    main()
