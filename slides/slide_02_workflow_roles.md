# Slide 2 · Quy trình & Phân vai (Chia đều 60 frame/người · Đổi vai R1 → R2)

* **Người trình bày:** Nguyễn Thanh Thản (40 giây)

## Phân vai 4 thành viên (12 Job CVAT = 240 frame → 3 job / 60 frame mỗi người)
| Thành viên | Round 1 (Task 0–5) | Job CVAT (60 frame/người) | Round 2 (Task 6–7) |
|---|---|---|---|
| **Phan Thanh Hào (Lead)** | Data Lead + Annotator 1 | `c01` (OV1), `c02` (OV2), `c03` | **Reviewer** (`team-gold`, QC 2, Memo) |
| **Nguyễn Đại** | Annotator 2 | `c01` (OV1), `c02` (OV2), `c06` | **Guideline Owner** (`v1`, `changelog`, Drive) |
| **Đào Quang Tuấn** | Reviewer | `c04`, `c07`, `c09` (Test Pre-label) | **Annotator 1 R2** + Pre-label & Edge cases |
| **Nguyễn Thanh Thản** | Guideline Owner | `c05`, `c08`, `c10` | **Annotator 2 R2** + `sources.csv` & CR |

## Điểm kiểm soát quy trình
* **Gán độc lập tuyệt đối** trên 2 overlap clip (`c01`, `c02`) qua CVAT + ngrok HTTPS (không trao đổi tới Task 5).
* **100% thay đổi quy tắc đi qua Form CR** có ảnh bằng chứng đã làm mờ biển số & mặt người (`QCD-26`).
