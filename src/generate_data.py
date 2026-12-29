from pathlib import Path
import numpy as np
import pandas as pd


def generate_supply_chain_dataset(n_rows: int = 2800, seed: int = 104) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    product_types = ["Skincare", "Haircare", "Cosmetics", "Wellness"]
    suppliers = ["Supplier_A", "Supplier_B", "Supplier_C", "Supplier_D", "Supplier_E"]
    sup_defect_base = {"Supplier_A": 1.1, "Supplier_B": 1.6, "Supplier_C": 2.4, "Supplier_D": 3.8, "Supplier_E": 5.2}
    carriers = ["Carrier_FastTrack", "Carrier_ValueHaul", "Carrier_SkyLink"]
    modes = ["Road", "Air", "Rail", "Sea"]
    locations = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad"]

    rows = []
    for i in range(n_rows):
        ptype = str(rng.choice(product_types, p=[0.32, 0.28, 0.25, 0.15]))
        sup = str(rng.choice(suppliers, p=[0.24, 0.22, 0.20, 0.18, 0.16]))
        mode = str(rng.choice(modes, p=[0.42, 0.20, 0.24, 0.14]))
        carrier = "Carrier_SkyLink" if mode == "Air" else str(rng.choice(carriers[:2], p=[0.55, 0.45]))
        loc = str(rng.choice(locations))

        price = float(np.clip(rng.normal({"Skincare": 48, "Haircare": 32, "Cosmetics": 56, "Wellness": 42}[ptype], 16), 9, 140))
        mfg_lead = int(np.clip(rng.normal(14 + 1.5 * suppliers.index(sup), 4), 4, 34))
        sup_lead = int(np.clip(rng.normal({"Road": 5, "Air": 2, "Rail": 7, "Sea": 16}[mode], 2.2), 1, 28))
        ship_time = int(np.clip(rng.normal({"Air": 2.3, "Road": 5.2, "Rail": 6.8, "Sea": 15.0}[mode], 1.5), 1, 26))

        order_qty = int(np.clip(rng.normal(420, 140), 60, 1100))
        stock_lvl = int(np.clip(rng.normal(310, 165), 15, 950))
        units_sold = int(np.clip(rng.normal(380 + 220 * (100 - price) / 100.0, 115), 40, 980))
        revenue = round(units_sold * price, 2)
        mfg_cost = round(price * rng.uniform(0.32, 0.54) * order_qty * 0.25, 2)
        ship_cost = round(float(np.clip(rng.normal({"Air": 18.5, "Road": 7.2, "Rail": 5.6, "Sea": 4.1}[mode] * (order_qty / 100.0), 4.5), 12, 320)), 2)

        defect = float(np.clip(rng.normal(sup_defect_base[sup], 1.05), 0.1, 12.0))
        if defect > 4.2:
            insp = str(rng.choice(["Fail", "Pending", "Pass"], p=[0.62, 0.22, 0.16]))
        elif defect > 2.2:
            insp = str(rng.choice(["Pass", "Pending", "Fail"], p=[0.56, 0.28, 0.16]))
        else:
            insp = str(rng.choice(["Pass", "Pending", "Fail"], p=[0.84, 0.12, 0.04]))

        rows.append({
            "sku_id": f"SKU_{i+1:05d}",
            "product_type": ptype,
            "supplier_name": sup,
            "location": loc,
            "transport_mode": mode,
            "shipping_carrier": carrier,
            "unit_price_usd": round(price, 2),
            "stock_level": stock_lvl,
            "order_quantity": order_qty,
            "units_sold": units_sold,
            "revenue_usd": revenue,
            "mfg_lead_time_days": mfg_lead,
            "shipping_time_days": ship_time,
            "total_lead_time_days": mfg_lead + sup_lead + ship_time,
            "mfg_cost_usd": mfg_cost,
            "shipping_cost_usd": ship_cost,
            "defect_rate_pct": round(defect, 2),
            "inspection_result": insp,
            "stockout_risk": bool(stock_lvl < 0.35 * units_sold),
        })

    return pd.DataFrame(rows)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "supply_chain_data.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_supply_chain_dataset()
    df.to_csv(out, index=False)
    print(f"Generated {out} with shape {df.shape}")


if __name__ == "__main__":
    main()
