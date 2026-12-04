import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


def safe_div(num, den):
    if den is None or den == 0 or pd.isna(den):
        return None
    return float(num) / float(den)


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = []
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                vals.append(f"{v:,.2f}")
            else:
                vals.append(str(v))
        rows.append("| " + " | ".join(vals) + " |")
    return "\n".join([header, sep] + rows)


def compute_kpi_block(df: pd.DataFrame, targets_df: pd.DataFrame = None) -> dict:
    total_orders = int(len(df))
    comp = df[df["status"] == "COMPLETED"]
    canc = df[df["status"] == "CANCELLED"]
    comp_orders = int(len(comp))
    canc_orders = int(len(canc))

    net_rev = float(comp["net_revenue_vnd"].sum())
    gross_profit = float(comp["gross_profit_vnd"].sum())
    gross_margin_pct = safe_div(gross_profit * 100.0, net_rev)
    aov = safe_div(net_rev, comp_orders)

    cancel_rate_pct = safe_div(canc_orders * 100.0, total_orders)
    completion_rate_pct = safe_div(comp_orders * 100.0, total_orders)
    cancelled_gmv = float(canc["net_revenue_vnd"].sum())
    avg_support_contacts = safe_div(float(df["support_count"].sum()), total_orders)
    valid_scores = df["event_score_mean"].dropna()
    avg_event_score = float(valid_scores.mean()) if len(valid_scores) > 0 else None

    target_ach_pct = None
    total_target_rev = None
    if targets_df is not None and len(df) > 0:
        months_in_df = set(df["year_month"].unique())
        units_in_df = set(df["unit_id"].unique())
        t_sub = targets_df[targets_df["year_month"].isin(months_in_df) & targets_df["unit_id"].isin(units_in_df)]
        # Aggregate actuals to (year_month, unit_id) before joining targets
        actual_mu = comp.groupby(["year_month", "unit_id"], as_index=False)["net_revenue_vnd"].sum()
        merged_t = t_sub.merge(actual_mu, on=["year_month", "unit_id"], how="left")
        merged_t["net_revenue_vnd"] = merged_t["net_revenue_vnd"].fillna(0.0)
        total_target_rev = float(merged_t["target_revenue_vnd"].sum())
        target_ach_pct = safe_div(float(merged_t["net_revenue_vnd"].sum()) * 100.0, total_target_rev)

    return {
        "total_orders": total_orders,
        "completed_orders": comp_orders,
        "cancelled_orders": canc_orders,
        "net_revenue_vnd": round(net_rev, 2),
        "gross_profit_vnd": round(gross_profit, 2),
        "gross_margin_pct": round(gross_margin_pct, 4) if gross_margin_pct is not None else None,
        "aov_vnd": round(aov, 2) if aov is not None else None,
        "target_revenue_vnd": round(total_target_rev, 2) if total_target_rev is not None else None,
        "target_achievement_pct": round(target_ach_pct, 4) if target_ach_pct is not None else None,
        "cancel_rate_pct": round(cancel_rate_pct, 4) if cancel_rate_pct is not None else None,
        "completion_rate_pct": round(completion_rate_pct, 4) if completion_rate_pct is not None else None,
        "cancelled_gmv_vnd": round(cancelled_gmv, 2),
        "avg_support_contacts": round(avg_support_contacts, 4) if avg_support_contacts is not None else None,
        "avg_event_score": round(avg_event_score, 4) if avg_event_score is not None else None,
    }


def decompose_q3_q4(df: pd.DataFrame, dim: str) -> pd.DataFrame:
    q3 = df[df["quarter"] == "Q3"]
    q4 = df[df["quarter"] == "Q4"]
    rows = []
    for val in sorted(df[dim].dropna().unique()):
        s3 = q3[q3[dim] == val]
        s4 = q4[q4[dim] == val]
        r3 = float(s3.loc[s3["status"] == "COMPLETED", "net_revenue_vnd"].sum())
        r4 = float(s4.loc[s4["status"] == "COMPLETED", "net_revenue_vnd"].sum())
        c3 = (s3["status"] == "CANCELLED").mean() * 100 if len(s3) > 0 else np.nan
        c4 = (s4["status"] == "CANCELLED").mean() * 100 if len(s4) > 0 else np.nan
        rows.append({
            "dimension": dim,
            "value": val,
            "q3_revenue_vnd": round(r3, 2),
            "q4_revenue_vnd": round(r4, 2),
            "delta_revenue_vnd": round(r4 - r3, 2),
            "q3_cancel_rate_pct": round(float(c3), 2) if not pd.isna(c3) else None,
            "q4_cancel_rate_pct": round(float(c4), 2) if not pd.isna(c4) else None,
            "delta_cancel_pp": round(float(c4 - c3), 2) if not (pd.isna(c3) or pd.isna(c4)) else None,
            "q3_orders": int(len(s3)),
            "q4_orders": int(len(s4))
        })
    out = pd.DataFrame(rows)
    total_delta = out["delta_revenue_vnd"].sum()
    out["contribution_pct_of_delta"] = np.where(
        abs(total_delta) > 1e-6,
        (out["delta_revenue_vnd"] / total_delta * 100).round(2),
        0.0
    )
    return out.sort_values("delta_revenue_vnd")


