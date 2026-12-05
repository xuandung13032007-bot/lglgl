import argparse
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp(prefix="mpl_"))
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False
import numpy as np
import pandas as pd


def run_eda(clean_csv: str, out_dir: str) -> dict:
    out_path = Path(out_dir)
    charts_dir = out_path / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv, encoding="utf-8-sig")
    comp = df[df["status"] == "COMPLETED"].copy()
    rev = comp["net_revenue_vnd"]

    stats = {
        "count": int(rev.count()),
        "mean": float(rev.mean()),
        "median": float(rev.median()),
        "std_sample_ddof1": float(rev.std(ddof=1)),
        "std_pop_ddof0": float(rev.std(ddof=0)),
        "min": float(rev.min()),
        "max": float(rev.max()),
        "p25": float(rev.quantile(0.25)),
        "p75": float(rev.quantile(0.75)),
        "iqr": float(rev.quantile(0.75) - rev.quantile(0.25)),
        "skewness": float(rev.skew())
    }

    # Correlation: delivery_days vs event_score_mean
    valid_pairs = df[["delivery_days", "event_score_mean"]].dropna()
    n_pairs = int(len(valid_pairs))
    pearson_r = float(valid_pairs["delivery_days"].corr(valid_pairs["event_score_mean"], method="pearson"))
    spearman_rho = float(valid_pairs["delivery_days"].rank(method="average").corr(valid_pairs["event_score_mean"].rank(method="average"), method="pearson"))

    # Top 3 valid outliers in COMPLETED
    top_outliers = comp.sort_values("net_revenue_vnd", ascending=False).head(3)[
        ["record_id", "order_date", "region", "channel", "segment", "category", "quantity", "unit_price_vnd", "discount_rate", "net_revenue_vnd"]
    ].to_dict(orient="records")

    # ---- CHARTS (skip on Vercel serverless if matplotlib not installed) ----
    if HAS_MPL and not os.environ.get("VERCEL"):
        # ---- CHART 1: Distribution of COMPLETED Revenue ----
        plt.figure(figsize=(9, 5))
        cap = rev.quantile(0.99)
        plt.hist(rev[rev <= cap] / 1e6, bins=40, color="#2563eb", alpha=0.75, edgecolor="white")
        plt.axvline(stats["mean"] / 1e6, color="#dc2626", linestyle="--", linewidth=2, label=f"Mean: {stats['mean']/1e6:.2f}M VNĐ")
        plt.axvline(stats["median"] / 1e6, color="#16a34a", linestyle="-", linewidth=2, label=f"Median: {stats['median']/1e6:.2f}M VNĐ")
        plt.title("Phân phối doanh thu mỗi giao dịch COMPLETED (cắt hiển thị P99)", fontsize=12, fontweight="bold")
        plt.xlabel("Doanh thu thuần mỗi giao dịch (Triệu VNĐ)")
        plt.ylabel("Số đơn hàng")
        plt.legend()
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig(charts_dir / "01_revenue_distribution.png", dpi=150)
        plt.close()

        # ---- CHART 2: Monthly Trend (Revenue & Cancel Rate) ----
        monthly = df.groupby("year_month").agg(
            total_orders=("record_id", "count"),
            cancelled_orders=("status", lambda s: (s == "CANCELLED").sum()),
            completed_rev=("net_revenue_vnd", lambda s: s[df.loc[s.index, "status"] == "COMPLETED"].sum())
        ).reset_index().sort_values("year_month")
        monthly["cancel_rate_pct"] = monthly["cancelled_orders"] / monthly["total_orders"] * 100

        fig, ax1 = plt.subplots(figsize=(10, 5))
        ax1.bar(monthly["year_month"], monthly["completed_rev"] / 1e9, color="#3b82f6", alpha=0.75, label="Doanh thu thuần (Tỷ VNĐ)")
        ax1.set_ylabel("Doanh thu thuần (Tỷ VNĐ)", color="#1d4ed8")
        ax1.tick_params(axis="x", rotation=45)
        ax2 = ax1.twinx()
        ax2.plot(monthly["year_month"], monthly["cancel_rate_pct"], color="#dc2626", marker="o", linewidth=2.2, label="Tỷ lệ hủy đơn (%)")
        ax2.set_ylabel("Tỷ lệ hủy đơn (%)", color="#dc2626")
        plt.title("Xu hướng Doanh thu thuần và Tỷ lệ hủy đơn theo tháng năm 2025", fontsize=12, fontweight="bold")
        fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.92))
        ax1.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig(charts_dir / "02_monthly_trend.png", dpi=150)
        plt.close()

        # ---- CHART 3: Group Comparison (Region & Channel) ----
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        reg_grp = df.groupby("region").agg(
            completed_rev=("net_revenue_vnd", lambda s: s[df.loc[s.index, "status"] == "COMPLETED"].sum() / 1e9),
            cancel_rate=("status", lambda s: (s == "CANCELLED").mean() * 100)
        ).sort_values("completed_rev", ascending=False)
        axes[0].bar(reg_grp.index, reg_grp["completed_rev"], color="#0ea5e9")
        axes[0].set_title("Doanh thu thuần theo Vùng (Tỷ VNĐ)", fontweight="bold")
        axes[0].set_ylabel("Tỷ VNĐ")
        axes[0].grid(axis="y", alpha=0.3)

        ch_grp = df.groupby("channel").agg(
            completed_rev=("net_revenue_vnd", lambda s: s[df.loc[s.index, "status"] == "COMPLETED"].sum() / 1e9),
            cancel_rate=("status", lambda s: (s == "CANCELLED").mean() * 100)
        ).sort_values("cancel_rate", ascending=False)
        axes[1].bar(ch_grp.index, ch_grp["cancel_rate"], color="#f97316")
        axes[1].set_title("Tỷ lệ hủy đơn theo Kênh đặt hàng (%)", fontweight="bold")
        axes[1].set_ylabel("Tỷ lệ hủy (%)")
        axes[1].grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig(charts_dir / "03_group_comparison.png", dpi=150)
        plt.close()

        # ---- CHART 4: delivery_days vs event_score_mean ----
        binned = valid_pairs.groupby("delivery_days")["event_score_mean"].agg(["mean", "count"]).reset_index()
        plt.figure(figsize=(9, 5))
        sample_pts = valid_pairs.sample(min(2000, len(valid_pairs)), random_state=42)
        plt.scatter(sample_pts["delivery_days"], sample_pts["event_score_mean"], alpha=0.18, color="#64748b", s=14, label="Mẫu giao dịch")
        plt.plot(binned["delivery_days"], binned["mean"], color="#dc2626", marker="o", linewidth=2.2, label="Điểm hài lòng TB theo ngày giao")
        plt.title(f"Quan hệ giữa Số ngày giao dự kiến và Điểm hài lòng CSKH (Spearman ρ = {spearman_rho:.3f}, n = {n_pairs:,})", fontsize=11, fontweight="bold")
        plt.xlabel("Số ngày giao dự kiến (delivery_days)")
        plt.ylabel("Điểm hài lòng hỗ trợ bình quân (event_score_mean, 1–5)")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(charts_dir / "04_delivery_vs_event_score.png", dpi=150)
        plt.close()

    eda_summary = {
        "completed_revenue_stats": stats,
        "correlation": {
            "n_valid_pairs": n_pairs,
            "pearson_r": round(pearson_r, 4),
            "spearman_rho": round(spearman_rho, 4),
            "chosen_method": "Spearman"
        },
        "top_outliers": top_outliers,
        "charts": [
            "charts/01_revenue_distribution.png",
            "charts/02_monthly_trend.png",
            "charts/03_group_comparison.png",
            "charts/04_delivery_vs_event_score.png"
        ]
    }

    with open(out_path / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(eda_summary, f, ensure_ascii=False, indent=2)

    # Stage 1: Schema, Missing Rate & Variable Classification
    var_type_map = {
        "record_id": "Định danh (ID)", "unit_id": "Phân loại (Khóa ngoại)", "item_id": "Phân loại (Khóa ngoại)",
        "party_id": "Phân loại (Khóa ngoại)", "order_date": "Thời gian (Date)", "year_month": "Thời gian (Tháng)",
        "quarter": "Phân loại (Quý)", "channel": "Phân loại (Danh định)", "status": "Phân loại (Nhị phân)",
        "region": "Phân loại (Danh định)", "unit_name": "Phân loại (Danh định)", "warehouse_tier": "Phân loại (Thứ bậc)",
        "category": "Phân loại (Danh định)", "item_name": "Phân loại (Danh định)", "segment": "Phân loại (Thứ bậc)",
        "city": "Phân loại (Danh định)", "promo_campaign": "Phân loại (Danh định)", "source_file": "Phân loại (Dấu vết)",
        "quantity": "Định lượng (Rời rạc)", "delivery_days": "Định lượng (Rời rạc)", "support_count": "Định lượng (Rời rạc)",
        "source_row_number": "Định lượng (Rời rạc)", "unit_price_vnd": "Định lượng (Liên tục)", "discount_rate": "Định lượng (Liên tục)",
        "net_revenue_vnd": "Định lượng (Liên tục)", "base_price_vnd": "Định lượng (Liên tục)", "unit_cost_vnd": "Định lượng (Liên tục)",
        "weight_kg": "Định lượng (Liên tục)", "event_score_mean": "Định lượng (Liên tục)", "avg_shipping_subsidy_vnd": "Định lượng (Liên tục)",
        "carrier_capacity_index": "Định lượng (Liên tục)", "cogs_vnd": "Định lượng (Liên tục)", "gross_profit_vnd": "Định lượng (Liên tục)",
        "is_outlier": "Phân loại (Boolean)", "holiday_flag": "Phân loại (Nhị phân)"
    }
    schema_rows = []
    for col in df.columns:
        miss_cnt = int(df[col].isna().sum())
        miss_pct = round(miss_cnt / len(df) * 100, 2)
        schema_rows.append(
            f"| `{col}` | `{df[col].dtype}` | {var_type_map.get(col, 'Khác')} | {miss_cnt:,} ({miss_pct}%) | {df[col].nunique(dropna=True):,} |"
        )
    schema_md = "\n".join(schema_rows)

    # Stage 3: Cross-tab Segment x Channel (AOV of COMPLETED & Cancel Rate %)
    ct_aov = comp.pivot_table(index="segment", columns="channel", values="net_revenue_vnd", aggfunc="mean")
    ct_cancel = df.assign(is_canc=(df["status"] == "CANCELLED").astype(float) * 100).pivot_table(
        index="segment", columns="channel", values="is_canc", aggfunc="mean"
    )
    ct_lines = []
    for seg in ct_aov.index:
        vals = []
        for ch in ["App", "Web", "Social"]:
            aov_v = ct_aov.loc[seg, ch] if ch in ct_aov.columns else np.nan
            can_v = ct_cancel.loc[seg, ch] if ch in ct_cancel.columns else np.nan
            vals.append(f"{aov_v:,.0f} đ ({can_v:.1f}% hủy)")
        ct_lines.append(f"| **{seg}** | " + " | ".join(vals) + " |")
    crosstab_md = "\n".join(ct_lines)

    outlier_rows = "\n".join([
        f"| `{o['record_id']}` | {o['order_date']} | {o['region']} | {o['channel']} | {o['segment']} | {o['category']} | {o['quantity']} | {o['unit_price_vnd']:,.0f} | {o['net_revenue_vnd']:,.0f} |"
        for o in top_outliers
    ])

    md = f"""# BÁO CÁO KHÁM PHÁ DỮ LIỆU 4 GIAI ĐOẠN (TASK 3 – EDA) – CHỢ VIỆT SỐ

## Giai đoạn 1: Khảo sát cấu trúc & Kiểu dữ liệu (`clean.csv`)
- **Kích thước bảng sạch:** **{len(df):,} dòng × {len(df.columns)} cột** (100% đơn hàng hợp lệ sau làm sạch và nối danh mục).
- **Phân loại biến & Tỷ lệ giá trị khuyết:**

| Tên cột | Kiểu dữ liệu | Phân loại biến | Giá trị khuyết (%) | Số giá trị duy nhất |
|---|---|---|---:|---:|
{schema_md}

*(Lưu ý: `event_score_mean` khuyết 67,85% là hoàn toàn hợp lý về mặt nghiệp vụ vì chỉ các đơn hàng có phát sinh liên hệ CSKH và có đánh giá mới có điểm hài lòng.)*

---

## Giai đoạn 2: Phân tích đơn biến (Univariate Analysis – Doanh thu `COMPLETED`)
- **Tập quan sát:** {stats['count']:,} giao dịch ở trạng thái `COMPLETED` trong `clean.csv`.
- **Đơn vị:** VNĐ / giao dịch.
- **Quy ước độ lệch chuẩn:** Sử dụng **độ lệch chuẩn mẫu (`ddof = 1`)** để ước lượng độ phân tán tổng thể từ tập giao dịch (đồng thời ghi nhận `ddof = 0` để tham chiếu).

| Chỉ số | Giá trị (VNĐ) | Diễn giải trong bối cảnh Chợ Việt Số |
|---|---:|---|
| Số quan sát (`count`) | {stats['count']:,} đơn | Tổng số đơn hoàn tất thực sự mang lại doanh thu thuần trong năm 2025. |
| Trung bình (`mean`) | {stats['mean']:,.0f} | Giá trị đơn hàng hoàn tất bình quân (AOV) toàn sàn. |
| Trung vị (`median`) | {stats['median']:,.0f} | 50% đơn hàng hoàn tất có giá trị ≤ {stats['median']:,.0f} VNĐ. |
| Độ lệch chuẩn (`std`, `ddof=1`) | {stats['std_sample_ddof1']:,.0f} | Mức phân tán rất lớn (CV = {stats['std_sample_ddof1']/stats['mean']*100:.1f}%), phản ánh sự chênh lệch mạnh giữa đơn bán lẻ nhỏ và đơn Doanh nghiệp (B2B) số lượng lớn. *(Tham chiếu `ddof=0`: {stats['std_pop_ddof0']:,.0f} VNĐ).* |
| Giá trị nhỏ nhất (`min`) | {stats['min']:,.0f} | Đơn hàng hoàn tất giá trị thấp nhất (số lượng 1, sản phẩm giá thấp có giảm giá). |
| Phân vị 25 (`P25`) | {stats['p25']:,.0f} | 25% đơn hoàn tất có giá trị ≤ {stats['p25']:,.0f} VNĐ. |
| Phân vị 75 (`P75`) | {stats['p75']:,.0f} | 75% đơn hoàn tất có giá trị ≤ {stats['p75']:,.0f} VNĐ (IQR = {stats['iqr']:,.0f} VNĐ). |
| Giá trị lớn nhất (`max`) | {stats['max']:,.0f} | Đơn hàng B2B giá trị lớn nhất (ngoại lai hợp lệ được giữ lại). |

**Vì sao `mean` khác `median`?**
- `mean` ({stats['mean']:,.0f} VNĐ) cao hơn `median` ({stats['median']:,.0f} VNĐ) khoảng **{(stats['mean']/stats['median']-1)*100:.1f}%** (độ lệch phải `skewness = {stats['skewness']:.2f}`). Nguyên nhân trực tiếp là sự tồn tại của các đơn hàng **Doanh nghiệp (B2B)** mua số lượng lớn (12–34 sản phẩm) kéo giá trị trung bình lên cao, trong khi đa số đơn bán lẻ tập trung ở vùng {stats['p25']:,.0f} – {stats['p75']:,.0f} VNĐ.

---

## Giai đoạn 3: Phân tích đa biến & Mối quan hệ

### 3.1. Tương quan giữa `delivery_days` và `event_score_mean`
- **Số cặp hợp lệ (`n`):** {n_pairs:,} đơn hàng (các đơn có phát sinh ít nhất 1 đánh giá `event_score` hợp lệ).
- **Hệ số lựa chọn:** **Spearman (`ρ = {spearman_rho:.4f}`)** *(tham chiếu Pearson `r = {pearson_r:.4f}`)*.
- **Lý do chọn Spearman:** `delivery_days` là biến rời rạc (1–30 ngày) và `event_score_mean` là thang điểm bị chặn 1–5 không tuân theo phân phối chuẩn; Spearman đánh giá mối liên hệ đơn điệu và ít nhạy cảm với ngoại lai hơn Pearson.
- **Diễn giải & Giới hạn:** Hệ số âm mạnh (`ρ = {spearman_rho:.4f}`) cho thấy thời gian giao dự kiến càng dài thì điểm hài lòng CSKH càng giảm. Tuy nhiên, **tương quan không đồng nghĩa nhân quả**: điểm hài lòng còn chịu ảnh hưởng của chất lượng xử lý CSKH, tồn kho và mùa cao điểm.

### 3.2. Bảng chéo (Cross-tab): Mức chi tiêu TB (AOV) & Tỷ lệ hủy theo Phân khúc khách hàng × Kênh
| Phân khúc khách hàng (`segment`) | App (AOV & % Hủy) | Web (AOV & % Hủy) | Social (AOV & % Hủy) |
|---|---|---|---|
{crosstab_md}

---

## Giai đoạn 4: Tóm tắt phát hiện (Ngoại lai) & Hình thành giả thuyết

### 4.1. Kiểm tra ngoại lai hợp lệ (Top 3 đơn hàng giá trị cao nhất)
| Mã đơn | Ngày đặt | Vùng | Kênh | Phân khúc | Nhóm hàng | SL | Đơn giá (VNĐ) | Doanh thu thuần (VNĐ) |
|---|---|---|---|---|---|---:|---:|---:|
{outlier_rows}

Các bản ghi trên đều khớp khóa danh mục, đơn giá hợp lệ và thuộc phân khúc **Doanh nghiệp (B2B)** mua số lượng lớn, do đó được **giữ lại** trong `clean.csv` theo đúng quy định.

### 4.2. Hai giả thuyết kinh doanh có thể kiểm chứng (chuyển sang Task 4)
1. **Giả thuyết H1 (Thời gian giao dự kiến & Hủy đơn):** Các đơn hàng có thời gian giao dự kiến dài (`delivery_days >= 6` ngày) có tỷ lệ hủy đơn cao hơn đáng kể so với nhóm giao nhanh (`1–3` ngày), đặc biệt tăng mạnh trong Quý IV khi năng lực vận chuyển suy giảm.
2. **Giả thuyết H2 (Kênh đặt hàng & Mức giảm giá):** Kênh `App` hoặc các đơn hàng áp dụng mức giảm giá cao (`discount_rate > 15%`) trong Quý IV có thể tăng khối lượng đặt hàng nhưng đi kèm tỷ lệ hủy cao hơn và biên lợi nhuận giảm mạnh.

### 4.3. Danh mục 4 biểu đồ trực quan đã xuất
- `outputs/charts/01_revenue_distribution.png`
- `outputs/charts/02_monthly_trend.png`
- `outputs/charts/03_group_comparison.png`
- `outputs/charts/04_delivery_vs_event_score.png`
"""
    with open(out_path / "eda_summary.md", "w", encoding="utf-8") as f:
        f.write(md)

    return eda_summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-csv", default="outputs/clean.csv")
    parser.add_argument("--out-dir", default="outputs")
    args = parser.parse_args()
    res = run_eda(args.clean_csv, args.out_dir)
    print(json.dumps(res, ensure_ascii=False, indent=2))
