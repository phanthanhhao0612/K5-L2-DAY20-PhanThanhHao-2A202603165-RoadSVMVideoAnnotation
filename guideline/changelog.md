# Nhật ký thay đổi Guideline (Changelog)

* **Phụ trách:** Nguyễn Đại (Guideline Owner R2)

| Phiên bản | Ngày | Mã CR | Lớp / Mục ảnh hưởng | Nội dung thay đổi |
|---|---|---|---|---|
| v0 | 2026-12-04 | — | Toàn bộ | Khởi tạo Guideline v0 (5 lớp chính Road v2.0, 5 quy tắc video, vùng không gán). |
| v1 | 2026-12-04 | `CR-TeamA-01` | `lane` | Quy định nối vạch đứt đoạn thành 1 polyline liên tục, không tách vụn nhiều track ngắn (khắc phục F1 lane v0 = 0.000). |
| v1 | 2026-12-04 | `CR-TeamA-02` | `crosswalk` | Chỉ gán khi thấy ≥ 3 dải sơn trắng song song; bắt buộc xóa polygon bắt nhầm vệt nắng (`c02`). |
| v1 | 2026-12-04 | `CR-TeamA-03` | `traffic_sign`, `traffic_light` | Xóa mọi track pre-label chỉ xuất hiện đúng 1 frame đơn lẻ (`QCV-24`, phát hiện 16 ca). |
| v1 | 2026-12-04 | *(Loại D)* | Vùng không gán | Bổ sung ghi chú chói đèn ban đêm (`c09`) vào `data/sources.csv`. |
