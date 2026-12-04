#!/usr/bin/env python3
"""Tạo giao diện HTML tương tác cho từng clip (c01.html .. c10.html + index.html)
để cả nhóm mở trực tiếp trên trình duyệt (file://), xem 20 frame, kiểm tra/sửa/vẽ thêm nhãn
(box, polyline, polygon), đổi Track ID & thuộc tính, và Export lại đúng chuẩn CVAT for video 1.1 XML.

Cách dùng:
    python scripts/build_review_html.py
"""

import csv
import json
import xml.etree.ElementTree as ET
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # thu muc goc du an, khong hardcode duong dan may ca nhan
FRAMES_DIR = ROOT / "frames"
XML_DIR = ROOT / "cvat_export"
SOURCES_CSV = ROOT / "data" / "sources.csv"
OUT_DIR = ROOT / "review_html"
OUT_DIR.mkdir(exist_ok=True)

OWNERS_R1 = {
    "c01": "Hào & Đại (Overlap 1)",
    "c02": "Hào & Đại (Overlap 2)",
    "c03": "Phan Thanh Hào",
    "c04": "Phan Thanh Hào",
    "c05": "Phan Thanh Hào",
    "c06": "Nguyễn Đại",
    "c07": "Nguyễn Đại",
    "c08": "Nguyễn Đại",
    "c09": "Đào Quang Tuấn (Test Pre-label)",
    "c10": "Nguyễn Thanh Thản",
}


def load_xml_shapes(xml_path: Path) -> list[dict]:
    if not xml_path.exists():
        return []
    tree = ET.parse(xml_path)
    root = tree.getroot()
    shapes = []
    for tr in root.findall(".//track"):
        tid = int(tr.attrib["id"])
        label = tr.attrib["label"]
        for elem in tr:
            if elem.tag not in ("box", "polygon", "polyline"):
                continue
            if elem.attrib.get("outside", "0") == "1":
                continue
            fr = int(elem.attrib["frame"])
            attrs = {a.attrib["name"]: (a.text or "").strip() for a in elem.findall("attribute")}
            if elem.tag == "box":
                pts = [
                    [float(elem.attrib["xtl"]), float(elem.attrib["ytl"])],
                    [float(elem.attrib["xbr"]), float(elem.attrib["ybr"])],
                ]
            else:
                pts = []
                for p in elem.attrib.get("points", "").split(";"):
                    if "," in p:
                        x, y = p.split(",", 1)
                        pts.append([float(x), float(y)])
            shapes.append({
                "tid": tid,
                "label": label,
                "type": elem.tag,
                "frame": fr,
                "pts": pts,
                "attrs": attrs,
            })
    return shapes


