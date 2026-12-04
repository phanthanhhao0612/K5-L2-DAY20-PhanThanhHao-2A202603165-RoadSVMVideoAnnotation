# Exit Ticket (Hướng dẫn tính nhanh) & Retro — Nguyễn Đại (Annotator 2 R1 / Guideline Owner R2)

## Phần 1 · Mẹo làm nhanh 3 câu Exit Ticket (7 điểm trên Form lớp)
1. **Tính F1:** `F1 = (2 * TP) / (2 * TP + FP + FN)`.
2. **Đếm Flicker:** Đếm số lần thuộc tính đổi qua lại giữa 2 frame liền kề mà thực tế không đổi (`A → B → A`). Đèn chuyển màu thật một chiều không phải flicker.
3. **Nguồn video hợp lệ:** Tự quay (người ngồi sau quay), dashcam người thân có đồng ý dùng nội bộ, hoặc YouTube Creative Commons (CC BY). Loại Standard YouTube License, reup mạng xã hội, người đang lái quay.

---

## Phần 2 · Bài Retro 3 câu (3 điểm — Copy điền Form lớp)

### Câu 1: Chỉ số nào làm nhóm bất ngờ nhất, vì sao?
> Là người gán độc lập bản `ann2` trên 2 overlap clip, mình bất ngờ nhất khi thấy **Cohen's kappa ở v0 mới đạt 0.646** (cả `c01` 0.656 và `c02` 0.636) và **F1 `c02` chỉ đạt 0.283**, trong khi lúc gán mình cảm thấy các nhãn vẽ khá rõ ràng. So sánh đối chiếu mới thấy sự khác biệt rất lớn về cách tách/gộp track `lane` (27 track vs 2 track) và việc còn sót 2 frame `crosswalk` nhiễu từ pre-label.

### Câu 2: Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?
> Khi tiếp nhận vai trò Guideline Owner ở Round 2 để cập nhật `guideline_v1.md` và `changelog.md`, thay đổi lớn nhất là bổ sung tiêu chí **định lượng kiểm chứng được** thay cho mô tả cảm tính: nối vạch đứt `lane` thành **1 polyline liên tục (`CR-TeamA-01`)**, `crosswalk` phải thấy **≥ 3 dải sơn trắng (`CR-TeamA-02`)**, và loại bỏ mọi track **< 2 frame (`CR-TeamA-03`)**. Nhờ đó F1 so với `team-gold` ở `c02` nhảy từ **0.283 lên 0.966** và kappa đạt **1.000**.

### Câu 3: Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?
> Nếu làm lại, mình sẽ giữ nguyên cách chọn **2 overlap clip khó** (`c01` giao lộ, `c02` đường đông xe máy vạch mờ) nhưng bổ sung thêm **1 clip có nhiều biển báo phụ QCVN 41 rõ nét hơn** và kết hợp thêm video tự quay thực tế quanh khu vực học tập để dữ liệu bớt phụ thuộc vào 100% nguồn YouTube Creative Commons.
