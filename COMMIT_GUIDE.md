# Hướng dẫn Commit theo nhiều lượt cho 4 thành viên

Cấu trúc file đã được tách riêng theo từng người phụ trách để **mỗi người commit độc lập, không bị merge conflict** và thể hiện rõ lịch sử đóng góp qua từng giai đoạn (Round 1 → Round 2 → Present).

---

## Lượt 1 · Khởi tạo repo & Công cụ (Task 0 · 09:40–10:05)

1. **Phan Thanh Hào** (khởi tạo khung dự án & script dữ liệu):
```bash
git add .gitignore README.md COMMIT_GUIDE.md raw/.gitkeep frames/.gitkeep cvat_export/.gitkeep scripts/make_clips.py scripts/check_dataset.py
git commit -m "chore(init): khoi tao cau truc du an va script chuan hoa du lieu (Hao)"
```

2. **Nguyễn Thanh Thản** (khai báo nguồn dữ liệu `sources.csv`):
```bash
git add data/sources.csv
git commit -m "data(task0): khai bao nguon va giay phep 10 video trong sources.csv (Than)"
```

---

## Lượt 2 · Guideline v0 & Đánh giá Pre-label (Task 1–2 · 10:05–10:35)

3. **Nguyễn Thanh Thản** (Guideline v0):
```bash
git add guideline/guideline_v0.md
git commit -m "docs(task1): hoan thien guideline v0 va quy tac video (Than)"
```

4. **Đào Quang Tuấn** (Script kiểm track & Báo cáo Pre-label):
```bash
git add scripts/prelabel_acceptance.py scripts/check_tracks.py reports/prelabel_report.md
git commit -m "feat(task2): bo sung script prelabel, check_tracks va bao cao prelabel (Tuan)"
```

---

## Lượt 3 · Round 1 Export & Đo đồng thuận v0 (Task 3–4 · 10:35–11:20)

5. **Phan Thanh Hào** (Script IAA + XML Round 1 của Hào):
```bash
git add scripts/iaa_video.py cvat_export/*_ann1.xml cvat_export/*_hao*.xml
git commit -m "feat(task3-4): them script iaa_video va export XML Round 1 (Hao)"
```

6. **Nguyễn Đại** (XML Round 1 của Đại):
```bash
git add cvat_export/*_ann2.xml cvat_export/*_dai*.xml
git commit -m "data(task3): export XML Round 1 cho overlap va clip rieng (Dai)"
```

7. **Đào Quang Tuấn** (XML clip `c09` + Log kiểm chéo Round 1):
```bash
git add cvat_export/*_c09*.xml qc/round1_review_log.csv
git commit -m "qc(task3): export clip c09 va log kiem cheo Round 1 (Tuan)"
```

8. **Nguyễn Thanh Thản** (XML clip `c10` + Báo cáo IAA v0):
```bash
git add cvat_export/*_c10*.xml reports/iaa_report_v0.md
git commit -m "docs(task4): export clip c10 va bao cao dong thuan IAA v0 (Than)"
```

---

## Lượt 4 · Edge Cases, Form CR & Guideline v1 (Task 5–6 · 11:30–12:10)

9. **Nguyễn Đại** (Log edge case + Guideline v1 + Changelog):
```bash
git add guideline/edge_cases.csv guideline/guideline_v1.md guideline/changelog.md
git commit -m "docs(task5-6): cap nhat edge_cases, guideline v1 va changelog (Dai)"
```

10. **Nguyễn Thanh Thản** (Tổng hợp các Form CR đã gửi Coach):
```bash
git add guideline/cr_forms.md
git commit -m "docs(task5): ghi nhan 3+ form de xuat sua guideline CR (Than)"
```

11. **Đào Quang Tuấn** (XML Round 2 sau khi đổi vai):
```bash
git add cvat_export/*_r2_tuan*.xml
git commit -m "data(task6): sua overlap clip theo guideline v1 Round 2 (Tuan)"
```

12. **Nguyễn Thanh Thản** (XML Round 2 sau khi đổi vai):
```bash
git add cvat_export/*_r2_than*.xml
git commit -m "data(task6): sua overlap clip theo guideline v1 Round 2 (Than)"
```

13. **Phan Thanh Hào** (Script gold_compare, `team-gold`, Phiếu QC 2 & Memo quyết định):
```bash
git add scripts/gold_compare.py cvat_export/*_gold.xml qc/qc2_sheet.csv qc/decision.md
git commit -m "qc(task6): chot team-gold, phieu QC 2 va memo quyet dinh (Hao)"
```

14. **Nguyễn Đại** (Báo cáo IAA v1):
```bash
git add reports/iaa_report_v1.md
git commit -m "docs(task6): cap nhat bao cao so sanh dong thuan v0 -> v1 (Dai)"
```

---

## Lượt 5 · Slide Present & Soát gói nộp (Task 7 · 12:10–12:50)

15. **Phan Thanh Hào**:
```bash
git add slides/slide_01_data_prelabel.md slides/slide_05_decision_lesson.md
git commit -m "docs(slide): hoan thien slide 1 va slide 5 (Hao)"
```

16. **Nguyễn Thanh Thản**:
```bash
git add slides/slide_02_workflow_roles.md
git commit -m "docs(slide): hoan thien slide 2 quy trinh va doi vai (Than)"
```

17. **Nguyễn Đại**:
```bash
git add slides/slide_03_iaa_v0_v1.md SUBMISSION_CHECKLIST.md
git commit -m "docs(slide): hoan thien slide 3 IAA va checklist nop Drive (Dai)"
```

18. **Đào Quang Tuấn**:
```bash
git add slides/slide_04_edge_cases_cr.md
git commit -m "docs(slide): hoan thien slide 4 edge cases va form CR (Tuan)"
```
