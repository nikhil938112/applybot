"""
utils/export.py — Export application history to CSV / Excel for external tracking.

Usage:
  python -c "from utils.export import export_csv; export_csv()"
  python -c "from utils.export import export_excel; export_excel()"
"""
import csv
import json
from pathlib import Path
from datetime import datetime
from loguru import logger

DATA_DIR = Path(__file__).parent.parent / "data"
EXPORTS_DIR = DATA_DIR / "exports"
EXPORTS_DIR.mkdir(exist_ok=True)


def load_apps() -> list:
    path = DATA_DIR / "applications.json"
    if not path.exists():
        return []
    with open(path) as f:
        return json.load(f)


def export_csv(output_path: str = None) -> str:
    """Export all applications to a CSV file."""
    apps = load_apps()
    if not apps:
        logger.warning("No applications to export")
        return ""

    filename = output_path or str(EXPORTS_DIR / f"applications_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")

    fields = ["timestamp", "platform", "title", "company", "location", "mode", "match_score", "status", "reason"]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for app in apps:
            writer.writerow({k: app.get(k, "") for k in fields})

    logger.success(f"📊 Exported {len(apps)} applications to {filename}")
    return filename


def export_excel(output_path: str = None) -> str:
    """Export all applications to an Excel file with formatting."""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        logger.error("openpyxl not installed. Run: pip install openpyxl")
        return ""

    apps = load_apps()
    if not apps:
        logger.warning("No applications to export")
        return ""

    filename = output_path or str(EXPORTS_DIR / f"applications_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Applications"

    # Header row styling
    headers = ["Date", "Platform", "Job Title", "Company", "Location", "Work Mode", "Match %", "Status", "Reason"]
    header_fill = PatternFill("solid", fgColor="1E2335")
    header_font = Font(bold=True, color="6B8AFF")

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Status colors
    status_fills = {
        "applied": PatternFill("solid", fgColor="D1FAE5"),
        "skipped": PatternFill("solid", fgColor="F3F4F6"),
        "failed":  PatternFill("solid", fgColor="FEE2E2"),
    }

    # Data rows
    fields = ["timestamp", "platform", "title", "company", "location", "work_mode", "match_score", "status", "reason"]
    for row_idx, app in enumerate(apps, 2):
        for col_idx, field in enumerate(fields, 1):
            val = app.get(field, "")
            if field == "timestamp" and val:
                try:
                    val = datetime.fromisoformat(val).strftime("%Y-%m-%d %H:%M")
                except Exception:
                    pass
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            status = app.get("status", "")
            if status in status_fills:
                cell.fill = status_fills[status]

    # Auto-width columns
    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=0)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    # Summary sheet
    ws2 = wb.create_sheet("Summary")
    total = len(apps)
    applied = sum(1 for a in apps if a.get("status") == "applied")
    skipped = sum(1 for a in apps if a.get("status") == "skipped")
    by_platform = {}
    for a in apps:
        p = a.get("platform", "unknown")
        by_platform[p] = by_platform.get(p, 0) + (1 if a.get("status") == "applied" else 0)

    summary_data = [
        ("Metric", "Value"),
        ("Total Applied", applied),
        ("Total Skipped", skipped),
        ("Total Records", total),
        ("LinkedIn Applied", by_platform.get("linkedin", 0)),
        ("Naukri Applied",   by_platform.get("naukri", 0)),
        ("Indeed Applied",   by_platform.get("indeed", 0)),
        ("Export Date", datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]
    for row in summary_data:
        ws2.append(row)

    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 20

    wb.save(filename)
    logger.success(f"📊 Excel exported: {filename}")
    return filename


def print_summary():
    """Print a quick text summary to terminal."""
    apps = load_apps()
    if not apps:
        print("No applications logged yet.")
        return

    total = len(apps)
    applied = sum(1 for a in apps if a.get("status") == "applied")
    skipped = sum(1 for a in apps if a.get("status") == "skipped")
    by_plat = {}
    for a in apps:
        p = a.get("platform", "?")
        if a.get("status") == "applied":
            by_plat[p] = by_plat.get(p, 0) + 1

    print(f"\n{'═'*40}")
    print(f"  📊 ApplyBot — Application Summary")
    print(f"{'═'*40}")
    print(f"  Total applied : {applied}")
    print(f"  Total skipped : {skipped}")
    print(f"  Total records : {total}")
    print(f"\n  By platform:")
    for p, count in by_plat.items():
        bar = "█" * min(count, 20)
        print(f"    {p:<10} {bar} {count}")
    print()
