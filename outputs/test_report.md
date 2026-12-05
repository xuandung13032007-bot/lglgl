# BÁO CÁO KIỂM THỬ VÀ ĐỐI SOÁT ĐỘC LẬP (TASK 5) – CHỢ VIỆT SỐ

## 1. Kết quả 8 Test Cases tự động (8/8 PASS)

| Mã | Tên kiểm thử | Đầu vào | Kết quả kỳ vọng | Kết quả thực tế | Kết luận |
|---|---|---|---|---|---|
| T01 | Chuẩn hóa dữ liệu (Schema & Format) | source_A.csv + source_B.csv (48,480 dòng) | channel ∈ {App, Web, Social}, status ∈ {COMPLETED, CANCELLED}, order_date YYYY-MM-DD | channel=['App', 'Social', 'Web'], status=['CANCELLED', 'COMPLETED'], date_iso=True | **PASS** |
| T02 | Phát hiện & tách bản lặp (Deduplication) | 48,480 dòng thô từ 2 nguồn | record_id duy nhất trong clean.csv; duplicates.csv có đủ dấu vết nguồn | unique_pk=True, duplicates=480, audit_cols=True | **PASS** |
| T03 | Cách ly lỗi & Đối soát tổng dòng (Quarantine) | Dữ liệu lỗi Q01–Q09 trong source_A/source_B | quarantine.csv có dấu vết; raw == clean + quarantine + duplicates | quarantine=600, audit_cols=True, reconcile=True | **PASS** |
| T04 | Giữ lại ngoại lai hợp lệ (Valid Outliers) | Đơn hàng B2B số lượng lớn (quantity >= 12) | Giữ lại trong clean.csv và gắn cờ is_outlier=True | is_outlier_count=4292, max_quantity=34 | **PASS** |
| T05 | Nối bảng không gây phình dữ liệu (Anti-fanout) | clean.csv nối units, items, parties, events (đã tổng hợp), context | Số dòng và tổng doanh thu COMPLETED trước/sau nối bằng nhau | rows: 47400->47400, rev_diff=0.0 | **PASS** |
| T06 | Tính KPI & Kiểm tra độc lập 4 KPI (Independent Check) | outputs/clean.csv | Sai lệch giữa pipeline chính (pandas) và script độc lập (csv thuần) = 0 | diff_rev=0.00, diff_gm=0.0000%, diff_aov=0.00, diff_cancel=0.0000% | **PASS** |
| T07 | Nạp lại replay_batch.csv 2 lần (Idempotency) | replay_batch.csv (500 dòng: 300 trùng + 200 mới) nạp 2 lần trên bản sao | Số dòng clean tăng đúng 200 ở lần 1 và không đổi ở lần 2; không trùng khóa | base=47400, replay_1=47600, replay_2=47600, unique_pk=True | **PASS** |
| T08 | Thiếu cột bắt buộc (Missing Required Column) | bad_missing_col.csv (chỉ có 2 cột, thiếu 9 cột bắt buộc) | Chốt kiểm tra 1 dừng và báo lỗi; giữ nguyên outputs/clean.csv hợp lệ trước đó | error_raised=True (CHECKPOINT_1_STOP: Missing required columns in bad_missing_c...), clean_preserved=True | **PASS** |

## 2. Đối soát độc lập 4 KPI (Python `csv.DictReader` thuần vs. Pipeline chính)

| KPI | Pipeline chính (`pandas`) | Script độc lập (`csv` thuần) | Chênh lệch | Kết luận |
|---|---:|---:|---:|---|
| Doanh thu thuần (VNĐ) | 108,174,930,000.00 | 108,174,930,000.00 | 0.00 | **KHỚP** |
| Biên lợi nhuận gộp (%) | 18.1383% | 18.1383% | 0.0000% | **KHỚP** |
| Giá trị đơn TB – AOV (VNĐ) | 2,633,916.00 | 2,633,916.00 | 0.00 | **KHỚP** |
| Tỷ lệ hủy đơn (%) | 13.3544% | 13.3544% | 0.0000% | **KHỚP** |

## 3. Nhật ký lỗi đã sửa & Hiệu năng 2 lần chạy cùng dữ liệu
- **Lỗi đã phát hiện và sửa:** Lỗi KeyError khi nối bảng context.csv do giả định sai tên cột shipping_subsidy_vnd và is_peak_season; đồng thời pandas.Series.corr(method='spearman') yêu cầu thư viện scipy chưa cài đặt.
  - *Trước khi sửa:* skill_data_prep.py thoát với mã lỗi 1 (KeyError); skill_eda.py thoát với ModuleNotFoundError: No module named 'scipy'.
  - *Sau khi sửa:* Cập nhật đúng tên cột avg_shipping_subsidy_vnd, holiday_flag theo header thực tế của context.csv và tính Spearman thuần bằng rank().corr(method='pearson'). Cả hai script chạy PASS 100%.
- **Thời gian chạy 2 lần liên tiếp trên cùng 48.480 dòng:**
  - Lần chạy 1: **1.9301 giây**
  - Lần chạy 2: **1.7394 giây**
