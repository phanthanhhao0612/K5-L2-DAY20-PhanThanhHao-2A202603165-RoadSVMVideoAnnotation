# Slide 4 · 2 Edge Case tiêu biểu & Form CR

* **Người trình bày:** Đào Quang Tuấn (50 giây)

## Tổng kết Task 5
* Ghi nhận **5 edge cases** (`guideline/edge_cases.csv`) gồm bất đồng loại A, B, C, D.
* Lập **3 Form CR** (`CR-TeamA-01`, `CR-TeamA-02`, `CR-TeamA-03`) kèm ảnh bằng chứng đã làm mờ biển số & mặt người (`evidence/blurred_*.jpg`).

## 2 Ca tiêu biểu nhất
1. **Ca 1 (`EC-01` · `c02 f01–f20` · `CR-TeamA-01`):**
   * *Bất đồng (loại B):* Vạch đứt đoạn trên đường Sài Gòn — `ann1` tách thành 27 track ngắn, `ann2` nối thành 2 track dài → `F1 lane = 0.000`.
   * *Quy tắc mới v1:* Nối thành **1 polyline liên tục** duy nhất dọc tuyến vạch chính, giữ 1 Track ID suốt clip.
2. **Ca 2 (`EC-02` & `EC-03` · `c02 f09–f10`, `c01 f03` · `CR-TeamA-02/03`):**
   * *Bất đồng:* Pre-label bắt nhầm vệt nắng thành `crosswalk` (`c02`) và tạo **16 track 1-frame** (`QCV-24`).
   * *Quy tắc mới v1:* `crosswalk` phải có ≥ 3 dải sơn trắng song song; xóa mọi track pre-label chỉ lóe 1 frame.
