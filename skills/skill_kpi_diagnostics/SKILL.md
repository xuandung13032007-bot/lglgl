# Skill: `skill_kpi_diagnostics` (Tính KPI và Phân tích chẩn đoán Q3 vs Q4)

- **Mục tiêu:** Tính 5 KPI chung và 5 KPI riêng (Mục 5 từ điển), so sánh Q3 vs Q4 2025, phân rã biến động doanh thu theo vùng, kênh và nhóm sản phẩm, kiểm chứng 2 giả thuyết và phân tích tỷ lệ hủy theo thời gian giao dự kiến & số lần liên hệ CSKH.
- **Input:** `outputs/clean.csv`, `Du_lieu/De_04/targets.csv`, `Du_lieu/De_04/context.csv`.
- **Output:**
  - `outputs/kpi_tables.csv`, `outputs/kpi_report.md`, `outputs/kpi_summary.json`
  - `outputs/q3_q4_decomposition.csv`
- **Cách gọi:** `python scripts/skill_kpi_diagnostics.py --clean-csv outputs/clean.csv --data-dir Du_lieu/De_04 --out-dir outputs`
- **Điều kiện kiểm tra:**
  1. Tổng hợp KPI về `(year_month, unit_id)` trước khi nối `targets.csv`.
  2. Tổng đóng góp biến động doanh thu Q4 - Q3 theo từng chiều (vùng, kênh, nhóm SP) khớp với biến động tổng (sai số < 1 VNĐ) (Chốt 3).
  3. Xử lý an toàn mọi phép chia cho 0 (`NaN` + cờ `ZERO_DENOMINATOR`).
