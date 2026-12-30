# KPI dictionary

These are the definitions used by `sql/002_views.sql` and by the live dashboard. The sample targets are operating targets for this portfolio model. They are not published HCLTech SLAs.

| KPI | Definition | Sample target |
| --- | --- | --- |
| Confirmation SLA | Purchase-order lines confirmed within 2 days of PO date, divided by PO lines. | 95% |
| OTIF | Goods receipt on or before the PO delivery date, and received quantity at least the ordered quantity. | 92% |
| GR completion | PO lines with a goods receipt, divided by PO lines. | 96% |
| Overdue open PO | PO lines with no goods receipt and a delivery date before 21 Mar 2026. | Review every line |
| Stock-out | Storage-location stock at or below zero. | Below 3% of SKU locations |
| Below reorder | Unrestricted stock below the plant reorder point (`MARC-MINBE`). | Watch list |
| Slow mover | No goods issue in the last 90 days before 21 Mar 2026. | Below 18% of SKU locations |
| Master-data completeness | Mandatory material-master fields filled, divided by mandatory fields. | 98% |
| GR/IR mismatch | Invoice quantity or value does not match the goods receipt. | Open items cleared in the weekly MIS |
| PR to PO | Days from purchase-requisition date to purchase-order date. | Watch the monthly MIS |
| PO to GR | Days from purchase-order date to goods receipt. | Watch the monthly MIS |

Movement types in the sample follow SAP MM:

- `101` goods receipt for purchase order
- `201` goods issue to cost centre
- `122` return to vendor
