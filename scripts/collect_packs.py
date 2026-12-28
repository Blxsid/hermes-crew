#!/usr/bin/env python3
"""Collect today's packs from the Hermes task board before the composer runs.

For each lane, take today's newest non-TEST pack, matched by title prefix.
Chase a missing lane once, wait up to 3 minutes, then mark it MISSING.
Edit LANES and TZ to suit your setup.
"""
import shutil
import sqlite3
import subprocess
import time
from datetime import datetime, time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Los_Angeles")
DB = Path.home() / ".hermes/kanban.db"
COMPOSER = "composer"
LANES = [("Today pack", "planner"), ("Money pack", "analyst"), ("Net worth pack", "planner")]
WAIT_SECONDS = 180


def find(prefix, owner):
    """A pack is either a task for the composer (body) or an answered chase (summary)."""
    start = int(datetime.combine(datetime.now(TZ).date(), dtime.min, TZ).timestamp())
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=15)
    try:
        rows = con.execute(
            """select t.assignee, coalesce(t.body, ''),
                      (select r.summary from task_runs r where r.task_id = t.id
                        order by r.rowid desc limit 1)
               from tasks t
               where t.title like ? and t.title not like '%TEST%'
                 and t.assignee in (?, ?) and t.created_at >= ? and t.status != 'archived'
               order by (t.assignee = ?) desc, t.created_at desc""",
            (prefix + " \u00b7%", COMPOSER, owner, start, COMPOSER),
        ).fetchall()
    finally:
        con.close()
    for assignee, body, summary in rows:
        text = (body if assignee == COMPOSER else summary or "").strip()
        if text and not text.startswith("Briefing chase"):
            return text
    return None


def chase(prefix, owner):
    today = datetime.now(TZ).strftime("%a %b %d, %Y")
    subprocess.run(
        [shutil.which("hermes") or "hermes", "kanban", "create", f"{prefix} \u00b7 {today}",
         "--assignee", owner, "--max-runtime", "600", "--created-by", COMPOSER,
         "--body", f"Briefing chase: put your finished {prefix} in your completion summary."],
        check=False, capture_output=True, timeout=60,
    )


def main():
    found = {lane: find(*lane) for lane in LANES}
    missing = [lane for lane in LANES if not found[lane]]
    for lane in missing:
        chase(*lane)
    deadline = time.time() + WAIT_SECONDS
    while missing and time.time() < deadline:
        time.sleep(15)
        for lane in list(missing):
            found[lane] = find(*lane)
            if found[lane]:
                missing.remove(lane)
    for lane in LANES:
        print(f"===== {lane[0]} ({lane[1]}) =====\n{found[lane] or 'MISSING'}\n")


if __name__ == "__main__":
    main()
