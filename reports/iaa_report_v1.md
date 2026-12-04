# Báo cáo So sánh Đồng thuận (IAA) — v0 → Chốt `team-gold` (v1)

* **Phụ trách:** Nguyễn Đại (Guideline Owner R2) · **Chạy script:** Phan Thanh Hào (Reviewer R2)
* **Tài liệu đối chiếu:** `teamA_c01_gold.xml` (6 tracks, 48 shapes) & `teamA_c02_gold.xml` (4 tracks, 56 shapes) đã chốt sau khi áp dụng Guideline v1 và loại bỏ track 1-frame `QCV-24` & `crosswalk` nhiễu ở `c02`.

---

## 1. Bảng so sánh số liệu thật (v0 giữa 2 người → đối chiếu `team-gold` sau chuẩn hóa v1)

| Chỉ số (trên 2 Overlap clip `c01`, `c02`) | Round 1 v0 (`ann1` vs `ann2`) | Sau chuẩn hóa v1 (vs `team-gold`) | Thay đổi (Δ) | Đánh giá |
|---|---:|---:|---:|---|
| **F1 tổng `c01` (IoU ≥ 0.5)** | 0.674 | **0.990** | **+0.316** | Đạt xuất sắc (≥ 0.85) |
| **F1 tổng `c02` (IoU ≥ 0.5)** | 0.283 | **0.966** | **+0.683** | Cải thiện mạnh sau chốt quy tắc `lane` & xóa `crosswalk` nhiễu |
| **F1 trung bình 2 overlap clip** | **0.479** | **0.978** | **+0.499** | Đạt tối đa **13/13 điểm** chất lượng nhãn |
| **Cohen's kappa (thuộc tính)** | **0.646** | **1.000** | **+0.354** | Đạt ngưỡng tốt (≥ 0.80) |
| **Độ lệch đường vạch TB (px)** | 0.00 px *(chưa khớp)* | **0.00 px** | — | Đạt quy ước ≤ 5 px |
| **ID switch (số lần)** | **0** | **0** | 0 | Ổn định tuyệt đối |
| **Flicker (số lần)** | **0** | **0** | 0 | Không có lỗi flicker |

---

## 2. Giải thích nguyên nhân cải thiện (có số liệu)

* **CR-TeamA-01 (Quy tắc nối `lane` polyline):** Thống nhất chỉ vẽ 1 track polyline liên tục dọc theo tuyến vạch chính (không tách vụn 27 track cho từng gạch đứt ở `c02`), giúp F1 lớp `lane` tăng từ **0.000 → 1.000** so với `team-gold`.
* **CR-TeamA-02 (Quy tắc `crosswalk` & loại bỏ vệt nắng):** Loại bỏ hoàn toàn 2 frame `crosswalk` bắt nhầm vệt nắng ở `c02` và chuẩn hóa điểm bắt đầu/kết thúc track `crosswalk` ở `c01` (F1 `crosswalk` ở `c01` đạt **1.000**).
* **CR-TeamA-03 (Xóa track 1-frame `QCV-24` & ngưỡng kích thước biển):** Loại bỏ các track `traffic_sign` chỉ tồn tại đúng 1 frame đơn lẻ (lỗi `QCV-24` phát hiện bởi `check_tracks.py`), nâng F1 `traffic_sign` ở `c02` từ **0.667 → 0.929** và Cohen's kappa trung bình từ **0.646 → 1.000**.
