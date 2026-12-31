# HCLTech Supply Chain Analyst sample

<p><a href="https://ashritha-mallapureddy.github.io/hcltech-mm-dashboard/">Open the live dashboard</a></p>
<p><a href="https://github.com/Ashritha-Mallapureddy/hcltech-mm-dashboard">Open the repository</a></p>

Portfolio project for Ashritha Mallapureddy’s Supply Chain Analyst work at HCLTech in Chennai, India, April 2025 to March 2026.

The live dashboard is a Power BI-style review of inventory, procurement, and delivery KPIs. The tables underneath are shaped like SAP S/4HANA Materials Management: material masters, plant stock, purchase requisitions, purchase orders, goods receipts, invoice receipts, and material documents.

The rows are synthetic. They are not an HCLTech export, not a live SAP client, and not an official HCLTech dashboard. Vendor names and plant codes are invented. The India delivery cities follow HCLTech’s public delivery network.

## Open the dashboard

<p><a href="https://ashritha-mallapureddy.github.io/hcltech-mm-dashboard/">Open the live dashboard</a></p>

That address is the GitHub Pages link. It opens the dashboard in the browser.

To run the same page on this computer, serve the folder:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8765/`.

Pages:

- Overview
- Inventory
- Procurement
- Delivery and SLA
- Materials Management
- Exceptions and MIS
- Vendor scorecard
- Bivariate analysis
- Multivariate analysis
- KPI dictionary

Slicers cover month, plant, and buying category.

## What the sample covers

This matches the analyst work on the profile:

- Live KPI dashboards for inventory, procurement, and delivery performance
- SAP and SAP S/4HANA Materials Management: material masters, stock movements, purchase orders, and goods receipts
- Exception finding, GR/IR reconciliation, and a recurring MIS pack
- KPI and SLA tracking, with definitions kept in SQL views

Buying categories in the sample are Technology and Business Services, the goods side of HCLTech Global Procurement Services. Contingent labour is outside Materials Management stock and is not modelled.

## Rebuild the sample

Python 3.10 or later is enough. The build uses the standard library.

```bash
python3 src/build.py
```

That writes:

- `data/*.csv` and `data/hcltech_mm.sqlite`
- `output/dashboard.html` and `index.html`
- `output/dashboard_data.json`

KPI definitions live in `sql/002_views.sql`. The dictionary is `docs/kpi_dictionary.md`. The SAP object map is `docs/sap_mm_map.md`.

## Optional Streamlit review

```bash
python3 -m pip install -r requirements.txt
python3 src/build.py
streamlit run app.py
```

## Disclaimer

This repository is a sample for a public portfolio. Do not treat any figure here as an HCLTech result.