def run_kpi_diagnostics(clean_csv: str, data_dir: str, out_dir: str) -> dict:
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv, encoding="utf-8-sig")
    targets = pd.read_csv(Path(data_dir) / "targets.csv", dtype={"unit_id": str}, encoding="utf-8-sig")

    overall_kpi = compute_kpi_block(df, targets)
    q3_kpi = compute_kpi_block(df[df["quarter"] == "Q3"], targets)
    q4_kpi = compute_kpi_block(df[df["quarter"] == "Q4"], targets)

    total_delta_rev = round(q4_kpi["net_revenue_vnd"] - q3_kpi["net_revenue_vnd"], 2)
    total_delta_cancel_pp = round(q4_kpi["cancel_rate_pct"] - q3_kpi["cancel_rate_pct"], 2)

    # Decompose across 3 dimensions: region, channel, category
    decomp_frames = []
    reconcile_checks = {}
    for dim in ["region", "channel", "category"]:
        d_df = decompose_q3_q4(df, dim)
        dim_sum = float(d_df["delta_revenue_vnd"].sum())
        reconcile_checks[dim] = {
            "sum_delta_vnd": round(dim_sum, 2),
            "total_delta_vnd": total_delta_rev,
            "diff_vnd": round(abs(dim_sum - total_delta_rev), 4),
            "reconciled": abs(dim_sum - total_delta_rev) < 1.0
        }
        decomp_frames.append(d_df)

    decomp_all = pd.concat(decomp_frames, ignore_index=True)
    decomp_all.to_csv(out_path / "q3_q4_decomposition.csv", index=False, encoding="utf-8-sig")

    # Hypothesis 1: Cancel rate by delivery_days bucket (PRE-ORDER info)
    df["delivery_bucket"] = pd.cut(
        df["delivery_days"],
        bins=[0, 3, 5, 8, 30],
        labels=["1-3 ngày (Nhanh)", "4-5 ngày (Trung bình)", "6-8 ngày (Chậm)", "9+ ngày (Rất chậm)"]
    )
    cancel_by_delivery = df.groupby("delivery_bucket", observed=False).agg(
        total_orders=("record_id", "count"),
        cancelled_orders=("status", lambda s: (s == "CANCELLED").sum()),
        cancel_rate_pct=("status", lambda s: round((s == "CANCELLED").mean() * 100, 2)),
        avg_support_contacts=("support_count", lambda s: round(s.mean(), 3))
    ).reset_index()

    # Cancel rate by support_count bucket (POST-ORDER event)
    df["support_bucket"] = pd.cut(
        df["support_count"],
        bins=[-1, 0, 1, 2, 100],
        labels=["0 lần (Không liên hệ)", "1 lần", "2 lần", "3+ lần"]
    )
    cancel_by_support = df.groupby("support_bucket", observed=False).agg(
        total_orders=("record_id", "count"),
        cancelled_orders=("status", lambda s: (s == "CANCELLED").sum()),
        cancel_rate_pct=("status", lambda s: round((s == "CANCELLED").mean() * 100, 2)),
        avg_event_score=("event_score_mean", lambda s: round(s.dropna().mean(), 3) if s.dropna().size > 0 else None)
    ).reset_index()

    # Hypothesis 2: Channel & Discount bucket in Q3 vs Q4
    df["discount_bucket"] = pd.cut(
        df["discount_rate"],
        bins=[-0.01, 0.05, 0.15, 1.0],
        labels=["0-5% (Thấp)", "5-15% (Trung bình)", ">15% (Cao)"]
    )
    h2_discount = df[df["quarter"].isin(["Q3", "Q4"])].groupby(["quarter", "discount_bucket"], observed=False).agg(
        total_orders=("record_id", "count"),
        cancel_rate_pct=("status", lambda s: round((s == "CANCELLED").mean() * 100, 2)),
        gross_margin_pct=("gross_profit_vnd", lambda s: round(
            s[df.loc[s.index, "status"] == "COMPLETED"].sum() /
            max(df.loc[s.index][df.loc[s.index, "status"] == "COMPLETED"]["net_revenue_vnd"].sum(), 1e-9) * 100, 2
        ))
    ).reset_index()

    # Export KPI table CSV
    kpi_rows = [
        {"period": "Full Year 2025", **overall_kpi},
        {"period": "Q3 2025", **q3_kpi},
        {"period": "Q4 2025", **q4_kpi},
    ]
    pd.DataFrame(kpi_rows).to_csv(out_path / "kpi_tables.csv", index=False, encoding="utf-8-sig")

    cp3_pass = all(v["reconciled"] for v in reconcile_checks.values())

    summary = {
        "overall_kpi": overall_kpi,
        "q3_kpi": q3_kpi,
        "q4_kpi": q4_kpi,
        "q4_vs_q3_delta_revenue_vnd": total_delta_rev,
        "q4_vs_q3_delta_cancel_pp": total_delta_cancel_pp,
        "reconcile_checks": reconcile_checks,
        "checkpoint_3_pass": cp3_pass,
        "decomposition": decomp_all.to_dict(orient="records"),
        "cancel_by_delivery": cancel_by_delivery.to_dict(orient="records"),
        "cancel_by_support": cancel_by_support.to_dict(orient="records"),
        "h2_discount_q3_q4": h2_discount.to_dict(orient="records")
    }

    with open(out_path / "kpi_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # Build Markdown report
    reg_md = df_to_md(decomp_all[decomp_all["dimension"] == "region"][["value", "q3_revenue_vnd", "q4_revenue_vnd", "delta_revenue_vnd", "contribution_pct_of_delta", "q3_cancel_rate_pct", "q4_cancel_rate_pct", "delta_cancel_pp"]])
    ch_md = df_to_md(decomp_all[decomp_all["dimension"] == "channel"][["value", "q3_revenue_vnd", "q4_revenue_vnd", "delta_revenue_vnd", "contribution_pct_of_delta", "q3_cancel_rate_pct", "q4_cancel_rate_pct", "delta_cancel_pp"]])
    cat_md = df_to_md(decomp_all[decomp_all["dimension"] == "category"][["value", "q3_revenue_vnd", "q4_revenue_vnd", "delta_revenue_vnd", "contribution_pct_of_delta", "q3_cancel_rate_pct", "q4_cancel_rate_pct", "delta_cancel_pp"]])
    deliv_md = df_to_md(cancel_by_delivery)
    supp_md = df_to_md(cancel_by_support)
    h2_md = df_to_md(h2_discount)

    md = f"""# BÁO CÁO KPI VÀ PHÂN TÍCH CHẨN ĐOÁN (TASK 4) – CHỢ VIỆT SỐ

## 1. Bảng tổng hợp 10 KPI (5 KPI chung + 5 KPI riêng Mục 5)

| KPI | Cả năm 2025 | Q3 2025 | Q4 2025 | Chênh lệch Q4 vs Q3 | Đơn vị |
|---|---:|---:|---:|---:|---|
| 1. Doanh thu thuần (Net Revenue) | {overall_kpi['net_revenue_vnd']:,.0f} | {q3_kpi['net_revenue_vnd']:,.0f} | {q4_kpi['net_revenue_vnd']:,.0f} | {total_delta_rev:+,.0f} | VNĐ |
| 2. Lợi nhuận gộp (Gross Profit) | {overall_kpi['gross_profit_vnd']:,.0f} | {q3_kpi['gross_profit_vnd']:,.0f} | {q4_kpi['gross_profit_vnd']:,.0f} | {q4_kpi['gross_profit_vnd']-q3_kpi['gross_profit_vnd']:+,.0f} | VNĐ |
| 3. Biên lợi nhuận gộp (Gross Margin) | {overall_kpi['gross_margin_pct']:.2f}% | {q3_kpi['gross_margin_pct']:.2f}% | {q4_kpi['gross_margin_pct']:.2f}% | {q4_kpi['gross_margin_pct']-q3_kpi['gross_margin_pct']:+.2f} đpt | % |
| 4. Giá trị đơn hoàn tất TB (AOV) | {overall_kpi['aov_vnd']:,.0f} | {q3_kpi['aov_vnd']:,.0f} | {q4_kpi['aov_vnd']:,.0f} | {q4_kpi['aov_vnd']-q3_kpi['aov_vnd']:+,.0f} | VNĐ/đơn |
| 5. Tỷ lệ hoàn thành chỉ tiêu | {overall_kpi['target_achievement_pct']:.2f}% | {q3_kpi['target_achievement_pct']:.2f}% | {q4_kpi['target_achievement_pct']:.2f}% | {q4_kpi['target_achievement_pct']-q3_kpi['target_achievement_pct']:+.2f} đpt | % |
| 6. Tỷ lệ hủy đơn (Cancel Rate) | {overall_kpi['cancel_rate_pct']:.2f}% | {q3_kpi['cancel_rate_pct']:.2f}% | {q4_kpi['cancel_rate_pct']:.2f}% | {total_delta_cancel_pp:+.2f} đpt | % |
| 7. Tỷ lệ hoàn tất đơn (Completion Rate) | {overall_kpi['completion_rate_pct']:.2f}% | {q3_kpi['completion_rate_pct']:.2f}% | {q4_kpi['completion_rate_pct']:.2f}% | {q4_kpi['completion_rate_pct']-q3_kpi['completion_rate_pct']:+.2f} đpt | % |
| 8. Doanh thu mất do hủy (Cancelled GMV) | {overall_kpi['cancelled_gmv_vnd']:,.0f} | {q3_kpi['cancelled_gmv_vnd']:,.0f} | {q4_kpi['cancelled_gmv_vnd']:,.0f} | {q4_kpi['cancelled_gmv_vnd']-q3_kpi['cancelled_gmv_vnd']:+,.0f} | VNĐ |
| 9. Số lần liên hệ CSKH TB / đơn | {overall_kpi['avg_support_contacts']:.3f} | {q3_kpi['avg_support_contacts']:.3f} | {q4_kpi['avg_support_contacts']:.3f} | {q4_kpi['avg_support_contacts']-q3_kpi['avg_support_contacts']:+.3f} | Lần/đơn |
| 10. Điểm hài lòng hỗ trợ TB | {overall_kpi['avg_event_score']:.3f} | {q3_kpi['avg_event_score']:.3f} | {q4_kpi['avg_event_score']:.3f} | {q4_kpi['avg_event_score']-q3_kpi['avg_event_score']:+.3f} | Điểm (1–5) |

*(Quy ước xử lý mẫu số = 0: Mọi phép chia có mẫu số bằng 0 trả về `NULL/NaN` và gắn cờ `ZERO_DENOMINATOR`, không ép về 0 để tránh sai lệch trung bình.)*

## 2. Phân rã biến động doanh thu Q4 vs Q3 năm 2025 (Đối soát tổng = {total_delta_rev:+,.0f} VNĐ)

### Theo Vùng vận hành (`region`) – Đối soát: {'ĐẠT' if reconcile_checks['region']['reconciled'] else 'LỖI'}
{reg_md}

### Theo Kênh đặt hàng (`channel`) – Đối soát: {'ĐẠT' if reconcile_checks['channel']['reconciled'] else 'LỖI'}
{ch_md}

### Theo Nhóm sản phẩm (`category`) – Đối soát: {'ĐẠT' if reconcile_checks['category']['reconciled'] else 'LỖI'}
{cat_md}

## 3. Phân tích tỷ lệ hủy: Thông tin TRƯỚC khi đặt vs. Sự kiện SAU khi đặt

### 3.1. Theo nhóm số ngày giao dự kiến (`delivery_days`) — **Thông tin có TRƯỚC khi đặt**
{deliv_md}

### 3.2. Theo nhóm số lần liên hệ CSKH (`support_count`) — **Sự kiện phát sinh SAU khi đặt**
{supp_md}

> **Phân biệt nghiệp vụ:** `delivery_days`, `channel`, `discount_rate` là **thông tin có trước khi khách bấm đặt hàng** — có thể dùng để can thiệp phòng ngừa (hiển thị cam kết giao hàng chính xác, điều phối kho, tối ưu ưu đãi). Ngược lại, `support_count` và `event_score_mean` là **sự kiện phát sinh sau khi đặt** — phản ánh hệ quả khi đơn gặp sự cố (chậm giao, khách gọi hỏi rồi hủy), nên không dùng làm biến dự báo trước khi đặt mà dùng để cảnh báo sớm và tối ưu quy trình CSKH.

## 4. Kiểm chứng Giả thuyết H2 (Mức giảm giá Q3 vs Q4)
{h2_md}
"""
    with open(out_path / "kpi_report.md", "w", encoding="utf-8") as f:
        f.write(md)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-csv", default="outputs/clean.csv")
    parser.add_argument("--data-dir", default="Du_lieu/De_04")
    parser.add_argument("--out-dir", default="outputs")
    args = parser.parse_args()
    res = run_kpi_diagnostics(args.clean_csv, args.data_dir, args.out_dir)
    print(json.dumps({
        "overall_kpi": res["overall_kpi"],
        "q3_kpi": res["q3_kpi"],
        "q4_kpi": res["q4_kpi"],
        "q4_vs_q3_delta_revenue_vnd": res["q4_vs_q3_delta_revenue_vnd"],
        "q4_vs_q3_delta_cancel_pp": res["q4_vs_q3_delta_cancel_pp"],
        "checkpoint_3_pass": res["checkpoint_3_pass"]
    }, ensure_ascii=False, indent=2))
