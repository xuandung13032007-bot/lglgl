# Skill: `skill_eda` (Khám phá dữ liệu & Hình thành giả thuyết)

- **Mục tiêu:** Thống kê mô tả doanh thu giao dịch `COMPLETED`, phân tích tương quan `delivery_days` vs `event_score_mean`, kiểm tra ngoại lai hợp lệ và xuất tối thiểu 4 biểu đồ trực quan.
- **Input:** `outputs/clean.csv`.
- **Output:**
  - `outputs/eda_summary.md` & `outputs/eda_summary.json`
  - 4 biểu đồ PNG trong `outputs/charts/`: phân phối doanh thu, xu hướng tháng, so sánh nhóm, quan hệ 2 biến.
- **Cách gọi:** `python scripts/skill_eda.py --clean-csv outputs/clean.csv --out-dir outputs`
- **Điều kiện kiểm tra:**
  1. Đầy đủ 8 chỉ số thống kê (`count`, `mean`, `median`, `std` với quy ước `ddof=1`, `min`, `max`, `P25`, `P75`) trên tập `COMPLETED`.
  2. Hệ số tương quan Spearman/Pearson kèm số cặp hợp lệ `n` và giải thích lựa chọn.
  3. Xuất thành công ≥ 4 biểu đồ không rỗng và phân tích ≥ 2 ngoại lai cụ thể.
