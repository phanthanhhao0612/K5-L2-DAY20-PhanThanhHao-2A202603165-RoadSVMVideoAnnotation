#!/usr/bin/env python3
"""Task 0 & Task 6: Kiểm tra quy cách dữ liệu (QCD-25 nguồn/giấy phép, QCD-27 quy cách frame).
Phụ trách: Phan Thanh Hào (Data Lead / Reviewer R2).
Cách dùng:
    python scripts/check_dataset.py --sources data/sources.csv --frames frames
"""

import argparse
import csv
import hashlib
import struct
import sys
from collections import Counter
from pathlib import Path

REQUIRED_COLS = [
    "clip_id", "video_file", "source_type", "url_or_owner",
    "licence_or_consent", "recorded_date", "location",
    "start_time", "scene", "conditions", "overlap", "note",
]
VALID_SOURCES = {"tu_quay", "dashcam_nguoi_than", "creative_commons"}
REQUIRED_SCENES = {"giao_lo_co_den", "vach_ro", "hem_vach_mo", "nhieu_bien"}


def jpeg_dimensions(path: Path) -> tuple[int, int] | None:
    """Đọc width, height của file JPEG bằng pure Python."""
    with path.open("rb") as f:
        if f.read(2) != b"\xff\xd8":
            return None
        while True:
            byte = f.read(1)
            if not byte:
                return None
            if byte != b"\xff":
                continue
            marker = f.read(1)
            while marker == b"\xff":
                marker = f.read(1)
            if not marker:
                return None
            m = marker[0]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                f.read(3)  # length (2) + precision (1)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            if m in (0xD8, 0xD9, 0x01) or (0xD0 <= m <= 0xD7):
                continue
            length_bytes = f.read(2)
            if len(length_bytes) < 2:
                return None
            length = struct.unpack(">H", length_bytes)[0]
            f.seek(length - 2, 1)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra QCD-25 và QCD-27 cho bộ dữ liệu Lab 20.")
    parser.add_argument("--sources", default="data/sources.csv")
    parser.add_argument("--frames", default="frames")
    args = parser.parse_args()

    sources_path = Path(args.sources)
    frames_dir = Path(args.frames)
    qcd25_errors: list[str] = []
    qcd27_errors: list[str] = []

    if not sources_path.exists():
        print(f"[FAIL][QCD-25] Không tìm thấy {sources_path}")
        return 1

    with sources_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        missing_cols = [c for c in REQUIRED_COLS if c not in fieldnames]
        if missing_cols:
            qcd25_errors.append(f"Thiếu cột bắt buộc trong sources.csv: {missing_cols}")
        rows = list(reader)

    if len(rows) < 8:
        qcd25_errors.append(f"Chỉ có {len(rows)} clip (< 8 clip tối thiểu ở mốc 10:05).")
    elif len(rows) < 10:
        print(f"[WARN] Hiện có {len(rows)}/10 clip (vẫn làm tiếp được nếu >= 8, cần ghi vào memo).")

    scenes = Counter()
    overlap_cnt = 0
    for row in rows:
        cid = (row.get("clip_id") or "").strip()
        stype = (row.get("source_type") or "").strip()
        owner = (row.get("url_or_owner") or "").strip()
        lic = (row.get("licence_or_consent") or "").strip()
        scene = (row.get("scene") or "").strip()
        if stype not in VALID_SOURCES:
            qcd25_errors.append(f"{cid}: source_type '{stype}' không hợp lệ ({VALID_SOURCES}).")
        if not owner or "[CAN_DIEN" in owner:
            qcd25_errors.append(f"{cid}: chưa điền url_or_owner thật.")
        if not lic or "[CAN_DIEN" in lic:
            qcd25_errors.append(f"{cid}: chưa điền licence_or_consent thật.")
        scenes[scene] += 1
        if (row.get("overlap") or "").strip().lower() == "yes":
            overlap_cnt += 1

        # Kiểm tra QCD-27 trên frames/<clip_id>
        cdir = frames_dir / cid
        if not cdir.exists():
            qcd27_errors.append(f"{cid}: chưa có thư mục {cdir}.")
            continue
        imgs = sorted(cdir.glob("*.jpg"))
        if len(imgs) != 20:
            qcd27_errors.append(f"{cid}: có {len(imgs)} ảnh (yêu cầu đúng 20).")
        hashes = set()
        for img in imgs:
            dims = jpeg_dimensions(img)
            if dims is None or dims[0] != 1280:
                qcd27_errors.append(f"{cid}/{img.name}: chiều rộng={dims[0] if dims else 'N/A'} (yêu cầu 1280 px).")
            h = sha256_file(img)
            if h in hashes:
                qcd27_errors.append(f"{cid}/{img.name}: phát hiện frame trùng lặp nội dung.")
            hashes.add(h)

    if overlap_cnt < 2:
        qcd25_errors.append(f"Chỉ có {overlap_cnt} overlap clip (yêu cầu đúng 2).")
    for sc in REQUIRED_SCENES:
        if scenes[sc] < 2:
            qcd25_errors.append(f"Loại cảnh '{sc}' mới có {scenes[sc]} clip (yêu cầu >= 2).")

    print("=== KẾT QUẢ KIỂM TRA DỮ LIỆU (QCD-25 & QCD-27) ===")
    print(f"Tổng số dòng sources.csv: {len(rows)} | Overlap: {overlap_cnt} | Phân bố cảnh: {dict(scenes)}")
    print(f"\n[QCD-25 Nguồn & Giấy phép]: {len(qcd25_errors)} lỗi")
    for e in qcd25_errors:
        print(f"  - {e}")
    print(f"\n[QCD-27 Quy cách Frame]: {len(qcd27_errors)} lỗi")
    for e in qcd27_errors[:30]:
        print(f"  - {e}")
    if len(qcd27_errors) > 30:
        print(f"  ... và {len(qcd27_errors) - 30} lỗi khác.")

    return 0 if (not qcd25_errors and not qcd27_errors) else 1


if __name__ == "__main__":
    sys.exit(main())
