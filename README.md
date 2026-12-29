# Supply Chain Dataset Analysis

> **The Manhattan Project · Data Science & EDA Portfolio — EDA Project 4**

End-to-end operational audit of **2,800 SKU-shipment records**, analyzing supplier defect disparities (`ANOVA`), inspection outcomes, transport mode cost-vs-speed trade-offs, total lead times, and stockout exposure.

## Verified Key Findings & Metrics

| Metric | Value |
|---|---|
| Rows | `2800` |
| Columns | `19` |
| Missing Values | `0` |
| Total Revenue Usd Millions | `60.53` |
| Overall Defect Rate Pct | `2.57` |
| Worst Supplier | `Supplier_E` |
| Worst Supplier Defect Pct | `5.1` |
| Best Supplier | `Supplier_A` |
| Best Supplier Defect Pct | `1.12` |
| Supplier Anova P | `0.0` |
| Fastest Mode | `Air` |
| Fastest Mode Days | `2.05` |
| Stockout Risk Rate Pct | `22.64` |

## Visualizations

![Supply Chain Supplier Defects](outputs/supply_chain_supplier_defects.png)

![Supply Chain Mode Cost Leadtime](outputs/supply_chain_mode_cost_leadtime.png)

![Supply Chain Inventory Revenue](outputs/supply_chain_inventory_revenue.png)

## Project Structure

```text
├── data/supply_chain_data.csv
├── notebooks/supply_chain_eda.ipynb
├── outputs/
│   ├── product_line_summary.csv
│   ├── summary.json
│   ├── supplier_quality_summary.csv
│   ├── supply_chain_inventory_revenue.png
│   ├── supply_chain_mode_cost_leadtime.png
│   ├── supply_chain_supplier_defects.png
│   └── transport_mode_summary.csv
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   └── analyze.py
├── tests/test_eda.py
├── requirements.txt
└── README.md
```

## Quickstart

```bash
pip install -r requirements.txt
python -m src.generate_data
python -m src.analyze
python -m pytest -v
```
