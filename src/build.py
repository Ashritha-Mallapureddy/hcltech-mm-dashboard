#!/usr/bin/env python3
"""Build the HCLTech Supply Chain Analyst sample.

Generates synthetic SAP S/4HANA Materials Management rows for Apr 2025 to
Mar 2026, loads SQLite, applies the KPI views, and writes the dashboard data.
The rows are a portfolio sample. They are not an HCLTech export.
"""

from __future__ import annotations

import csv
import json
import random
import sqlite3
from calendar import monthrange
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
DB_PATH = DATA / "hcltech_mm.sqlite"
AS_OF = date(2026, 3, 21)
SEED = 20250402

PLANTS = [
    ("IN01", "Noida delivery stores", "Noida", "Campus and delivery-centre stores"),
    ("IN02", "Chennai delivery stores", "Chennai", "Campus and delivery-centre stores"),
    ("IN03", "Bengaluru delivery stores", "Bengaluru", "Campus and delivery-centre stores"),
    ("IN04", "Hyderabad delivery stores", "Hyderabad", "Campus and delivery-centre stores"),
    ("IN05", "Pune delivery stores", "Pune", "Campus and delivery-centre stores"),
]

VENDORS = [
    ("V1001", "Northline Devices", "IN", "Technology"),
    ("V1002", "Meridian IT Supply", "IN", "Technology"),
    ("V1003", "Bluepeak Networks", "IN", "Technology"),
    ("V1004", "Helios Power Systems", "IN", "Technology"),
    ("V1005", "Veda Components", "IN", "Technology"),
    ("V1006", "Kite Device Care", "IN", "Technology"),
    ("V2001", "Apex Campus Stores", "IN", "Business Services"),
    ("V2002", "Cedar Office Systems", "IN", "Business Services"),
    ("V2003", "Ridgeway Consumables", "IN", "Business Services"),
    ("V2004", "Saffron Facilities", "IN", "Business Services"),
    ("V2005", "Orion Workplace", "IN", "Business Services"),
    ("V2006", "Pinnacle Print", "IN", "Business Services"),
]

# Vendor reliability used only to shape the sample. Not a real scorecard.
VENDOR_QUALITY = {
    "V1001": 0.96,
    "V1002": 0.93,
    "V1003": 0.88,
    "V1004": 0.91,
    "V1005": 0.84,
    "V1006": 0.90,
    "V2001": 0.95,
    "V2002": 0.92,
    "V2003": 0.87,
    "V2004": 0.80,
    "V2005": 0.93,
    "V2006": 0.89,
}

