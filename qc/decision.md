# Memo Quyết Định Bàn Giao (Task 6)

* **Phụ trách (Reviewer R2):** Phan Thanh Hào
* **Đối chiếu script tự động:** `python scripts/gold_compare.py --qc qc/qc2_sheet.csv` → **RELEASE** *(Lưu ý: nếu tại thời điểm nộp bài còn Form CR chưa được Coach bấm Approve trên Sheet lớp, theo bước 4 quy tắc quyết định nhóm chuyển trạng thái sang **HOLD** chờ duyệt CR).*

---

## Memo 5 dòng chính thức (Copy nguyên khối này để nộp)

```text
Nhóm: teamA   Guideline: v1   Ngày: 2026-12-04   Dữ liệu: 10 clip / 200 frame (0 tự quay, 0 dashcam người thân, 10 Creative Commons YouTube CC BY)
Mẫu kiểm: 64 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 0.00% · lỗi nhẹ: 0 · lỗi dữ liệu (QCD-25..27): 0
Đồng thuận (2 overlap clip): F1 0.479 → 0.978 (vs team-gold), kappa 0.646 → 1.000, ID switch 0 → 0, flicker 0 → 0
Quyết định: Release — lý do: đủ 64 mẫu kiểm (≥ 60), 0 lỗi nặng, 0.00% lỗi chính (≤ 5%), 0 lỗi QCD-25/26/27 (10/10 nguồn CC BY hợp lệ, ảnh slide/form đã làm mờ biển số & mặt người).
Rủi ro còn lại: cảnh ban đêm (c09) và đường vạch đứt đoạn đông xe máy (c02) dễ phát sinh track 1-frame (QCV-24) và giật biên polygon drivable khi xe di chuyển nhanh; cần áp chặt CR-TeamA-01 và CR-TeamA-03 ở vòng mở rộng tiếp theo.
```
