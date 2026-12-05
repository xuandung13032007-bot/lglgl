# BÁO CÁO QUẢN TRỊ – PHÂN TÍCH ĐƠN HỦY & HIỆU QUẢ BÁN HÀNG (CHỢ VIỆT SỐ)

## 1. Tóm tắt điều hành (Executive Summary)
Giữa **Quý III** và **Quý IV năm 2025**, doanh thu thuần toàn sàn Chợ Việt Số giảm **-2,66 tỷ VNĐ** (từ 31,90 tỷ xuống 29,24 tỷ VNĐ; hoàn thành chỉ tiêu giảm từ **100,38%** xuống **89,37%**), trong khi **tỷ lệ hủy đơn tăng gấp đôi từ 10,31% lên 20,78% (+10,47 điểm %)**, làm thất thoát **7,97 tỷ VNĐ** doanh thu tiềm năng (Cancelled GMV) riêng trong Quý IV.

Kết quả phân tích trên toàn bộ **47.400 đơn hàng sạch** (từ 48.480 dòng thô) khẳng định nhận định của Trưởng bộ phận CSKH: **không nên tăng khuyến mại đại trà trên App trước khi xử lý nút thắt thời gian giao hàng tại Miền Trung và Miền Nam.**

---

## 2. Ba (03) Insight cốt lõi có dẫn chứng số liệu

### Insight 1: Miền Trung và Miền Nam + Nhóm Điện tử/Gia dụng là tâm điểm kéo tụt doanh thu Q4
- **Số liệu:** Trong tổng mức giảm doanh thu **-2,66 tỷ VNĐ** giữa Q3 và Q4:
  - **Miền Trung** giảm **-1,48 tỷ VNĐ (55,68% mức giảm)**, tỷ lệ hủy tăng vọt từ **9,16% → 26,61%** (+17,45 đpt).
  - **Miền Nam** giảm **-1,35 tỷ VNĐ (50,72% mức giảm)**, tỷ lệ hủy tăng từ **10,12% → 25,40%** (+15,28 đpt).
  - Về nhóm sản phẩm, **Điện tử (-1,41 tỷ; 52,97% mức giảm; hủy 24,01%)** và **Gia dụng (-840 triệu; 31,56% mức giảm; hủy 21,36%)** chiếm tới **84,53%** tổng mức sụt giảm doanh thu.
- **Ý nghĩa:** Các mặt hàng giá trị cao/cồng kềnh tại 2 vùng có tải vận chuyển căng thẳng trong Q4 bị hủy hàng loạt, trực tiếp kéo giảm doanh thu và biên lợi nhuận gộp (từ 18,88% xuống 15,83%).

### Insight 2: Thời gian giao dự kiến (trước khi đặt) là yếu tố kích hoạt hủy đơn & quá tải CSKH (sau khi đặt)
- **Số liệu:**
  - **Thông tin trước khi đặt (`delivery_days`):** Tỷ lệ hủy tăng theo bậc thang từ **9,27%** (giao 1–3 ngày) → **13,74%** (4–5 ngày) → **26,72%** (6–8 ngày) → **33,33%** (9+ ngày).
  - **Tương quan:** `delivery_days` có tương quan âm mạnh với điểm hài lòng hỗ trợ `event_score_mean` (**Spearman ρ = -0,7187**, `n = 15.238` cặp hợp lệ).
  - **Sự kiện sau khi đặt (`support_count`):** Đơn không liên hệ CSKH chỉ hủy **6,39%**, nhưng khi khách phải liên hệ **2 lần** tỷ lệ hủy vọt lên **32,99%**, và từ **3+ lần** lên tới **75,06%** (điểm hài lòng rơi xuống 2,49/5).
- **Ý nghĩa:** Khách hàng không hủy ngẫu nhiên — thời gian giao dự kiến kéo dài khiến khách lo ngại, liên hệ CSKH nhiều lần rồi hủy đơn.

### Insight 3: Đẩy mạnh khuyến mại sâu (>15%) trên App trong Q4 làm xói mòn biên lợi nhuận mà không giảm được tỷ lệ hủy
- **Số liệu:**
  - Kênh **App** tăng doanh thu Q4 (+1,91 tỷ VNĐ) nhưng có **tỷ lệ hủy cao nhất sàn (22,18%)**, trong khi Web (-3,15 tỷ) và Social (-1,43 tỷ) sụt giảm mạnh.
  - Nhóm đơn hàng giảm giá **>15%** tăng gấp 3,4 lần ở Q4 (từ 785 lên 2.678 đơn), nhưng tỷ lệ hủy vọt lên **23,90%** và **biên lợi nhuận gộp tụt xuống chỉ còn 3,56%** (so với 21,92% ở nhóm giảm giá 0–5%).
- **Ý nghĩa:** Tăng khuyến mại khi năng lực giao vận chưa đáp ứng chỉ tạo ra "đơn ảo dễ hủy" và bào mòn lợi nhuận.

---

## 3. Hai (02) Hành động đề xuất

### Hành động 1: Tái cấu trúc cam kết giao hàng & điều phối kho cho Miền Trung, Miền Nam (nhóm Điện tử & Gia dụng)
- **Đối tượng áp dụng:** Các đơn hàng nhóm **Điện tử** và **Gia dụng** tại kho **Miền Trung** và **Miền Nam** có `delivery_days >= 6`.
- **Cách thực hiện:**
  1. Hiển thị minh bạch khoảng thời gian giao thực tế ngay trên màn hình giỏ hàng (trước khi đặt) kèm tùy chọn giao nhanh có điều kiện hoặc chuyển kho gần nhất.
  2. Thiết lập cảnh báo tự động cho CSKH ngay khi đơn có `support_count >= 1` để xử lý chủ động trước khi khách liên hệ lần 2–3.
