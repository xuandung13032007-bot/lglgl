# BÁO CÁO KHÁM PHÁ DỮ LIỆU 4 GIAI ĐOẠN (TASK 3 – EDA) – CHỢ VIỆT SỐ

## Giai đoạn 1: Khảo sát cấu trúc & Kiểu dữ liệu (`clean.csv`)
- **Kích thước bảng sạch:** **47,400 dòng × 35 cột** (100% đơn hàng hợp lệ sau làm sạch và nối danh mục).
- **Phân loại biến & Tỷ lệ giá trị khuyết:**

| Tên cột | Kiểu dữ liệu | Phân loại biến | Giá trị khuyết (%) | Số giá trị duy nhất |
|---|---|---|---:|---:|
| `record_id` | `str` | Định danh (ID) | 0 (0.0%) | 47,400 |
| `order_date` | `str` | Thời gian (Date) | 0 (0.0%) | 365 |
| `unit_id` | `str` | Phân loại (Khóa ngoại) | 0 (0.0%) | 8 |
| `item_id` | `str` | Phân loại (Khóa ngoại) | 0 (0.0%) | 60 |
| `party_id` | `str` | Phân loại (Khóa ngoại) | 0 (0.0%) | 3,500 |
| `channel` | `str` | Phân loại (Danh định) | 0 (0.0%) | 3 |
| `quantity` | `int64` | Định lượng (Rời rạc) | 0 (0.0%) | 22 |
| `unit_price_vnd` | `float64` | Định lượng (Liên tục) | 0 (0.0%) | 54 |
| `discount_rate` | `float64` | Định lượng (Liên tục) | 0 (0.0%) | 6 |
| `delivery_days` | `int64` | Định lượng (Rời rạc) | 0 (0.0%) | 9 |
| `status` | `str` | Phân loại (Nhị phân) | 0 (0.0%) | 2 |
| `year_month` | `str` | Thời gian (Tháng) | 0 (0.0%) | 12 |
| `quarter` | `str` | Phân loại (Quý) | 0 (0.0%) | 4 |
| `net_revenue_vnd` | `float64` | Định lượng (Liên tục) | 0 (0.0%) | 1,238 |
| `is_outlier` | `bool` | Phân loại (Boolean) | 0 (0.0%) | 2 |
| `source_file` | `str` | Phân loại (Dấu vết) | 0 (0.0%) | 2 |
| `source_row_number` | `int64` | Định lượng (Rời rạc) | 0 (0.0%) | 28,245 |
| `unit_name` | `str` | Phân loại (Danh định) | 0 (0.0%) | 8 |
| `region` | `str` | Phân loại (Danh định) | 0 (0.0%) | 4 |
| `warehouse_tier` | `str` | Phân loại (Thứ bậc) | 0 (0.0%) | 2 |
| `item_name` | `str` | Phân loại (Danh định) | 0 (0.0%) | 60 |
| `category` | `str` | Phân loại (Danh định) | 0 (0.0%) | 5 |
| `base_price_vnd` | `int64` | Định lượng (Liên tục) | 0 (0.0%) | 54 |
| `unit_cost_vnd` | `int64` | Định lượng (Liên tục) | 0 (0.0%) | 60 |
| `weight_kg` | `float64` | Định lượng (Liên tục) | 0 (0.0%) | 59 |
| `segment` | `str` | Phân loại (Thứ bậc) | 0 (0.0%) | 4 |
| `city` | `str` | Phân loại (Danh định) | 0 (0.0%) | 8 |
| `support_count` | `int64` | Định lượng (Rời rạc) | 0 (0.0%) | 5 |
| `event_score_mean` | `float64` | Định lượng (Liên tục) | 32,162 (67.85%) | 24 |
| `promo_campaign` | `str` | Phân loại (Danh định) | 0 (0.0%) | 3 |
| `avg_shipping_subsidy_vnd` | `int64` | Định lượng (Liên tục) | 0 (0.0%) | 5 |
| `carrier_capacity_index` | `float64` | Định lượng (Liên tục) | 0 (0.0%) | 18 |
| `holiday_flag` | `int64` | Phân loại (Nhị phân) | 0 (0.0%) | 2 |
| `cogs_vnd` | `int64` | Định lượng (Liên tục) | 0 (0.0%) | 322 |
| `gross_profit_vnd` | `float64` | Định lượng (Liên tục) | 0 (0.0%) | 1,195 |

