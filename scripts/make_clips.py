#!/usr/bin/env python3
"""Task 0: Đọc data/sources.csv, cắt 10 clip x 20 frame (1280px, 5fps) và tạo contact_sheet.jpg.
Phụ trách: Phan Thanh Hào (Data Lead).
Cách dùng:
    python scripts/make_clips.py --team teamA --sources data/sources.csv --raw raw --out frames
"""

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd: list[str]) -> bool:
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        print(f"[ERROR] Lệnh thất bại: {' '.join(cmd)}")
        print(result.stderr.strip()[:400])
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Cắt 20 frame/clip từ raw/ theo sources.csv và tạo contact sheet.")
    parser.add_argument("--team", default="teamA", help="Tên nhóm dùng trong tiền tố tên file (vd: teamA)")
    parser.add_argument("--sources", default="data/sources.csv", help="Đường dẫn tới sources.csv")
    parser.add_argument("--raw", default="raw", help="Thư mục chứa video gốc v01.mp4..v10.mp4")
    parser.add_argument("--out", default="frames", help="Thư mục xuất frames/")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        print("[ERROR] Không tìm thấy ffmpeg trong PATH. Hãy cài ffmpeg trước khi chạy.")
        return 1

    sources_path = Path(args.sources)
    raw_dir = Path(args.raw)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if not sources_path.exists():
        print(f"[ERROR] Không tìm thấy file {sources_path}")
        return 1

    preview_frames: list[Path] = []
    ok_clips = 0

    with sources_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        clip_id = (row.get("clip_id") or "").strip()
        video_file = (row.get("video_file") or "").strip()
        start_time = (row.get("start_time") or "00:00:00").strip()
        if not clip_id or not video_file:
            continue

        video_path = raw_dir / video_file
        if not video_path.exists():
            print(f"[SKIP] {clip_id}: không tìm thấy {video_path}")
            continue

        clip_out = out_dir / clip_id
        clip_out.mkdir(parents=True, exist_ok=True)
        out_pattern = str(clip_out / f"{args.team}_{clip_id}_%03d.jpg")

        cmd = [
            "ffmpeg", "-y",
            "-ss", start_time,
            "-i", str(video_path),
            "-vf", "fps=5,scale=1280:-2",
            "-frames:v", "20",
            "-q:v", "2",
            out_pattern,
        ]
        print(f"[CUT] {clip_id} ({video_file} @ {start_time}) -> {clip_out}")
        if run_cmd(cmd):
            imgs = sorted(clip_out.glob("*.jpg"))
            print(f"      -> Đã xuất {len(imgs)} frame")
            if len(imgs) >= 1:
                # Lấy 4 frame đại diện (đầu, 1/3, 2/3, cuối) cho contact sheet
                idxs = sorted({0, len(imgs) // 3, (2 * len(imgs)) // 3, len(imgs) - 1})
                for idx in idxs:
                    preview_frames.append(imgs[idx])
            if len(imgs) == 20:
                ok_clips += 1

    # Tạo contact_sheet.jpg nếu có ảnh
    if preview_frames:
        list_file = out_dir / "_contact_list.txt"
        with list_file.open("w", encoding="utf-8") as lf:
            for p in preview_frames:
                lf.write(f"file '{p.resolve().as_posix()}'\n")
        cols = 4
        rows_cnt = (len(preview_frames) + cols - 1) // cols
        contact_path = out_dir / "contact_sheet.jpg"
        cmd_sheet = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(list_file),
            "-vf", f"scale=320:-2,tile={cols}x{rows_cnt}",
            "-frames:v", "1",
            str(contact_path),
        ]
        if run_cmd(cmd_sheet):
            print(f"[OK] Đã tạo contact sheet: {contact_path}")
        list_file.unlink(missing_ok=True)

    print(f"\nHoàn tất: {ok_clips}/{len(rows)} clip đạt đủ 20 frame.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
