# Skill: `skill_data_prep` (Chuẩn bị, làm sạch và hợp nhất dữ liệu)

- **Mục tiêu:** Đọc dữ liệu thô (`source_A.csv`, `source_B.csv`), chuẩn hóa theo `schema_mapping.json`, cách ly bản ghi lỗi (`Q01–Q09`), khử trùng theo `record_id` (ưu tiên `source_A` trước `source_B`), giữ lại ngoại lai hợp lệ, tổng hợp `events.csv` về 1 dòng/`record_id` và nối các bảng danh mục không gây phình dữ liệu.
- **Input:**
  - `data_dir`: Đường dẫn thư mục `Du_lieu/De_04/` (hoặc file upload bổ sung).
  - `schema_mapping.json`: Quy tắc ánh xạ cột, kiểu dữ liệu, giá trị hợp lệ và quy tắc cách ly.
- **Output:**
  - `outputs/clean.csv`: Bảng giao dịch sạch đã nối danh mục & `events` tổng hợp.
  - `outputs/quarantine.csv`: Bản ghi lỗi kèm `source_file`, `source_row_number`, `quarantine_reason`.
  - `outputs/duplicates.csv`: Bản ghi trùng lặp kèm `source_file`, `source_row_number`, `duplicate_reason`.
  - `outputs/data_quality_report.md` & `outputs/data_quality_summary.json`.
- **Cách gọi:** `python scripts/skill_data_prep.py --data-dir Du_lieu/De_04 --out-dir outputs`
- **Điều kiện kiểm tra:**
  1. Đủ 11 cột bắt buộc sau ánh xạ (Chốt 1).
  2. `raw_count == clean_count + quarantine_count + duplicate_count` (Chốt 2).
  3. Số dòng và tổng doanh thu `COMPLETED` trước/sau khi nối bảng bằng nhau tuyệt đối (Anti-fanout).
