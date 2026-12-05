# TỪ ĐIỂN DỮ LIỆU (DATA DICTIONARY) – DA301 ĐỀ THI GIỮA MÔN – ĐỀ 04
## Đề tài: Phân tích đơn hủy và hiệu quả bán hàng trực tuyến – Sàn TMĐT Chợ Việt Số

---

### 1. Danh mục các tệp dữ liệu trong `Du_lieu/De_04/`

| Tệp dữ liệu | Số dòng dự kiến | Khóa chính (PK) | Mô tả & Cấp độ dữ liệu (Data Grain) |
|---|---:|---|---|
| `source_A.csv` | 28,480 | `record_id` *(thô, có trùng/lỗi)* | Giao dịch đơn hàng từ hệ thống ERP chính (định dạng ngày `YYYY-MM-DD`, có nhiễu hoa/thường & khoảng trắng nhẹ). |
| `source_B.csv` | 20,000 | `order_code` → `record_id` | Giao dịch đơn hàng từ hệ thống đối tác/cũ (tên cột khác, ngày `DD/MM/YYYY`, giá có dấu phẩy ngăn cách nghìn). **Tổng 2 nguồn thô = 48,480 dòng.** |
| `units.csv` | 8 | `unit_id` | Danh mục đơn vị vận hành / kho hàng (`unit_id`, `unit_name`, `region`, `warehouse_tier`, `manager_name`) thuộc 4 vùng: `Miền Bắc`, `Miền Trung`, `Miền Nam`, `Miền Tây`. |
| `items.csv` | 60 | `item_id` | Danh mục sản phẩm gồm nhóm hàng (`category`), giá niêm yết (`base_price_vnd`), giá vốn (`unit_cost_vnd`) và trọng lượng (`weight_kg`). |
| `parties.csv` | 3,500 | `party_id` | Danh mục khách hàng gồm phân khúc (`VIP`, `Thường xuyên`, `Mới`, `Doanh nghiệp`), thành phố và ngày đăng ký. |
| `targets.csv` | 96 | `(year_month, unit_id)` | Chỉ tiêu doanh thu (`target_revenue_vnd`) và trần tỷ lệ hủy (`max_cancel_rate_pct`) theo **tháng × đơn vị vận hành** năm 2025. |
| `context.csv` | 48 | `(year_month, region)` | Bối cảnh vận hành theo tháng × vùng: chiến dịch khuyến mại, trợ giá vận chuyển, chỉ số năng lực vận chuyển (`carrier_capacity_index`), cờ mùa lễ. |
| `events.csv` | ~18,000–35,000 | `event_id` *(FK: `record_id`)* | Nhật ký liên hệ chăm sóc khách hàng (**quan hệ 1:n với đơn hàng** — một `record_id` có thể có nhiều dòng liên hệ). **Bắt buộc tổng hợp về 1 dòng / `record_id` trước khi nối.** |
| `replay_batch.csv` | 500 | `record_id` | Lô nạp lại dùng cho **Task 5** (gồm 300 khóa đã tồn tại + 200 khóa mới) để kiểm thử tính bất biến (idempotency). |

---

### 2. Mô tả các trường dữ liệu chuẩn (Canonical Transaction Schema)

| Tên trường | Kiểu dữ liệu | Đơn vị / Giá trị hợp lệ | Thời điểm phát sinh | Ý nghĩa nghiệp vụ |
|---|---|---|---|---|
| `record_id` | String | `ORD_2025_XXXXXX` | Khi đặt hàng | Mã đơn hàng duy nhất (khóa chính sau khi khử trùng). |
| `order_date` | Date | `YYYY-MM-DD` (năm 2025) | Khi đặt hàng | Ngày khách đặt đơn; dùng trích xuất `year_month` và `quarter` (Q1–Q4). |
| `unit_id` | String | `U01`..`U08` | Trước khi đặt | Mã kho / đơn vị vận hành xử lý đơn hàng. |
| `item_id` | String | `ITM_001`..`ITM_060` | Khi đặt hàng | Mã sản phẩm (SKU). |
| `party_id` | String | `CUS_00001`..`CUS_03500` | Khi đặt hàng | Mã khách hàng đặt mua. |
| `channel` | String | `App`, `Web`, `Social` | **Trước khi đặt** | Kênh đặt hàng. |
| `quantity` | Integer | `> 0` (thùng/đơn vị SP) | Khi đặt hàng | Số lượng đặt mua (đơn hàng B2B có thể 12–34 sản phẩm — **ngoại lai hợp lệ**). |
| `unit_price_vnd` | Float/Int | `> 0` (VNĐ) | Khi đặt hàng | Đơn giá niêm yết tại thời điểm đặt. |
| `discount_rate` | Float | `[0.0, 1.0]` | **Trước khi đặt** | Tỷ lệ giảm giá áp dụng trên đơn hàng. |
| `delivery_days` | Integer | `1..30` (ngày) | **Trước khi đặt** | Số ngày giao hàng **dự kiến** hiển thị cho khách trước khi xác nhận đơn. |
| `status` | String | `COMPLETED`, `CANCELLED` | Sau khi đặt | Trạng thái cuối cùng của đơn hàng. |

