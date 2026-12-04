# Slide 1 · Dữ liệu & Đánh giá Pre-label

* **Người trình bày:** Phan Thanh Hào (45 giây)

## 1. Dữ liệu thu thập (10 clip × 20 frame = 200 frame · 0 lỗi QCD-25/27)
* **Nguồn:** **10/10 Creative Commons (YouTube CC BY)** — đầy đủ URL, tên kênh, giấy phép, `start_time` trong `data/sources.csv`.
* **Phân bố cảnh:** 3 giao lộ có đèn (`c01`, `c03`, `c09` đêm) · 3 hẻm/vạch mờ (`c02`, `c06`, `c10`) · 2 vạch rõ (`c04`, `c05`) · 2 nhiều biển (`c07`, `c08`).
* **Clip đã loại trước 10:05:** Loại `KSXCHpFJHHM` (quay dọc 1728×3072) & `Pi6vd99C6SQ` (lỗi truy cập).
* **2 Overlap clip khó nhất:** `c01` (giao lộ Hà Nội đông xe) & `c02` (đường Sài Gòn vạch mờ/xe máy đông).

## 2. Kết quả Pre-label (`SegFormer-B1 16:9 + YOLO11s`) trên clip test `c09` (12 track)
* **Giữ (Accept):** **5 (41.7%)** · **Sửa (Edit):** **3 (25.0%)** · **Xóa (Delete):** **4 (33.3%)** · **Bỏ sót (Missed):** **1**.
* **Hạn chế trên cảnh VN:** Bắt nhầm vệt nắng thành `crosswalk` (`c02`), thiếu phân loại nhóm biển QCVN 41, phát sinh track 1-frame ban đêm (`c09`).