*(Lưu ý: `event_score_mean` khuyết 67,85% là hoàn toàn hợp lý về mặt nghiệp vụ vì chỉ các đơn hàng có phát sinh liên hệ CSKH và có đánh giá mới có điểm hài lòng.)*

---

## Giai đoạn 2: Phân tích đơn biến (Univariate Analysis – Doanh thu `COMPLETED`)
- **Tập quan sát:** 41,070 giao dịch ở trạng thái `COMPLETED` trong `clean.csv`.
- **Đơn vị:** VNĐ / giao dịch.
- **Quy ước độ lệch chuẩn:** Sử dụng **độ lệch chuẩn mẫu (`ddof = 1`)** để ước lượng độ phân tán tổng thể từ tập giao dịch (đồng thời ghi nhận `ddof = 0` để tham chiếu).

| Chỉ số | Giá trị (VNĐ) | Diễn giải trong bối cảnh Chợ Việt Số |
|---|---:|---|
| Số quan sát (`count`) | 41,070 đơn | Tổng số đơn hoàn tất thực sự mang lại doanh thu thuần trong năm 2025. |
| Trung bình (`mean`) | 2,633,916 | Giá trị đơn hàng hoàn tất bình quân (AOV) toàn sàn. |
| Trung vị (`median`) | 1,156,000 | 50% đơn hàng hoàn tất có giá trị ≤ 1,156,000 VNĐ. |
| Độ lệch chuẩn (`std`, `ddof=1`) | 4,557,924 | Mức phân tán rất lớn (CV = 173.0%), phản ánh sự chênh lệch mạnh giữa đơn bán lẻ nhỏ và đơn Doanh nghiệp (B2B) số lượng lớn. *(Tham chiếu `ddof=0`: 4,557,869 VNĐ).* |
| Giá trị nhỏ nhất (`min`) | 67,500 | Đơn hàng hoàn tất giá trị thấp nhất (số lượng 1, sản phẩm giá thấp có giảm giá). |
| Phân vị 25 (`P25`) | 513,000 | 25% đơn hoàn tất có giá trị ≤ 513,000 VNĐ. |
| Phân vị 75 (`P75`) | 2,976,000 | 75% đơn hoàn tất có giá trị ≤ 2,976,000 VNĐ (IQR = 2,463,000 VNĐ). |
| Giá trị lớn nhất (`max`) | 194,056,500 | Đơn hàng B2B giá trị lớn nhất (ngoại lai hợp lệ được giữ lại). |

**Vì sao `mean` khác `median`?**
- `mean` (2,633,916 VNĐ) cao hơn `median` (1,156,000 VNĐ) khoảng **127.8%** (độ lệch phải `skewness = 11.56`). Nguyên nhân trực tiếp là sự tồn tại của các đơn hàng **Doanh nghiệp (B2B)** mua số lượng lớn (12–34 sản phẩm) kéo giá trị trung bình lên cao, trong khi đa số đơn bán lẻ tập trung ở vùng 513,000 – 2,976,000 VNĐ.

---

## Giai đoạn 3: Phân tích đa biến & Mối quan hệ