- **KPI theo dõi:** Tỷ lệ hủy nhóm `delivery_days >= 6` (mục tiêu giảm từ 26,7% xuống <18%), tỷ lệ đơn có `support_count >= 2`, và điểm `event_score_mean` (mục tiêu >3,2/5).
- **Giới hạn / Rủi ro:** Có thể làm giảm nhẹ tỷ lệ chuyển đổi (conversion rate) ban đầu khi hiển thị ngày giao thực tế dài hơn; cần theo dõi song song tỷ lệ hoàn tất đơn (`Completion Rate`).

### Hành động 2: Tái phân bổ ngân sách khuyến mại có điều kiện (Conditional Promo) trên kênh App
- **Đối tượng áp dụng:** Chiến dịch khuyến mại kênh **App** có mức giảm giá `discount_rate > 15%`.
- **Cách thực hiện:**
  1. Ngừng giảm giá sâu đại trà (>15%) ở các vùng/thời điểm có chỉ số năng lực vận chuyển (`carrier_capacity_index`) thấp.
  2. Chuyển một phần ngân sách giảm giá sang **trợ giá vận chuyển nhanh** cho đơn hoàn tất, hoặc chỉ áp dụng mã giảm sâu cho nhóm hàng tồn kho sẵn giao trong 1–3 ngày.
- **KPI theo dõi:** Biên lợi nhuận gộp nhóm khuyến mại cao (mục tiêu từ 3,56% lên >10%), tỷ lệ hủy kênh App (mục tiêu <15%), và Tỷ lệ hoàn thành chỉ tiêu doanh thu Q1/2026.
- **Giới hạn / Rủi ro:** Khối lượng đơn thô trên App có thể tăng chậm hơn kế hoạch ngắn hạn của Giám đốc Kinh doanh, nhưng doanh thu thực thu (`Net Revenue`) và lợi nhuận gộp sẽ tăng bền vững hơn.

---

## 4. Dàn ý Slide thuyết trình (8 Slides)
1. **Slide 1:** Tiêu đề, Bối cảnh Chợ Việt Số & Câu hỏi nghiệp vụ Q3 vs Q4 2025.
2. **Slide 2:** Kiến trúc Data Analytics Agent, 3 Chốt kiểm tra & 4 Skills + Phân công nhóm.
3. **Slide 3:** Chất lượng dữ liệu (48.480 → 47.400 sạch / 600 cách ly / 480 lặp) & Chống phình dữ liệu.
4. **Slide 4:** Khám phá dữ liệu (EDA): Phân phối doanh thu `COMPLETED`, ngoại lai B2B & Tương quan `delivery_days` vs `event_score_mean` (`ρ = -0,719`).
5. **Slide 5:** Bức tranh 10 KPI & Phân rã biến động doanh thu Q3 vs Q4 (-2,66 tỷ VNĐ) theo Vùng, Kênh, Nhóm SP.
6. **Slide 6:** Chẩn đoán đơn hủy: Thông tin TRƯỚC khi đặt (`delivery_days`, `discount_rate`) vs. Sự kiện SAU khi đặt (`support_count`).
7. **Slide 7:** 3 Insight cốt lõi & 2 Hành động đề xuất (Đối tượng – Cách làm – KPI – Giới hạn).
8. **Slide 8:** Demo trực tiếp Web Agent trên Vercel & Kết quả 8/8 Test kiểm thử + Đối soát độc lập.

---

## 5. Bảng phân công phần việc của các thành viên
*(Điền tên thành viên tương ứng trước khi nộp)*

| STT | Thành viên | Vai trò / Skill phụ trách | Phần việc cụ thể | Chỉ số & Phép kiểm tra giải thích khi demo |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `[Thành viên 1]` | **Agent Orchestrator & Web/Deploy** | Thiết kế luồng 3 Chốt kiểm tra (`agent_orchestrator.py`), API (`api/run.py`), giao diện Web (`public/index.html`) và triển khai URL. | Giải thích kiến trúc Agent, cơ chế dừng ở Chốt 1 khi thiếu cột và demo chạy trực tiếp trên URL. |
| 2 | `[Thành viên 2]` | **Skill 1 – Data Prep (`skill_data_prep`)** | Làm sạch 48.480 dòng thô → 47.400 sạch, 600 cách ly, 480 lặp; chống phình dữ liệu khi gộp bảng và xuất báo cáo chất lượng. | Giải thích quy tắc tách `quarantine.csv`, `duplicates.csv` và kiểm tra bảo toàn tổng dòng (47.400 + 600 + 480 = 48.480). |
| 3 | `[Thành viên 3]` | **Skill 2 – EDA (`skill_eda`)** | Phân tích phân phối doanh thu `COMPLETED`, phát hiện ngoại lai B2B, tính tương quan Spearman (`ρ = -0,7187`) và vẽ 4 biểu đồ. | Giải thích ý nghĩa tương quan âm `delivery_days` vs `event_score_mean` và sự chênh lệch Mean/Median do ngoại lai. |
| 4 | `[Thành viên 4]` | **Skill 3 & 4 – KPI, QA & Báo cáo** | Tính 10 KPI, phân rã Q3→Q4 (-2,66 tỷ VNĐ), viết 8/8 test tự động (`skill_qa_testing`), tổng hợp 3 Insight, 2 Hành động & Slide. | Giải thích phân rã đóng góp vùng/nhóm SP, 2 hành động đề xuất và kết quả 8/8 test PASS. |
