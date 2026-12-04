#!/usr/bin/env python3
"""Task 3 & Task 6: Tự kiểm lỗi QCV-21..24 trên 1 file CVAT for video 1.1 XML.
Phụ trách: Đào Quang Tuấn (Reviewer R1).
Cách dùng:
    python scripts/check_tracks.py --xml cvat_export/teamA_c01_ann1.xml
"""

import argparse
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_points(pts_str: str) -> list[tuple[float, float]]:
    pts = []
    for pair in pts_str.strip().split(";"):
        if "," in pair:
            x, y = pair.split(",", 1)
            pts.append((float(x), float(y)))
    return pts


def shape_center(elem: ET.Element) -> tuple[float, float]:
    if elem.tag == "box":
        return (
            (float(elem.attrib["xtl"]) + float(elem.attrib["xbr"])) / 2.0,
            (float(elem.attrib["ytl"]) + float(elem.attrib["ybr"])) / 2.0,
        )
    pts = parse_points(elem.attrib.get("points", ""))
    if not pts:
        return (0.0, 0.0)
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra QCV-21..24 trên file CVAT XML.")
    parser.add_argument("--xml", required=True, help="Đường dẫn file CVAT for video 1.1 XML")
    parser.add_argument("--jump-px", type=float, default=10.0, help="Ngưỡng giật hình QCV-23 (mặc định 10 px)")
    args = parser.parse_args()

    tree = ET.parse(Path(args.xml))
    root = tree.getroot()

    qcv22_flicker = []
    qcv23_jump = []
    qcv24_lifecycle = []

    for tr in root.findall(".//track"):
        tid = tr.attrib["id"]
        label = tr.attrib["label"]
        elems = [c for c in tr if c.tag in ("box", "polygon", "polyline")]
        elems.sort(key=lambda e: int(e.attrib["frame"]))

        active = [e for e in elems if e.attrib.get("outside", "0") != "1"]
        if not active:
            qcv24_lifecycle.append(f"Track {tid} ({label}): không có frame nào hiển thị.")
            continue

        # QCV-22: Phát hiện flicker (thuộc tính đổi A -> B -> A ở 3 frame liên tiếp)
        attr_series: dict[str, list[tuple[int, str]]] = {}
        for e in active:
            fr = int(e.attrib["frame"])
            for a in e.findall("attribute"):
                attr_series.setdefault(a.attrib["name"], []).append((fr, (a.text or "").strip()))

        for aname, seq in attr_series.items():
            for i in range(1, len(seq) - 1):
                f_prev, v_prev = seq[i - 1]
                f_cur, v_cur = seq[i]
                f_next, v_next = seq[i + 1]
                if f_cur == f_prev + 1 and f_next == f_cur + 1 and v_prev == v_next and v_cur != v_prev:
                    qcv22_flicker.append(
                        f"Track {tid} ({label}) f{f_prev}->f{f_cur}->f{f_next}: {aname} nhảy {v_prev}->{v_cur}->{v_next}"
                    )

        # QCV-23: Giật vị trí > 10 px giữa 2 frame liền nhau (đo tâm hình)
        for i in range(1, len(active)):
            f1, f2 = int(active[i - 1].attrib["frame"]), int(active[i].attrib["frame"])
            if f2 == f1 + 1:
                c1, c2 = shape_center(active[i - 1]), shape_center(active[i])
                dist = math.hypot(c2[0] - c1[0], c2[1] - c1[1])
                if dist > args.jump_px:
                    qcv23_jump.append(
                        f"Track {tid} ({label}) f{f1}->f{f2}: dịch chuyển {dist:.1f} px (> {args.jump_px} px)"
                    )

        # QCV-24: Kiểm tra track chỉ xuất hiện 1 frame đơn lẻ (nghi gán nhầm ảnh lẻ)
        if len(active) == 1:
            qcv24_lifecycle.append(f"Track {tid} ({label}): chỉ xuất hiện đúng 1 frame (f{active[0].attrib['frame']}).")

    print(f"=== KẾT QUẢ KIỂM TRA TRACK: {args.xml} ===")
    print(f"[QCV-22 Flicker (chính)]     : {len(qcv22_flicker)}")
    for x in qcv22_flicker:
        print(f"  - {x}")
    print(f"[QCV-23 Giật hình (nhẹ)]     : {len(qcv23_jump)}")
    for x in qcv23_jump[:20]:
        print(f"  - {x}")
    print(f"[QCV-24 Vòng đời (chính)]    : {len(qcv24_lifecycle)}")
    for x in qcv24_lifecycle:
        print(f"  - {x}")
    return 0


# Dam bao in duoc tieng Viet tren console Windows (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    sys.exit(main())
