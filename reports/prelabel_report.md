# Báo cáo Đánh giá Pre-label (Task 2)

* **Phụ trách:** Đào Quang Tuấn (chạy model & kiểm sửa `c09`) · Nguyễn Đại & Nguyễn Thanh Thản (tổng hợp số liệu)
* **Clip thử nghiệm chính:** `c09` (20 frame · cảnh: giao lộ có đèn, ban đêm · Hà Nội) — tổng cộng đã chạy pre-label trên cả 10 clip (200 frame) bằng [run_prelabel.py](../scripts/run_prelabel.py) trên GPU RTX 3050 Ti.
* **Model sử dụng:** **SegFormer-B1 (`nvidia/segformer-b1-finetuned-cityscapes-1024-1024`, 16:9 `576×1024`) + YOLO11s (`yolo11s.pt`) + bộ phát hiện `crosswalk` & `lane` trong vùng đường**.

---

## 1. Phân công model theo lớp nhãn & Kết quả chạy thực tế (10 clip / 200 frame)

* **Tổng sản lượng pre-label tự động (SegFormer-B1 + YOLO11s + Cross-class NMS):** **83 tracks / 551 shapes** trên 10 clip (riêng `c09`: **12 tracks / 84 shapes** gồm 1 `drivable`, 2 `lane`, 8 `traffic_sign`, 1 `traffic_light`).

| Lớp nhãn | Model dùng | Hạn chế quan sát được trên cảnh Việt Nam |
|---|---|---|
| `drivable` (polygon) | SegFormer-B1 (Cityscapes class 0 `road`) | Bám sát mép đường/bánh xe tốt ở 16:9 (`eps=0.0018`), chỉ cần chỉnh nhẹ ở vùng ngược sáng/ban đêm. |
| `lane` (polyline) | HSV + HoughLinesP trong vùng `road` | Nhận được vạch rõ (`c02`, `c04`, `c08`, `c09`), bỏ sót ở đường vạch mờ/không vạch hoặc giao lộ (`c01`, `c03`, `c06`). |
| `traffic_light` (bbox) | SegFormer-B1 (class 6) + YOLO11s (class 9) + HSV color | Bắt tốt đèn rõ (`c03`, `c09`, `c10`), nhưng ở ban đêm dễ phát sinh track 1-frame đơn lẻ (`QCV-24`) và màu đèn HSV cần người kiểm. |
| `traffic_sign` (bbox) | SegFormer-B1 (class 7) + YOLO11s (class 11) | Ôm khít biển báo hơn COCO thuần, nhưng mặc định `sign_group=cam` và đôi khi bắt nhầm biển hiệu ven đường. |
| `crosswalk` (polygon) | Bộ lọc cụm vạch trắng trong vùng `road` | Dễ bắt nhầm vệt nắng ngang đường (`c02`, cần xóa) và bỏ sót vạch qua đường mờ (`c01`, người vẽ bổ sung). |

---

## 2. Kết quả đo thật trên clip thử nghiệm `c09` (từ `scripts/prelabel_acceptance.py`)

Lệnh đã chạy: `python scripts/prelabel_acceptance.py --prelabel cvat_export/teamA_c09_prelabel.xml --edited cvat_export/teamA_c09_tuan.xml`

| Trạng thái track | Số lượng | Tỉ lệ (%) | Ghi chú thực tế |
|---|---:|---:|---|
| **Giữ (Accept)** — đúng, không cần sửa | **5** | **41.7%** | `drivable` và các biển báo rõ bám sát khung |
| **Sửa (Edit)** — chỉnh hình vẽ hoặc thuộc tính | **3** | **25.0%** | Sửa `sign_group`, chỉnh lại vị trí `lane` & `traffic_light` |
| **Xóa (Delete)** — sai hoặc nhiễu ban đêm | **4** | **33.3%** | Xóa biển hiệu/đèn bắt nhầm và track nhiễu 1-frame |
| **Bỏ sót (Missed)** — model không thấy, người vẽ thêm | **1** | — | Vẽ bổ sung phần tử đường bị thiếu ở cảnh đêm |
| **Tổng track pre-label ban đầu** | **12** | **100%** | *(Tỉ lệ sửa + xóa = 58.3%, không có hiện tượng giữ nguyên pre-label)* |

---

## 3. Ba chỗ model bỏ sót / sai tiêu biểu trên cảnh Việt Nam (đã ghi vào `edge_cases.csv`)

1. **Bắt nhầm vệt nắng thành `crosswalk` (`c02`) & bỏ sót `crosswalk` mờ (`c01`):** Ở `c02`, bóng nắng ngang đường bị nhận nhầm thành `crosswalk` (phải xóa); ở `c01`, vạch qua đường mờ bị bỏ sót hoàn toàn (Hào & Đại đều phải vẽ bổ sung).
2. **Không phân loại được 5 nhóm biển QCVN 41 & phát sinh track 1-frame (`QCV-24`):** SegFormer mặc định gán `sign_group=cam` và trên cảnh đêm `c09` tạo ra 4 track nhiễu/1-frame phải xóa hoặc sửa.
3. **Bất đồng cách vẽ `lane` khi vạch đứt đoạn / bị xe máy che (`c01`, `c02`):** Bộ lọc tự động không nối được vạch làn khi xe máy đông, dẫn đến 2 annotator tự vẽ tay theo 2 cách khác nhau ở Round 1 (`F1 lane = 0.000` ở v0).

---

## 4. Kết luận chốt Pre-label cho Round 1 (2 dòng lý do)

* **Quyết định:** Sử dụng tổ hợp **SegFormer-B1 (16:9) + YOLO11s + bộ lọc `crosswalk`/`lane`** (đã nạp sẵn vào cả 12 Task CVAT).
* **Lý do:** (1) Tiết kiệm thời gian dựng khung nền với **41.7% track giữ nguyên** và **25.0% chỉ cần sửa nhẹ** trên clip đêm khó `c09`; (2) Bắt buộc người gán kiểm kỹ từng track (đã xóa **33.3% track nhiễu** trên `c09`) và vẽ bổ sung `crosswalk`/`lane` để tránh đồng thuận ảo.
