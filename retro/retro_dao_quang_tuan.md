# Exit Ticket (Hướng dẫn tính nhanh) & Retro — Đào Quang Tuấn (Reviewer R1 / Pre-label / Annotator R2)

## Phần 1 · Mẹo làm nhanh 3 câu Exit Ticket (7 điểm trên Form lớp)
1. **Tính F1:** `F1 = (2 * TP) / (2 * TP + FP + FN)`.
2. **Đếm Flicker:** Chỉ tính các lần thuộc tính nhảy qua lại giữa các frame liền nhau dù thực tế không đổi (vd `red → green → red` hoặc `red → unknown → red`).
3. **Nguồn video hợp lệ:** Tự quay (người quay không phải người lái), dashcam người thân có đồng ý nội bộ, hoặc YouTube **Creative Commons (CC BY)**. Loại video Standard YouTube License, TikTok/FB reup, clip tai nạn.

---

## Phần 2 · Bài Retro 3 câu (3 điểm — Copy điền Form lớp)

### Câu 1: Chỉ số nào làm nhóm bất ngờ nhất, vì sao?
> Mình bất ngờ nhất với **tỉ lệ Xóa (Delete) pre-label lên tới 33.3% (4/12 track)** trên clip đêm `c09` và **16 track 1-frame đơn lẻ (`QCV-24`)** phát hiện khi chạy `check_tracks.py` toàn bộ các clip riêng. Dù đã nâng model lên SegFormer-B1 (16:9) + YOLO11s, ánh đèn ban đêm và biển hiệu cửa hàng Việt Nam vẫn khiến model sinh nhiều track nhiễu ngắn — chứng tỏ không bao giờ được tin mù quáng vào pre-label.

### Câu 2: Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?
> Quy tắc thay đổi rõ nhất từ góc nhìn Reviewer là **`CR-TeamA-03` (vòng đời track ≥ 2 frame, xóa track 1-frame `QCV-24`)** và **`CR-TeamA-01` (nối polyline `lane` liên tục)**. Sau khi áp dụng hai quy tắc này, các lỗi `QCV-24` trên overlap clip đã được dọn sạch khi chốt `team-gold` và mẫu kiểm QC 2 (64 nhãn trên 8 clip riêng) đạt **0.00% lỗi chính**.

### Câu 3: Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?
> Nếu thu thập lại, mình sẽ đa dạng hóa thêm nguồn tự quay bằng điện thoại kẹp giá cố định ở cùng một độ cao camera để giảm độ giật biên polygon `drivable` giữa các frame (`QCV-23`), đồng thời chọn clip test pre-label (`c09`) có cả ban ngày lẫn ban đêm để đánh giá model công bằng hơn trước khi chạy hàng loạt.
