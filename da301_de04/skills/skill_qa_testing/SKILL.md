# Skill: `skill_qa_testing` (Kiểm thử tự động & Đối soát độc lập)

- **Mục tiêu:** Chạy tối thiểu 8 test case (chuẩn hóa, bản lặp, cách ly, ngoại lai hợp lệ, nối bảng, KPI, nạp lại `replay_batch.csv` 2 lần, thiếu cột bắt buộc), đối soát độc lập tối thiểu 3 KPI bằng mã tách biệt và đo thời gian 2 lần chạy.
- **Input:** `Du_lieu/De_04/`, `outputs/`.
- **Output:** `outputs/test_report.md`, `outputs/test_results.json`.
- **Cách gọi:** `python scripts/skill_qa_testing.py --data-dir Du_lieu/De_04 --out-dir outputs`
- **Điều kiện kiểm tra:**
  1. 8/8 test case PASS.
  2. 3/3 KPI đối soát độc lập sai lệch = 0.
  3. Lô `replay_batch.csv` nạp 2 lần trên bản sao trạng thái cho kết quả giống hệt nhau (không tăng trùng khóa).
  4. File thiếu cột bắt buộc báo lỗi rõ ràng và không làm hỏng `outputs/clean.csv` hợp lệ trước đó.
