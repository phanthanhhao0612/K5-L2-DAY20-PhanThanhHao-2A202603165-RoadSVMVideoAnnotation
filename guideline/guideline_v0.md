# Guideline Gán Nhãn Video Road/SVM — Phiên bản v0

* **Phụ trách (Guideline Owner R1):** Nguyễn Thanh Thản
* **Ngày lập:** 2026-12-04
* **Phạm vi dữ liệu:** 10 clip giao thông Việt Nam × 20 frame (5 fps, 1280 px)
* **Tham chiếu gốc:** Guideline Road v2.0 & QCVN 41

---

## 1. Các lớp nhãn chính được chọn (5 lớp) & Lý do

*(Đã đối chiếu `frames/contact_sheet.jpg` của 10 clip thật: 3 giao lộ có đèn, 3 hẻm/vạch mờ, 2 vạch rõ, 2 nhiều biển.)*

| STT | Lớp nhãn (`label`) | Hình học | Thuộc tính bắt buộc | Lý do chọn cho bộ dữ liệu nhóm |
|---|---|---|---|---|
| 1 | `lane` | Polyline | `line_type` (solid/dashed/double), `color` (white/yellow), `occluded` (true/false) | Xuất hiện ở đa số tuyến đường chính (`vach_ro`, `giao_lo_co_den`), quan trọng cho bám làn. |
| 2 | `drivable` | Polygon | `occluded` (true/false) | Phù hợp đặc thù hẻm/đường vạch mờ tại Việt Nam (`hem_vach_mo`) nơi không có `lane` rõ. |
| 3 | `traffic_light` | BBox | `color` (red/yellow/green/unknown), `occluded` (true/false) | Có ít nhất 2 clip giao lộ có đèn; dễ lộ lỗi `flicker` khi gán chuỗi frame. |
| 4 | `traffic_sign` | BBox | `sign_group` (cam/nguy_hiem/hieu_lenh/chi_dan/phu), `occluded` (true/false) | Có ít nhất 2 clip nhiều biển báo Việt Nam; kiểm tra khả năng nhận diện ngoài COCO. |
| 5 | `crosswalk` | Polygon | `occluded` (true/false) | Xuất hiện thường xuyên tại giao lộ và đoạn đường đô thị, hay bị xe máy che khuất. |

* **Không gán:** Xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Nếu các vật này che khuất phần tử đường → chỉ bật thuộc tính `occluded = true` cho phần tử đường tương ứng.

---

## 2. Năm quy tắc cốt lõi cho gán nhãn Video

1. **Giữ ID nhất quán suốt clip (Track ID):**
   * Mỗi thực thể đường (1 vạch làn, 1 cụm đèn, 1 biển báo) giữ **duy nhất 1 Track ID** từ lúc xuất hiện đến lúc ra khỏi khung hình. Không gộp hai vật tách biệt vào cùng 1 ID.
2. **Xử lý bị xe máy / phương tiện che khuất (`occluded`):**
   * Bị che một phần (vẫn thấy ≥ 20% vật): giữ nguyên track, bật `occluded = true`.
   * Bị che hoàn toàn rồi xuất hiện lại trong vòng **≤ 5 frame (≤ 1 giây)** và chắc chắn là cùng 1 vật: nối tiếp **giữ nguyên ID cũ** (đánh dấu `outside` ở các frame bị che hoàn toàn). Nếu không chắc chắn → mở track mới và ghi vào `edge_cases.csv`.
3. **Vòng đời track (Mở & Kết thúc):**
   * Mở track ngay tại frame đầu tiên vật nhìn rõ (kích thước tối thiểu BBox ≥ 12×12 px đối với đèn/biển).
   * Bật `outside = true` ngay tại frame đầu tiên vật ra khỏi khung hình hoàn toàn. Không kéo dài track ra rìa ảnh khi vật đã biến mất.
4. **Đổi thuộc tính theo thời gian (Chống Flicker):**
   * Chỉ đổi thuộc tính (ví dụ `traffic_light.color`: `red` → `green`) tại đúng frame thực tế chuyển trạng thái. Tuyệt đối không để thuộc tính nhảy qua lại giữa 2 frame liền nhau (`red` → `unknown` → `red`).
5. **Keyframe & Nội suy (Chống giật hình):**
   * Vẽ chính xác tại các keyframe (cách nhau 3–5 frame) rồi để CVAT tự nội suy; chỉ chỉnh sửa các frame giữa nếu đường vạch/polygon lệch quá **5 px** hoặc giật quá **10 px** giữa hai frame liền kề.

---

## 3. Vùng không gán (Ignore / Do-not-label regions)

* Dòng chữ ngày giờ, tốc độ, tọa độ GPS, tên hãng camera hành trình in trên góc khung hình.
* Nắp capo ô tô, phần gương/đầu xe máy của chính xe quay (ego-vehicle).
* Vết bẩn cố định, bóng phản chiếu nội thất trên kính chắn gió.
* *(Cập nhật thêm vùng riêng của từng clip vào cột `note` trong `data/sources.csv` nếu phát sinh lỗi loại D).*

---

## 4. Danh sách ca còn chưa rõ (Cần thử ở 3 frame & theo dõi sang Task 5)

1. Vạch làn quá mờ (chỉ còn thấy < 30% sơn) có gán `lane` hay bỏ qua?
2. Đèn đếm ngược (số giây) nằm cạnh đèn tín hiệu có gộp chung vào BBox `traffic_light` hay chỉ khoanh phần đèn tròn?
3. Biển báo phụ gắn ngay dưới biển chính: gán 1 BBox gộp hay tách 2 track `traffic_sign` riêng?
4. Đường hẻm có xe máy đậu sát mép đường: polygon `drivable` có bao gồm phần gầm/lề dưới xe đậu không?

> **[HƯỚNG DẪN XUẤT PDF]:** Sau khi cả nhóm chốt v0 trong 15′ Task 1, xuất file này sang `guideline_v0.pdf` để nộp lên Drive.
