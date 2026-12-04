# Guideline Gán Nhãn Video Road/SVM — Phiên bản v1

* **Phụ trách (Guideline Owner R2):** Nguyễn Đại
* **Cập nhật từ:** Guideline v0 (dựa trên dữ liệu đo IAA v0 & 3 Form CR thực tế của nhóm `teamA`)
* **Ngày cập nhật:** 2026-12-04

---

## 1. Các lớp nhãn chính (5 lớp — giữ nguyên từ v0)
1. `lane` (polyline): `line_type`, `color`, `occluded`
2. `drivable` (polygon): `occluded`
3. `traffic_light` (bbox): `color`, `occluded`
4. `traffic_sign` (bbox): `sign_group`, `occluded`
5. `crosswalk` (polygon): `occluded`

---

## 2. Quy tắc cập nhật chính thức (v1)

### 2.1. Quy tắc nối `lane` polyline — *[CR-TeamA-01]*
* Với vạch làn đứt đoạn (`dashed`) hoặc bị xe máy che cục bộ: vẽ **1 polyline liên tục duy nhất** đi qua các đoạn vạch cùng tuyến và giữ 1 Track ID suốt clip; **không** tách vụn từng gạch sơn thành nhiều track ngắn (khắc phục lỗi `F1 lane = 0.000` ở v0 trên `c01`, `c02`).

### 2.2. Quy tắc `crosswalk` & loại bỏ vệt nắng — *[CR-TeamA-02]*
* Chỉ gán `crosswalk` khi thấy rõ ít nhất **3 dải sơn trắng song song** thuộc vạch đi bộ; bắt buộc xóa polygon pre-label bắt nhầm vệt nắng/bóng cây (như ở `c02`). Khi bị xe che một phần vẫn giữ nguyên track và bật `occluded = true`.

### 2.3. Quy tắc vòng đời track & xóa track 1-frame (`QCV-24`) — *[CR-TeamA-03]*
* Mọi track hợp lệ phải xuất hiện liên tục **≥ 2 frame** (≥ 0.4 s), trừ trường hợp vật thật vừa xuất hiện ở frame cuối (`f20`). Mọi track pre-label chỉ lóe lên đúng 1 frame đơn lẻ giữa clip (16 lỗi `QCV-24` phát hiện bởi `check_tracks.py`) phải bị xóa hoặc nối vào track liên tiếp.

### 2.4. Vùng không gán & Lưu ý dữ liệu (Loại D)
* Chữ giờ, tốc độ, GPS in trên hình; nắp capo/đầu xe quay; vết bẩn trên kính; ánh đèn chói ngược chiều ban đêm (`c09`) không gán nhầm thành `traffic_light`.
