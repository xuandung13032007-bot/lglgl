# BÁO CÁO KPI VÀ PHÂN TÍCH CHẨN ĐOÁN (TASK 4) – CHỢ VIỆT SỐ

## 1. Bảng tổng hợp 10 KPI (5 KPI chung + 5 KPI riêng Mục 5)

| KPI | Cả năm 2025 | Q3 2025 | Q4 2025 | Chênh lệch Q4 vs Q3 | Đơn vị |
|---|---:|---:|---:|---:|---|
| 1. Doanh thu thuần (Net Revenue) | 108,174,930,000 | 31,899,503,500 | 29,239,563,500 | -2,659,940,000 | VNĐ |
| 2. Lợi nhuận gộp (Gross Profit) | 19,621,110,000 | 6,022,683,500 | 4,628,047,500 | -1,394,636,000 | VNĐ |
| 3. Biên lợi nhuận gộp (Gross Margin) | 18.14% | 18.88% | 15.83% | -3.05 đpt | % |
| 4. Giá trị đơn hoàn tất TB (AOV) | 2,633,916 | 2,674,786 | 2,568,705 | -106,082 | VNĐ/đơn |
| 5. Tỷ lệ hoàn thành chỉ tiêu | 97.39% | 100.38% | 89.37% | -11.01 đpt | % |
| 6. Tỷ lệ hủy đơn (Cancel Rate) | 13.35% | 10.31% | 20.78% | +10.47 đpt | % |
| 7. Tỷ lệ hoàn tất đơn (Completion Rate) | 86.65% | 89.69% | 79.22% | -10.47 đpt | % |
| 8. Doanh thu mất do hủy (Cancelled GMV) | 17,185,042,000 | 3,761,075,000 | 7,970,585,000 | +4,209,510,000 | VNĐ |
| 9. Số lần liên hệ CSKH TB / đơn | 0.543 | 0.418 | 0.848 | +0.430 | Lần/đơn |
| 10. Điểm hài lòng hỗ trợ TB | 3.011 | 3.497 | 2.349 | -1.148 | Điểm (1–5) |

*(Quy ước xử lý mẫu số = 0: Mọi phép chia có mẫu số bằng 0 trả về `NULL/NaN` và gắn cờ `ZERO_DENOMINATOR`, không ép về 0 để tránh sai lệch trung bình.)*

## 2. Phân rã biến động doanh thu Q4 vs Q3 năm 2025 (Đối soát tổng = -2,659,940,000 VNĐ)

### Theo Vùng vận hành (`region`) – Đối soát: ĐẠT
| value | q3_revenue_vnd | q4_revenue_vnd | delta_revenue_vnd | contribution_pct_of_delta | q3_cancel_rate_pct | q4_cancel_rate_pct | delta_cancel_pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Miền Trung | 6,408,735,500.00 | 4,927,573,500.00 | -1,481,162,000.00 | 55.68 | 9.16 | 26.61 | 17.45 |
| Miền Nam | 12,256,660,500.00 | 10,907,574,000.00 | -1,349,086,500.00 | 50.72 | 10.12 | 25.40 | 15.28 |
| Miền Tây | 5,180,042,000.00 | 5,009,378,000.00 | -170,664,000.00 | 6.42 | 10.40 | 14.61 | 4.21 |
| Miền Bắc | 8,054,065,500.00 | 8,395,038,000.00 | 340,972,500.00 | -12.82 | 11.36 | 13.29 | 1.93 |

### Theo Kênh đặt hàng (`channel`) – Đối soát: ĐẠT
| value | q3_revenue_vnd | q4_revenue_vnd | delta_revenue_vnd | contribution_pct_of_delta | q3_cancel_rate_pct | q4_cancel_rate_pct | delta_cancel_pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Web | 10,744,299,000.00 | 7,599,188,500.00 | -3,145,110,500.00 | 118.24 | 8.12 | 18.29 | 10.17 |
| Social | 4,875,815,500.00 | 3,446,881,000.00 | -1,428,934,500.00 | 53.72 | 8.30 | 17.98 | 9.68 |
| App | 16,279,389,000.00 | 18,193,494,000.00 | 1,914,105,000.00 | -71.96 | 12.28 | 22.18 | 9.89 |

