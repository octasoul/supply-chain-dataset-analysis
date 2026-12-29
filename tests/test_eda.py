from pathlib import Path
from src.analyze import run_analysis


def test_supply_chain_eda():
    root = Path(__file__).resolve().parent.parent
    res = run_analysis(root)
    assert res["rows"] == 2800
    assert res["missing_values"] == 0
    assert res["worst_supplier_defect_pct"] > res["best_supplier_defect_pct"]
    assert res["fastest_mode"] == "Air"
    for fname in [
        "summary.json",
        "supplier_quality_summary.csv",
        "transport_mode_summary.csv",
        "product_line_summary.csv",
        "supply_chain_supplier_defects.png",
        "supply_chain_mode_cost_leadtime.png",
        "supply_chain_inventory_revenue.png",
    ]:
        assert (root / "outputs" / fname).exists()
