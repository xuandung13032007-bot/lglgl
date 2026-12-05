# DA301 – ĐỀ 04: DATA ANALYTICS AGENT (CHỢ VIỆT SỐ)

## 1. Giới thiệu
Hệ thống **Data Analytics Agent** xử lý toàn bộ **48.480 dòng giao dịch thô** của sàn TMĐT Chợ Việt Số (`Du_lieu/De_04/`), gồm 4 Skills độc lập, 3 Chốt kiểm tra (Human-in-the-Loop), 8+ bài kiểm thử tự động và giao diện Web tương tác sẵn sàng triển khai lên **Vercel**.

## 2. Cấu trúc thư mục
- `Du_lieu/De_04/`: Dữ liệu gốc (chỉ đọc, giữ nguyên vẹn).
- `skills/`: Đặc tả 4 Skills (`skill_data_prep`, `skill_eda`, `skill_kpi_diagnostics`, `skill_qa_testing`).
- `scripts/`: Mã nguồn Python thực thi từng Skill.
- `agent_orchestrator.py`: Bộ điều phối Agent & ghi nhật ký (`logs/agent_run.log`).
- `outputs/`: Toàn bộ bảng sạch (`clean.csv`), cách ly (`quarantine.csv`), bản lặp (`duplicates.csv`), báo cáo chất lượng, EDA, 4 biểu đồ (`outputs/charts/`), KPI và hồ sơ kiểm thử.
- `reports/executive_report.md`: Báo cáo quản trị (3 insight, 2 hành động, dàn ý slide).
- `public/index.html` + `api/run.py` + `vercel.json` + `server.py`: Ứng dụng Web triển khai Vercel & chạy local.

## 3. Hướng dẫn chạy cục bộ (Local)
```bash
pip install -r requirements.txt
# Chạy toàn bộ Agent CLI (xuất đầy đủ outputs/ và logs/)
python agent_orchestrator.py

# Khởi chạy Web App cục bộ tại http://localhost:8000
python server.py
```

## 4. Hướng dẫn triển khai lên Vercel
1. Đẩy thư mục dự án `da301_de04` lên GitHub repository.
2. Truy cập [vercel.com](https://vercel.com) → **Add New Project** → Chọn repository vừa tạo.
3. Giữ nguyên cấu hình mặc định (Vercel tự động nhận diện `vercel.json`, `public/index.html` và Python Serverless Function `api/run.py` cùng `requirements.txt`).
4. Nhấn **Deploy** để nhận URL trực tuyến. Qua URL này, giảng viên có thể chọn bộ dữ liệu `De_04`, thử nạp `replay_batch.csv`, tải lên file CSV thiếu cột để kiểm tra Chốt 1, và tải toàn bộ kết quả.
