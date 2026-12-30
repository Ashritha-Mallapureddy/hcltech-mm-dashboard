-- KPI definitions for the Supply Chain Analyst sample.
-- A dashboard figure that disagrees with these views is wrong.

CREATE VIEW vw_po_line AS
SELECT
    h.ebeln,
    i.ebelp,
    h.lifnr,
    v.name1 AS vendor_name,
    v.category AS vendor_category,
    h.bedat,
    substr(h.bedat, 1, 7) AS year_month,
    i.matnr,
    m.maktx,
    i.werks,
    p.city,
    i.category,
    i.menge,
    i.netpr,
    i.menge * i.netpr AS net_value,
    i.eindt,
    i.confirmation_date,
    i.banfn,
    pr.badat AS pr_date,
    CASE
        WHEN i.confirmation_date IS NOT NULL
         AND julianday(i.confirmation_date) - julianday(h.bedat) <= 2
        THEN 1 ELSE 0
    END AS confirmation_sla_flag,
    gr.budat AS gr_date,
    COALESCE(gr.menge, 0) AS gr_qty,
    CASE WHEN gr.belnr IS NULL THEN 0 ELSE 1 END AS gr_flag,
    CASE
        WHEN gr.belnr IS NOT NULL
         AND gr.budat <= i.eindt
         AND gr.menge >= i.menge
        THEN 1 ELSE 0
    END AS otif_flag,
    CASE
        WHEN gr.belnr IS NULL AND i.eindt < '2026-03-21' THEN 1
        ELSE 0
    END AS overdue_open_flag,
    CASE
        WHEN gr.belnr IS NOT NULL
         AND julianday(gr.budat) - julianday(i.eindt) > 0
        THEN CAST(julianday(gr.budat) - julianday(i.eindt) AS INTEGER)
        ELSE 0
    END AS days_late,
    CASE
        WHEN pr.badat IS NOT NULL
        THEN CAST(julianday(h.bedat) - julianday(pr.badat) AS INTEGER)
        ELSE NULL
    END AS pr_to_po_days,
    CASE
        WHEN gr.budat IS NOT NULL
        THEN CAST(julianday(gr.budat) - julianday(h.bedat) AS INTEGER)
        ELSE NULL
    END AS po_to_gr_days,
    CASE
        WHEN ir.belnr IS NOT NULL AND (
            ABS(ir.menge - COALESCE(gr.menge, 0)) > 0.01
            OR ABS(ir.wrbtr - COALESCE(gr.wrbtr, 0)) > 1
        ) THEN 1 ELSE 0
    END AS gr_ir_mismatch_flag
FROM ekko h
JOIN ekpo i ON i.ebeln = h.ebeln
JOIN lfa1 v ON v.lifnr = h.lifnr
JOIN mara m ON m.matnr = i.matnr
JOIN t001w p ON p.werks = i.werks
LEFT JOIN eban pr ON pr.banfn = i.banfn AND pr.matnr = i.matnr AND pr.werks = i.werks
LEFT JOIN (
    SELECT ebeln, ebelp, MIN(belnr) AS belnr, MIN(budat) AS budat, SUM(menge) AS menge, SUM(wrbtr) AS wrbtr
    FROM ekbe
    WHERE bewtp = 'E'
    GROUP BY ebeln, ebelp
) gr ON gr.ebeln = i.ebeln AND gr.ebelp = i.ebelp
LEFT JOIN (
    SELECT ebeln, ebelp, MIN(belnr) AS belnr, SUM(menge) AS menge, SUM(wrbtr) AS wrbtr
    FROM ekbe
    WHERE bewtp = 'Q'
    GROUP BY ebeln, ebelp
) ir ON ir.ebeln = i.ebeln AND ir.ebelp = i.ebelp;

CREATE VIEW vw_inventory AS
SELECT
    d.matnr,
    m.maktx,
    m.category,
    m.completeness_pct,
    d.werks,
    p.city,
    d.lgort,
    d.labst,
    d.stock_value,
    c.minbe,
    c.eisbe,
    d.last_issue_date,
    CASE WHEN d.labst <= 0 THEN 1 ELSE 0 END AS stockout_flag,
    CASE WHEN d.labst < c.minbe THEN 1 ELSE 0 END AS below_reorder_flag,
    CASE WHEN d.labst < c.eisbe THEN 1 ELSE 0 END AS below_safety_flag,
    CASE
        WHEN d.last_issue_date IS NULL OR d.last_issue_date < '2025-12-21' THEN 1
        ELSE 0
    END AS slow_mover_flag
FROM mard d
JOIN mara m ON m.matnr = d.matnr
JOIN marc c ON c.matnr = d.matnr AND c.werks = d.werks
JOIN t001w p ON p.werks = d.werks;

CREATE VIEW vw_month_kpi AS
SELECT
    year_month,
    COUNT(*) AS po_lines,
    ROUND(SUM(net_value), 2) AS po_value,
    ROUND(100.0 * AVG(confirmation_sla_flag), 1) AS confirmation_sla_pct,
    ROUND(100.0 * AVG(otif_flag), 1) AS otif_pct,
    ROUND(100.0 * AVG(gr_flag), 1) AS gr_complete_pct,
    SUM(overdue_open_flag) AS overdue_open_lines,
    SUM(gr_ir_mismatch_flag) AS gr_ir_mismatches,
    ROUND(AVG(pr_to_po_days), 1) AS avg_pr_to_po_days,
    ROUND(AVG(po_to_gr_days), 1) AS avg_po_to_gr_days
FROM vw_po_line
GROUP BY year_month;

CREATE VIEW vw_vendor_score AS
SELECT
    lifnr,
    vendor_name,
    vendor_category,
    COUNT(*) AS po_lines,
    ROUND(SUM(net_value), 2) AS po_value,
    ROUND(100.0 * AVG(confirmation_sla_flag), 1) AS confirmation_sla_pct,
    ROUND(100.0 * AVG(otif_flag), 1) AS otif_pct,
    SUM(overdue_open_flag) AS overdue_open_lines,
    SUM(gr_ir_mismatch_flag) AS gr_ir_mismatches
FROM vw_po_line
GROUP BY lifnr, vendor_name, vendor_category;

CREATE VIEW vw_plant_inventory AS
SELECT
    werks,
    city,
    COUNT(*) AS sku_locations,
    ROUND(SUM(stock_value), 2) AS stock_value,
    SUM(stockout_flag) AS stockouts,
    SUM(below_reorder_flag) AS below_reorder,
    SUM(slow_mover_flag) AS slow_movers,
    ROUND(100.0 * AVG(stockout_flag), 1) AS stockout_pct,
    ROUND(100.0 * AVG(slow_mover_flag), 1) AS slow_mover_pct,
    ROUND(AVG(completeness_pct), 1) AS master_completeness_pct
FROM vw_inventory
GROUP BY werks, city;
