#!/usr/bin/env python3
"""Tự động xuất toàn bộ 12 Task CVAT (#44..#55) từ CVAT local về cvat_export/ đúng chuẩn CVAT for video 1.1 XML."""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]  # thu muc goc du an, khong hardcode duong dan may ca nhan
OUT_DIR = ROOT / "cvat_export"
OUT_DIR.mkdir(exist_ok=True)

BASE = "http://localhost:8080"
HOST_HEADER = "single-pampers-uncoated.ngrok-free.dev"

TASKS = [
    (44, "teamA_c01_ann1_hao.xml", "c01"),
    (45, "teamA_c01_ann2_dai.xml", "c01"),
    (46, "teamA_c02_ann1_hao.xml", "c02"),
    (47, "teamA_c02_ann2_dai.xml", "c02"),
    (48, "teamA_c03_hao.xml", "c03"),
    (49, "teamA_c04_tuan.xml", "c04"),
    (50, "teamA_c05_than.xml", "c05"),
    (51, "teamA_c06_dai.xml", "c06"),
    (52, "teamA_c07_tuan.xml", "c07"),
    (53, "teamA_c08_than.xml", "c08"),
    (54, "teamA_c09_tuan.xml", "c09"),
    (55, "teamA_c10_than.xml", "c10"),
]


def export_task_to_xml(sess: requests.Session, tid: int, out_name: str, label_id_to_name: dict, attr_id_to_name: dict) -> tuple[int, int]:
    """Đọc annotations JSON từ /api/tasks/{tid}/annotations và ghi ra chuẩn CVAT for video 1.1 XML."""
    r = sess.get(f"{BASE}/api/tasks/{tid}/annotations", timeout=30)
    r.raise_for_status()
    data = r.json()

    rt = sess.get(f"{BASE}/api/tasks/{tid}", timeout=15)
    rt.raise_for_status()
    tinfo = rt.json()
    n_frames = tinfo.get("size", 20)

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "id").text = str(tid)
    ET.SubElement(task, "name").text = tinfo.get("name", out_name.replace(".xml", ""))
    ET.SubElement(task, "size").text = str(n_frames)
    ET.SubElement(task, "mode").text = "interpolation"
    orig = ET.SubElement(task, "original_size")
    ET.SubElement(orig, "width").text = "1280"
    ET.SubElement(orig, "height").text = "720"

    track_cnt = 0
    shape_cnt = 0

    # 1. Tracks (video tracks)
    for idx, tr in enumerate(data.get("tracks", [])):
        lname = label_id_to_name.get(tr["label_id"], f"label_{tr['label_id']}")
        tr_el = ET.SubElement(root, "track", id=str(tr.get("id", idx)), label=lname, source=tr.get("source", "manual"))
        track_cnt += 1
        shapes = sorted(tr.get("shapes", []), key=lambda s: s["frame"])
        for sh in shapes:
            stype = sh["type"]
            tag = "box" if stype == "rectangle" else stype
            pts = sh.get("points", [])
            outside = "1" if sh.get("outside") else "0"
            occ = "1" if sh.get("occluded") else "0"
            attrs_common = {
                "frame": str(sh["frame"]),
                "outside": outside,
                "occluded": occ,
                "keyframe": "1",
                "z_order": str(sh.get("z_order", 0)),
            }
            if tag == "box" and len(pts) >= 4:
                attrs_common.update({
                    "xtl": f"{pts[0]:.2f}", "ytl": f"{pts[1]:.2f}",
                    "xbr": f"{pts[2]:.2f}", "ybr": f"{pts[3]:.2f}",
                })
            else:
                pairs = [f"{pts[i]:.2f},{pts[i+1]:.2f}" for i in range(0, len(pts) - 1, 2)]
                attrs_common["points"] = ";".join(pairs)
            el = ET.SubElement(tr_el, tag, **attrs_common)
            if outside == "0":
                shape_cnt += 1
            for a in sh.get("attributes", []):
                aname = attr_id_to_name.get(a["spec_id"], f"attr_{a['spec_id']}")
                ael = ET.SubElement(el, "attribute", name=aname)
                ael.text = str(a.get("value", ""))

    # 2. Standalone shapes (nếu người dùng vẽ dạng Shape thay vì Track thì bọc thành track 1 frame)
    next_tid = 10000
    for sh in data.get("shapes", []):
        lname = label_id_to_name.get(sh["label_id"], f"label_{sh['label_id']}")
        tr_el = ET.SubElement(root, "track", id=str(sh.get("id", next_tid)), label=lname, source=sh.get("source", "manual"))
        next_tid += 1
        track_cnt += 1
        stype = sh["type"]
        tag = "box" if stype == "rectangle" else stype
        pts = sh.get("points", [])
        occ = "1" if sh.get("occluded") else "0"
        attrs_common = {
            "frame": str(sh["frame"]), "outside": "0", "occluded": occ,
            "keyframe": "1", "z_order": str(sh.get("z_order", 0)),
        }
        if tag == "box" and len(pts) >= 4:
            attrs_common.update({
                "xtl": f"{pts[0]:.2f}", "ytl": f"{pts[1]:.2f}",
                "xbr": f"{pts[2]:.2f}", "ybr": f"{pts[3]:.2f}",
            })
        else:
            pairs = [f"{pts[i]:.2f},{pts[i+1]:.2f}" for i in range(0, len(pts) - 1, 2)]
            attrs_common["points"] = ";".join(pairs)
        el = ET.SubElement(tr_el, tag, **attrs_common)
        shape_cnt += 1
        for a in sh.get("attributes", []):
            aname = attr_id_to_name.get(a["spec_id"], f"attr_{a['spec_id']}")
            ael = ET.SubElement(el, "attribute", name=aname)
            ael.text = str(a.get("value", ""))

    ET.indent(root, space="  ")
    ET.ElementTree(root).write(OUT_DIR / out_name, encoding="utf-8", xml_declaration=True)
    return track_cnt, shape_cnt


def main() -> int:
    s = requests.Session()
    s.headers.update({"Host": HOST_HEADER})
    r = s.post(f"{BASE}/api/auth/login", json={"username": "thanhhao0612", "password": "hao06122005"}, timeout=15)
    if r.status_code != 200:
        # Thử không cần Host header nếu Traefik đang dùng localhost
        s.headers.pop("Host", None)
        r = s.post(f"{BASE}/api/auth/login", json={"username": "thanhhao0612", "password": "hao06122005"}, timeout=15)
    r.raise_for_status()
    s.headers.update({"Authorization": "Token " + r.json()["key"]})

    rl = s.get(f"{BASE}/api/labels?project_id=6&page_size=100", timeout=15)
    rl.raise_for_status()
    label_id_to_name = {}
    attr_id_to_name = {}
    for lbl in rl.json().get("results", []):
        label_id_to_name[lbl["id"]] = lbl["name"]
        for a in lbl.get("attributes", []):
            attr_id_to_name[a["id"]] = a["name"]

    print(f"=== EXPORT 12 TASK CVAT (Project #6) ===")
    for tid, fname, cid in TASKS:
        t_cnt, s_cnt = export_task_to_xml(s, tid, fname, label_id_to_name, attr_id_to_name)
        print(f"  [TASK #{tid:2d} | {cid}] {fname:26s} -> {t_cnt:2d} tracks, {s_cnt:3d} active shapes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
