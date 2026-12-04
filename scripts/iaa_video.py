#!/usr/bin/env python3
"""Task 4 & Task 6: Tính đồng thuận IAA (F1 IoU>=0.5, độ lệch polyline px, Cohen's kappa, ID switch, flicker).
Phụ trách: Phan Thanh Hào.
Cách dùng:
    python scripts/iaa_video.py --ann1 cvat_export/teamA_c01_ann1.xml --ann2 cvat_export/teamA_c01_ann2.xml
"""

import argparse
import math
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path


def parse_points(pts_str: str) -> list[tuple[float, float]]:
    pts = []
    for pair in pts_str.strip().split(";"):
        if "," in pair:
            x, y = pair.split(",", 1)
            pts.append((float(x), float(y)))
    return pts


def bbox_from_elem(e: ET.Element) -> tuple[float, float, float, float]:
    if e.tag == "box":
        return (float(e.attrib["xtl"]), float(e.attrib["ytl"]), float(e.attrib["xbr"]), float(e.attrib["ybr"]))
    pts = parse_points(e.attrib.get("points", ""))
    if not pts:
        return (0.0, 0.0, 0.0, 0.0)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def bbox_iou(b1: tuple[float, ...], b2: tuple[float, ...]) -> float:
    x1, y1 = max(b1[0], b2[0]), max(b1[1], b2[1])
    x2, y2 = min(b1[2], b2[2]), min(b1[3], b2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0


def polyline_mean_dist(p1: list[tuple[float, float]], p2: list[tuple[float, float]]) -> float:
    if not p1 or not p2:
        return 999.0
    d1 = [min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in p2) for a in p1]
    d2 = [min(math.hypot(b[0] - a[0], b[1] - a[1]) for a in p1) for b in p2]
    return (sum(d1) / len(d1) + sum(d2) / len(d2)) / 2.0


def load_frames(xml_path: Path) -> tuple[dict[int, list[dict]], int]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    frames: dict[int, list[dict]] = defaultdict(list)
    flicker_cnt = 0

    for tr in root.findall(".//track"):
        tid = tr.attrib["id"]
        label = tr.attrib["label"]
        active_elems = sorted(
            [c for c in tr if c.tag in ("box", "polygon", "polyline") and c.attrib.get("outside", "0") != "1"],
            key=lambda e: int(e.attrib["frame"]),
        )
        attr_seq: dict[str, list[tuple[int, str]]] = defaultdict(list)
        for e in active_elems:
            fr = int(e.attrib["frame"])
            attrs = {a.attrib["name"]: (a.text or "").strip() for a in e.findall("attribute")}
            for k, v in attrs.items():
                attr_seq[k].append((fr, v))
            frames[fr].append({
                "tid": tid,
                "label": label,
                "tag": e.tag,
                "bbox": bbox_from_elem(e),
                "pts": parse_points(e.attrib.get("points", "")) if e.tag != "box" else [],
                "attrs": attrs,
            })
        for seq in attr_seq.values():
            for i in range(1, len(seq) - 1):
                if seq[i][0] == seq[i - 1][0] + 1 and seq[i + 1][0] == seq[i][0] + 1:
                    if seq[i - 1][1] == seq[i + 1][1] and seq[i][1] != seq[i - 1][1]:
                        flicker_cnt += 1
    return frames, flicker_cnt


def cohen_kappa(pairs: list[tuple[str, str]]) -> float | None:
    if not pairs:
        return None
    n = len(pairs)
    po = sum(1 for a, b in pairs if a == b) / n
    c1 = Counter(a for a, _ in pairs)
    c2 = Counter(b for _, b in pairs)
    pe = sum((c1[k] / n) * (c2[k] / n) for k in set(c1) | set(c2))
    if pe >= 1.0:
        return 1.0
    return (po - pe) / (1.0 - pe)


