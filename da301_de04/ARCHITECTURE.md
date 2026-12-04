# KIẾN TRÚC DATA ANALYTICS AGENT – CHỢ VIỆT SỐ (ĐỀ 04)

## 1. Tổng quan kiến trúc End-to-End

```mermaid
flowchart LR
    A["Nguồn dữ liệu thô<br/>(source_A, source_B, 6 bảng danh mục)"] --> B["Skill 1: Data Prep<br/>Chuẩn hóa, Khử trùng, Cách ly, Nối bảng"]
    B --> C1{"Chốt kiểm tra 1<br/>Schema & Tỷ lệ lỗi"}
    C1 -- "Đạt" --> C2{"Chốt kiểm tra 2<br/>Đối soát dòng & Anti-fanout"}
    C1 -- "Dừng" --> H1["Con người kiểm tra<br/>file lỗi / thiếu cột"]
    C2 -- "Đạt" --> D["Skill 2: EDA<br/>Thống kê, Tương quan, Biểu đồ"]
    C2 -- "Dừng" --> H2["Con người kiểm tra<br/>phình dữ liệu / lệch dòng"]
    D --> E["Skill 3: KPI & Diagnostics<br/>10 KPI, Q3 vs Q4, Phân rã, Đơn hủy"]
    E --> C3{"Chốt kiểm tra 3<br/>Đối soát KPI độc lập & Phân rã"}
    C3 -- "Đạt" --> F["Skill 4: QA & Testing<br/>8+ Test, Replay 2x, Báo cáo"]
    C3 -- "Dừng" --> H3["Con người rà soát<br/>công thức KPI"]
    F --> G["Web App (Vercel)<br/>Dashboard tương tác & Tải kết quả"]
```

### Đầu vào (Inputs)
- Thư mục chỉ đọc `Du_lieu/De_04/`: `source_A.csv` (28.480 dòng), `source_B.csv` (20.000 dòng), `units.csv`, `items.csv`, `parties.csv`, `targets.csv`, `context.csv`, `events.csv`, `replay_batch.csv`, `DATA_DICTIONARY.md`, `schema_mapping.json`.
- Tệp CSV tùy chọn do người dùng tải lên qua giao diện Web (bao gồm lô nạp lại hoặc file kiểm thử thiếu cột).

### Công cụ xử lý (Tools)
- **Động cơ tính toán:** Python 3 + `pandas`, `numpy`, `matplotlib` (xử lý 100% 48.480+ dòng bằng mã nguồn, tuyệt đối không dùng LLM tính toán).
- **Điều phối Agent:** `agent_orchestrator.py` điều phối tuần tự 4 Skills và thực thi 3 Chốt kiểm tra (Human-in-the-Loop).
- **Triển khai trực tuyến:** Web App (HTML/JS/Tailwind/Chart.js) + Python Serverless API (`api/run.py`) sẵn sàng deploy lên Vercel, kèm `server.py` chạy cục bộ.

### Đầu ra (Outputs)
- `outputs/clean.csv`, `outputs/quarantine.csv`, `outputs/duplicates.csv`, `outputs/data_quality_report.md`
- `outputs/eda_summary.md`, `outputs/charts/*.png` (4+ biểu đồ)
- `outputs/kpi_tables.csv`, `outputs/kpi_report.md`, `outputs/q3_q4_decomposition.csv`
- `outputs/test_report.md`, `logs/agent_run.log`
- `reports/executive_report.md` (3 insight, 2 hành động, dàn ý slide, bảng phân công)

---

## 2. Ba (03) Chốt kiểm tra (Human-in-the-Loop Checkpoints)

