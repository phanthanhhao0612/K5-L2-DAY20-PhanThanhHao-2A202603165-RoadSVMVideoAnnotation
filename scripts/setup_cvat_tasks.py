#!/usr/bin/env python3
"""Tự động tạo Project, tạo 12 Task CVAT (2 overlap x 2 annotator + 8 clip riêng),
upload 20 frame/task, nạp sẵn file pre-label CVAT XML 1.1 và gán Job cho 4 thành viên.

Cách dùng:
    python scripts/setup_cvat_tasks.py --url http://localhost:8080 --user <ADMIN_USER> --password <ADMIN_PASS>
"""

import argparse
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]  # thu muc goc du an, khong hardcode duong dan may ca nhan
FRAMES_DIR = ROOT / "frames"
XML_DIR = ROOT / "cvat_export"

# 5 lớp Road v2.0 + thuộc tính theo Guideline v0
LABELS_SPEC = [
    {
        "name": "drivable",
        "color": "#a855f7",
        "type": "polygon",
        "attributes": [
            {"name": "occluded", "mutable": True, "input_type": "select", "default_value": "false", "values": ["false", "true"]},
        ],
    },
    {
        "name": "lane",
        "color": "#38bdf8",
        "type": "polyline",
        "attributes": [
            {"name": "line_type", "mutable": True, "input_type": "select", "default_value": "solid", "values": ["solid", "dashed", "double"]},
            {"name": "color", "mutable": True, "input_type": "select", "default_value": "white", "values": ["white", "yellow"]},
            {"name": "occluded", "mutable": True, "input_type": "select", "default_value": "false", "values": ["false", "true"]},
        ],
    },
    {
        "name": "crosswalk",
        "color": "#f43f5e",
        "type": "polygon",
        "attributes": [
            {"name": "occluded", "mutable": True, "input_type": "select", "default_value": "false", "values": ["false", "true"]},
        ],
    },
    {
        "name": "traffic_light",
        "color": "#22c55e",
        "type": "rectangle",
        "attributes": [
            {"name": "color", "mutable": True, "input_type": "select", "default_value": "unknown", "values": ["red", "yellow", "green", "unknown"]},
            {"name": "occluded", "mutable": True, "input_type": "select", "default_value": "false", "values": ["false", "true"]},
        ],
    },
    {
        "name": "traffic_sign",
        "color": "#f59e0b",
        "type": "rectangle",
        "attributes": [
            {"name": "sign_group", "mutable": True, "input_type": "select", "default_value": "cam", "values": ["cam", "nguy_hiem", "hieu_lenh", "chi_dan", "phu"]},
            {"name": "occluded", "mutable": True, "input_type": "select", "default_value": "false", "values": ["false", "true"]},
        ],
    },
]

# Phân bổ 12 task cho 4 thành viên (2 overlap x 2 annotator + 8 clip riêng)
TASK_PLAN = [
    ("teamA_c01_ann1_hao", "c01", "thanhhao0612"),
    ("teamA_c01_ann2_dai", "c01", "nguyendai"),
    ("teamA_c02_ann1_hao", "c02", "thanhhao0612"),
    ("teamA_c02_ann2_dai", "c02", "nguyendai"),
    ("teamA_c03_hao", "c03", "thanhhao0612"),
    ("teamA_c04_hao", "c04", "thanhhao0612"),
    ("teamA_c05_hao", "c05", "thanhhao0612"),
    ("teamA_c06_dai", "c06", "nguyendai"),
    ("teamA_c07_dai", "c07", "nguyendai"),
    ("teamA_c08_dai", "c08", "nguyendai"),
    ("teamA_c09_tuan", "c09", "daoquangtuan"),
    ("teamA_c10_than", "c10", "nguyenthanhthan"),
]

