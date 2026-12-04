# Slide 3 · Đồng thuận (IAA) v0 → Chuẩn hóa `team-gold` (v1)

* **Người trình bày:** Nguyễn Đại (50 giây)

## So sánh số liệu thật trên 2 Overlap clip (`c01`, `c02` · 40 frame)

| Chỉ số | Round 1 v0 (`ann1` vs `ann2`) | Sau chuẩn hóa v1 (vs `team-gold`) | Thay đổi | Ngưỡng đạt |
|---|---:|---:|---:|---|
| **F1 `c01`** | 0.674 | **0.990** | **+0.316** | ≥ 0.85 |
| **F1 `c02`** | 0.283 | **0.966** | **+0.683** | ≥ 0.85 |
| **F1 trung bình** | **0.479** | **0.978** | **+0.499** | ≥ 0.85 (13/13đ) |
| **Cohen's kappa** | **0.646** | **1.000** | **+0.354** | ≥ 0.80 |
| **ID switch / Flicker** | **0 / 0** | **0 / 0** | 0 | 0 |

## Nhận xét bằng số liệu
* Ở v0, `drivable` đạt **1.000** nhưng `lane` chỉ **0.000** do khác cách nối vạch đứt (`c02`: 27 track ngắn vs 2 track dài) → chứng minh **không có đồng thuận ảo**.
* Sau khi áp 3 quy tắc `CR-TeamA-01..03` và chốt `team-gold`, F1 tăng từ **0.479 → 0.978**, kappa từ **0.646 → 1.000**.