CLIP_HTML_TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Review & Sửa nhãn · __CLIP_ID__ (__SCENE__)</title>
<style>
  :root { --bg:#0f172a; --panel:#1e293b; --line:#334155; --fg:#f1f5f9; --muted:#94a3b8; --accent:#38bdf8; --ok:#22c55e; --warn:#f59e0b; --err:#ef4444; }
  * { box-sizing:border-box; }
  body { margin:0; font:14px/1.45 system-ui,sans-serif; background:var(--bg); color:var(--fg); display:flex; flex-direction:column; height:100vh; overflow:hidden; }
  header { background:#111827; border-bottom:1px solid var(--line); padding:8px 14px; display:flex; align-items:center; gap:12px; flex-wrap:wrap; }
  header a { color:var(--accent); text-decoration:none; font-weight:600; }
  header h1 { margin:0; font-size:16px; }
  .badge { background:#1e3a5f; color:#93c5fd; padding:2px 8px; border-radius:999px; font-size:12px; font-weight:600; }
  .badge.ov { background:#7f1d1d; color:#fca5a5; }
  .spacer { flex:1; }
  button, select, input { font:inherit; color:var(--fg); background:#0f172a; border:1px solid var(--line); border-radius:6px; padding:5px 10px; }
  button { cursor:pointer; background:#1e293b; font-weight:600; }
  button:hover { border-color:var(--accent); }
  button.primary { background:#0284c7; border-color:#0284c7; color:#fff; }
  button.ok { background:#15803d; border-color:#15803d; color:#fff; }
  button.danger { background:#b91c1c; border-color:#b91c1c; color:#fff; }
  button.active { background:#0284c7; border-color:#38bdf8; color:#fff; }

  .workspace { flex:1; display:grid; grid-template-columns: 1fr 330px; min-height:0; }
  .stage-wrap { display:flex; flex-direction:column; min-height:0; background:#020617; }
  .toolbar { padding:8px 12px; background:var(--panel); border-bottom:1px solid var(--line); display:flex; flex-wrap:wrap; gap:6px; align-items:center; }
  .canvas-box { flex:1; position:relative; display:flex; align-items:center; justify-content:center; overflow:auto; padding:8px; }
  canvas { max-width:100%; max-height:100%; border:1px solid var(--line); cursor:crosshair; background:#000; }
  .timeline { padding:8px 14px; background:var(--panel); border-top:1px solid var(--line); display:flex; align-items:center; gap:10px; }
  .timeline input[type=range] { flex:1; padding:0; }
  .thumbs { display:flex; gap:4px; padding:6px 12px; background:#0b1220; border-top:1px solid var(--line); overflow-x:auto; }
  .thumb { position:relative; cursor:pointer; border:2px solid transparent; border-radius:4px; overflow:hidden; flex:0 0 auto; }
  .thumb.cur { border-color:var(--accent); }
  .thumb img { height:42px; display:block; }
  .thumb span { position:absolute; bottom:0; right:0; background:rgba(0,0,0,.75); font-size:10px; padding:0 4px; }
  .thumb .dot { position:absolute; top:2px; left:2px; width:7px; height:7px; border-radius:50%; background:var(--ok); }

  aside { background:var(--panel); border-left:1px solid var(--line); display:flex; flex-direction:column; min-height:0; }
  .sec { padding:10px 12px; border-bottom:1px solid var(--line); }
  .sec h3 { margin:0 0 8px; font-size:13px; text-transform:uppercase; letter-spacing:.05em; color:var(--accent); }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:6px; }
  .list { flex:1; overflow-y:auto; padding:8px 12px; }
  .item { background:#0f172a; border:1px solid var(--line); border-radius:6px; padding:7px 9px; margin-bottom:6px; cursor:pointer; }
  .item.sel { border-color:var(--accent); background:#172554; }
  .item .top { display:flex; justify-content:space-between; font-weight:600; font-size:13px; }
  .item .sub { font-size:12px; color:var(--muted); margin-top:2px; }
  .help { font-size:12px; color:var(--muted); line-height:1.4; }
  label.fld { display:block; font-size:12px; color:var(--muted); margin:5px 0 2px; }
</style>
</head>
<body>
<header>
  <a href="index.html">← Danh sách 10 clip</a>
  <h1>Clip __CLIP_ID__</h1>
  <span class="badge">__SCENE__ · __COND__</span>
  __OVERLAP_BADGE__
  <span class="badge">Phụ trách R1: __OWNER__</span>
  <div class="spacer"></div>
  <label style="font-size:12px;color:var(--muted)">Người gán:
    <select id="annotatorSel">
      <option value="ann1_hao">Phan Thanh Hào (ann1)</option>
      <option value="ann2_dai">Nguyễn Đại (ann2)</option>
      <option value="r2_tuan">Đào Quang Tuấn</option>
      <option value="r2_than">Nguyễn Thanh Thản</option>
      <option value="gold">team-gold</option>
    </select>
  </label>
  <input type="file" id="importXml" accept=".xml" style="display:none">
  <button onclick="document.getElementById('importXml').click()">Nạp XML</button>
  <button class="ok" onclick="exportCVAT()">Export CVAT XML 1.1</button>
</header>

<div class="workspace">
  <div class="stage-wrap">
    <div class="toolbar">
      <button id="toolSelect" class="active" onclick="setTool('select')">Chọn / Sửa (V)</button>
      <button id="toolBox" onclick="setTool('box')">Vẽ BBox (B)</button>
      <button id="toolPoly" onclick="setTool('polyline')">Vẽ Polyline (L)</button>
      <button id="toolGon" onclick="setTool('polygon')">Vẽ Polygon (P)</button>
      <select id="newLabel">
        <option value="traffic_light">traffic_light (BBox)</option>
        <option value="traffic_sign">traffic_sign (BBox)</option>
        <option value="lane">lane (Polyline)</option>
        <option value="drivable">drivable (Polygon)</option>
        <option value="crosswalk">crosswalk (Polygon)</option>
      </select>
      <button onclick="finishPoly()" title="Hoàn tất vẽ polyline/polygon (Enter)">Xong nét (Enter)</button>
      <button onclick="copyToNextFrame()" title="Nhân bản nhãn đang chọn sang frame kế tiếp (N)">Chép → Frame sau (N)</button>
      <button onclick="propagateSelected()" title="Nhân bản nhãn đang chọn tới tất cả frame còn lại">Chép → Hết clip</button>
      <button class="danger" onclick="deleteSelected()" title="Xóa nhãn đang chọn (Del)">Xóa (Del)</button>
    </div>

    <div class="canvas-box">
      <canvas id="cv" width="1280" height="720"></canvas>
    </div>

    <div class="timeline">
      <button onclick="stepFrame(-1)">◀ Trước (←)</button>
      <button id="playBtn" onclick="togglePlay()">▶ Phát 5fps</button>
      <button onclick="stepFrame(1)">Sau (→) ▶</button>
      <input type="range" id="frameSlider" min="0" max="19" value="0" oninput="goFrame(+this.value)">
      <b id="frameInfo" style="min-width:110px;text-align:right">Frame 1 / 20</b>
    </div>
    <div class="thumbs" id="thumbs"></div>
  </div>

  <aside>
    <div class="sec">
      <h3>Thuộc tính nhãn đang chọn</h3>
      <div id="propEmpty" class="help">Bấm vào 1 nhãn trên ảnh hoặc danh sách bên dưới để sửa Track ID, lớp hoặc thuộc tính.</div>
      <div id="propForm" style="display:none">
        <div class="grid2">
          <div>
            <label class="fld">Track ID</label>
            <input type="number" id="pTid" min="0" style="width:100%" onchange="updateSelectedProp()">
          </div>
          <div>
            <label class="fld">Lớp (label)</label>
            <select id="pLabel" style="width:100%" onchange="updateSelectedProp()">
              <option value="traffic_light">traffic_light</option>
              <option value="traffic_sign">traffic_sign</option>
              <option value="lane">lane</option>
              <option value="drivable">drivable</option>
              <option value="crosswalk">crosswalk</option>
            </select>
          </div>
        </div>
        <div class="grid2">
          <div>
            <label class="fld">occluded</label>
            <select id="pOcc" style="width:100%" onchange="updateSelectedProp()">
              <option value="false">false</option>
              <option value="true">true</option>
            </select>
          </div>
          <div id="wrapColor">
            <label class="fld">color (đèn/vạch)</label>
            <select id="pColor" style="width:100%" onchange="updateSelectedProp()">
              <option value="">(trống)</option>
              <option value="red">red</option>
              <option value="yellow">yellow</option>
              <option value="green">green</option>
              <option value="unknown">unknown</option>
              <option value="white">white</option>
            </select>
          </div>
        </div>
        <div class="grid2">
          <div id="wrapSign">
            <label class="fld">sign_group</label>
            <select id="pSign" style="width:100%" onchange="updateSelectedProp()">
              <option value="">(trống)</option>
              <option value="cam">cam</option>
              <option value="nguy_hiem">nguy_hiem</option>
              <option value="hieu_lenh">hieu_lenh</option>
              <option value="chi_dan">chi_dan</option>
              <option value="phu">phu</option>
            </select>
          </div>
          <div id="wrapLine">
            <label class="fld">line_type</label>
            <select id="pLine" style="width:100%" onchange="updateSelectedProp()">
              <option value="">(trống)</option>
              <option value="solid">solid</option>
              <option value="dashed">dashed</option>
              <option value="double">double</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <div class="sec" style="display:flex;justify-content:space-between;align-items:center">
      <h3 style="margin:0">Nhãn tại Frame hiện tại (<span id="cntCur">0</span>)</h3>
      <button style="font-size:11px;padding:3px 7px" onclick="resetPrelabel()">Khôi phục Pre-label</button>
    </div>
    <div class="list" id="shapeList"></div>

    <div class="sec help">
      <b>Phím tắt:</b> <code>←/→</code> chuyển frame · <code>V</code> chọn · <code>B</code> vẽ BBox · <code>L</code> vẽ Polyline · <code>P</code> vẽ Polygon · <code>Enter</code> xong nét · <code>N</code> chép sang frame sau · <code>Del</code> xóa. Tự lưu vào trình duyệt.
    </div>
  </aside>
</div>

<script>
const CLIP_ID = __CLIP_ID_JSON__;
const FRAMES = __FRAMES_JSON__;
const INITIAL_SHAPES = __SHAPES_JSON__;
const STORAGE_KEY = "lab20_v4_shapes_" + CLIP_ID;

const COLORS = {
  traffic_light: "#22c55e",
  traffic_sign: "#f59e0b",
  lane: "#38bdf8",
  drivable: "#a855f7",
  crosswalk: "#f43f5e",
};

let shapes = [];
try {
  const saved = localStorage.getItem(STORAGE_KEY);
  shapes = saved ? JSON.parse(saved) : JSON.parse(JSON.stringify(INITIAL_SHAPES));
} catch(e) {
  shapes = JSON.parse(JSON.stringify(INITIAL_SHAPES));
}

let curFrame = 0;
let tool = "select";
let selectedIdx = -1;
let drawingBox = null;
let drawingPoly = [];
let playTimer = null;

const cv = document.getElementById("cv");
const ctx = cv.getContext("2d");
const imgs = FRAMES.map(src => { const im = new Image(); im.src = src; return im; });

function saveLocal() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(shapes)); } catch(e) {}
  renderThumbs();
}

function nextTrackId() {
  let mx = 0;
  shapes.forEach(s => { if (s.tid > mx) mx = s.tid; });
  return mx + 1;
}

function setTool(t) {
  tool = t;
  drawingBox = null;
  drawingPoly = [];
  ["Select","Box","Poly","Gon"].forEach(n => document.getElementById("tool"+n).classList.remove("active"));
  const map = {select:"Select", box:"Box", polyline:"Poly", polygon:"Gon"};
  document.getElementById("tool"+map[t]).classList.add("active");
  if (t === "polyline") document.getElementById("newLabel").value = "lane";
  if (t === "polygon" && !["drivable","crosswalk"].includes(document.getElementById("newLabel").value)) {
    document.getElementById("newLabel").value = "drivable";
  }
  draw();
}

function getCanvasPt(evt) {
  const r = cv.getBoundingClientRect();
  return [(evt.clientX - r.left) * (cv.width / r.width), (evt.clientY - r.top) * (cv.height / r.height)];
}

cv.addEventListener("mousedown", evt => {
  const [x, y] = getCanvasPt(evt);
  if (tool === "select") {
    selectedIdx = findHit(x, y);
    renderSide();
    draw();
  } else if (tool === "box") {
    drawingBox = [x, y, x, y];
  } else if (tool === "polyline" || tool === "polygon") {
    drawingPoly.push([x, y]);
    draw();
  }
});

cv.addEventListener("mousemove", evt => {
  if (tool === "box" && drawingBox) {
    const [x, y] = getCanvasPt(evt);
    drawingBox[2] = x; drawingBox[3] = y;
    draw();
  }
});

cv.addEventListener("mouseup", evt => {
  if (tool === "box" && drawingBox) {
    const [x1, y1, x2, y2] = drawingBox;
    drawingBox = null;
    if (Math.abs(x2 - x1) >= 6 && Math.abs(y2 - y1) >= 6) {
      const lbl = document.getElementById("newLabel").value;
      const attrs = { occluded: "false" };
      if (lbl === "traffic_light") attrs.color = "unknown";
      if (lbl === "traffic_sign") attrs.sign_group = "cam";
      shapes.push({
        tid: nextTrackId(), label: lbl, type: "box", frame: curFrame,
        pts: [[Math.min(x1,x2), Math.min(y1,y2)], [Math.max(x1,x2), Math.max(y1,y2)]],
        attrs
      });
      selectedIdx = shapes.length - 1;
      saveLocal(); renderSide(); draw();
    }
  }
});

cv.addEventListener("dblclick", () => { if (tool === "polyline" || tool === "polygon") finishPoly(); });

function finishPoly() {
  if (drawingPoly.length < 2) { drawingPoly = []; draw(); return; }
  const lbl = document.getElementById("newLabel").value;
  const attrs = { occluded: "false" };
  if (lbl === "lane") { attrs.line_type = "solid"; attrs.color = "white"; }
  shapes.push({
    tid: nextTrackId(), label: lbl, type: tool === "polygon" ? "polygon" : "polyline",
    frame: curFrame, pts: drawingPoly.slice(), attrs
  });
  drawingPoly = [];
  selectedIdx = shapes.length - 1;
  saveLocal(); renderSide(); draw();
}

function findHit(x, y) {
  for (let i = shapes.length - 1; i >= 0; i--) {
    const s = shapes[i];
    if (s.frame !== curFrame) continue;
    if (s.type === "box") {
      const [[x1,y1],[x2,y2]] = s.pts;
      if (x >= x1-6 && x <= x2+6 && y >= y1-6 && y <= y2+6) return i;
    } else {
      for (const [px, py] of s.pts) {
        if (Math.hypot(px - x, py - y) <= 14) return i;
      }
      const xs = s.pts.map(p=>p[0]), ys = s.pts.map(p=>p[1]);
      if (x >= Math.min(...xs) && x <= Math.max(...xs) && y >= Math.min(...ys) && y <= Math.max(...ys)) return i;
    }
  }
  return -1;
}

function draw() {
  const im = imgs[curFrame];
  if (im && im.complete && im.naturalWidth > 0) {
    if (cv.width !== im.naturalWidth || cv.height !== im.naturalHeight) {
      cv.width = im.naturalWidth; cv.height = im.naturalHeight;
    }
    ctx.drawImage(im, 0, 0);
  } else {
    ctx.fillStyle = "#000"; ctx.fillRect(0, 0, cv.width, cv.height);
  }

  shapes.forEach((s, i) => {
    if (s.frame !== curFrame) return;
    const isSel = (i === selectedIdx);
    const col = COLORS[s.label] || "#ffffff";
    ctx.strokeStyle = isSel ? "#ffffff" : col;
    ctx.lineWidth = isSel ? 3.5 : 2.2;
    ctx.fillStyle = col + "33";

    if (s.type === "box") {
      const [[x1,y1],[x2,y2]] = s.pts;
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
      if (isSel) ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
      drawTag(x1, y1, `#${s.tid} ${s.label}` + formatAttrShort(s.attrs), col);
    } else if (s.pts.length >= 2) {
      ctx.beginPath();
      ctx.moveTo(s.pts[0][0], s.pts[0][1]);
      for (let k = 1; k < s.pts.length; k++) ctx.lineTo(s.pts[k][0], s.pts[k][1]);
      if (s.type === "polygon") { ctx.closePath(); ctx.fill(); }
      ctx.stroke();
      s.pts.forEach(([px, py]) => {
        ctx.fillStyle = isSel ? "#fff" : col;
        ctx.beginPath(); ctx.arc(px, py, 3.5, 0, Math.PI*2); ctx.fill();
      });
      drawTag(s.pts[0][0], s.pts[0][1], `#${s.tid} ${s.label}` + formatAttrShort(s.attrs), col);
    }
  });

  if (drawingBox) {
    const [x1,y1,x2,y2] = drawingBox;
    ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 2; ctx.setLineDash([6,4]);
    ctx.strokeRect(x1, y1, x2-x1, y2-y1);
    ctx.setLineDash([]);
  }
  if (drawingPoly.length > 0) {
    ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(drawingPoly[0][0], drawingPoly[0][1]);
    drawingPoly.slice(1).forEach(([px,py]) => ctx.lineTo(px,py));
    ctx.stroke();
    drawingPoly.forEach(([px,py]) => { ctx.fillStyle="#38bdf8"; ctx.beginPath(); ctx.arc(px,py,4,0,Math.PI*2); ctx.fill(); });
  }
}

function formatAttrShort(attrs) {
  const parts = [];
  if (attrs.color) parts.push(attrs.color);
  if (attrs.sign_group) parts.push(attrs.sign_group);
  if (attrs.line_type) parts.push(attrs.line_type);
  if (attrs.occluded === "true") parts.push("occ");
  return parts.length ? " (" + parts.join(",") + ")" : "";
}

function drawTag(x, y, text, col) {
  ctx.font = "bold 13px system-ui, sans-serif";
  const w = ctx.measureText(text).width + 10;
  const ty = Math.max(20, y - 4);
  ctx.fillStyle = col;
  ctx.fillRect(x, ty - 16, w, 18);
  ctx.fillStyle = "#000";
  ctx.fillText(text, x + 5, ty - 3);
}

function renderSide() {
  const list = document.getElementById("shapeList");
  const curItems = shapes.map((s, i) => ({s, i})).filter(x => x.s.frame === curFrame);
  document.getElementById("cntCur").textContent = curItems.length;
  list.innerHTML = curItems.map(({s, i}) => `
    <div class="item ${i === selectedIdx ? 'sel' : ''}" onclick="selectShape(${i})">
      <div class="top"><span>#${s.tid} · ${s.label}</span><span style="color:var(--muted)">${s.type}</span></div>
      <div class="sub">${formatAttrShort(s.attrs) || '(không có thuộc tính)'}</div>
    </div>
  `).join("") || '<div class="help">Frame này chưa có nhãn nào. Chọn BBox / Polyline / Polygon để vẽ thêm.</div>';

  const hasSel = selectedIdx >= 0 && shapes[selectedIdx] && shapes[selectedIdx].frame === curFrame;
  document.getElementById("propEmpty").style.display = hasSel ? "none" : "block";
  document.getElementById("propForm").style.display = hasSel ? "block" : "none";
  if (hasSel) {
    const s = shapes[selectedIdx];
    document.getElementById("pTid").value = s.tid;
    document.getElementById("pLabel").value = s.label;
    document.getElementById("pOcc").value = s.attrs.occluded || "false";
    document.getElementById("pColor").value = s.attrs.color || "";
    document.getElementById("pSign").value = s.attrs.sign_group || "";
    document.getElementById("pLine").value = s.attrs.line_type || "";
  }
}

function selectShape(i) { selectedIdx = i; renderSide(); draw(); }

function updateSelectedProp() {
  if (selectedIdx < 0 || !shapes[selectedIdx]) return;
  const s = shapes[selectedIdx];
  s.tid = Math.max(0, parseInt(document.getElementById("pTid").value || "0", 10));
  s.label = document.getElementById("pLabel").value;
  s.attrs = { occluded: document.getElementById("pOcc").value };
  const c = document.getElementById("pColor").value;
  const sg = document.getElementById("pSign").value;
  const lt = document.getElementById("pLine").value;
  if (c) s.attrs.color = c;
  if (sg) s.attrs.sign_group = sg;
  if (lt) s.attrs.line_type = lt;
  saveLocal(); renderSide(); draw();
}

function deleteSelected() {
  if (selectedIdx < 0 || !shapes[selectedIdx]) return;
  shapes.splice(selectedIdx, 1);
  selectedIdx = -1;
  saveLocal(); renderSide(); draw();
}

function copyToNextFrame() {
  if (selectedIdx < 0 || !shapes[selectedIdx] || curFrame + 1 >= FRAMES.length) return;
  const s = JSON.parse(JSON.stringify(shapes[selectedIdx]));
  s.frame = curFrame + 1;
  shapes.push(s);
  saveLocal();
  goFrame(curFrame + 1);
  selectedIdx = shapes.length - 1;
  renderSide(); draw();
}

function propagateSelected() {
  if (selectedIdx < 0 || !shapes[selectedIdx]) return;
  const base = shapes[selectedIdx];
  for (let f = curFrame + 1; f < FRAMES.length; f++) {
    const exists = shapes.some(s => s.frame === f && s.tid === base.tid);
    if (!exists) {
      const cp = JSON.parse(JSON.stringify(base));
      cp.frame = f;
      shapes.push(cp);
    }
  }
  saveLocal(); renderSide(); draw();
}

function resetPrelabel() {
  if (!confirm("Khôi phục toàn bộ nhãn clip này về bản Pre-label ban đầu?")) return;
  shapes = JSON.parse(JSON.stringify(INITIAL_SHAPES));
  selectedIdx = -1;
  saveLocal(); renderSide(); draw();
}

function goFrame(f) {
  curFrame = Math.max(0, Math.min(FRAMES.length - 1, f));
  document.getElementById("frameSlider").value = curFrame;
  document.getElementById("frameInfo").textContent = `Frame ${curFrame + 1} / ${FRAMES.length}`;
  selectedIdx = -1;
  renderThumbs();
  renderSide();
  draw();
}

function stepFrame(d) { goFrame(curFrame + d); }

function togglePlay() {
  if (playTimer) {
    clearInterval(playTimer); playTimer = null;
    document.getElementById("playBtn").textContent = "▶ Phát 5fps";
  } else {
    document.getElementById("playBtn").textContent = "⏸ Dừng";
    playTimer = setInterval(() => goFrame((curFrame + 1) % FRAMES.length), 200);
  }
}

function renderThumbs() {
  const wrap = document.getElementById("thumbs");
  wrap.innerHTML = FRAMES.map((src, i) => {
    const has = shapes.some(s => s.frame === i);
    return `<div class="thumb ${i===curFrame?'cur':''}" onclick="goFrame(${i})">
      <img src="${src}" loading="lazy">
      <span>${i+1}</span>${has?'<div class="dot"></div>':''}
    </div>`;
  }).join("");
}

function escXml(s) {
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}

function exportCVAT() {
  const ann = document.getElementById("annotatorSel").value;
  const byTrack = new Map();
  shapes.forEach(s => {
    if (!byTrack.has(s.tid)) byTrack.set(s.tid, { label: s.label, items: [] });
    byTrack.get(s.tid).items.push(s);
  });

  let xml = `<?xml version="1.0" encoding="utf-8"?>\n<annotations>\n  <version>1.1</version>\n  <meta>\n    <task>\n      <name>teamA_${CLIP_ID}_${ann}</name>\n      <size>${FRAMES.length}</size>\n      <mode>interpolation</mode>\n      <original_size><width>${cv.width}</width><height>${cv.height}</height></original_size>\n    </task>\n  </meta>\n`;

  [...byTrack.entries()].sort((a,b)=>a[0]-b[0]).forEach(([tid, tdata]) => {
    xml += `  <track id="${tid}" label="${escXml(tdata.label)}" source="manual">\n`;
    const items = tdata.items.sort((a,b)=>a.frame - b.frame);
    items.forEach(s => {
      const occ = s.attrs.occluded === "true" ? "1" : "0";
      if (s.type === "box") {
        const [[x1,y1],[x2,y2]] = s.pts;
        xml += `    <box frame="${s.frame}" outside="0" occluded="${occ}" keyframe="1" xtl="${x1.toFixed(2)}" ytl="${y1.toFixed(2)}" xbr="${x2.toFixed(2)}" ybr="${y2.toFixed(2)}" z_order="0">\n`;
      } else {
        const ptsStr = s.pts.map(p => `${p[0].toFixed(2)},${p[1].toFixed(2)}`).join(";");
        xml += `    <${s.type} frame="${s.frame}" outside="0" occluded="${occ}" keyframe="1" points="${ptsStr}" z_order="0">\n`;
      }
      Object.entries(s.attrs).forEach(([k,v]) => {
        xml += `      <attribute name="${escXml(k)}">${escXml(v)}</attribute>\n`;
      });
      xml += `    </${s.type}>\n`;
    });
    xml += `  </track>\n`;
  });
  xml += `</annotations>\n`;

  const blob = new Blob([xml], { type: "application/xml" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `teamA_${CLIP_ID}_${ann}.xml`;
  a.click();
}

document.getElementById("importXml").addEventListener("change", evt => {
  const file = evt.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const doc = new DOMParser().parseFromString(reader.result, "application/xml");
    const loaded = [];
    doc.querySelectorAll("track").forEach(tr => {
      const tid = parseInt(tr.getAttribute("id"), 10);
      const label = tr.getAttribute("label");
      tr.querySelectorAll("box, polygon, polyline").forEach(el => {
        if (el.getAttribute("outside") === "1") return;
        const fr = parseInt(el.getAttribute("frame"), 10);
        const attrs = {};
        el.querySelectorAll("attribute").forEach(a => attrs[a.getAttribute("name")] = (a.textContent || "").trim());
        let pts = [];
        if (el.tagName === "box") {
          pts = [[+el.getAttribute("xtl"), +el.getAttribute("ytl")], [+el.getAttribute("xbr"), +el.getAttribute("ybr")]];
        } else {
          pts = (el.getAttribute("points") || "").split(";").filter(Boolean).map(p => p.split(",").map(Number));
        }
        loaded.push({ tid, label, type: el.tagName, frame: fr, pts, attrs });
      });
    });
    shapes = loaded;
    selectedIdx = -1;
    saveLocal(); renderSide(); draw();
    alert(`Đã nạp ${loaded.length} nhãn từ ${file.name}`);
  };
  reader.readAsText(file);
});

window.addEventListener("keydown", e => {
  if (["INPUT","SELECT","TEXTAREA"].includes(document.activeElement.tagName)) return;
  if (e.key === "ArrowLeft") stepFrame(-1);
  else if (e.key === "ArrowRight") stepFrame(1);
  else if (e.key.toLowerCase() === "v") setTool("select");
  else if (e.key.toLowerCase() === "b") setTool("box");
  else if (e.key.toLowerCase() === "l") setTool("polyline");
  else if (e.key.toLowerCase() === "p") setTool("polygon");
  else if (e.key === "Enter") finishPoly();
  else if (e.key.toLowerCase() === "n") copyToNextFrame();
  else if (e.key === "Delete" || e.key === "Backspace") deleteSelected();
});

imgs[0].onload = () => draw();
goFrame(0);
</script>
</body>
</html>
"""


def main():
    with SOURCES_CSV.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    cards_html = []
    for row in rows:
        cid = row["clip_id"].strip()
        scene = row["scene"].strip()
        cond = row["conditions"].strip()
        ov = row["overlap"].strip().lower() == "yes"
        owner = OWNERS_R1.get(cid, "")

        frame_files = sorted((FRAMES_DIR / cid).glob("*.jpg"))
        rel_frames = [f"../frames/{cid}/{p.name}" for p in frame_files]
        shapes = load_xml_shapes(XML_DIR / f"teamA_{cid}_prelabel.xml")

        html = (
            CLIP_HTML_TEMPLATE
            .replace("__CLIP_ID__", cid)
            .replace("__SCENE__", scene)
            .replace("__COND__", cond)
            .replace("__OWNER__", owner)
            .replace("__OVERLAP_BADGE__", '<span class="badge ov">OVERLAP CLIP</span>' if ov else "")
            .replace("__CLIP_ID_JSON__", json.dumps(cid))
            .replace("__FRAMES_JSON__", json.dumps(rel_frames))
            .replace("__SHAPES_JSON__", json.dumps(shapes, ensure_ascii=False))
        )
        (OUT_DIR / f"{cid}.html").write_text(html, encoding="utf-8")

        thumb = rel_frames[len(rel_frames) // 2] if rel_frames else ""
        cards_html.append(f"""
        <a class="card" href="{cid}.html">
          <img src="{thumb}" alt="{cid}">
          <div class="info">
            <div class="top"><b>{cid.upper()}</b> {'<span class="ov">OVERLAP</span>' if ov else ''}</div>
            <div class="meta">{scene} · {cond} · {row['location']}</div>
            <div class="meta">Phụ trách R1: <b>{owner}</b></div>
            <div class="meta">Pre-label: <b>{len(shapes)}</b> nhãn · 20 frame</div>
          </div>
        </a>""")

    index_html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lab 20 · Bảng Review & Sửa nhãn 10 Clip (200 Frame)</title>
<style>
  body {{ margin:0; font:15px/1.5 system-ui,sans-serif; background:#0f172a; color:#f1f5f9; padding:24px; }}
  h1 {{ margin:0 0 6px; font-size:24px; }}
  p.sub {{ margin:0 0 20px; color:#94a3b8; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(290px, 1fr)); gap:16px; }}
  .card {{ display:block; background:#1e293b; border:1px solid #334155; border-radius:10px; overflow:hidden; text-decoration:none; color:inherit; transition:.15s; }}
  .card:hover {{ border-color:#38bdf8; transform:translateY(-2px); }}
  .card img {{ width:100%; height:165px; object-fit:cover; display:block; background:#000; }}
  .info {{ padding:12px 14px; }}
  .top {{ display:flex; justify-content:space-between; align-items:center; font-size:16px; margin-bottom:4px; }}
  .ov {{ background:#7f1d1d; color:#fca5a5; font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px; }}
  .meta {{ font-size:13px; color:#cbd5e1; margin-top:2px; }}
</style>
</head>
<body>
  <h1>Lab Ngày 20 · Review & Sửa nhãn 10 Video (200 Frame)</h1>
  <p class="sub">Bấm vào từng clip để xem đủ 20 frame, kiểm tra/sửa/vẽ thêm nhãn (BBox, Polyline, Polygon), chọn đúng tên người gán và bấm <b>Export CVAT XML 1.1</b> để lưu vào <code>cvat_export/</code>.</p>
  <div class="grid">{''.join(cards_html)}</div>
</body>
</html>"""

    (OUT_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"[OK] Đã tạo {OUT_DIR / 'index.html'} và 10 trang c01.html .. c10.html")


# Dam bao in duoc tieng Viet tren console Windows (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    main()
