"""
Update the "Website-Automation code" tab of the Google Sheet with the
results of the latest GitHub Actions run.

Input : logs/results.tsv   (written by the workflow, one line per script)
          <script file name> \t <PASS|FAIL|TIMEOUT> \t <exit code> \t <seconds>
Output: Desktop (Status)  -> column I  (found by header, falls back to I)
        Mobile (Status)   -> column J  (found by header, falls back to J)
        Last Run (IST)    -> found by header, created next to the last header if missing

How a script is matched to a row
  1. sheet_mapping.json (repo root): {"<script file name>": "<text of the Cases cell, column C>"}
     The row whose column C equals that text is used, so inserting rows in the
     sheet does not break anything. A plain row number (e.g. 50) also works.
  2. Otherwise: any cell in the row whose text equals the base script name,
     ignoring case, spaces, "_", "-", ".py" and "(M)".
  Scripts ending in "(M)" fill the Mobile column, all others fill the Desktop column.

Env vars
  GOOGLE_SERVICE_ACCOUNT_JSON  service-account key (JSON text)       [required]
  SHEET_ID                     spreadsheet id                        [required]
  SHEET_TAB                    tab name (default: Website-Automation code)
  RUN_URL                      link to the Actions run (for the Last Run cell)
  DRY_RUN=1                    print what would change, write nothing
"""

import json
import os
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

RESULTS_FILE = os.environ.get("RESULTS_FILE", "logs/results.tsv")
MAPPING_FILE = os.environ.get("MAPPING_FILE", "sheet_mapping.json")
TAB = os.environ.get("SHEET_TAB", "Website-Automation code")
DESKTOP_FALLBACK_COL = 9   # I
MOBILE_FALLBACK_COL = 10   # J
LAST_RUN_HEADER = "Last Run (IST)"

STATUS_TEXT = {"PASS": "Pass", "FAIL": "Fail", "TIMEOUT": "Fail (Timeout)"}


def norm(text):
    """'HomePage_Redirection_CityPage(M).py' -> 'homepageredirectioncitypage'"""
    t = str(text).strip().lower()
    t = re.sub(r"\.py$", "", t)
    t = re.sub(r"\(m\)$", "", t.strip())
    return re.sub(r"[^a-z0-9]", "", t)


def file_key(name):
    """Exact script identity, keeping the (M) marker: 'X(M).py' -> 'x(m)'."""
    t = re.sub(r"\.py$", "", str(name).strip().lower())
    return re.sub(r"[^a-z0-9()]", "", t)


def is_mobile(script_name):
    return bool(re.search(r"\(m\)(\.py)?$", script_name.strip(), re.I))


def col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def read_results(path):
    results = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and parts[0]:
                results.append({"script": parts[0], "status": parts[1].upper(),
                                 "exit": parts[2] if len(parts) > 2 else "",
                                 "secs": parts[3] if len(parts) > 3 else ""})
    return results


def find_header(rows):
    """Return (header_row_index0, desktop_col, mobile_col, lastrun_col or None)."""
    for i, row in enumerate(rows[:15]):
        cells = [norm(c) for c in row]
        if "desktopstatus" in cells or "mobilestatus" in cells:
            d = cells.index("desktopstatus") + 1 if "desktopstatus" in cells else DESKTOP_FALLBACK_COL
            m = cells.index("mobilestatus") + 1 if "mobilestatus" in cells else MOBILE_FALLBACK_COL
            lr = cells.index(norm(LAST_RUN_HEADER)) + 1 if norm(LAST_RUN_HEADER) in cells else None
            return i, d, m, lr
    print("::warning::'Desktop (Status)' header not found - using columns I and J, header row 1")
    return 0, DESKTOP_FALLBACK_COL, MOBILE_FALLBACK_COL, None


def build_row_index(rows, header_idx, skip_cols):
    """normalized script name -> 1-based row number (first match wins)."""
    index = {}
    for i in range(header_idx + 1, len(rows)):
        for c, val in enumerate(rows[i], start=1):
            if c in skip_cols or not str(val).strip():
                continue
            key = norm(val)
            if key and key not in index:
                index[key] = i + 1
    return index