| Chốt | Thời điểm | Điều kiện Agent ĐƯỢC TIẾP TỤC (GO) | Điều kiện Agent PHẢI DỪNG (STOP – Con người kiểm tra) |
|---|---|---|---|
| **Chốt 1: Schema & Đầu vào** | Sau khi đọc `source_A`, `source_B` và áp dụng `schema_mapping.json` | Có đủ 11 cột bắt buộc sau ánh xạ; định dạng file hợp lệ; tỷ lệ quarantine < 15%. | Thiếu bất kỳ cột bắt buộc nào (báo lỗi và giữ nguyên kết quả hợp lệ trước đó), hoặc tỷ lệ quarantine ≥ 15%. |
| **Chốt 2: Đối soát & Chống phình (Anti-fanout)** | Sau khi xuất `clean`, `quarantine`, `duplicates` và nối bảng danh mục + `events` | `raw_rows == clean + quarantine + duplicates`; số dòng và tổng doanh thu `COMPLETED` trước/sau khi nối bảng khớp tuyệt đối (sai lệch = 0). | Lệch đối soát số dòng hoặc phép nối làm tăng số đơn / tăng tổng doanh thu. |
| **Chốt 3: Xác thực KPI & Phân rã** | Sau khi tính 10 KPI và phân rã doanh thu Q3 vs Q4 | Tổng đóng góp theo từng chiều (vùng, kênh, nhóm SP) khớp với biến động doanh thu tổng (sai số làm tròn < 1 VNĐ); 3 KPI kiểm tra độc lập khớp 100%. | Lệch đối soát chiều phân rã hoặc kết quả kiểm tra độc lập khác pipeline chính. |

---

## 3. Danh mục 4 Skills của Agent

1. **`skills/skill_data_prep/SKILL.md`** (`scripts/skill_data_prep.py`): Chuẩn hóa, cách ly lỗi (`Q01–Q09`), khử trùng ưu tiên `source_A` trước `source_B`, giữ ngoại lai hợp lệ, tổng hợp `events.csv` về 1 dòng/`record_id`, nối bảng và đối soát chống phình.
2. **`skills/skill_eda/SKILL.md`** (`scripts/skill_eda.py`): Tính thống kê mô tả doanh thu `COMPLETED` (n, mean, median, std `ddof=1`, min, max, P25, P75), tương quan `delivery_days` vs `event_score_mean` (Spearman & Pearson), kiểm tra ngoại lai và vẽ 4 biểu đồ.
3. **`skills/skill_kpi_diagnostics/SKILL.md`** (`scripts/skill_kpi_diagnostics.py`): Tính 5 KPI chung + 5 KPI riêng (Mục 5), so sánh Q3 vs Q4 2025, phân rã doanh thu theo 3 chiều (vùng, kênh, nhóm SP), kiểm chứng 2 giả thuyết và phân tích đơn hủy (trước vs sau khi đặt).
4. **`skills/skill_qa_testing/SKILL.md`** (`scripts/skill_qa_testing.py`): Thực thi 8+ test tự động (chuẩn hóa, bản lặp, cách ly, ngoại lai, nối bảng, KPI, nạp lại `replay_batch.csv` 2 lần, thiếu cột bắt buộc), đối soát độc lập 3 KPI và đo thời gian 2 lần chạy.

---

## 4. Phân công công việc nhóm (Mẫu 4 thành viên – dễ điều chỉnh)

| Thành viên | Vai trò chính | Skill / Module phụ trách | Sản phẩm bàn giao |
|---|---|---|---|
| **TV 1 (Trưởng nhóm / Data Engineer)** | Kiến trúc Agent, Chốt kiểm tra & Chuẩn bị dữ liệu | `skill_data_prep` + `agent_orchestrator.py` | `clean.csv`, `quarantine.csv`, `duplicates.csv`, `data_quality_report.md`, sơ đồ kiến trúc |
| **TV 2 (Data Analyst – EDA)** | Khám phá dữ liệu, ngoại lai & giả thuyết | `skill_eda` | `eda_summary.md`, 4+ biểu đồ trực quan, phân tích tương quan & 2 giả thuyết |
| **TV 3 (BI & Diagnostics Analyst)** | Tính 10 KPI, phân rã Q3 vs Q4 & báo cáo quản trị | `skill_kpi_diagnostics` + `executive_report.md` | `kpi_tables.csv`, `kpi_report.md`, 3 insight, 2 hành động, dàn ý slide |
| **TV 4 (QA & Full-stack Deployment)** | Kiểm thử 8+ test, đối soát độc lập & Deploy Vercel | `skill_qa_testing` + Web App (`public/`, `api/`) | `test_report.md`, URL Vercel hoạt động trực tuyến, `README.md`, nhật ký chạy |

**Cách tích hợp:** Mỗi thành viên phát triển Skill độc lập theo chuẩn Input/Output JSON + CSV trong `outputs/`. `agent_orchestrator.py` gọi tuần tự 4 Skills và kiểm tra 3 Chốt kiểm tra; Web App gọi trực tiếp orchestrator qua API `/api/run` để người dùng tương tác trực tuyến.
