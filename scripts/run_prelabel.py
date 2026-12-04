#!/usr/bin/env python3
"""Task 2: Pre-label đa lớp chuẩn xác cao (SegFormer-B1 Cityscapes 16:9 + YOLO11s + Crosswalk & Lane detector).
Chạy trên GPU RTX 3050 Ti, xuất đúng chuẩn CVAT for video 1.1 XML cho cả 5 lớp Road v2.0:
  1. drivable (polygon): SegFormer-B1 class 0 (road), eps=0.0018 bám sát mép đường & bánh xe
  2. crosswalk (polygon): phát hiện cụm vạch ngựa vằn trắng song song nằm trong vùng road
  3. lane (polyline): nối vạch sơn trắng/vàng trong vùng road theo phối cảnh
  4. traffic_light (bbox + color): SegFormer-B1 class 6 + YOLO11s class 9 + Cross-class NMS
  5. traffic_sign (bbox + sign_group): SegFormer-B1 class 7 + YOLO11s class 11 + Cross-class NMS
"""

import argparse
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, SegformerForSemanticSegmentation
from ultralytics import YOLO

CITYSCAPES_ROAD = 0
CITYSCAPES_TLIGHT = 6
CITYSCAPES_TSIGN = 7


def guess_light_color(img_bgr: np.ndarray, x1: float, y1: float, x2: float, y2: float) -> str:
    h_img, w_img = img_bgr.shape[:2]
    ix1, iy1 = max(0, int(x1)), max(0, int(y1))
    ix2, iy2 = min(w_img, int(x2)), min(h_img, int(y2))
    crop = img_bgr[iy1:iy2, ix1:ix2]
    if crop.size == 0 or crop.shape[0] < 6 or crop.shape[1] < 4:
        return "unknown"
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h = hsv.shape[0]
    third = max(1, h // 3)
    v_top = float(hsv[:third, :, 2].mean())
    v_mid = float(hsv[third : 2 * third, :, 2].mean())
    v_bot = float(hsv[2 * third :, :, 2].mean())
    mx = max(v_top, v_mid, v_bot)
    if mx < 95:
        return "unknown"
    if mx == v_top:
        return "red"
    if mx == v_bot:
        return "green"
    return "yellow"


def bbox_iou(b1: tuple[float, ...], b2: tuple[float, ...]) -> float:
    x1, y1 = max(b1[0], b2[0]), max(b1[1], b2[1])
    x2, y2 = min(b1[2], b2[2]), min(b1[3], b2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0


def extract_drivable_polygon(road_mask: np.ndarray) -> list[tuple[float, float]] | None:
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    clean = cv2.morphologyEx(road_mask, cv2.MORPH_OPEN, k)
    clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, k)
    contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 10000:
        return None
    eps = 0.0018 * cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, eps, True)
    pts = [(float(p[0][0]), float(p[0][1])) for p in approx]
    return pts if len(pts) >= 4 else None


def extract_crosswalk_polygon(img_bgr: np.ndarray, road_mask: np.ndarray) -> list[tuple[float, float]] | None:
    """Phát hiện vạch qua đường (zebra crosswalk): >= 3 mảng sơn trắng nằm cùng dải ngang trong vùng road."""
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    # Tương phản cục bộ để bắt vạch sơn trắng sáng hơn mặt đường xung quanh
    blur = cv2.GaussianBlur(gray, (51, 51), 0)
    diff = cv2.subtract(gray, blur)
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    low_sat = (hsv[:, :, 1] < 55).astype(np.uint8) * 255
    bright_mark = ((diff > 16) & (gray > 125)).astype(np.uint8) * 255
    mark = cv2.bitwise_and(cv2.bitwise_and(bright_mark, low_sat), road_mask)
    mark[: int(h * 0.55), :] = 0

    k = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 5))
    mark = cv2.morphologyEx(mark, cv2.MORPH_OPEN, k)
    num_labels, _, stats, centroids = cv2.connectedComponentsWithStats(mark, connectivity=8)

    stripes = []
    for idx in range(1, num_labels):
        x, y, bw, bh, area = stats[idx]
        if 35 <= bw <= 260 and 16 <= bh <= 140 and area >= 550:
            if area / float(bw * bh) >= 0.42:
                stripes.append((x, y, x + bw, y + bh, centroids[idx][1]))

    if len(stripes) < 3:
        return None

    # Gom các vạch có cùng dải tọa độ Y (chênh lệch tâm Y <= 55 px)
    best_group = []
    for s in stripes:
        grp = [t for t in stripes if abs(t[4] - s[4]) <= 55]
        if len(grp) > len(best_group):
            best_group = grp

    if len(best_group) < 3:
        return None

    x1 = min(g[0] for g in best_group)
    y1 = min(g[1] for g in best_group)
    x2 = max(g[2] for g in best_group)
    y2 = max(g[3] for g in best_group)
    if (x2 - x1) < 260:
        return None
    return [(float(x1), float(y1)), (float(x2), float(y1)), (float(x2), float(y2)), (float(x1), float(y2))]