TEAM_NEW_USERS = [
    ("nguyendai", "Nguyen", "Dai", "nguyendai@lab20.local", "Lab20@12345"),
    ("daoquangtuan", "Dao", "Quang Tuan", "daoquangtuan@lab20.local", "Lab20@12345"),
    ("nguyenthanhthan", "Nguyen", "Thanh Than", "nguyenthanhthan@lab20.local", "Lab20@12345"),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Tạo 12 task CVAT, upload 20 frame + pre-label XML và gán job.")
    parser.add_argument("--url", default="http://localhost:8080")
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--project", default="Lab20_Road_SVM")
    args = parser.parse_args()

    base = args.url.rstrip("/")
    sess = requests.Session()
    r = sess.post(f"{base}/api/auth/login", json={"username": args.user, "password": args.password}, timeout=10)
    if r.status_code != 200:
        print(f"[ERROR] Đăng nhập CVAT thất bại ({r.status_code}): {r.text[:200]}")
        return 1
    token = r.json().get("key")
    sess.headers.update({"Authorization": f"Token {token}"})
    print(f"[OK] Đăng nhập CVAT thành công với user '{args.user}'.")

    # Đăng ký thêm tài khoản cho 3 thành viên còn lại nếu chưa có
    for uname, fn, ln, email, pwd in TEAM_NEW_USERS:
        requests.post(
            f"{base}/api/auth/register",
            json={
                "username": uname,
                "first_name": fn,
                "last_name": ln,
                "email": email,
                "password1": pwd,
                "password2": pwd,
            },
            timeout=10,
        )

    # Lấy danh sách user hiện có trên CVAT để gán job
    users_map = {}
    ru = sess.get(f"{base}/api/users?page_size=100", timeout=10)
    if ru.status_code == 200:
        for u in ru.json().get("results", []):
            users_map[u["username"].lower()] = u["id"]
    print(f"[INFO] Users hiện có trên CVAT: {list(users_map.keys())}")

    # Tạo hoặc lấy Project
    proj_id = None
    rp = sess.get(f"{base}/api/projects?search={args.project}", timeout=10)
    if rp.status_code == 200:
        for p in rp.json().get("results", []):
            if p["name"] == args.project:
                proj_id = p["id"]
                break
    if proj_id is None:
        cp = sess.post(f"{base}/api/projects", json={"name": args.project, "labels": LABELS_SPEC}, timeout=15)
        if cp.status_code not in (200, 201):
            print(f"[ERROR] Tạo project thất bại: {cp.status_code} {cp.text[:300]}")
            return 1
        proj_id = cp.json()["id"]
        print(f"[OK] Đã tạo Project '{args.project}' (id={proj_id}) với 5 lớp Road v2.0.")
    else:
        print(f"[OK] Dùng Project sẵn có '{args.project}' (id={proj_id}).")

    created_summary = []
    for task_name, cid, owner_key in TASK_PLAN:
        imgs = sorted((FRAMES_DIR / cid).glob("*.jpg"))
        if len(imgs) != 20:
            print(f"[SKIP] {task_name}: không đủ 20 frame.")
            continue

        # 1. Tạo Task
        assignee_id = users_map.get(owner_key)
        payload = {"name": task_name, "project_id": proj_id}
        if assignee_id:
            payload["assignee_id"] = assignee_id
        rt = sess.post(f"{base}/api/tasks", json=payload, timeout=15)
        if rt.status_code not in (200, 201):
            print(f"[ERR] Tạo task {task_name}: {rt.status_code} {rt.text[:200]}")
            continue
        tid = rt.json()["id"]

        # 2. Upload 20 frame
        files = []
        opened = []
        for idx, p in enumerate(imgs):
            fh = p.open("rb")
            opened.append(fh)
            files.append((f"client_files[{idx}]", (p.name, fh, "image/jpeg")))
        data_fields = {"image_quality": "85", "sorting_method": "lexicographical"}
        rd = sess.post(f"{base}/api/tasks/{tid}/data", data=data_fields, files=files, timeout=60)
        for fh in opened:
            fh.close()
        if rd.status_code not in (200, 201, 202):
            print(f"[ERR] Upload frames cho {task_name} (id={tid}): {rd.status_code} {rd.text[:200]}")
            continue

        # Chờ CVAT xử lý xong dữ liệu (tạo job)
        job_id = None
        for _ in range(30):
            time.sleep(1.0)
            rj = sess.get(f"{base}/api/jobs?task_id={tid}", timeout=10)
            if rj.status_code == 200 and rj.json().get("results"):
                job_id = rj.json()["results"][0]["id"]
                break

        # Gán assignee cho job nếu có user
        if job_id and assignee_id:
            sess.patch(f"{base}/api/jobs/{job_id}", json={"assignee": assignee_id}, timeout=10)

        # 3. Upload pre-label XML (CVAT 1.1)
        xml_path = XML_DIR / f"teamA_{cid}_prelabel.xml"
        prelabel_status = "no_xml"
        if xml_path.exists():
            with xml_path.open("rb") as xf:
                ra = sess.put(
                    f"{base}/api/tasks/{tid}/annotations?format=CVAT%201.1",
                    files={"annotation_file": (xml_path.name, xf, "application/xml")},
                    timeout=30,
                )
            if ra.status_code in (200, 201, 202):
                prelabel_status = "OK"
            else:
                prelabel_status = f"ERR({ra.status_code})"

        created_summary.append((tid, job_id, task_name, owner_key, prelabel_status))
        print(f"[TASK #{tid:2d} | JOB #{str(job_id):>3s}] {task_name:22s} | owner={owner_key:4s} | prelabel={prelabel_status}")

    print(f"\n=== HOÀN TẤT TẠO {len(created_summary)} TASK CVAT ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
