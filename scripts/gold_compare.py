#!/usr/bin/env python3
"""Task 6: So sánh nhãn annotator với team-gold và gợi ý Release / Hold / Rework theo quy tắc mục 7.
Phụ trách: Phan Thanh Hào (Reviewer R2).
Cách dùng:
    python scripts/gold_compare.py --qc qc/qc2_sheet.csv [--ann cvat_export/c01_r2_tuan.xml --gold cvat_export/c01_gold.xml]
"""

import argparse
import csv
import subprocess
import sys
from pathlib import Path


def score_f1(f1: float) -> float:
    """Thang điểm chất lượng nhãn mục 8: <=0.50 -> 0đ, >=0.85 -> 13đ, ở giữa tuyến tính."""
    if f1 <= 0.50:
        return 0.0
    if f1 >= 0.85:
        return 13.0
    return 13.0 * (f1 - 0.50) / (0.85 - 0.50)


def evaluate_qc(qc_path: Path, pending_cr: bool) -> None:
    with qc_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    label_samples = [r for r in rows if not (r.get("sample_id") or "").startswith("DATA-")]
    data_checks = [r for r in rows if (r.get("sample_id") or "").startswith("DATA-")]

    n_samples = len(label_samples)
    severe_non_qcd25 = 0
    qcd25_missing_info = 0
    major = 0
    minor = 0

    for r in rows:
        if (r.get("pass_fail") or "").strip().upper() != "FAIL":
            continue
        sev = (r.get("severity") or "").strip().lower()
        code = (r.get("qc_code") or "").strip().upper()
        if sev == "nang":
            if code == "QCD-25":
                qcd25_missing_info += 1
            else:
                severe_non_qcd25 += 1
        elif sev == "chinh":
            major += 1
        elif sev == "nhe":
            minor += 1

    major_rate = (major / n_samples * 100.0) if n_samples > 0 else 0.0

    # Cây quyết định 5 bước (mục 7)
    if n_samples < 60:
        decision = "HOLD (Kiểm thêm mẫu)"
        reason = f"Mẫu kiểm mới đạt {n_samples} nhãn (< 60 nhãn tối thiểu)."
    elif severe_non_qcd25 >= 1:
        decision = "REWORK"
        reason = f"Có {severe_non_qcd25} lỗi nặng."
    elif qcd25_missing_info >= 1:
        decision = "HOLD"
        reason = f"Có {qcd25_missing_info} lỗi QCD-25 thiếu thông tin nguồn, cần bổ sung sources.csv."
    elif major_rate > 5.0:
        decision = "REWORK"
        reason = f"Tỉ lệ lỗi chính {major_rate:.2f}% vượt ngưỡng 5%."
    elif pending_cr:
        decision = "HOLD"
        reason = "Còn ca chưa rõ (Form CR) đang chờ Coach duyệt."
    else:
        decision = "RELEASE"
        reason = f"Đủ {n_samples} nhãn kiểm, 0 lỗi nặng, lỗi chính {major_rate:.2f}% (<= 5%), không còn CR chờ duyệt."

    print("=== ĐÁNH GIÁ QC 2 & GỢI Ý QUYẾT ĐỊNH ===")
    print(f"Mẫu kiểm nhãn      : {n_samples} (yêu cầu >= 60)")
    print(f"Kiểm dữ liệu (QCD) : {len(data_checks)} mục")
    print(f"Lỗi nặng (khác 25) : {severe_non_qcd25} | QCD-25: {qcd25_missing_info}")
    print(f"Lỗi chính          : {major} ({major_rate:.2f}%) | Lỗi nhẹ: {minor}")
    print(f"--> GỢI Ý QUYẾT ĐỊNH: {decision}")
    print(f"    Lý do           : {reason}")


def main() -> int:
    parser = argparse.ArgumentParser(description="So sánh với team-gold và đánh giá QC 2.")
    parser.add_argument("--qc", default="qc/qc2_sheet.csv")
    parser.add_argument("--ann", help="File XML annotator (tùy chọn)")
    parser.add_argument("--gold", help="File XML team-gold (tùy chọn)")
    parser.add_argument("--pending-cr", action="store_true", help="Bật nếu còn Form CR chưa được Coach duyệt")
    args = parser.parse_args()

    if args.ann and args.gold:
        iaa_script = Path(__file__).parent / "iaa_video.py"
        subprocess.run([sys.executable, str(iaa_script), "--ann1", args.ann, "--ann2", args.gold], check=False)
        print()

    evaluate_qc(Path(args.qc), args.pending_cr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
