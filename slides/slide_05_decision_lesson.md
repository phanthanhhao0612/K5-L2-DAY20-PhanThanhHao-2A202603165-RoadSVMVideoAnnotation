# Slide 5 · Quyết định QC 2 & Bài học rút ra

* **Người trình bày:** Phan Thanh Hào (55 giây + Q&A)

## Kết quả kiểm mẫu QC 2 (`qc/qc2_sheet.csv` · `gold_compare.py`)
* **Mẫu kiểm:** **64 nhãn** lấy đều từ 8 clip riêng (`c03`–`c10`) + kiểm toàn bộ `sources.csv` & `frames/` (`QCD-25..27`).
* **Số liệu lỗi:** Lỗi nặng: **0** · Lỗi chính: **0.00%** (≤ 5%) · Lỗi nhẹ: **0** · Lỗi QCD: **0**.

## Quyết định bàn giao
> **QUYẾT ĐỊNH: RELEASE** *(chuyển HOLD nếu còn CR chờ Coach duyệt trên Sheet lớp)*  
> **Lý do:** Đủ 64 nhãn kiểm (≥ 60), 0 lỗi nặng, 0.00% lỗi chính (≤ 5%), 10/10 nguồn CC BY hợp lệ, ảnh slide/form đã làm mờ biển số & mặt người (`QCD-26`).  
> **Rủi ro còn lại:** Cảnh đêm (`c09`) và đường đông xe máy (`c02`) dễ phát sinh track 1-frame (`QCV-24`) và giật biên polygon khi xe di chuyển nhanh.

## 1 Bài học cốt lõi của nhóm
* **Đo IAA sớm trên 2 overlap clip khó (`c01`, `c02`) phát hiện ngay lỗ hổng quy tắc nối `lane` (`F1 = 0.000`) và track 1-frame**, giúp chuẩn hóa Guideline v1 bằng số liệu thật thay vì chạy theo F1 cao giả tạo.