### Theo Nhóm sản phẩm (`category`) – Đối soát: ĐẠT
| value | q3_revenue_vnd | q4_revenue_vnd | delta_revenue_vnd | contribution_pct_of_delta | q3_cancel_rate_pct | q4_cancel_rate_pct | delta_cancel_pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Điện tử | 18,306,589,500.00 | 16,897,529,500.00 | -1,409,060,000.00 | 52.97 | 10.86 | 24.01 | 13.16 |
| Gia dụng | 7,284,885,500.00 | 6,445,284,500.00 | -839,601,000.00 | 31.56 | 9.64 | 21.36 | 11.73 |
| Mỹ phẩm | 3,169,776,500.00 | 2,862,872,000.00 | -306,904,500.00 | 11.54 | 9.81 | 19.31 | 9.50 |
| Thời trang | 2,320,266,500.00 | 2,249,421,000.00 | -70,845,500.00 | 2.66 | 12.50 | 21.09 | 8.58 |
| Bách hóa | 817,985,500.00 | 784,456,500.00 | -33,529,000.00 | 1.26 | 8.80 | 18.10 | 9.30 |

## 3. Phân tích tỷ lệ hủy: Thông tin TRƯỚC khi đặt vs. Sự kiện SAU khi đặt

### 3.1. Theo nhóm số ngày giao dự kiến (`delivery_days`) — **Thông tin có TRƯỚC khi đặt**
| delivery_bucket | total_orders | cancelled_orders | cancel_rate_pct | avg_support_contacts |
| --- | --- | --- | --- | --- |
| 1-3 ngày (Nhanh) | 24527 | 2274 | 9.27 | 0.40 |
| 4-5 ngày (Trung bình) | 16108 | 2213 | 13.74 | 0.54 |
| 6-8 ngày (Chậm) | 6231 | 1665 | 26.72 | 1.08 |
| 9+ ngày (Rất chậm) | 534 | 178 | 33.33 | 1.17 |

### 3.2. Theo nhóm số lần liên hệ CSKH (`support_count`) — **Sự kiện phát sinh SAU khi đặt**
| support_bucket | total_orders | cancelled_orders | cancel_rate_pct | avg_event_score |
| --- | --- | --- | --- | --- |
| 0 lần (Không liên hệ) | 31905 | 2038 | 6.39 | nan |
| 1 lần | 8433 | 893 | 10.59 | 3.25 |
| 2 lần | 4520 | 1491 | 32.99 | 2.87 |
| 3+ lần | 2542 | 1908 | 75.06 | 2.49 |

> **Phân biệt nghiệp vụ:** `delivery_days`, `channel`, `discount_rate` là **thông tin có trước khi khách bấm đặt hàng** — có thể dùng để can thiệp phòng ngừa (hiển thị cam kết giao hàng chính xác, điều phối kho, tối ưu ưu đãi). Ngược lại, `support_count` và `event_score_mean` là **sự kiện phát sinh sau khi đặt** — phản ánh hệ quả khi đơn gặp sự cố (chậm giao, khách gọi hỏi rồi hủy), nên không dùng làm biến dự báo trước khi đặt mà dùng để cảnh báo sớm và tối ưu quy trình CSKH.

## 4. Kiểm chứng Giả thuyết H2 (Mức giảm giá Q3 vs Q4)
| quarter | discount_bucket | total_orders | cancel_rate_pct | gross_margin_pct |
| --- | --- | --- | --- | --- |
| Q3 | 0-5% (Thấp) | 7887 | 10.11 | 22.24 |
| Q3 | 5-15% (Trung bình) | 4625 | 10.16 | 14.32 |
| Q3 | >15% (Cao) | 785 | 13.25 | 5.37 |
| Q4 | 0-5% (Thấp) | 5270 | 19.62 | 21.92 |
| Q4 | 5-15% (Trung bình) | 6421 | 20.43 | 14.16 |
| Q4 | >15% (Cao) | 2678 | 23.90 | 3.56 |
