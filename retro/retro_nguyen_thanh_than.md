# Exit Ticket (Hướng dẫn tính nhanh) & Retro — Nguyễn Thanh Thản (Guideline Owner R1 / Annotator R2)

## Phần 1 · Mẹo làm nhanh 3 câu Exit Ticket (7 điểm trên Form lớp)
1. **Tính F1:** `F1 = (2 * TP) / (2 * TP + FP + FN)` (với `TP` = số nhãn khớp IoU ≥ 0.5, `FP` = nhãn dư của người 1, `FN` = nhãn người 2 có mà người 1 thiếu).
2. **Đếm Flicker:** Đếm số lần thuộc tính nhảy qua lại bất thường giữa các frame liền nhau (`A → B → A`). Đổi trạng thái thật một chiều (`đỏ → xanh`) không tính là flicker.
3. **Nguồn video hợp lệ:** Chỉ chọn **tự quay (người ngồi sau)**, **dashcam người thân có đồng ý**, hoặc **YouTube Creative Commons (CC BY)**. Loại Standard YouTube License, reup TikTok/FB, người lái tự quay.

---

## Phần 2 · Bài Retro 3 câu (3 điểm — Copy điền Form lớp)

### Câu 1: Chỉ số nào làm nhóm bất ngờ nhất, vì sao?
> Với vai trò người viết Guideline v0, mình bất ngờ nhất khi thấy **F1 tổng ở `c02` chỉ đạt 0.283** và **F1 lớp `crosswalk` ở `c02` bằng 0.000** dù lúc viết v0 nhóm nghĩ quy tắc 5 lớp đã khá rõ ràng. Nguyên nhân là pre-label bắt nhầm vệt nắng ngang đường thành `crosswalk` (2 frame), một người xóa còn một người giữ lại, đồng thời hai người hiểu khác nhau cách vẽ vạch đứt `lane`. Điều đó chứng minh guideline viết chưa đủ tiêu chí kiểm chứng định lượng sẽ lập tức gây bất đồng khi gán độc lập.

### Câu 2: Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?
> Thay đổi lớn nhất từ v0 sang v1 nằm ở 3 Form CR nhóm đã lập: **`CR-TeamA-01`** (bắt buộc nối vạch đứt đoạn `lane` thành 1 polyline liên tục thay vì tách nhiều track ngắn), **`CR-TeamA-02`** (chỉ gán `crosswalk` khi thấy ≥ 3 dải sơn trắng song song, loại bỏ vệt nắng phản chiếu) và **`CR-TeamA-03`** (xóa các track pre-label chỉ tồn tại 1 frame theo mã `QCV-24`).

### Câu 3: Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?
> Nếu thu thập lại, mình sẽ kiểm tra `contact_sheet.jpg` kỹ hơn ngay ở Task 0 để chọn đoạn 4 giây có nhiều **đèn giao thông chuyển màu thật** (để kiểm thử rõ hơn bài toán `color` và `flicker`), kết hợp thêm **video dashcam của người thân** thay vì dùng 100% Creative Commons, và ghi sẵn các vùng chói nắng/vệt sáng vào cột `note` của `sources.csv` ngay từ đầu.