def main() -> int:
    parser = argparse.ArgumentParser(description="Tính IAA cho 2 file CVAT for video 1.1 XML.")
    parser.add_argument("--ann1", required=True)
    parser.add_argument("--ann2", required=True)
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--poly-px", type=float, default=15.0, help="Ngưỡng khoảng cách polyline để ghép cặp")
    args = parser.parse_args()

    f1, flick1 = load_frames(Path(args.ann1))
    f2, flick2 = load_frames(Path(args.ann2))
    all_frames = sorted(set(f1) | set(f2))

    tp_by_cls: Counter[str] = Counter()
    fp_by_cls: Counter[str] = Counter()
    fn_by_cls: Counter[str] = Counter()
    poly_dists: list[float] = []
    attr_pairs: list[tuple[str, str]] = []
    prev_id_map: dict[str, str] = {}
    id_switches = 0

    for fr in all_frames:
        objs1 = f1.get(fr, [])
        objs2 = f2.get(fr, [])
        used2 = set()

        for o1 in objs1:
            best_j, best_score = -1, -1.0
            for j, o2 in enumerate(objs2):
                if j in used2 or o2["label"] != o1["label"]:
                    continue
                if o1["tag"] == "polyline" and o2["tag"] == "polyline":
                    dist = polyline_mean_dist(o1["pts"], o2["pts"])
                    if dist <= args.poly_px:
                        sc = 1.0 / (1.0 + dist)
                        if sc > best_score:
                            best_j, best_score = j, sc
                else:
                    iou = bbox_iou(o1["bbox"], o2["bbox"])
                    if iou >= args.iou and iou > best_score:
                        best_j, best_score = j, iou

            if best_j >= 0:
                used2.add(best_j)
                o2 = objs2[best_j]
                tp_by_cls[o1["label"]] += 1
                if o1["tag"] == "polyline" and o2["tag"] == "polyline":
                    poly_dists.append(polyline_mean_dist(o1["pts"], o2["pts"]))
                for k in set(o1["attrs"]) & set(o2["attrs"]):
                    attr_pairs.append((f"{o1['label']}:{k}={o1['attrs'][k]}", f"{o2['label']}:{k}={o2['attrs'][k]}"))
                if o1["tid"] in prev_id_map and prev_id_map[o1["tid"]] != o2["tid"]:
                    id_switches += 1
                prev_id_map[o1["tid"]] = o2["tid"]
            else:
                fp_by_cls[o1["label"]] += 1

        for j, o2 in enumerate(objs2):
            if j not in used2:
                fn_by_cls[o2["label"]] += 1

    print(f"=== BÁO CÁO ĐỒNG THUẬN IAA ({Path(args.ann1).name} vs {Path(args.ann2).name}) ===")
    classes = sorted(set(tp_by_cls) | set(fp_by_cls) | set(fn_by_cls))
    tot_tp = sum(tp_by_cls.values())
    tot_fp = sum(fp_by_cls.values())
    tot_fn = sum(fn_by_cls.values())
    overall_f1 = (2 * tot_tp) / (2 * tot_tp + tot_fp + tot_fn) if (tot_tp + tot_fp + tot_fn) > 0 else 0.0

    for c in classes:
        tp, fp, fn = tp_by_cls[c], fp_by_cls[c], fn_by_cls[c]
        f1_c = (2 * tp) / (2 * tp + fp + fn) if (tp + fp + fn) > 0 else 0.0
        print(f"  - Lớp {c:15s}: F1 = {f1_c:.3f} (TP={tp}, FP={fp}, FN={fn})")

    mean_poly = (sum(poly_dists) / len(poly_dists)) if poly_dists else 0.0
    kappa = cohen_kappa(attr_pairs)
    print(f"\nF1 tổng (IoU>={args.iou}) : {overall_f1:.3f}")
    print(f"Độ lệch vạch TB (px)   : {mean_poly:.2f} px (đạt <= 5.0 px)")
    print(f"Cohen's kappa          : {f'{kappa:.3f}' if kappa is not None else 'N/A'} (tốt >= 0.80)")
    print(f"ID switch              : {id_switches}")
    print(f"Flicker (ann1 / ann2)  : {flick1} / {flick2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