def plan_updates(rows, results, mapping, run_url, now_ist):
    header_idx, dcol, mcol, lrcol = find_header(rows)
    header_row_no = header_idx + 1
    updates, notes = [], []

    if lrcol is None:
        header = rows[header_idx] if header_idx < len(rows) else []
        used = max((c for c, v in enumerate(header, start=1) if str(v).strip()), default=0)
        lrcol = max(used + 1, mcol + 1)
        updates.append({"range": f"{col_letter(lrcol)}{header_row_no}", "values": [[LAST_RUN_HEADER]]})
        notes.append(f"Created '{LAST_RUN_HEADER}' header in column {col_letter(lrcol)}")

    row_index = build_row_index(rows, header_idx, {dcol, mcol, lrcol})
    case_rows = {}
    for i in range(header_idx + 1, len(rows)):
        if len(rows[i]) > 2 and rows[i][2].strip():
            case_rows.setdefault(rows[i][2].strip(), i + 1)
    mapping_rows = {}
    for k, v in mapping.items():
        if k.startswith("_"):
            continue
        row = v if isinstance(v, int) else case_rows.get(str(v).strip())
        if row:
            mapping_rows[file_key(k)] = row
        else:
            notes.append(f"sheet_mapping.json: no row with Cases = '{v}' (for {k})")

    stamp = now_ist.strftime("%d-%b-%Y %I:%M %p IST")
    last_run_value = f'=HYPERLINK("{run_url}","{stamp}")' if run_url else stamp

    matched, unmatched, touched_rows = [], [], set()
    for r in results:
        key = norm(r["script"])
        row = mapping_rows.get(file_key(r["script"])) or row_index.get(key)
        if not row:
            unmatched.append(r["script"])
            continue
        col = mcol if is_mobile(r["script"]) else dcol
        status = STATUS_TEXT.get(r["status"], r["status"].title())
        updates.append({"range": f"{col_letter(col)}{row}", "values": [[status]]})
        touched_rows.add(row)
        matched.append((r["script"], row, col_letter(col), status))

    for row in sorted(touched_rows):
        updates.append({"range": f"{col_letter(lrcol)}{row}", "values": [[last_run_value]]})

    return {"updates": updates, "matched": matched, "unmatched": unmatched,
            "notes": notes, "cols": (col_letter(dcol), col_letter(mcol), col_letter(lrcol)),
            "header_row": header_row_no, "lrcol": lrcol}


def write_summary(plan, dry_run):
    lines = ["", "## Google Sheet update" + (" (dry run)" if dry_run else ""),
             f"Desktop → **{plan['cols'][0]}**, Mobile → **{plan['cols'][1]}**, "
             f"Last Run → **{plan['cols'][2]}** (header row {plan['header_row']})", ""]
    lines += [f"- {n}" for n in plan["notes"]]
    if plan["matched"]:
        lines += ["", "| Script | Row | Cell | Status |", "|---|---|---|---|"]
        lines += [f"| {s} | {row} | {c}{row} | {st} |" for s, row, c, st in plan["matched"]]
    if plan["unmatched"]:
        lines += ["", "**Not found in the sheet (add the script name to its row, or to sheet_mapping.json):**"]
        lines += [f"- {s}" for s in plan["unmatched"]]
    text = "\n".join(lines) + "\n"
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text)


def main():
    dry_run = os.environ.get("DRY_RUN") == "1"
    if not os.path.exists(RESULTS_FILE):
        print(f"::warning::{RESULTS_FILE} not found - scripts did not run, nothing to update")
        return 0
    results = read_results(RESULTS_FILE)
    if not results:
        print("::warning::No script results recorded - nothing to update")
        return 0

    mapping = {}
    if os.path.exists(MAPPING_FILE):
        with open(MAPPING_FILE, encoding="utf-8") as f:
            mapping = json.load(f)

    import gspread
    from google.oauth2.service_account import Credentials

    creds = Credentials.from_service_account_info(
        json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets"])
    ws = gspread.authorize(creds).open_by_key(os.environ["SHEET_ID"]).worksheet(TAB)

    rows = ws.get_all_values()
    plan = plan_updates(rows, results, mapping, os.environ.get("RUN_URL", ""),
                        datetime.now(ZoneInfo("Asia/Kolkata")))

    if not dry_run and plan["updates"]:
        if plan["lrcol"] > ws.col_count:
            ws.add_cols(plan["lrcol"] - ws.col_count)
        ws.batch_update(plan["updates"], value_input_option="USER_ENTERED")
    write_summary(plan, dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
