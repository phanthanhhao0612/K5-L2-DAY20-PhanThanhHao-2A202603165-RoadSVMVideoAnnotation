#!/usr/bin/env python3
"""Task 2: So file CVAT XML pre-label với file đã sửa, đếm Giữ / Sửa / Xóa / Bỏ sót theo track.
Phụ trách: Đào Quang Tuấn (Reviewer R1).
Cách dùng:
    python scripts/prelabel_acceptance.py --prelabel cvat_export/c09_pre.xml --edited cvat_export/c09_edited.xml
"""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_tracks(xml_path: Path) -> dict[str, dict]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    tracks: dict[str, dict] = {}
    for tr in root.findall(".//track"):
        tid = tr.attrib["id"]
        label = tr.attrib["label"]
        shapes = {}
        for child in tr:
            if child.tag not in ("box", "polygon", "polyline"):
                continue
            if child.attrib.get("outside", "0") == "1":
                continue
            frame = int(child.attrib["frame"])
            attrs = {a.attrib["name"]: (a.text or "").strip() for a in child.findall("attribute")}
            geom = (
                tuple(round(float(child.attrib[k]), 1) for k in ("xtl", "ytl", "xbr", "ybr"))
                if child.tag == "box"
                else child.attrib.get("points", "")
            )
            shapes[frame] = {"tag": child.tag, "geom": geom, "attrs": attrs}
        tracks[tid] = {"label": label, "shapes": shapes}
    return tracks


def bbox_iou(b1: tuple[float, ...], b2: tuple[float, ...]) -> float:
    x1, y1 = max(b1[0], b2[0]), max(b1[1], b2[1])
    x2, y2 = min(b1[2], b2[2]), min(b1[3], b2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0


def track_similarity(t1: dict, t2: dict) -> tuple[float, bool]:
    """Trả về (mean_iou_or_match, exact_same)."""
    common = set(t1["shapes"]) & set(t2["shapes"])
    if not common:
        return 0.0, False
    exact = (t1["label"] == t2["label"] and set(t1["shapes"]) == set(t2["shapes"]))
    scores = []
    for f in common:
        s1, s2 = t1["shapes"][f], t2["shapes"][f]
        if s1["attrs"] != s2["attrs"]:
            exact = False
        if s1["tag"] == "box" and s2["tag"] == "box":
            iou = bbox_iou(s1["geom"], s2["geom"])
            scores.append(iou)
            if iou < 0.98:
                exact = False
        else:
            same_pts = (s1["geom"] == s2["geom"])
            scores.append(1.0 if same_pts else 0.6)
            if not same_pts:
                exact = False
    return sum(scores) / len(scores), exact


def main() -> int:
    parser = argparse.ArgumentParser(description="Đánh giá tỉ lệ Giữ/Sửa/Xóa/Bỏ sót của Pre-label.")
    parser.add_argument("--prelabel", required=True, help="File XML pre-label")
    parser.add_argument("--edited", required=True, help="File XML sau khi người kiểm & sửa")
    args = parser.parse_args()

    pre = parse_tracks(Path(args.prelabel))
    edt = parse_tracks(Path(args.edited))

    matched_edt = set()
    accept = edit = delete = 0

    for pid, pt in pre.items():
        best_eid, best_score, best_exact = None, 0.0, False
        for eid, et in edt.items():
            if eid in matched_edt or et["label"] != pt["label"]:
                continue
            sc, ex = track_similarity(pt, et)
            if sc > best_score:
                best_eid, best_score, best_exact = eid, sc, ex
        if best_eid is not None and best_score >= 0.5:
            matched_edt.add(best_eid)
            if best_exact:
                accept += 1
            else:
                edit += 1
        else:
            delete += 1

    missed = len(edt) - len(matched_edt)
    total_pre = max(1, accept + edit + delete)

    print("=== BÁO CÁO PRE-LABEL ACCEPTANCE ===")
    print(f"Tổng track pre-label : {accept + edit + delete}")
    print(f"  - Giữ (Accept)     : {accept} ({accept / total_pre * 100:.1f}%)")
    print(f"  - Sửa (Edit)       : {edit} ({edit / total_pre * 100:.1f}%)")
    print(f"  - Xóa (Delete)     : {delete} ({delete / total_pre * 100:.1f}%)")
    print(f"  - Bỏ sót (Missed)  : {missed} (người vẽ thêm)")
    return 0


# Dam bao in duoc tieng Viet tren console Windows (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    sys.exit(main())
