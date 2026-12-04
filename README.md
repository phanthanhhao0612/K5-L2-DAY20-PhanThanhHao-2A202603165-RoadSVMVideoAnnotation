# Lab Ngày 20 · Xưởng nhãn video Road/SVM

Dự án thực hành quy trình gán nhãn video giao thông Việt Nam (10 clip × 20 frame = 200 frame) theo tài liệu [Lab_Day_20.html](./Lab_Day_20.html).

## Thành viên & Phân vai

| Thành viên | Round 1 (Task 0–5) | Clip Round 1 | Round 2 (Task 6–7) |
|---|---|---|---|
| **Phan Thanh Hào (Lead)** | Data Lead + Annotator 1 | `c01`, `c02` (overlap) + `c03`–`c05` | Reviewer (`team-gold`, QC 2, `decision.md`) |
| **Nguyễn Đại** | Annotator 2 | `c01`, `c02` (overlap) + `c06`–`c08` | Guideline Owner (`guideline_v1`, `changelog`, chốt Drive) |
| **Đào Quang Tuấn** | Reviewer | `c09` + kiểm chéo + pre-label | Annotator 1 R2 (sửa `c01`, `c02` theo v1) |
| **Nguyễn Thanh Thản** | Guideline Owner | `c10` + `guideline_v0`, `sources.csv`, Form CR | Annotator 2 R2 (sửa `c01`, `c02` theo v1) |

## Cấu trúc thư mục (đã tách theo từng người để commit riêng)

```text
Lab 20/
├── .gitignore                        # [Hào]
├── README.md                         # [Hào]
├── COMMIT_GUIDE.md                   # [Hào] Hướng dẫn commit nhiều lượt không xung đột
├── SUBMISSION_CHECKLIST.md           # [Đại] Checklist soát 8 hạng mục nộp Drive
├── raw/                              # Chứa v01.mp4 .. v10.mp4 (không push lên git)
├── frames/                           # Chứa c01/ .. c10/ (20 ảnh JPG/clip) + contact_sheet.jpg
├── cvat_export/                      # File XML CVAT for video 1.1 của từng người + team-gold
├── data/
│   └── sources.csv                   # [Thản] Nguồn, giấy phép, cảnh, overlap, note
├── guideline/
│   ├── guideline_v0.md               # [Thản] Guideline 1 trang v0
│   ├── cr_forms.md                   # [Thản] Nháp >= 3 Form đề xuất sửa guideline
│   ├── edge_cases.csv                # [Đại] Log >= 5 ca khó (A/B/C/D)
│   ├── guideline_v1.md               # [Đại] Guideline v1 sau khi Coach duyệt CR
│   └── changelog.md                  # [Đại] Nhật ký thay đổi gắn mã CR
├── reports/
│   ├── prelabel_report.md            # [Tuấn] Đánh giá model pre-label (giữ/sửa/xóa/bỏ sót)
│   ├── iaa_report_v0.md              # [Thản] Báo cáo đồng thuận Round 1 (v0)
│   └── iaa_report_v1.md              # [Đại] Báo cáo so sánh đồng thuận v0 -> v1
├── qc/
│   ├── round1_review_log.csv         # [Tuấn] Kiểm chéo clip riêng Round 1
│   ├── qc2_sheet.csv                 # [Hào] Phiếu QC 2 mở rộng (>= 60 nhãn + QCV/QCD)
│   └── decision.md                   # [Hào] Memo quyết định 5 dòng (Release/Hold/Rework)
├── slides/
│   ├── slide_01_data_prelabel.md     # [Hào] Slide 1
│   ├── slide_02_workflow_roles.md    # [Thản] Slide 2
│   ├── slide_03_iaa_v0_v1.md         # [Đại] Slide 3
│   ├── slide_04_edge_cases_cr.md     # [Tuấn] Slide 4
│   └── slide_05_decision_lesson.md   # [Hào] Slide 5
└── scripts/
    ├── make_clips.py                 # [Hào] Cắt 20 frame 1280px + tạo contact sheet
    ├── check_dataset.py              # [Hào] Kiểm QCD-25, QCD-27
    ├── prelabel_acceptance.py        # [Tuấn] Đếm giữ/sửa/xóa/bỏ sót từ CVAT XML
    ├── check_tracks.py               # [Tuấn] Tự kiểm QCV-21..24
    ├── iaa_video.py                  # [Hào] Tính F1, độ lệch vạch, kappa, ID switch, flicker
    └── gold_compare.py               # [Hào] So với team-gold & gợi ý Release/Hold/Rework
```

## 4 Quy tắc vận hành bắt buộc
1. Mọi quyết định về quy tắc gán nhãn đều phải ghi lại.
2. Không sửa guideline bằng lời nói; mọi thay đổi đi qua Google Form CR (vi phạm bị trừ 5 điểm).
3. Mọi kết luận phải có số liệu cụ thể (vi phạm bị trừ 5 điểm/lần).
4. Clip chưa có dòng nguồn & giấy phép hợp lệ trong `data/sources.csv` thì không đưa vào CVAT.
