# Exit Ticket (Hướng dẫn tính nhanh) & Retro — Phan Thanh Hào (Lead · Data Lead / Reviewer R2)

## Phần 1 · Mẹo làm nhanh 3 câu Exit Ticket (7 điểm trên Form lớp)
1. **Tính F1 từ số nhãn khớp (`TP`, `FP`, `FN`):**
   * `Precision = TP / (TP + FP)` · `Recall = TP / (TP + FN)`
   * Công thức bấm máy nhanh nhất: **`F1 = (2 * TP) / (2 * TP + FP + FN)`**
   * *(Ví dụ thật của nhóm ở `c01` v0: `TP = 30, FP = 19, FN = 10` → `F1 = 60 / (60 + 19 + 10) = 60 / 89 = 0.674`.)*
2. **Đếm Flicker trên chuỗi frame:**
   * Mỗi lần thuộc tính đổi giữa 2 frame liền nhau mà ngoài thực tế **không** đổi (nhảy qua lại `đỏ → xanh → đỏ` hoặc `đỏ → unknown → đỏ`) được tính là flicker. Chú ý: đèn đổi màu **thật** 1 chiều (`đỏ → xanh` rồi giữ xanh) thì **không** phải flicker.
3. **Chọn nguồn video hợp lệ:**
   * **Hợp lệ:** Tự quay (**người ngồi sau quay**, giá cố định) · Dashcam người thân (**có đồng ý dùng nội bộ**) · YouTube có giấy phép **Creative Commons (CC BY)**.
   * **KHÔNG hợp lệ:** Người đang lái xe tự quay (0/10đ) · Standard YouTube License · Video reup TikTok/Facebook không rõ chủ · Clip tai nạn · Dataset chưa đọc điều khoản (WoodScape, BDD100K…).

---

## Phần 2 · Bài Retro 3 câu (3 điểm — Copy điền Form lớp)

### Câu 1: Chỉ số nào làm nhóm bất ngờ nhất, vì sao?
> Chỉ số làm mình bất ngờ nhất là **F1 lớp `lane` ở Round 1 v0 bằng 0.000** trên cả hai overlap clip (`c01` và `c02`), kéo F1 tổng trung bình xuống **0.479** dù `drivable` đạt **1.000** và `ID switch = 0`, `flicker = 0`. Lý do không phải do một người gán ẩu mà do mình (Annotator 1) vẽ tách từng đoạn vạch đứt ở `c02` thành 27 track ngắn, trong khi Đại (Annotator 2) nối thành 2 track dài liên tục. Nhờ đó nhóm thấy rõ giá trị của việc đo IAA sớm để phát hiện lỗ hổng trong Guideline v0.

### Câu 2: Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?
> Quy tắc thay đổi mạnh nhất là **quy tắc nối polyline lớp `lane` (`CR-TeamA-01`)** và **vòng đời track (`CR-TeamA-03`)**: từ chỗ v0 chỉ ghi chung chung "gán `lane` bằng polyline", v1 quy định bắt buộc nối các đoạn vạch đứt cùng tuyến thành **1 polyline liên tục giữ 1 Track ID** và xóa toàn bộ **16 track 1-frame đơn lẻ (`QCV-24`)** từ pre-label. Nhờ chuẩn hóa này, F1 đối chiếu `team-gold` tăng từ **0.479 lên 0.978** và Cohen's kappa tăng từ **0.646 lên 1.000**.

### Câu 3: Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?
> Hiện 10/10 clip của nhóm đều từ nguồn YouTube Creative Commons (tuy hợp lệ 0 lỗi `QCD-25/27` nhưng góc quay mỗi kênh khác nhau). Nếu thu thập lại, mình sẽ ưu tiên **≥ 50% clip tự quay (người ngồi sau kẹp giá cố định)** để kiểm soát góc camera và độ ổn định khung hình, bổ sung thêm **1 clip trời mưa thật** bên cạnh clip đêm `c09`, và giữ nguyên tiêu chí chọn **2 overlap clip khó nhất** (giao lộ + đường đông xe máy vạch mờ) vì chính độ khó đó giúp tìm ra edge case ngay từ Round 1.
