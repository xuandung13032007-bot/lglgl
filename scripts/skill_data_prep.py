import argparse
import json
import os
import time
from pathlib import Path
import numpy as np
import pandas as pd


REQUIRED_CANONICAL_COLS = [
    "record_id", "order_date", "unit_id", "item_id", "party_id",
    "channel", "quantity", "unit_price_vnd", "discount_rate",
    "delivery_days", "status"
]


def load_and_map_source(file_path: Path, source_cfg: dict, source_name: str) -> pd.DataFrame:
    df = pd.read_csv(file_path, dtype=str, encoding=source_cfg.get("encoding", "utf-8-sig"), keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    col_map = source_cfg["column_mapping"]

    # Check if source columns exist (either raw mapped names or already canonical)
    if all(c in df.columns for c in col_map.keys()):
        df = df.rename(columns=col_map)
    elif all(c in df.columns for c in REQUIRED_CANONICAL_COLS):
        pass
    else:
        missing = [c for c in col_map.keys() if c not in df.columns]
        raise ValueError(f"CHECKPOINT_1_STOP: Missing required columns in {source_name}: {missing}")

    missing_canon = [c for c in REQUIRED_CANONICAL_COLS if c not in df.columns]
    if missing_canon:
        raise ValueError(f"CHECKPOINT_1_STOP: Missing canonical columns in {source_name}: {missing_canon}")

    df = df[REQUIRED_CANONICAL_COLS].copy()
    df["source_file"] = source_name
    df["source_row_number"] = np.arange(1, len(df) + 1)
    df["_date_format"] = source_cfg.get("date_format", "%Y-%m-%d")
    return df


def run_data_prep(data_dir: str, out_dir: str, extra_batch_path: str = None, replace_csv_path: str = None, write_outputs: bool = True) -> dict:
    t0 = time.perf_counter()
    data_path = Path(data_dir)
    out_path = Path(out_dir)

    with open(data_path / "schema_mapping.json", "r", encoding="utf-8") as f:
        schema = json.load(f)

    # Load master tables
    units = pd.read_csv(data_path / "units.csv", dtype={"unit_id": str}, encoding="utf-8-sig")
    items = pd.read_csv(data_path / "items.csv", dtype={"item_id": str}, encoding="utf-8-sig")
    parties = pd.read_csv(data_path / "parties.csv", dtype={"party_id": str}, encoding="utf-8-sig")
    context = pd.read_csv(data_path / "context.csv", encoding="utf-8-sig")
    events = pd.read_csv(data_path / "events.csv", dtype={"record_id": str, "event_id": str}, encoding="utf-8-sig")

    valid_units = set(units["unit_id"].astype(str).str.strip())
    valid_items = set(items["item_id"].astype(str).str.strip())
    valid_parties = set(parties["party_id"].astype(str).str.strip())

    # Load raw sources in priority order: source_A then source_B (or replace_csv_path if provided)
    frames = []
    source_counts = {}
    if replace_csv_path:
        rp = Path(replace_csv_path)
        df_rep = load_and_map_source(rp, schema["sources"]["source_A.csv"], rp.name)
        source_counts[rp.name] = len(df_rep)
        frames.append(df_rep)
    else:
        for src_name in schema["deduplication_rule"]["source_priority"]:
            src_cfg = schema["sources"][src_name]
            df_src = load_and_map_source(data_path / src_name, src_cfg, src_name)
            source_counts[src_name] = len(df_src)
            frames.append(df_src)

        if extra_batch_path:
            ep = Path(extra_batch_path)
            # Try source_A canonical mapping first
            df_extra = load_and_map_source(ep, schema["sources"]["source_A.csv"], ep.name)
            source_counts[ep.name] = len(df_extra)
            frames.append(df_extra)

    raw_df = pd.concat(frames, ignore_index=True)
    raw_total = len(raw_df)

    # Strip whitespace on all string columns
    for col in REQUIRED_CANONICAL_COLS:
        raw_df[col] = raw_df[col].astype(str).str.strip()

    # Value normalization
    chan_map = schema["value_normalization"]["channel"]
    stat_map = schema["value_normalization"]["status"]
    raw_df["channel_norm"] = raw_df["channel"].str.lower().map(chan_map).fillna(raw_df["channel"])
    raw_df["status_norm"] = raw_df["status"].str.lower().map(stat_map).fillna(raw_df["status"])

    # Numeric cleaning (strip commas and spaces from unit_price_vnd)
    price_clean = raw_df["unit_price_vnd"].str.replace(",", "", regex=False).str.replace(" ", "", regex=False)
    raw_df["unit_price_num"] = pd.to_numeric(price_clean, errors="coerce")
    raw_df["quantity_num"] = pd.to_numeric(raw_df["quantity"], errors="coerce")
    raw_df["discount_num"] = pd.to_numeric(raw_df["discount_rate"], errors="coerce")
    raw_df["delivery_num"] = pd.to_numeric(raw_df["delivery_days"], errors="coerce")

    # Date parsing per source format
    parsed_dates = pd.Series(pd.NaT, index=raw_df.index, dtype="datetime64[ns]")
    for fmt, grp in raw_df.groupby("_date_format"):
        parsed_dates.loc[grp.index] = pd.to_datetime(grp["order_date"], format=fmt, errors="coerce")
    # Fallback for any ISO dates in extra batches
    still_nat = parsed_dates.isna() & (raw_df["order_date"] != "")
    if still_nat.any():
        parsed_dates.loc[still_nat] = pd.to_datetime(raw_df.loc[still_nat, "order_date"], format="%Y-%m-%d", errors="coerce")
    raw_df["order_date_parsed"] = parsed_dates

    # Quarantine rules Q01..Q09 (+ channel/delivery_days checks)
    reasons = pd.Series("", index=raw_df.index)

    def add_reason(mask, code):
        nonlocal reasons
        reasons = np.where(mask, np.where(reasons == "", code, reasons + "; " + code), reasons)

    add_reason(raw_df["record_id"] == "", "Q01:MISSING_RECORD_ID")
    add_reason(raw_df["order_date_parsed"].isna(), "Q02:INVALID_OR_MISSING_DATE")
    add_reason(raw_df["unit_price_num"].isna() | (raw_df["unit_price_num"] <= 0), "Q03:INVALID_UNIT_PRICE")
    add_reason(raw_df["quantity_num"].isna() | (raw_df["quantity_num"] <= 0) | (raw_df["quantity_num"] % 1 != 0), "Q04:INVALID_QUANTITY")
    add_reason(~raw_df["unit_id"].isin(valid_units), "Q05:INVALID_UNIT_ID_FK")
    add_reason(~raw_df["item_id"].isin(valid_items), "Q06:INVALID_ITEM_ID_FK")
    add_reason(~raw_df["party_id"].isin(valid_parties), "Q07:INVALID_PARTY_ID_FK")
    add_reason(raw_df["discount_num"].isna() | (raw_df["discount_num"] < 0.0) | (raw_df["discount_num"] > 1.0), "Q08:INVALID_DISCOUNT_RATE")
    add_reason(~raw_df["status_norm"].isin(["COMPLETED", "CANCELLED"]), "Q09:INVALID_STATUS")
    add_reason(~raw_df["channel_norm"].isin(["App", "Web", "Social"]), "Q10:INVALID_CHANNEL")
    add_reason(raw_df["delivery_num"].isna() | (raw_df["delivery_num"] < 1) | (raw_df["delivery_num"] > 30), "Q11:INVALID_DELIVERY_DAYS")

    raw_df["quarantine_reason"] = reasons
    q_mask = raw_df["quarantine_reason"] != ""

    quarantine_df = raw_df.loc[q_mask, REQUIRED_CANONICAL_COLS + ["source_file", "source_row_number", "quarantine_reason"]].copy()
    valid_df = raw_df.loc[~q_mask].copy()

    # Checkpoint 1: Quarantine rate threshold check
    q_rate = len(quarantine_df) / raw_total if raw_total > 0 else 0.0
    cp1_pass = q_rate < 0.15

    # Deduplication by record_id (source_A prioritized before source_B because of concat order)
    dup_mask = valid_df.duplicated(subset=["record_id"], keep="first")
    duplicates_df = valid_df.loc[dup_mask, REQUIRED_CANONICAL_COLS + ["source_file", "source_row_number"]].copy()
    duplicates_df["duplicate_reason"] = "DUPLICATE_RECORD_ID_KEEP_FIRST_PRIORITY_SOURCE_A"

    clean_df = valid_df.loc[~dup_mask].copy()

    # Build canonical clean columns
    clean_df["order_date"] = clean_df["order_date_parsed"].dt.strftime("%Y-%m-%d")
    clean_df["year_month"] = clean_df["order_date_parsed"].dt.strftime("%Y-%m")
    clean_df["quarter"] = "Q" + clean_df["order_date_parsed"].dt.quarter.astype(str)
    clean_df["channel"] = clean_df["channel_norm"]
    clean_df["status"] = clean_df["status_norm"]
    clean_df["quantity"] = clean_df["quantity_num"].astype(int)
    clean_df["unit_price_vnd"] = clean_df["unit_price_num"].astype(float)
    clean_df["discount_rate"] = clean_df["discount_num"].astype(float)
    clean_df["delivery_days"] = clean_df["delivery_num"].astype(int)
    clean_df["net_revenue_vnd"] = clean_df["quantity"] * clean_df["unit_price_vnd"] * (1.0 - clean_df["discount_rate"])

    # Flag valid outliers (retain in clean.csv!)
    comp_rev = clean_df.loc[clean_df["status"] == "COMPLETED", "net_revenue_vnd"]
    q1, q3 = comp_rev.quantile(0.25), comp_rev.quantile(0.75)
    iqr_upper = q3 + 1.5 * (q3 - q1)
    clean_df["is_outlier"] = (clean_df["quantity"] >= 12) | (clean_df["net_revenue_vnd"] > iqr_upper)

    base_cols = REQUIRED_CANONICAL_COLS + [
        "year_month", "quarter", "net_revenue_vnd", "is_outlier", "source_file", "source_row_number"
    ]
    clean_df = clean_df[base_cols].copy()

    # Pre-join metrics for Anti-fanout check
    rows_before_join = len(clean_df)
    rev_before_join = float(clean_df.loc[clean_df["status"] == "COMPLETED", "net_revenue_vnd"].sum())

    # Aggregate events.csv to 1 row per record_id BEFORE joining
    events["record_id"] = events["record_id"].astype(str).str.strip()
    events["event_score"] = pd.to_numeric(events["event_score"], errors="coerce")
    events_agg = events.groupby("record_id", as_index=False).agg(
        support_count=("event_id", "count"),
        event_score_mean=("event_score", "mean")
    )

    # Join master tables
    clean_df = clean_df.merge(units[["unit_id", "unit_name", "region", "warehouse_tier"]], on="unit_id", how="left")
    clean_df = clean_df.merge(items[["item_id", "item_name", "category", "base_price_vnd", "unit_cost_vnd", "weight_kg"]], on="item_id", how="left")
    clean_df = clean_df.merge(parties[["party_id", "segment", "city"]], on="party_id", how="left")
    clean_df = clean_df.merge(events_agg, on="record_id", how="left")
    clean_df["support_count"] = clean_df["support_count"].fillna(0).astype(int)
    clean_df = clean_df.merge(
        context[["year_month", "region", "promo_campaign", "avg_shipping_subsidy_vnd", "carrier_capacity_index", "holiday_flag"]],
        on=["year_month", "region"],
        how="left"
    )

    clean_df["cogs_vnd"] = clean_df["quantity"] * clean_df["unit_cost_vnd"]
    clean_df["gross_profit_vnd"] = clean_df["net_revenue_vnd"] - clean_df["cogs_vnd"]

    # Post-join metrics for Anti-fanout check
    rows_after_join = len(clean_df)
    rev_after_join = float(clean_df.loc[clean_df["status"] == "COMPLETED", "net_revenue_vnd"].sum())

    # Checkpoint 2: Row reconciliation & Anti-fanout
    reconcile_ok = (raw_total == len(clean_df) + len(quarantine_df) + len(duplicates_df))
    fanout_ok = (rows_before_join == rows_after_join) and (abs(rev_before_join - rev_after_join) < 1e-6)
    cp2_pass = reconcile_ok and fanout_ok

    if not cp2_pass:
        raise RuntimeError(f"CHECKPOINT_2_STOP: Reconcile={reconcile_ok}, Fanout={fanout_ok}")

    # Quarantine breakdown
    q_breakdown = quarantine_df["quarantine_reason"].value_counts().to_dict()
    elapsed_sec = round(time.perf_counter() - t0, 4)

    summary = {
        "raw_total": int(raw_total),
        "source_counts": source_counts,
        "clean_count": int(len(clean_df)),
        "quarantine_count": int(len(quarantine_df)),
        "duplicate_count": int(len(duplicates_df)),
        "reconciliation_check": reconcile_ok,
        "quarantine_rate_pct": round(q_rate * 100, 2),
        "outlier_count": int(clean_df["is_outlier"].sum()),
        "events_raw_rows": int(len(events)),
        "events_agg_rows": int(len(events_agg)),
        "rows_before_join": int(rows_before_join),
        "rows_after_join": int(rows_after_join),
        "completed_rev_before_join": round(rev_before_join, 2),
        "completed_rev_after_join": round(rev_after_join, 2),
        "anti_fanout_check": fanout_ok,
        "checkpoint_1_pass": cp1_pass,
        "checkpoint_2_pass": cp2_pass,
        "quarantine_breakdown": q_breakdown,
        "elapsed_seconds": elapsed_sec
    }

    if write_outputs:
        out_path.mkdir(parents=True, exist_ok=True)
        clean_df.to_csv(out_path / "clean.csv", index=False, encoding="utf-8-sig")
        quarantine_df.to_csv(out_path / "quarantine.csv", index=False, encoding="utf-8-sig")
        duplicates_df.to_csv(out_path / "duplicates.csv", index=False, encoding="utf-8-sig")

        with open(out_path / "data_quality_summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        # Write Markdown report
        q_lines = "\n".join([f"| `{k}` | {v:,} |" for k, v in q_breakdown.items()])
        report_md = f"""# BÁO CÁO CHẤT LƯỢNG DỮ LIỆU (TASK 2) – CHỢ VIỆT SỐ

## 1. Đối soát số lượng bản ghi (Row Reconciliation)
| Hạng mục | Số dòng | Tỷ lệ (%) |
|---|---:|---:|
| Tổng dữ liệu thô đầu vào | **{raw_total:,}** | 100.00% |
| Dữ liệu sạch (`clean.csv`) | **{len(clean_df):,}** | {len(clean_df)/raw_total*100:.2f}% |
| Dữ liệu cách ly (`quarantine.csv`) | **{len(quarantine_df):,}** | {len(quarantine_df)/raw_total*100:.2f}% |
| Bản ghi trùng lặp (`duplicates.csv`) | **{len(duplicates_df):,}** | {len(duplicates_df)/raw_total*100:.2f}% |
| **Kiểm tra đối soát (`raw == clean + quarantine + duplicates`)** | **{'ĐẠT (PASS)' if reconcile_ok else 'LỖI'}** | — |

## 2. Chi tiết lý do cách ly (`quarantine.csv`)
| Mã quy tắc & Lý do | Số dòng |
|---|---:|
{q_lines}

## 3. Kiểm tra chống phình dữ liệu khi nối bảng (Anti-fanout)
- Nhật ký `events.csv` thô: **{len(events):,}** dòng → Tổng hợp về 1 dòng/`record_id`: **{len(events_agg):,}** dòng.
- Số dòng `clean` trước khi nối: **{rows_before_join:,}** | Sau khi nối: **{rows_after_join:,}**.
- Tổng doanh thu `COMPLETED` trước khi nối: **{rev_before_join:,.0f} VNĐ** | Sau khi nối: **{rev_after_join:,.0f} VNĐ**.
- Kết luận chống phình: **{'ĐẠT (PASS)' if fanout_ok else 'LỖI'}**.
- Số bản ghi ngoại lai hợp lệ được giữ lại (`is_outlier = True`): **{int(clean_df['is_outlier'].sum()):,}** dòng.
- Thời gian thực thi: **{elapsed_sec} giây**.
"""
        with open(out_path / "data_quality_report.md", "w", encoding="utf-8") as f:
            f.write(report_md)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="Du_lieu/De_04")
    parser.add_argument("--out-dir", default="outputs")
    parser.add_argument("--extra-batch", default=None)
    args = parser.parse_args()
    res = run_data_prep(args.data_dir, args.out_dir, args.extra_batch)
    print(json.dumps(res, ensure_ascii=False, indent=2))
