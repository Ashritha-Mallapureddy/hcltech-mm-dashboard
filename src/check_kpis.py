#!/usr/bin/env python3
"""Check that dashboard payload figures match the SQL KPI views."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "hcltech_mm.sqlite"
PAYLOAD = ROOT / "output" / "dashboard_data.json"


def main() -> None:
    payload = json.loads(PAYLOAD.read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    po = [dict(row) for row in conn.execute("SELECT * FROM vw_po_line")]
    inv = [dict(row) for row in conn.execute("SELECT * FROM vw_inventory")]
    assert len(po) == len(payload["po_lines"]), "PO line count drifted from the SQL view"
    assert len(inv) == len(payload["inventory"]), "Inventory count drifted from the SQL view"
    sql_sla = 100 * sum(row["confirmation_sla_flag"] for row in po) / len(po)
    dash_sla = 100 * sum(row["confirmation_sla_flag"] for row in payload["po_lines"]) / len(payload["po_lines"])
    sql_otif = 100 * sum(row["otif_flag"] for row in po) / len(po)
    dash_otif = 100 * sum(row["otif_flag"] for row in payload["po_lines"]) / len(payload["po_lines"])
    assert abs(sql_sla - dash_sla) < 0.01, "Confirmation SLA drifted"
    assert abs(sql_otif - dash_otif) < 0.01, "OTIF drifted"
    print(
        json.dumps(
            {
                "po_lines": len(po),
                "confirmation_sla_pct": round(sql_sla, 1),
                "otif_pct": round(sql_otif, 1),
                "stock_value": round(sum(row["stock_value"] for row in inv), 2),
                "exceptions": len(payload["exceptions"]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
