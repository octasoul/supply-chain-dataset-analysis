import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats


def run_analysis(project_root: Path | None = None) -> dict:
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(root / "data" / "supply_chain_data.csv")

    sup_summary = (
        df.groupby("supplier_name")
        .agg(
            skus=("sku_id", "count"),
            mean_defect_pct=("defect_rate_pct", "mean"),
            pass_rate_pct=("inspection_result", lambda s: (s == "Pass").mean() * 100),
            fail_rate_pct=("inspection_result", lambda s: (s == "Fail").mean() * 100),
            avg_mfg_lead_days=("mfg_lead_time_days", "mean"),
            total_revenue_usd=("revenue_usd", "sum"),
        )
        .round(2)
        .sort_values("mean_defect_pct", ascending=False)
    )
    sup_summary.to_csv(out_dir / "supplier_quality_summary.csv")

    mode_summary = (
        df.groupby("transport_mode")
        .agg(
            shipments=("sku_id", "count"),
            avg_ship_days=("shipping_time_days", "mean"),
            avg_ship_cost_usd=("shipping_cost_usd", "mean"),
            avg_total_lead_days=("total_lead_time_days", "mean"),
        )
        .round(2)
        .sort_values("avg_ship_days")
    )
    mode_summary.to_csv(out_dir / "transport_mode_summary.csv")

    ptype_summary = (
        df.groupby("product_type")
        .agg(
            skus=("sku_id", "count"),
            total_revenue_usd=("revenue_usd", "sum"),
            stockout_risk_pct=("stockout_risk", lambda s: s.mean() * 100),
            avg_defect_pct=("defect_rate_pct", "mean"),
        )
        .round(2)
        .sort_values("total_revenue_usd", ascending=False)
    )
    ptype_summary.to_csv(out_dir / "product_line_summary.csv")

    f_def, p_def = stats.f_oneway(*[g["defect_rate_pct"].values for _, g in df.groupby("supplier_name")])

    sns.set_theme(style="whitegrid", context="notebook")

    # Chart 1: Supplier quality & inspection pass/fail mix
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    ss = sup_summary.reset_index()
    sns.barplot(data=ss, x="supplier_name", y="mean_defect_pct", hue="supplier_name", palette="Reds_r", legend=False, ax=axes[0])
    for idx, val in enumerate(ss["mean_defect_pct"]):
        axes[0].text(idx, val + 0.12, f"{val:.2f}%", ha="center", fontweight="bold")
    axes[0].set_ylim(0, ss["mean_defect_pct"].max() + 1.0)
    axes[0].set_title(f"Supplier Defect Rate Audit (ANOVA p = {p_def:.2e})", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Mean Defect Rate (%)")

    insp_ct = pd.crosstab(df["supplier_name"], df["inspection_result"], normalize="index") * 100
    insp_ct[["Pass", "Pending", "Fail"]].loc[sup_summary.index].plot(
        kind="bar", stacked=True, color=["#10B981", "#F59E0B", "#DC2626"], ax=axes[1], edgecolor="white"
    )
    axes[1].set_title("Quality Inspection Outcomes by Supplier", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Share of Lots (%)")
    axes[1].tick_params(axis="x", rotation=12)
    axes[1].legend(title="Inspection", loc="lower right")
    plt.tight_layout()
    fig.savefig(out_dir / "supply_chain_supplier_defects.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Transport mode speed vs shipping cost
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    ms = mode_summary.reset_index()
    sns.scatterplot(
        data=ms, x="avg_ship_days", y="avg_ship_cost_usd", s=360,
        hue="transport_mode", palette="deep", ax=axes[0],
    )
    for _, row in ms.iterrows():
        axes[0].text(row["avg_ship_days"] + 0.3, row["avg_ship_cost_usd"] + 0.8, row["transport_mode"], fontweight="bold")
    axes[0].set_xlim(0, ms["avg_ship_days"].max() + 4)
    axes[0].set_ylim(0, ms["avg_ship_cost_usd"].max() + 12)
    axes[0].set_title("Transport Cost vs. Transit Time Trade-Off", fontweight="bold")
    axes[0].set_xlabel("Avg Shipping Time (Days)")
    axes[0].set_ylabel("Avg Shipping Cost (USD)")
    axes[0].legend_.remove()

    sns.boxplot(data=df, x="transport_mode", y="total_lead_time_days", hue="transport_mode", palette="Set2", legend=False, ax=axes[1])
    axes[1].set_title("End-to-End Total Lead Time Distribution", fontweight="bold")
    axes[1].set_xlabel("Transport Mode")
    axes[1].set_ylabel("Total Lead Time (Days)")
    plt.tight_layout()
    fig.savefig(out_dir / "supply_chain_mode_cost_leadtime.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 3: Product line revenue & stockout risk
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    ps = ptype_summary.reset_index()
    sns.barplot(data=ps, x="product_type", y="total_revenue_usd", hue="product_type", palette="Blues_r", legend=False, ax=axes[0])
    axes[0].yaxis.set_major_formatter(lambda x, _: f"${x/1e6:.1f}M")
    axes[0].set_title("Revenue by Product Line", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Total Revenue (USD)")

    sns.barplot(data=ps, x="product_type", y="stockout_risk_pct", hue="product_type", palette="Oranges_r", legend=False, ax=axes[1])
    for idx, val in enumerate(ps["stockout_risk_pct"]):
        axes[1].text(idx, val + 0.6, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[1].set_ylim(0, ps["stockout_risk_pct"].max() + 6)
    axes[1].set_title("Stockout Risk Share by Product Line", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("SKUs at Stockout Risk (%)")
    plt.tight_layout()
    fig.savefig(out_dir / "supply_chain_inventory_revenue.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_values": int(df.isna().sum().sum()),
        "total_revenue_usd_millions": round(float(df["revenue_usd"].sum() / 1e6), 2),
        "overall_defect_rate_pct": round(float(df["defect_rate_pct"].mean()), 2),
        "worst_supplier": str(sup_summary.index[0]),
        "worst_supplier_defect_pct": float(sup_summary["mean_defect_pct"].iloc[0]),
        "best_supplier": str(sup_summary.index[-1]),
        "best_supplier_defect_pct": float(sup_summary["mean_defect_pct"].iloc[-1]),
        "supplier_anova_p": float(p_def),
        "fastest_mode": str(mode_summary.index[0]),
        "fastest_mode_days": float(mode_summary["avg_ship_days"].iloc[0]),
        "stockout_risk_rate_pct": round(float(df["stockout_risk"].mean() * 100), 2),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_analysis(), indent=2))