### 3.1. Tương quan giữa `delivery_days` và `event_score_mean`
- **Số cặp hợp lệ (`n`):** 15,238 đơn hàng (các đơn có phát sinh ít nhất 1 đánh giá `event_score` hợp lệ).
- **Hệ số lựa chọn:** **Spearman (`ρ = -0.7187`)** *(tham chiếu Pearson `r = -0.7338`)*.
- **Lý do chọn Spearman:** `delivery_days` là biến rời rạc (1–30 ngày) và `event_score_mean` là thang điểm bị chặn 1–5 không tuân theo phân phối chuẩn; Spearman đánh giá mối liên hệ đơn điệu và ít nhạy cảm với ngoại lai hơn Pearson.
- **Diễn giải & Giới hạn:** Hệ số âm mạnh (`ρ = -0.7187`) cho thấy thời gian giao dự kiến càng dài thì điểm hài lòng CSKH càng giảm. Tuy nhiên, **tương quan không đồng nghĩa nhân quả**: điểm hài lòng còn chịu ảnh hưởng của chất lượng xử lý CSKH, tồn kho và mùa cao điểm.

### 3.2. Bảng chéo (Cross-tab): Mức chi tiêu TB (AOV) & Tỷ lệ hủy theo Phân khúc khách hàng × Kênh
| Phân khúc khách hàng (`segment`) | App (AOV & % Hủy) | Web (AOV & % Hủy) | Social (AOV & % Hủy) |
|---|---|---|---|
| **Doanh nghiệp** | 3,171,633 đ (14.6% hủy) | 3,152,878 đ (10.6% hủy) | 5,249,765 đ (11.4% hủy) |
| **Mới** | 2,595,200 đ (14.8% hủy) | 2,563,654 đ (10.9% hủy) | 2,465,104 đ (10.9% hủy) |
| **Thường xuyên** | 2,535,999 đ (15.8% hủy) | 2,636,083 đ (10.3% hủy) | 2,542,918 đ (10.3% hủy) |
| **VIP** | 2,589,628 đ (15.9% hủy) | 2,421,825 đ (13.1% hủy) | 2,779,272 đ (11.1% hủy) |

---

## Giai đoạn 4: Tóm tắt phát hiện (Ngoại lai) & Hình thành giả thuyết

### 4.1. Kiểm tra ngoại lai hợp lệ (Top 3 đơn hàng giá trị cao nhất)
| Mã đơn | Ngày đặt | Vùng | Kênh | Phân khúc | Nhóm hàng | SL | Đơn giá (VNĐ) | Doanh thu thuần (VNĐ) |
|---|---|---|---|---|---|---:|---:|---:|
| `ORD_2025_002880` | 2025-04-19 | Miền Bắc | Social | Doanh nghiệp | Điện tử | 33 | 6,190,000 | 194,056,500 |
| `ORD_2025_006400` | 2025-02-12 | Miền Nam | Web | Doanh nghiệp | Điện tử | 28 | 6,190,000 | 164,654,000 |
| `ORD_2025_039362` | 2025-09-01 | Miền Trung | Social | Doanh nghiệp | Điện tử | 27 | 6,100,000 | 156,465,000 |

Các bản ghi trên đều khớp khóa danh mục, đơn giá hợp lệ và thuộc phân khúc **Doanh nghiệp (B2B)** mua số lượng lớn, do đó được **giữ lại** trong `clean.csv` theo đúng quy định.

### 4.2. Hai giả thuyết kinh doanh có thể kiểm chứng (chuyển sang Task 4)
1. **Giả thuyết H1 (Thời gian giao dự kiến & Hủy đơn):** Các đơn hàng có thời gian giao dự kiến dài (`delivery_days >= 6` ngày) có tỷ lệ hủy đơn cao hơn đáng kể so với nhóm giao nhanh (`1–3` ngày), đặc biệt tăng mạnh trong Quý IV khi năng lực vận chuyển suy giảm.
2. **Giả thuyết H2 (Kênh đặt hàng & Mức giảm giá):** Kênh `App` hoặc các đơn hàng áp dụng mức giảm giá cao (`discount_rate > 15%`) trong Quý IV có thể tăng khối lượng đặt hàng nhưng đi kèm tỷ lệ hủy cao hơn và biên lợi nhuận giảm mạnh.

### 4.3. Danh mục 4 biểu đồ trực quan đã xuất
- `outputs/charts/01_revenue_distribution.png`
- `outputs/charts/02_monthly_trend.png`
- `outputs/charts/03_group_comparison.png`
- `outputs/charts/04_delivery_vs_event_score.png`