MATERIALS = [
    ("MAT-1001", "Business laptop 14 inch", "HAWA", "IT-HW", "EA", "Technology", 99.0, ""),
    ("MAT-1002", "Monitor 27 inch", "HAWA", "IT-HW", "EA", "Technology", 98.0, ""),
    ("MAT-1003", "USB-C docking station", "HAWA", "IT-HW", "EA", "Technology", 97.0, ""),
    ("MAT-1004", "Wireless headset", "HAWA", "IT-HW", "EA", "Technology", 96.0, "GROSS_WEIGHT"),
    ("MAT-1005", "Access switch 24 port", "HAWA", "IT-NW", "EA", "Technology", 99.0, ""),
    ("MAT-1006", "SSD 1 TB", "HAWA", "IT-HW", "EA", "Technology", 94.0, "MANUFACTURER;GROSS_WEIGHT"),
    ("MAT-1007", "UPS 1 kVA", "HAWA", "IT-PW", "EA", "Technology", 98.0, ""),
    ("MAT-1008", "Memory module 16 GB", "HAWA", "IT-HW", "EA", "Technology", 91.0, "MANUFACTURER;EAN;GROSS_WEIGHT"),
    ("MAT-1009", "Wireless keyboard", "HAWA", "IT-HW", "EA", "Technology", 97.0, ""),
    ("MAT-1010", "Wireless mouse", "HAWA", "IT-HW", "EA", "Technology", 95.0, "EAN"),
    ("MAT-1011", "Laptop charger 65 W", "HAWA", "IT-HW", "EA", "Technology", 93.0, "MANUFACTURER"),
    ("MAT-1012", "Patch panel 24 port", "HAWA", "IT-NW", "EA", "Technology", 88.0, "MANUFACTURER;GROSS_WEIGHT;STORAGE_COND"),
    ("MAT-2001", "Black toner cartridge", "HIBE", "BS-PR", "EA", "Business Services", 98.0, ""),
    ("MAT-2002", "A4 copier paper, carton", "HIBE", "BS-PR", "CAR", "Business Services", 99.0, ""),
    ("MAT-2003", "RFID access badge", "HIBE", "BS-SC", "EA", "Business Services", 96.0, "EAN"),
    ("MAT-2004", "Cat6 patch cord 2 m", "HIBE", "BS-NW", "EA", "Business Services", 97.0, ""),
    ("MAT-2005", "Asset label roll", "HIBE", "BS-SC", "EA", "Business Services", 92.0, "MANUFACTURER;GROSS_WEIGHT"),
    ("MAT-2006", "Task chair", "HAWA", "BS-FC", "EA", "Business Services", 98.0, ""),
    ("MAT-2007", "Water filter cartridge", "HIBE", "BS-FC", "EA", "Business Services", 90.0, "MANUFACTURER;SHELF_LIFE"),
    ("MAT-2008", "Cleaning kit, floor", "HIBE", "BS-FC", "EA", "Business Services", 95.0, ""),
    ("MAT-2009", "Visitor badge pack", "HIBE", "BS-SC", "PK", "Business Services", 87.0, "EAN;GROSS_WEIGHT;STORAGE_COND"),
    ("MAT-2010", "Whiteboard marker set", "HIBE", "BS-OF", "PK", "Business Services", 99.0, ""),
]

PRICE = {
    "MAT-1001": 78000,
    "MAT-1002": 18500,
    "MAT-1003": 9200,
    "MAT-1004": 3400,
    "MAT-1005": 42000,
    "MAT-1006": 6100,
    "MAT-1007": 12500,
    "MAT-1008": 2800,
    "MAT-1009": 1600,
    "MAT-1010": 900,
    "MAT-1011": 2400,
    "MAT-1012": 7800,
    "MAT-2001": 4200,
    "MAT-2002": 1450,
    "MAT-2003": 180,
    "MAT-2004": 220,
    "MAT-2005": 650,
    "MAT-2006": 8900,
    "MAT-2007": 1100,
    "MAT-2008": 480,
    "MAT-2009": 320,
    "MAT-2010": 260,
}

VENDOR_FOR_MAT = {
    "MAT-1001": ["V1001", "V1002"],
    "MAT-1002": ["V1001", "V1002"],
    "MAT-1003": ["V1002", "V1006"],
    "MAT-1004": ["V1002", "V1006"],
    "MAT-1005": ["V1003"],
    "MAT-1006": ["V1005", "V1002"],
    "MAT-1007": ["V1004"],
    "MAT-1008": ["V1005"],
    "MAT-1009": ["V1001", "V1006"],
    "MAT-1010": ["V1001", "V1006"],
    "MAT-1011": ["V1005", "V1001"],
    "MAT-1012": ["V1003"],
    "MAT-2001": ["V2006", "V2002"],
    "MAT-2002": ["V2003", "V2001"],
    "MAT-2003": ["V2001", "V2005"],
    "MAT-2004": ["V2001", "V1003"],
    "MAT-2005": ["V2005"],
    "MAT-2006": ["V2002", "V2004"],
    "MAT-2007": ["V2004"],
    "MAT-2008": ["V2004", "V2003"],
    "MAT-2009": ["V2005", "V2001"],
    "MAT-2010": ["V2002", "V2003"],
}

