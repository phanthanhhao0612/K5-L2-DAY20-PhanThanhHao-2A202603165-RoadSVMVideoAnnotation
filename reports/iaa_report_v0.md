# Báo cáo Đồng thuận (IAA) — Round 1 (Guideline v0)

* **Phụ trách tổng hợp:** Nguyễn Thanh Thản · **Chạy script:** Phan Thanh Hào (`scripts/iaa_video.py`)
* **2 Overlap clip (gán độc lập, không trao đổi):**
  * `c01` (20 frame) — Giao lộ Hà Nội ban ngày, xe máy đông (`teamA_c01_ann1_hao.xml` vs `teamA_c01_ann2_dai.xml`)
  * `c02` (20 frame) — Đường Sài Gòn đông xe máy, vạch mờ (`teamA_c02_ann1_hao.xml` vs `teamA_c02_ann2_dai.xml`)

---

## 1. Bảng chỉ số đồng thuận v0 (số liệu chạy thật từ `scripts/iaa_video.py`)

| Lớp / Chỉ số | `c01` (v0) | `c02` (v0) | Trung bình v0 | Ngưỡng đạt | Nhận xét thực tế |
|---|---:|---:|---:|---|---|
| **F1 tổng (IoU ≥ 0.5)** | **0.674** | **0.283** | **0.479** | ≥ 0.85 | Thấp chủ yếu do bất đồng cách vẽ `lane` (loại B) |
| F1 — `drivable` | **1.000** | **1.000** | **1.000** | Gần 1 | Hai người thống nhất cao trên vùng mặt đường |
| F1 — `traffic_sign` | **1.000** | **0.667** | **0.834** | Gần 1 | Khác nhau 5 box biển xa/nhỏ ở `c02` |
| F1 — `crosswalk` | **0.778** | **0.000** | **0.389** | Gần 1 | `c02` có crosswalk bắt nhầm vệt nắng (Hào xóa, Đại giữ 2 frame) |
| F1 — `lane` | **0.000** | **0.000** | **0.000** | Gần 1 | Hào vẽ tách từng đoạn đứt (27 track ở `c02`), Đại chỉ giữ 2 track chính |
| **Độ lệch đường vạch (px)** | **0.00 px** | **0.00 px** | **0.00 px** | ≤ 5 px | *(Chưa có cặp polyline `lane` khớp ngưỡng 15 px ở v0)* |
| **Cohen's kappa (thuộc tính)** | **0.656** | **0.636** | **0.646** | ≥ 0.80 tốt; < 0.60 sửa | Ở mức trung bình khá, cần làm rõ quy tắc `line_type`/`sign_group` |
| **ID switch (số lần)** | **0** | **0** | **0** | Càng thấp càng tốt | Không có đổi ID trên các track khớp |
| **Flicker (ann1 / ann2)** | **0 / 0** | **0 / 0** | **0** | 0 | Thuộc tính ổn định, không nhảy qua lại |

---

## 2. Ba chỗ đồng thuận thấp nhất đưa sang xử lý ở Task 5

1. **`lane` (F1 = 0.000 ở cả `c01` và `c02`):** Bất đồng loại (B) — Guideline v0 chưa quy định rõ vẽ nối 1 polyline dài hay tách từng đoạn vạch đứt, và chưa có ngưỡng độ dài/độ rõ tối thiểu → Gửi **CR-TeamA-01**.
2. **`crosswalk` ở `c02` (F1 = 0.000) & `c01` (F1 = 0.778):** Bất đồng loại (A/B) — `c02` có vệt nắng bị pre-label nhầm thành `crosswalk` (Hào xóa, Đại còn giữ 2 frame); ở `c01` khác số frame đóng/mở track khi xe che → Gửi **CR-TeamA-02**.
3. **`traffic_sign` nhỏ/mờ & track 1-frame `QCV-24` (`c02` F1 = 0.667, kappa = 0.636):** Bất đồng loại (B/C) — chưa thống nhất ngưỡng kích thước tối thiểu và quy tắc xóa các track chỉ xuất hiện 1 frame đơn lẻ từ pre-label → Gửi **CR-TeamA-03**.
