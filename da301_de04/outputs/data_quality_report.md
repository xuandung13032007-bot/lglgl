# BÁO CÁO CHẤT LƯỢNG DỮ LIỆU (TASK 2) – CHỢ VIỆT SỐ

## 1. Đối soát số lượng bản ghi (Row Reconciliation)
| Hạng mục | Số dòng | Tỷ lệ (%) |
|---|---:|---:|
| Tổng dữ liệu thô đầu vào | **48,480** | 100.00% |
| Dữ liệu sạch (`clean.csv`) | **47,400** | 97.77% |
| Dữ liệu cách ly (`quarantine.csv`) | **600** | 1.24% |
| Bản ghi trùng lặp (`duplicates.csv`) | **480** | 0.99% |
| **Kiểm tra đối soát (`raw == clean + quarantine + duplicates`)** | **ĐẠT (PASS)** | — |

## 2. Chi tiết lý do cách ly (`quarantine.csv`)
| Mã quy tắc & Lý do | Số dòng |
|---|---:|
| `Q08:INVALID_DISCOUNT_RATE` | 100 |
| `Q02:INVALID_OR_MISSING_DATE` | 100 |
| `Q04:INVALID_QUANTITY` | 100 |
| `Q03:INVALID_UNIT_PRICE` | 100 |
| `Q01:MISSING_RECORD_ID` | 100 |
| `Q05:INVALID_UNIT_ID_FK` | 100 |

## 3. Kiểm tra chống phình dữ liệu khi nối bảng (Anti-fanout)
- Nhật ký `events.csv` thô: **25,742** dòng → Tổng hợp về 1 dòng/`record_id`: **15,495** dòng.
- Số dòng `clean` trước khi nối: **47,400** | Sau khi nối: **47,400**.
- Tổng doanh thu `COMPLETED` trước khi nối: **108,174,930,000 VNĐ** | Sau khi nối: **108,174,930,000 VNĐ**.
- Kết luận chống phình: **ĐẠT (PASS)**.
- Số bản ghi ngoại lai hợp lệ được giữ lại (`is_outlier = True`): **4,292** dòng.
- Thời gian thực thi: **1.4087 giây**.