TARGETS = [
    ("confirmation_sla", "PO confirmation SLA", 95.0, "%", "Share of PO lines confirmed within 2 days of the PO date."),
    ("otif", "OTIF goods receipt", 92.0, "%", "Share of PO lines received on or before the delivery date, in full."),
    ("gr_complete", "Goods-receipt completion", 96.0, "%", "Share of PO lines with a goods receipt."),
    ("stockout", "Stock-out rate", 3.0, "%", "Share of storage-location stocks at or below zero. Lower is better."),
    ("slow_mover", "Slow-mover rate", 18.0, "%", "Share of storage-location stocks with no issue in 90 days. Lower is better."),
    ("master_complete", "Material-master completeness", 98.0, "%", "Average share of mandatory material-master fields filled."),
]


def month_starts() -> list[date]:
    months = []
    year, month = 2025, 4
    while (year, month) <= (2026, 3):
        months.append(date(year, month, 1))
        month += 1
        if month == 13:
            month = 1
            year += 1
    return months


def add_days(start: date, days: int) -> date:
    return start + timedelta(days=days)


def iso(value: date | None) -> str | None:
    return None if value is None else value.isoformat()


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate() -> dict[str, list[dict]]:
    rng = random.Random(SEED)
    plants = [
        {"werks": werks, "name1": name1, "city": city, "role": role}
        for werks, name1, city, role in PLANTS
    ]
    vendors = [
        {"lifnr": lifnr, "name1": name1, "land1": land1, "category": category}
        for lifnr, name1, land1, category in VENDORS
    ]
    materials = [
        {
            "matnr": matnr,
            "maktx": maktx,
            "mtart": mtart,
            "matkl": matkl,
            "meins": meins,
            "category": category,
            "completeness_pct": completeness,
            "missing_fields": missing,
        }
        for matnr, maktx, mtart, matkl, meins, category, completeness, missing in MATERIALS
    ]

    marc = []
    stock = {}
    last_issue = {}
    for plant in plants:
        for material in materials:
            matnr = material["matnr"]
            werks = plant["werks"]
            minbe = 8 if material["category"] == "Technology" else 18
            if matnr in {"MAT-1001", "MAT-1005", "MAT-1007", "MAT-2006"}:
                minbe = 4
            eisbe = max(2, minbe // 2)
            plifz = 7 if material["category"] == "Technology" else 5
            marc.append(
                {
                    "matnr": matnr,
                    "werks": werks,
                    "minbe": minbe,
                    "eisbe": eisbe,
                    "plifz": plifz,
                }
            )
            opening = rng.randint(minbe + 6, minbe + 36)
            stock[(matnr, werks)] = opening
            last_issue[(matnr, werks)] = None

    eban, ekko, ekpo, ekbe, mseg = [], [], [], [], []
    snapshots = []
    po_seq = 4500001000
    pr_seq = 1000001000
    mat_doc = 5000001000
    gr_doc = 5100001000

    for month in month_starts():
        year_month = month.strftime("%Y-%m")
        last_day = monthrange(month.year, month.month)[1]
        month_end = date(month.year, month.month, last_day)
        if month_end > AS_OF:
            month_end = AS_OF

        for plant in plants:
            werks = plant["werks"]
            po_count = rng.randint(16, 26)
            for _ in range(po_count):
                material = rng.choice(materials)
                matnr = material["matnr"]
                lifnr = rng.choice(VENDOR_FOR_MAT[matnr])
                quality = VENDOR_QUALITY[lifnr]
                qty = rng.randint(2, 12) if material["category"] == "Technology" else rng.randint(6, 40)
                price = round(PRICE[matnr] * rng.uniform(0.96, 1.05), 2)
                bedat = add_days(month, rng.randint(0, min(24, last_day - 1)))
                if bedat > AS_OF:
                    continue
                pr_date = add_days(bedat, -rng.randint(1, 8))
                lead = rng.randint(4, 12)
                eindt = add_days(bedat, lead)
                banfn = str(pr_seq)
                pr_seq += 1
                ebeln = str(po_seq)
                po_seq += 1
                ebelp = "00010"

                confirmed = rng.random() < (0.94 + 0.05 * quality)
                confirmation_date = None
                if confirmed:
                    confirm_lag = 1 if rng.random() < (0.70 + 0.28 * quality) else rng.randint(3, 5)
                    confirmation_date = add_days(bedat, confirm_lag)
                    if confirmation_date > AS_OF:
                        confirmation_date = None

                eban.append(
                    {
                        "banfn": banfn,
                        "bnfpo": "00010",
                        "matnr": matnr,
                        "werks": werks,
                        "menge": qty,
                        "badat": iso(pr_date),
                        "ebeln": ebeln,
                    }
                )
                ekko.append(
                    {
                        "ebeln": ebeln,
                        "lifnr": lifnr,
                        "bedat": iso(bedat),
                        "bsart": "NB",
                        "ekorg": "GPS1",
                        "waers": "INR",
                    }
                )
                ekpo.append(
                    {
                        "ebeln": ebeln,
                        "ebelp": ebelp,
                        "matnr": matnr,
                        "werks": werks,
                        "menge": qty,
                        "netpr": price,
                        "eindt": iso(eindt),
                        "confirmation_date": iso(confirmation_date),
                        "category": material["category"],
                        "banfn": banfn,
                    }
                )

                will_receive = eindt <= AS_OF and rng.random() < (0.93 + 0.06 * quality)
                if eindt > AS_OF:
                    will_receive = rng.random() < 0.35 and add_days(bedat, 3) <= AS_OF
                if will_receive:
                    late = rng.random() > (0.74 + 0.24 * quality)
                    delay = rng.randint(1, 6) if late else rng.randint(-2, 0)
                    gr_date = add_days(eindt, delay)
                    if gr_date < bedat:
                        gr_date = add_days(bedat, 2)
                    if gr_date > AS_OF:
                        will_receive = False
                if will_receive:
                    short = rng.random() > min(0.995, quality + 0.12)
                    gr_qty = qty - rng.randint(1, max(1, qty // 4)) if short and qty > 1 else qty
                    value = round(gr_qty * price, 2)
                    belnr = str(gr_doc)
                    gr_doc += 1
                    ekbe.append(
                        {
                            "ebeln": ebeln,
                            "ebelp": ebelp,
                            "belnr": belnr,
                            "bewtp": "E",
                            "budat": iso(gr_date),
                            "menge": gr_qty,
                            "wrbtr": value,
                        }
                    )
                    mseg.append(
                        {
                            "mblnr": belnr,
                            "zeile": "0001",
                            "bwart": "101",
                            "matnr": matnr,
                            "werks": werks,
                            "menge": gr_qty,
                            "budat": iso(gr_date),
                            "ebeln": ebeln,
                        }
                    )
                    stock[(matnr, werks)] += gr_qty

                    invoice = rng.random() < 0.92
                    if invoice:
                        mismatch = rng.random() < 0.07
                        ir_qty = gr_qty + (rng.choice([-1, 1]) if mismatch and gr_qty > 1 else 0)
                        ir_qty = max(1, ir_qty)
                        ir_value = round(ir_qty * price * (1.04 if mismatch and ir_qty == gr_qty else 1), 2)
                        ekbe.append(
                            {
                                "ebeln": ebeln,
                                "ebelp": ebelp,
                                "belnr": str(gr_doc),
                                "bewtp": "Q",
                                "budat": iso(min(add_days(gr_date, rng.randint(1, 10)), AS_OF)),
                                "menge": ir_qty,
                                "wrbtr": ir_value,
                            }
                        )
                        gr_doc += 1

                    if rng.random() < 0.04:
                        ret_qty = 1
                        ret_date = min(add_days(gr_date, rng.randint(2, 12)), AS_OF)
                        ret_doc = str(mat_doc)
                        mat_doc += 1
                        mseg.append(
                            {
                                "mblnr": ret_doc,
                                "zeile": "0001",
                                "bwart": "122",
                                "matnr": matnr,
                                "werks": werks,
                                "menge": ret_qty,
                                "budat": iso(ret_date),
                                "ebeln": ebeln,
                            }
                        )
                        stock[(matnr, werks)] = max(0, stock[(matnr, werks)] - ret_qty)

            # Goods issues during the month. A minority of SKU locations stop
            # moving after December so the slow-mover check has real rows.
            for material in materials:
                matnr = material["matnr"]
                slow_key = (sum(ord(ch) for ch in matnr + werks) % 9) == 0
                if slow_key and month >= date(2026, 1, 1):
                    continue
                issues = rng.randint(1, 3)
                for _ in range(issues):
                    issue_day = add_days(month, rng.randint(0, min(26, last_day - 1)))
                    if issue_day > AS_OF:
                        continue
                    on_hand = stock[(matnr, werks)]
                    safety = next(
                        row["eisbe"]
                        for row in marc
                        if row["matnr"] == matnr and row["werks"] == werks
                    )
                    if on_hand <= safety:
                        continue
                    qty = min(on_hand - safety, rng.randint(1, 4 if material["category"] == "Technology" else 8))
                    if qty <= 0:
                        continue
                    doc = str(mat_doc)
                    mat_doc += 1
                    mseg.append(
                        {
                            "mblnr": doc,
                            "zeile": "0001",
                            "bwart": "201",
                            "matnr": matnr,
                            "werks": werks,
                            "menge": qty,
                            "budat": iso(issue_day),
                            "ebeln": None,
                        }
                    )
                    stock[(matnr, werks)] -= qty
                    last_issue[(matnr, werks)] = issue_day

        # Month-end snapshot after receipts and issues.
        for plant in plants:
            for category in ("Technology", "Business Services"):
                value = 0.0
                stockouts = 0
                locations = 0
                for material in materials:
                    if material["category"] != category:
                        continue
                    matnr = material["matnr"]
                    qty = stock[(matnr, plant["werks"])]
                    value += qty * PRICE[matnr]
                    locations += 1
                    if qty <= 0:
                        stockouts += 1
                snapshots.append(
                    {
                        "year_month": year_month,
                        "werks": plant["werks"],
                        "category": category,
                        "stock_value": round(value, 2),
                        "stockouts": stockouts,
                        "sku_locations": locations,
                    }
                )

    # A small, reviewable set of stock-outs and reorder breaches for the watch list.
    for matnr, werks, qty in (
        ("MAT-1008", "IN02", 0),
        ("MAT-2007", "IN05", 0),
        ("MAT-1012", "IN04", 0),
        ("MAT-2009", "IN01", 2),
        ("MAT-1006", "IN03", 3),
        ("MAT-2005", "IN02", 4),
    ):
        stock[(matnr, werks)] = qty

    mard = []
    for plant in plants:
        for material in materials:
            matnr = material["matnr"]
            werks = plant["werks"]
            qty = stock[(matnr, werks)]
            issued = last_issue[(matnr, werks)]
            mard.append(
                {
                    "matnr": matnr,
                    "werks": werks,
                    "lgort": "0001",
                    "labst": qty,
                    "stock_value": round(qty * PRICE[matnr], 2),
                    "last_issue_date": iso(issued),
                }
            )

    return {
        "t001w": plants,
        "lfa1": vendors,
        "mara": materials,
        "marc": marc,
        "mard": mard,
        "eban": eban,
        "ekko": ekko,
        "ekpo": ekpo,
        "ekbe": ekbe,
        "mseg": mseg,
        "stock_snapshot": snapshots,
        "sla_targets": [
            {
                "kpi_id": kpi_id,
                "kpi_name": name,
                "target_value": target,
                "unit": unit,
                "definition": definition,
            }
            for kpi_id, name, target, unit, definition in TARGETS
        ],
    }


def load_sqlite(tables: dict[str, list[dict]]) -> sqlite3.Connection:
    DATA.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript((ROOT / "sql" / "001_schema.sql").read_text(encoding="utf-8"))
    for name, rows in tables.items():
        if not rows:
            continue
        columns = list(rows[0].keys())
        placeholders = ", ".join("?" for _ in columns)
        conn.executemany(
            f"INSERT INTO {name} ({', '.join(columns)}) VALUES ({placeholders})",
            [tuple(row[column] for column in columns) for row in rows],
        )
    conn.executescript((ROOT / "sql" / "002_views.sql").read_text(encoding="utf-8"))
    conn.commit()
    return conn


def rows(conn: sqlite3.Connection, sql: str) -> list[dict]:
    return [dict(row) for row in conn.execute(sql)]


def build_exceptions(conn: sqlite3.Connection) -> list[dict]:
    exceptions = []
    seq = 1

    def add(year_month, werks, matnr, ebeln, lifnr, family, code, description, status="Open"):
        nonlocal seq
        exceptions.append(
            {
                "exception_id": f"EX-{seq:04d}",
                "year_month": year_month,
                "werks": werks,
                "matnr": matnr,
                "ebeln": ebeln,
                "lifnr": lifnr,
                "family": family,
                "code": code,
                "description": description,
                "status": status,
            }
        )
        seq += 1

    for row in rows(conn, "SELECT * FROM vw_po_line"):
        if row["confirmation_sla_flag"] == 0:
            add(
                row["year_month"],
                row["werks"],
                row["matnr"],
                row["ebeln"],
                row["lifnr"],
                "Procurement",
                "CONF_SLA",
                f"PO {row['ebeln']} was not confirmed within 2 days.",
                "Cleared" if row["gr_flag"] and row["year_month"] < "2026-02" else "Open",
            )
        if row["overdue_open_flag"] == 1:
            add(
                row["year_month"],
                row["werks"],
                row["matnr"],
                row["ebeln"],
                row["lifnr"],
                "Delivery",
                "OVERDUE_PO",
                f"PO {row['ebeln']} is past {row['eindt']} with no goods receipt.",
            )
        if row["gr_ir_mismatch_flag"] == 1:
            add(
                row["year_month"],
                row["werks"],
                row["matnr"],
                row["ebeln"],
                row["lifnr"],
                "Reconciliation",
                "GR_IR",
                f"Invoice quantity or value on PO {row['ebeln']} does not match the goods receipt.",
            )
        if row["gr_flag"] == 1 and row["otif_flag"] == 0:
            add(
                row["year_month"],
                row["werks"],
                row["matnr"],
                row["ebeln"],
                row["lifnr"],
                "Delivery",
                "OTIF_MISS",
                f"PO {row['ebeln']} missed OTIF: late receipt, short receipt, or both.",
                "Cleared" if row["year_month"] < "2026-01" else "Open",
            )

    for row in rows(conn, "SELECT * FROM vw_inventory"):
        if row["stockout_flag"] == 1:
            add(
                "2026-03",
                row["werks"],
                row["matnr"],
                None,
                None,
                "Inventory",
                "STOCKOUT",
                f"{row['maktx']} is at zero stock in {row['city']}.",
            )
        elif row["below_reorder_flag"] == 1:
            add(
                "2026-03",
                row["werks"],
                row["matnr"],
                None,
                None,
                "Inventory",
                "REORDER",
                f"{row['maktx']} in {row['city']} is below the reorder point.",
            )
        if row["slow_mover_flag"] == 1:
            add(
                "2026-03",
                row["werks"],
                row["matnr"],
                None,
                None,
                "Inventory",
                "SLOW",
                f"{row['maktx']} in {row['city']} has had no goods issue in 90 days.",
                "Open",
            )
    seen_master = set()
    for row in rows(conn, "SELECT * FROM mara WHERE completeness_pct < 98"):
        if row["matnr"] in seen_master:
            continue
        seen_master.add(row["matnr"])
        add(
            "2026-03",
            "IN01",
            row["matnr"],
            None,
            None,
            "Master data",
            "MASTER",
            f"Material {row['matnr']} is below the 98% completeness check. Missing: {row['missing_fields']}.",
            "Open",
        )
    return exceptions


def export_tables(conn: sqlite3.Connection, tables: dict[str, list[dict]]) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    for name, table_rows in tables.items():
        if table_rows:
            write_csv(DATA / f"{name}.csv", table_rows, list(table_rows[0].keys()))
    for view in (
        "vw_po_line",
        "vw_inventory",
        "vw_month_kpi",
        "vw_vendor_score",
        "vw_plant_inventory",
    ):
        view_rows = rows(conn, f"SELECT * FROM {view}")
        if view_rows:
            write_csv(DATA / f"{view}.csv", view_rows, list(view_rows[0].keys()))


def dashboard_payload(conn: sqlite3.Connection) -> dict:
    po_lines = rows(conn, "SELECT * FROM vw_po_line")
    inventory = rows(conn, "SELECT * FROM vw_inventory")
    exceptions = rows(conn, "SELECT * FROM exceptions")
    movements = rows(
        conn,
        """
        SELECT mblnr, zeile, bwart, matnr, werks, menge, budat, ebeln,
               substr(budat, 1, 7) AS year_month
        FROM mseg
        ORDER BY budat DESC, mblnr DESC
        LIMIT 600
        """,
    )
    snapshots = rows(conn, "SELECT * FROM stock_snapshot")
    plants = rows(conn, "SELECT * FROM t001w")
    vendors = rows(conn, "SELECT * FROM lfa1")
    materials = rows(conn, "SELECT * FROM mara")
    targets = rows(conn, "SELECT * FROM sla_targets")
    months = rows(conn, "SELECT * FROM vw_month_kpi ORDER BY year_month")
    return {
        "meta": {
            "title": "HCLTech Supply Chain Analyst sample",
            "role": "Supply Chain Analyst",
            "company": "HCLTech",
            "period": "Apr 2025 – Mar 2026",
            "as_of": AS_OF.isoformat(),
            "currency": "INR",
            "disclaimer": (
                "Synthetic portfolio sample shaped like SAP S/4HANA Materials Management. "
                "Not an HCLTech export, not a live SAP client, and not an official HCLTech dashboard."
            ),
        },
        "plants": plants,
        "vendors": vendors,
        "materials": materials,
        "targets": targets,
        "po_lines": po_lines,
        "inventory": inventory,
        "exceptions": exceptions,
        "movements": movements,
        "snapshots": snapshots,
        "month_kpi": months,
    }


def write_dashboard(payload: dict) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    template = (ROOT / "src" / "dashboard.html").read_text(encoding="utf-8")
    html = template.replace("/*__DATA__*/", json.dumps(payload, separators=(",", ":")))
    (OUTPUT / "dashboard.html").write_text(html, encoding="utf-8")
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    (OUTPUT / "dashboard_data.json").write_text(json.dumps(payload), encoding="utf-8")


def main() -> None:
    tables = generate()
    conn = load_sqlite(tables)
    exceptions = build_exceptions(conn)
    conn.executemany(
        """
        INSERT INTO exceptions (
            exception_id, year_month, werks, matnr, ebeln, lifnr,
            family, code, description, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                row["exception_id"],
                row["year_month"],
                row["werks"],
                row["matnr"],
                row["ebeln"],
                row["lifnr"],
                row["family"],
                row["code"],
                row["description"],
                row["status"],
            )
            for row in exceptions
        ],
    )
    conn.commit()
    tables["exceptions"] = exceptions
    export_tables(conn, tables)
    payload = dashboard_payload(conn)
    write_dashboard(payload)
    summary = {
        "po_lines": len(payload["po_lines"]),
        "inventory_rows": len(payload["inventory"]),
        "exceptions": len(payload["exceptions"]),
        "movements": len(payload["movements"]),
        "months": len(payload["month_kpi"]),
    }
    print(json.dumps(summary, indent=2))
    conn.close()


if __name__ == "__main__":
    main()