def extract_tight_boxes(
    prob_map: np.ndarray,
    pred_map: np.ndarray,
    cls_id: int,
    prob_thr: float,
    min_w: int,
    min_h: int,
    max_w: int = 160,
    max_h: int = 160,
) -> list[tuple[tuple[float, float, float, float], float]]:
    mask = ((pred_map == cls_id) & (prob_map >= prob_thr)).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    out = []
    for idx in range(1, num_labels):
        x, y, w, h, area = stats[idx]
        if not (min_w <= w <= max_w and min_h <= h <= max_h):
            continue
        if area / float(w * h) < 0.35:
            continue
        score = float(prob_map[labels == idx].mean())
        out.append(((float(x), float(y), float(x + w), float(y + h)), score))
    return out


def cross_class_nms(
    candidates: list[tuple[str, tuple[float, float, float, float], float]],
    iou_thr: float = 0.25,
) -> list[tuple[str, tuple[float, float, float, float], float]]:
    candidates.sort(key=lambda x: x[2], reverse=True)
    kept = []
    for item in candidates:
        _, b, _ = item
        if all(bbox_iou(b, kb) < iou_thr for _, kb, _ in kept):
            kept.append(item)
    return kept


def extract_lane_polylines(img_bgr: np.ndarray, road_mask: np.ndarray) -> list[dict]:
    h, w = img_bgr.shape[:2]
    erode_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
    inner_road = cv2.erode(road_mask, erode_k)
    inner_road[: int(h * 0.50), :] = 0

    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    white = cv2.inRange(hsv, np.array([0, 0, 190]), np.array([180, 48, 255]))
    yellow = cv2.inRange(hsv, np.array([15, 75, 125]), np.array([36, 255, 255]))
    lane_mask = cv2.bitwise_and(cv2.bitwise_or(white, yellow), inner_road)

    edges = cv2.Canny(lane_mask, 55, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=38, minLineLength=50, maxLineGap=32)
    if lines is None:
        return []

    left_segs, right_segs = [], []
    for l in lines.reshape(-1, 4):
        x1, y1, x2, y2 = float(l[0]), float(l[1]), float(l[2]), float(l[3])
        if abs(x2 - x1) < 1e-3:
            continue
        slope = (y2 - y1) / (x2 - x1)
        if abs(slope) < 0.30 or abs(slope) > 3.5:
            continue
        length = math.hypot(x2 - x1, y2 - y1)
        if slope < 0:
            left_segs.append((x1, y1, x2, y2, length))
        else:
            right_segs.append((x1, y1, x2, y2, length))

    results = []
    for side_id, segs in [("left", left_segs), ("right", right_segs)]:
        if not segs:
            continue
        segs.sort(key=lambda s: s[4], reverse=True)
        top = segs[:3]
        pts_all = []
        for x1, y1, x2, y2, _ in top:
            pts_all.extend([(x1, y1), (x2, y2)])
        pts_all.sort(key=lambda p: p[1])
        ys = np.array([p[1] for p in pts_all])
        xs = np.array([p[0] for p in pts_all])
        if ys[-1] - ys[0] < 45:
            continue
        poly_coef = np.polyfit(ys, xs, 1)
        y_vals = np.linspace(ys[0], ys[-1], 4)
        poly_pts = [(float(np.clip(np.polyval(poly_coef, yv), 0, w - 1)), float(yv)) for yv in y_vals]

        sample_y = int(np.clip(y_vals[len(y_vals) // 2], 0, h - 1))
        sample_x = int(np.clip(poly_pts[len(poly_pts) // 2][0], 0, w - 1))
        patch = yellow[max(0, sample_y - 6) : sample_y + 6, max(0, sample_x - 6) : sample_x + 6]
        l_color = "yellow" if (patch.size > 0 and patch.mean() > 45) else "white"
        results.append({
            "side": side_id,
            "pts": poly_pts,
            "attrs": {"line_type": "solid", "color": l_color, "occluded": "false"},
        })
    return results


class SimpleIoUTracker:
    def __init__(self, start_id: int = 10):
        self.next_id = start_id
        self.last_boxes: dict[int, tuple[str, tuple[float, float, float, float], int]] = {}

    def match(self, frame_idx: int, label: str, boxes: list[tuple[float, float, float, float]]) -> list[tuple[int, tuple[float, float, float, float]]]:
        assigned = []
        used_tids = set()
        for b in boxes:
            best_tid, best_score = None, 0.0
            for tid, (tlbl, tb, tfr) in self.last_boxes.items():
                if tid in used_tids or tlbl != label or frame_idx - tfr > 4:
                    continue
                iou = bbox_iou(b, tb)
                cx1, cy1 = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                cx2, cy2 = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2
                dist = math.hypot(cx1 - cx2, cy1 - cy2)
                score = iou if iou >= 0.15 else (0.14 * max(0.0, 1.0 - dist / 80.0))
                if score > best_score and (iou >= 0.15 or dist <= 65.0):
                    best_tid, best_score = tid, score
            if best_tid is None:
                best_tid = self.next_id
                self.next_id += 1
            used_tids.add(best_tid)
            self.last_boxes[best_tid] = (label, b, frame_idx)
            assigned.append((best_tid, b))
        return assigned


def build_cvat_xml(clip_id: str, width: int, height: int, n_frames: int, tracks: dict) -> ET.ElementTree:
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = f"teamA_{clip_id}_prelabel"
    ET.SubElement(task, "size").text = str(n_frames)
    ET.SubElement(task, "mode").text = "interpolation"
    orig = ET.SubElement(task, "original_size")
    ET.SubElement(orig, "width").text = str(width)
    ET.SubElement(orig, "height").text = str(height)

    for tid, tdata in sorted(tracks.items(), key=lambda kv: int(kv[0])):
        tr_el = ET.SubElement(root, "track", id=str(tid), label=tdata["label"], source="auto")
        items = sorted(tdata["items"], key=lambda x: x["frame"])
        for it in items:
            if it["type"] == "box":
                x1, y1, x2, y2 = it["geom"]
                el = ET.SubElement(
                    tr_el, "box", frame=str(it["frame"]), outside="0", occluded="0", keyframe="1",
                    xtl=f"{x1:.2f}", ytl=f"{y1:.2f}", xbr=f"{x2:.2f}", ybr=f"{y2:.2f}", z_order="0",
                )
            else:
                pts_str = ";".join(f"{x:.2f},{y:.2f}" for x, y in it["geom"])
                el = ET.SubElement(
                    tr_el, it["type"], frame=str(it["frame"]), outside="0", occluded="0", keyframe="1",
                    points=pts_str, z_order="0",
                )
            for ak, av in it["attrs"].items():
                a_el = ET.SubElement(el, "attribute", name=ak)
                a_el.text = av

    ET.indent(root, space="  ")
    return ET.ElementTree(root)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-label 5 lớp chuẩn cao (SegFormer-B1 16:9 + YOLO11s + Crosswalk/Lane).")
    parser.add_argument("--frames", default="frames")
    parser.add_argument("--out", default="cvat_export")
    parser.add_argument("--preview", default="prelabel_preview")
    parser.add_argument("--seg-model", default="nvidia/segformer-b1-finetuned-cityscapes-1024-1024")
    parser.add_argument("--yolo-model", default="yolo11s.pt")
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[INIT] Device: {device} | SegFormer-B1 16:9 (576x1024) | YOLO11s: {args.yolo_model}")

    processor = AutoImageProcessor.from_pretrained(args.seg_model, size={"height": 576, "width": 1024})
    seg_model = SegformerForSemanticSegmentation.from_pretrained(args.seg_model).to(device).eval()
    yolo = YOLO(args.yolo_model)

    frames_root = Path(args.frames)
    out_dir = Path(args.out)
    prev_dir = Path(args.preview)
    out_dir.mkdir(parents=True, exist_ok=True)
    prev_dir.mkdir(parents=True, exist_ok=True)

    grand_tracks = 0
    grand_shapes = 0

    for i in range(1, 11):
        cid = f"c{i:02d}"
        imgs = sorted((frames_root / cid).glob("*.jpg"))
        if not imgs:
            continue

        tracks: dict[int, dict] = {}
        tracker = SimpleIoUTracker(start_id=10)
        width, height = 1280, 720

        for f_idx, img_path in enumerate(imgs):
            img_bgr = cv2.imread(str(img_path))
            if img_bgr is None:
                continue
            height, width = img_bgr.shape[:2]
            img_rgb = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))

            inputs = processor(images=img_rgb, return_tensors="pt").to(device)
            with torch.no_grad():
                outputs = seg_model(**inputs)
                logits = torch.nn.functional.interpolate(
                    outputs.logits, size=(height, width), mode="bilinear", align_corners=False
                )
                probs = torch.softmax(logits, dim=1)[0]
                max_probs, pred_t = probs.max(dim=0)
                pred = pred_t.cpu().numpy().astype(np.uint8)
                prob_map = max_probs.cpu().numpy()

            # 1a. drivable (Track ID = 1)
            road_mask = ((pred == CITYSCAPES_ROAD) & (prob_map >= 0.65)).astype(np.uint8) * 255
            drivable_pts = extract_drivable_polygon(road_mask)
            if drivable_pts:
                tracks.setdefault(1, {"label": "drivable", "items": []})["items"].append({
                    "frame": f_idx, "type": "polygon", "geom": drivable_pts, "attrs": {"occluded": "false"}
                })

            # 1b. crosswalk (Track ID = 4)
            cw_pts = extract_crosswalk_polygon(img_bgr, road_mask)
            if cw_pts:
                tracks.setdefault(4, {"label": "crosswalk", "items": []})["items"].append({
                    "frame": f_idx, "type": "polygon", "geom": cw_pts, "attrs": {"occluded": "false"}
                })

            # 1c. lane polylines (Track ID = 2 left, 3 right)
            for ln in extract_lane_polylines(img_bgr, road_mask):
                tid = 2 if ln["side"] == "left" else 3
                tracks.setdefault(tid, {"label": "lane", "items": []})["items"].append({
                    "frame": f_idx, "type": "polyline", "geom": ln["pts"], "attrs": ln["attrs"]
                })

            # 1d. traffic_light & traffic_sign (SegFormer-B1 + YOLO11s + Cross-class NMS)
            candidates: list[tuple[str, tuple[float, float, float, float], float]] = []
            for b, sc in extract_tight_boxes(prob_map, pred, CITYSCAPES_TLIGHT, prob_thr=0.70, min_w=10, min_h=14, max_w=90, max_h=140):
                candidates.append(("traffic_light", b, sc))
            for b, sc in extract_tight_boxes(prob_map, pred, CITYSCAPES_TSIGN, prob_thr=0.66, min_w=14, min_h=14, max_w=150, max_h=150):
                candidates.append(("traffic_sign", b, sc))

            yres = yolo.predict(img_bgr, classes=[9, 11], conf=0.38, verbose=False, device=0 if device == "cuda" else "cpu")[0]
            if yres.boxes is not None and len(yres.boxes) > 0:
                for box, cls_id, cf in zip(
                    yres.boxes.xyxy.cpu().numpy(),
                    yres.boxes.cls.cpu().numpy().astype(int),
                    yres.boxes.conf.cpu().numpy(),
                ):
                    b = tuple(float(v) for v in box)
                    lbl = "traffic_light" if cls_id == 9 else "traffic_sign"
                    candidates.append((lbl, b, float(cf) + 0.15))

            kept = cross_class_nms(candidates, iou_thr=0.25)
            tl_boxes = [b for lbl, b, _ in kept if lbl == "traffic_light"]
            ts_boxes = [b for lbl, b, _ in kept if lbl == "traffic_sign"]

            for tid, b in tracker.match(f_idx, "traffic_light", tl_boxes):
                col = guess_light_color(img_bgr, *b)
                tracks.setdefault(tid, {"label": "traffic_light", "items": []})["items"].append({
                    "frame": f_idx, "type": "box", "geom": b, "attrs": {"color": col, "occluded": "false"}
                })

            for tid, b in tracker.match(f_idx, "traffic_sign", ts_boxes):
                tracks.setdefault(tid, {"label": "traffic_sign", "items": []})["items"].append({
                    "frame": f_idx, "type": "box", "geom": b, "attrs": {"sign_group": "cam", "occluded": "false"}
                })

            if f_idx == len(imgs) // 2:
                vis = img_bgr.copy()
                if drivable_pts:
                    overlay = vis.copy()
                    pts_arr = np.array(drivable_pts, dtype=np.int32)
                    cv2.fillPoly(overlay, [pts_arr], (180, 60, 180))
                    vis = cv2.addWeighted(overlay, 0.25, vis, 0.75, 0)
                    cv2.polylines(vis, [pts_arr], True, (220, 120, 255), 2)
                if cw_pts:
                    cw_arr = np.array(cw_pts, dtype=np.int32)
                    cv2.polylines(vis, [cw_arr], True, (80, 80, 255), 3)
                    cv2.putText(vis, "#4 crosswalk", (int(cw_pts[0][0]), max(18, int(cw_pts[0][1]) - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (80, 80, 255), 2)
                for tid, td in tracks.items():
                    for it in td["items"]:
                        if it["frame"] != f_idx:
                            continue
                        if it["type"] == "box":
                            x1, y1, x2, y2 = [int(v) for v in it["geom"]]
                            c = (0, 255, 0) if td["label"] == "traffic_light" else (0, 165, 255)
                            cv2.rectangle(vis, (x1, y1), (x2, y2), c, 2)
                            cv2.putText(vis, f"#{tid} {td['label']}", (x1, max(16, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 2)
                        elif it["type"] == "polyline":
                            pts = np.array(it["geom"], dtype=np.int32)
                            cv2.polylines(vis, [pts], False, (255, 200, 0), 3)
                cv2.imwrite(str(prev_dir / f"{cid}_midframe_prelabel.jpg"), vis)

        xml_path = out_dir / f"teamA_{cid}_prelabel.xml"
        build_cvat_xml(cid, width, height, len(imgs), tracks).write(xml_path, encoding="utf-8", xml_declaration=True)

        cnt_by_lbl = {}
        n_sh = 0
        for td in tracks.values():
            cnt_by_lbl[td["label"]] = cnt_by_lbl.get(td["label"], 0) + 1
            n_sh += len(td["items"])
        grand_tracks += len(tracks)
        grand_shapes += n_sh
        print(f"[PRELABEL-B1+Y11] {cid}: {len(tracks):2d} tracks | {n_sh:3d} shapes | {cnt_by_lbl}")

    print(f"\n=== HOÀN TẤT PRE-LABEL SEGFORMER-B1 + YOLO11S: {grand_tracks} tracks / {grand_shapes} shapes ===")
    return 0


# Dam bao in duoc tieng Viet tren console Windows (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    sys.exit(main())
