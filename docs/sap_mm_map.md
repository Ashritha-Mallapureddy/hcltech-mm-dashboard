# SAP S/4HANA Materials Management map

The sample uses public SAP object names so a reviewer can see which master and transaction data the KPIs read. Field values are invented.

| Object | What it holds in this sample |
| --- | --- |
| `T001W` | Plants for Noida, Chennai, Bengaluru, Hyderabad, and Pune. These cities are HCLTech delivery locations. The plant codes are sample codes. |
| `LFA1` | Vendor master. Names are invented. |
| `MARA` | Material master, including a completeness score for mandatory fields. |
| `MARC` | Plant data: reorder point, safety stock, planned delivery time. |
| `MARD` | Storage-location stock and stock value. |
| `EBAN` | Purchase requisitions, used for PR-to-PO cycle time. |
| `EKKO` / `EKPO` | Purchase-order header and item. |
| `EKBE` | Purchase-order history. `BEWTP = E` is the goods receipt. `BEWTP = Q` is the invoice receipt. |
| `MSEG` | Material documents for receipts, issues, and returns. |

HCLTech Global Procurement Services buys Technology, Contingent Labour, and Business Services. This sample covers the goods side of that work: campus and delivery-centre technology, plus business-services materials that sit in Materials Management. Contingent labour is outside MM stock and is not modelled here.

Public sources used for the operating context:

- HCLTech Global Procurement Policy: GPS buys Technology, Contingent Labour, and Business Services. https://www.hcltech.com/procurement-policy
- HCLTech Global Delivery Network: India delivery cities include Noida, Chennai, Bengaluru, Hyderabad, and Pune. https://www.hcltech.com/global-delivery-network
