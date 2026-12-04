# Tổng hợp Form Đề Xuất Sửa Guideline (Change Request - CR)

* **Phụ trách gửi Google Form lớp:** Nguyễn Thanh Thản & Phan Thanh Hào
* **Ảnh bằng chứng đính kèm:** Đã làm mờ toàn bộ biển số xe & mặt người bằng YOLOv8n (`evidence/blurred_*.jpg`, đạt `QCD-26`).

---

## Form 1 · `CR-TeamA-01` (Nguyên nhân chính làm `lane` F1 v0 = 0.000)

| Trường | Nội dung (Copy lên Google Form của lớp) |
|---|---|
| `cr_id` | `CR-TeamA-01` |
| `team` / `proposer` | `teamA` / Phan Thanh Hào |
| `evidence` | `c01 f01–f20`, `c02 f01–f20` · Ảnh: `evidence/blurred_c02_f10.jpg` (đã làm mờ biển số/mặt người) |
| `current_rule` | Guideline v0 yêu cầu gán `lane` bằng polyline nhưng chưa nói rõ nối vạch đứt đoạn thành 1 track liên tục hay vẽ tách từng gạch ngắn. |
| `problem` | Ở `c02`, `ann1` vẽ tách thành 27 track ngắn còn `ann2` gộp thành 2 track dài → F1 lớp `lane` = **0.000** trên cả `c01` và `c02`, kéo F1 tổng xuống 0.479. |
| `proposed_rule` | Với vạch làn đứt đoạn (`dashed`) hoặc bị xe máy che cục bộ: vẽ **1 polyline liên tục duy nhất** đi qua các đoạn vạch cùng tuyến và giữ 1 Track ID suốt clip; không tách vụn từng gạch sơn thành nhiều track. |
| `impact` | Ảnh hưởng lớp `lane` trên `c01` (5 track), `c02` (27 → 2 track), `c04`, `c08`, `c09`. |
| `status` / `coach_note` | `[Điền sau khi Coach bấm duyệt trên Sheet lớp]` |

---

## Form 2 · `CR-TeamA-02` (Xử lý `crosswalk` giả do vệt nắng & che khuất)

| Trường | Nội dung |
|---|---|
| `cr_id` | `CR-TeamA-02` |
| `team` / `proposer` | `teamA` / Nguyễn Thanh Thản |
| `evidence` | `c01 f05`, `c02 f09–f10` · Ảnh: `evidence/blurred_c01_f05.jpg`, `evidence/blurred_c02_f10.jpg` |
| `current_rule` | Guideline v0 chỉ liệt kê lớp `crosswalk` (polygon), chưa có tiêu chí phân biệt vạch qua đường thật với vệt nắng phản chiếu và cách đóng track khi xe máy che. |
| `problem` | Trên `c02`, pre-label bắt nhầm vệt nắng thành `crosswalk` (2 frame) khiến 1 người xóa, 1 người giữ (`F1 = 0.000`). Trên `c01`, khác thời điểm mở/đóng track (`F1 = 0.778`). |
| `proposed_rule` | Chỉ gán `crosswalk` khi thấy rõ ít nhất **3 dải sơn trắng song song** thuộc vạch đi bộ (xóa toàn bộ polygon do vệt nắng/bóng cây). Khi bị xe che một phần vẫn giữ nguyên track và bật `occluded = true`. |
| `impact` | Ảnh hưởng lớp `crosswalk` trên `c01` (1 track) và `c02` (xóa 1 track nhiễu). |
| `status` / `coach_note` | `[Điền sau khi Coach bấm duyệt trên Sheet lớp]` |

---

## Form 3 · `CR-TeamA-03` (Xóa track 1-frame `QCV-24` & chuẩn hóa biển xa)

| Trường | Nội dung |
|---|---|
| `cr_id` | `CR-TeamA-03` |
| `team` / `proposer` | `teamA` / Nguyễn Đại |
| `evidence` | `c01 f03` (Track 24/27), `c09 f04 & f17` · Ảnh: `evidence/blurred_c01_f05.jpg`, `evidence/blurred_c09_f10.jpg` |
| `current_rule` | Guideline v0 quy định mở track khi BBox ≥ 12×12 px nhưng chưa quy định xử lý các track pre-label chỉ lóe lên đúng 1 frame đơn lẻ. |
| `problem` | `check_tracks.py` phát hiện **16 track 1-frame** (`QCV-24`) rải rác trên các clip (`c01`, `c08`, `c09`, `c10`), làm sai vòng đời track và giảm F1 lớp `traffic_sign` (`c02` F1 = 0.667). |
| `proposed_rule` | Mọi track hợp lệ phải xuất hiện liên tục **≥ 2 frame** (≥ 0.4 giây) trừ trường hợp vật thật vừa xuất hiện ở frame cuối (`f20`). Mọi track pre-label chỉ lóe lên đúng 1 frame giữa clip bắt buộc phải xóa hoặc nối vào track liên tiếp. |
| `impact` | Ảnh hưởng 16 track `traffic_sign`/`traffic_light` 1-frame trên toàn bộ 10 clip. |
| `status` / `coach_note` | `[Điền sau khi Coach bấm duyệt trên Sheet lớp]` |