**Các trường tổng hợp từ `events.csv` (sự kiện phát sinh SAU khi đặt hàng):**
- `support_count`: Số lần khách hàng liên hệ bộ phận CSKH cho đơn hàng (`COUNT(event_id)` theo `record_id`; đơn không có liên hệ = `0`).
- `event_score_mean`: Điểm hài lòng hỗ trợ bình quân trên thang 1–5 (`MEAN(event_score)` theo `record_id`, bỏ qua giá trị null).

---

### 3. Quy tắc làm sạch, cách ly và đối soát (Task 2)
1. Chuẩn hóa tên cột, kiểu dữ liệu, ngày tháng và giá trị danh mục theo `schema_mapping.json`.
2. **Không tự điền** mã, ngày hoặc giá bị thiếu; mọi bản ghi vi phạm quy tắc `Q01`–`Q09` phải chuyển sang `quarantine.csv` kèm `source_file`, `source_row_number` và `quarantine_reason`.
3. Khử trùng theo khóa `record_id` (ưu tiên `source_A.csv` trước `source_B.csv`, giữ bản ghi hợp lệ đầu tiên); bản ghi dư chuyển sang `duplicates.csv` kèm dấu vết nguồn.
4. **Ngoại lai hợp lệ** (đơn hàng Doanh nghiệp/số lượng lớn, hợp lệ về mọi quy tắc) **phải được giữ lại** trong `clean.csv` và giải thích ở Task 3.
5. **Đối soát bắt buộc:** `Tổng dòng thô (48,480) = Số dòng clean.csv + Số dòng quarantine.csv + Số dòng duplicates.csv`.

---

### 4. Năm (05) KPI chung (General KPIs)

| # | Tên KPI | Công thức | Đơn vị | Cấp dữ liệu & Tập quan sát | Xử lý mẫu số = 0 |
|---:|---|---|---|---|---|
| 1 | **Doanh thu thuần (Net Revenue)** | $\sum \text{quantity} \times \text{unit\_price\_vnd} \times (1 - \text{discount\_rate})$ | VNĐ | Giao dịch `COMPLETED` | Không có mẫu số |
| 2 | **Lợi nhuận gộp (Gross Profit)** | $\sum \left(\text{Net Revenue} - \text{quantity} \times \text{unit\_cost\_vnd}\right)$ | VNĐ | Giao dịch `COMPLETED` (sau khi nối `items.csv`) | Không có mẫu số |
| 3 | **Biên lợi nhuận gộp (Gross Margin %)** | $\frac{\text{Gross Profit}}{\text{Net Revenue}} \times 100\%$ | % | Giao dịch `COMPLETED` | Trả về `NULL/NaN` và gắn cờ `ZERO_DENOMINATOR` |
| 4 | **Giá trị giao dịch hoàn tất bình quân (AOV)** | $\frac{\text{Net Revenue}}{\text{Số đơn COMPLETED}}$ | VNĐ/đơn | Giao dịch `COMPLETED` | Trả về `NULL/NaN` |
| 5 | **Tỷ lệ hoàn thành chỉ tiêu (Target Achievement %)** | $\frac{\text{Net Revenue}_{tháng, đơn\ vị}}{\text{target\_revenue\_vnd}_{tháng, đơn\ vị}} \times 100\%$ | % | Tổng hợp theo `(year_month, unit_id)` trước khi nối `targets.csv` | Trả về `NULL/NaN` |

---

### 5. KPI riêng của Đề 04 (Domain-Specific KPIs – Mục 5)

| # | Tên KPI riêng | Công thức | Đơn vị | Cấp dữ liệu & Tập quan sát | Xử lý mẫu số = 0 |
|---:|---|---|---|---|---|
| 6 | **Tỷ lệ hủy đơn (Cancellation Rate %)** | $\frac{\text{Số đơn CANCELLED}}{\text{Tổng số đơn sạch (COMPLETED + CANCELLED)}} \times 100\%$ | % | Toàn bộ đơn hàng trong `clean.csv` | Trả về `NULL/NaN` |
| 7 | **Tỷ lệ hoàn tất đơn (Completion Rate %)** | $\frac{\text{Số đơn COMPLETED}}{\text{Tổng số đơn sạch}} \times 100\%$ | % | Toàn bộ đơn hàng trong `clean.csv` | Trả về `NULL/NaN` |
| 8 | **Doanh thu tiềm năng mất do hủy đơn (Cancelled GMV)** | $\sum_{status=CANCELLED} \text{quantity} \times \text{unit\_price\_vnd} \times (1 - \text{discount\_rate})$ | VNĐ | Giao dịch `CANCELLED` | Không có mẫu số |
| 9 | **Số lần liên hệ CSKH bình quân / đơn (Avg Support Contacts)** | $\frac{\sum \text{support\_count}}{\text{Tổng số đơn sạch}}$ | Lần/đơn | Toàn bộ `clean.csv` sau khi Left Join `events` đã tổng hợp | Trả về `NULL/NaN` |
| 10 | **Điểm hài lòng hỗ trợ bình quân (Avg Event Score)** | $\text{MEAN}(\text{event\_score\_mean})$ | Điểm (1–5) | Các đơn có ít nhất 1 đánh giá `event_score` hợp lệ | Trả về `NULL/NaN` |
