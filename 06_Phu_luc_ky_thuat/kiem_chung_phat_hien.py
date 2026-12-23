#!/usr/bin/env python3
"""Kiểm chứng giả thuyết hunt H1 trên log tổng hợp (Phụ lục A, Chuyên đề 1 – SolarWinds/SUNBURST).

Quy tắc H1: ghi cảnh báo khi trên CÙNG MỘT MÁY có
  (1) sự kiện EDR nạp thư viện ngoài hồ sơ (image_load, baseline = ngoai_ho_so), và
  (2) truy vấn DNS tới đích KHÔNG thuộc danh sách cho phép,
  trong đó DNS xảy ra SAU sự kiện nạp và cách không quá CỬA SỔ phút (mặc định 30).

Ngoài cảnh báo H1, script tạo ticket THIẾU DỮ LIỆU khi có DNS ngoài chính sách trên máy
mà cảm biến EDR báo mất kết nối trong cửa sổ trước đó: SOC không được coi "không có cảnh báo"
là "không có hành vi".

Chỉ dùng thư viện chuẩn, đọc dữ liệu cục bộ trong thư mục du_lieu/. Tên máy và tên miền
đều là giả (.test). Kết quả không đại diện cho hiệu quả trên môi trường production.

Cách chạy:
    python3 kiem_chung_phat_hien.py              # cửa sổ 30 phút như báo cáo
    python3 kiem_chung_phat_hien.py --cua-so 29  # thử lại với cửa sổ khác
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
DU_LIEU = THU_MUC / "du_lieu"
NHAT_KY = THU_MUC / "nhat_ky"
TEP_SU_KIEN = DU_LIEU / "su_kien_tong_hop.jsonl"
TEP_NHAN = DU_LIEU / "nhan_ca.csv"
TEP_CHINH_SACH = DU_LIEU / "chinh_sach_dns.json"


def doc_thoi_gian(chuoi: str) -> datetime:
    """Đọc thời gian ISO 8601 dạng ...Z thành datetime UTC (tương thích Python 3.8+)."""
    return datetime.fromisoformat(chuoi.replace("Z", "+00:00")).astimezone(timezone.utc)


def doc_su_kien(tep: Path) -> list[dict]:
    su_kien = []
    for so_dong, dong in enumerate(tep.read_text(encoding="utf-8").splitlines(), 1):
        if not dong.strip():
            continue
        sk = json.loads(dong)
        sk["_ts"] = doc_thoi_gian(sk["ts"])
        sk["_dong"] = so_dong
        su_kien.append(sk)
    return sorted(su_kien, key=lambda s: s["_ts"])


def doc_nhan(tep: Path) -> list[dict]:
    with tep.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ngoai_chinh_sach(sk: dict, cho_phep: set[str]) -> bool:
    return sk["event_type"] == "dns_query" and sk["query"].lower() not in cho_phep


def la_nap_bat_thuong(sk: dict) -> bool:
    return sk["event_type"] == "image_load" and sk.get("baseline") == "ngoai_ho_so"


def ap_dung_h1(su_kien: list[dict], cho_phep: set[str], cua_so: timedelta):
    """Trả về (danh sách cảnh báo H1, danh sách ticket thiếu dữ liệu)."""
    canh_bao, thieu_du_lieu = [], []
    for dns in (s for s in su_kien if ngoai_chinh_sach(s, cho_phep)):
        khop = [
            nap for nap in su_kien
            if la_nap_bat_thuong(nap)
            and nap["host"] == dns["host"]
            and timedelta(0) <= dns["_ts"] - nap["_ts"] <= cua_so
        ]
        if khop:
            nap = max(khop, key=lambda s: s["_ts"])  # sự kiện nạp gần nhất
            canh_bao.append({
                "ma": f"H1-{len(canh_bao) + 1:03d}",
                "host": dns["host"],
                "su_kien": [nap["event_id"], dns["event_id"]],
                "nap_luc": nap["ts"],
                "dns_luc": dns["ts"],
                "khoang_cach_phut": int((dns["_ts"] - nap["_ts"]).total_seconds() // 60),
                "module": nap["module"],
                "query": dns["query"],
                "muc_do": "P1",
            })
            continue
        mat_cam_bien = [
            s for s in su_kien
            if s["event_type"] == "sensor_status" and s.get("status") == "offline"
            and s["host"] == dns["host"]
            and timedelta(0) <= dns["_ts"] - s["_ts"] <= cua_so
        ]
        if mat_cam_bien:
            thieu_du_lieu.append({
                "ma": f"GAP-{len(thieu_du_lieu) + 1:03d}",
                "host": dns["host"],
                "su_kien": [mat_cam_bien[-1]["event_id"], dns["event_id"]],
                "query": dns["query"],
                "ghi_chu": "DNS ngoài chính sách khi EDR mất kết nối: cần khôi phục cảm biến và điều tra thủ công",
            })
    return canh_bao, thieu_du_lieu


def ly_do_khong_canh_bao(ca_sk: list[dict], tat_ca: list[dict], cho_phep: set[str], cua_so: timedelta) -> str:
    """Giải thích vì sao một ca không sinh cảnh báo H1 (để đối chiếu Bảng A2)."""
    dns_list = [s for s in ca_sk if s["event_type"] == "dns_query"]
    if not dns_list:
        return "Không có sự kiện DNS"
    dns = dns_list[0]
    if not ngoai_chinh_sach(dns, cho_phep):
        return f"DNS tới {dns['query']} thuộc danh sách cho phép"
    nap_cung_may = [s for s in tat_ca if la_nap_bat_thuong(s) and s["host"] == dns["host"]]
    if not nap_cung_may:
        if any(s["event_type"] == "sensor_status" for s in ca_sk):
            return "Không có sự kiện nạp thư viện vì cảm biến EDR mất kết nối"
        nap_khac_may = [s for s in ca_sk if la_nap_bat_thuong(s)]
        if nap_khac_may:
            return f"Nạp thư viện ở {nap_khac_may[0]['host']}, DNS ở {dns['host']}: khác máy"
        return "Không có sự kiện nạp thư viện bất thường trên cùng máy"
    lech = min(((dns["_ts"] - s["_ts"]).total_seconds() / 60 for s in nap_cung_may), key=abs)
    if lech < 0:
        ngoai = " và ngoài cửa sổ" if abs(lech) > cua_so.total_seconds() / 60 else ""
        return f"DNS xảy ra trước nạp thư viện {abs(lech):.0f} phút (sai thứ tự{ngoai})"
    return f"Khoảng cách {lech:.0f} phút vượt cửa sổ {int(cua_so.total_seconds() // 60)} phút"


def kiem_tra_bien(cho_phep: set[str], cua_so: timedelta) -> list[tuple[str, bool, bool]]:
    """Các ca biên dựng trong bộ nhớ, KHÔNG tính vào chỉ số 8 ca."""
    goc = datetime(2026, 11, 18, 12, 0, tzinfo=timezone.utc)
    phut = int(cua_so.total_seconds() // 60)

    def cap(lech_phut: int, host_dns: str = "B-01") -> list[dict]:
        nap = {"event_id": "B1", "ts": goc.isoformat(), "_ts": goc, "host": "B-01",
               "event_type": "image_load", "baseline": "ngoai_ho_so", "module": "x.dll"}
        t = goc + timedelta(minutes=lech_phut)
        dns = {"event_id": "B2", "ts": t.isoformat(), "_ts": t, "host": host_dns,
               "event_type": "dns_query", "query": "bien.c2-lab.test"}
        return [nap, dns]

    ca_bien = [
        (f"DNS sau {phut} phút (đúng biên)", cap(phut), True),
        (f"DNS sau {phut + 1} phút (vượt biên 1 phút)", cap(phut + 1), False),
        ("DNS trước nạp 5 phút (sai thứ tự)", cap(-5), False),
        ("DNS sau 5 phút nhưng khác máy", cap(5, "B-02"), False),
    ]
    ket_qua = []
    for ten, sk, ky_vong in ca_bien:
        cb, _ = ap_dung_h1(sk, cho_phep, cua_so)
        ket_qua.append((ten, ky_vong, bool(cb)))
    return ket_qua


def sha256(tep: Path) -> str:
    return hashlib.sha256(tep.read_bytes()).hexdigest()


def ty_le(tu: int, mau: int) -> str:
    return f"{tu / mau:.0%}" if mau else "không xác định"


def main() -> int:
    ap = argparse.ArgumentParser(description="Kiểm chứng quy tắc H1 trên 8 ca log tổng hợp.")
    ap.add_argument("--cua-so", type=int, default=30, help="Cửa sổ tương quan, tính bằng phút (mặc định 30)")
    ap.add_argument("--khong-ghi", action="store_true", help="Chỉ in ra màn hình, không ghi thư mục nhat_ky/")
    args = ap.parse_args()
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252/cp1258
    cua_so = timedelta(minutes=args.cua_so)

    su_kien = doc_su_kien(TEP_SU_KIEN)
    nhan = doc_nhan(TEP_NHAN)
    cho_phep = {d.lower() for d in json.loads(TEP_CHINH_SACH.read_text(encoding="utf-8"))["cho_phep"]}
    theo_id = {s["event_id"]: s for s in su_kien}

    canh_bao, thieu_du_lieu = ap_dung_h1(su_kien, cho_phep, cua_so)
    id_canh_bao = {i for cb in canh_bao for i in cb["su_kien"]}

    dong: list[str] = []
    out = dong.append
    out("=" * 78)
    out("KIỂM CHỨNG GIẢ THUYẾT H1 – ORION CÓ KẾT NỐI NGOÀI HỒ SƠ")
    out("Chuyên đề 1 · SolarWinds/SUNBURST · Doanh nghiệp giả định Minh Hải")
    out("=" * 78)
    out(f"Thời điểm chạy (UTC) : {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    out(f"Cửa sổ tương quan    : {args.cua_so} phút, cùng máy, DNS sau sự kiện nạp")
    out(f"Số sự kiện / số ca   : {len(su_kien)} sự kiện UTC / {len(nhan)} ca")
    out("SHA-256 dữ liệu đầu vào:")
    for tep in (TEP_SU_KIEN, TEP_NHAN, TEP_CHINH_SACH):
        out(f"  {sha256(tep)}  du_lieu/{tep.name}")
    out("")
    out("CẢNH BÁO H1")
    if not canh_bao:
        out("  (không có)")
    for cb in canh_bao:
        out(f"  {cb['ma']} [{cb['muc_do']}] {cb['host']}: {cb['module']} lúc {cb['nap_luc']} -> "
            f"DNS {cb['query']} lúc {cb['dns_luc']} (+{cb['khoang_cach_phut']} phút) "
            f"[{', '.join(cb['su_kien'])}]")
    out("")
    out("TICKET THIẾU DỮ LIỆU")
    if not thieu_du_lieu:
        out("  (không có)")
    for t in thieu_du_lieu:
        out(f"  {t['ma']} {t['host']}: DNS {t['query']} [{', '.join(t['su_kien'])}] – {t['ghi_chu']}")
    out("")
    out("ĐỐI CHIẾU NHÃN TỪNG CA")
    out(f"  {'Ca':<4}{'Nhãn':<7}{'Dự đoán':<10}{'Kết quả':<9}{'Khớp Bảng A2':<14}Giải thích")
    tp = fp = fn = tn = 0
    khop_bang = 0
    for ca in nhan:
        ids = ca["su_kien"].split(";")
        du_doan = bool(id_canh_bao.intersection(ids))
        duong = ca["nhan"] == "duong"
        kq = {(True, True): "TP", (False, True): "FP", (True, False): "FN", (False, False): "TN"}[(duong, du_doan)]
        tp += kq == "TP"; fp += kq == "FP"; fn += kq == "FN"; tn += kq == "TN"
        khop = kq == ca["ket_qua_ky_vong"]
        khop_bang += khop
        if du_doan:
            giai_thich = "Đủ điều kiện H1"
            if not duong:
                giai_thich += "; thiếu sự kiện phê duyệt canary từ sổ thay đổi"
        else:
            giai_thich = ly_do_khong_canh_bao([theo_id[i] for i in ids], su_kien, cho_phep, cua_so)
        out(f"  {ca['ca']:<4}{'dương' if duong else 'âm':<7}{'cảnh báo' if du_doan else 'không':<10}"
            f"{kq:<9}{'có' if khop else 'KHÔNG':<14}{giai_thich}")
    out("")
    out("CHỈ SỐ")
    out(f"  TP = {tp}   FP = {fp}   FN = {fn}   TN = {tn}")
    out(f"  Precision = TP/(TP+FP) = {tp}/{tp + fp} = {ty_le(tp, tp + fp)}")
    out(f"  Recall    = TP/(TP+FN) = {tp}/{tp + fn} = {ty_le(tp, tp + fn)}")
    out(f"  Khớp kết quả kỳ vọng trong Bảng A2: {khop_bang}/{len(nhan)} ca")
    out("")
    out("KIỂM TRA BIÊN QUY TẮC (không tính vào chỉ số 8 ca)")
    bien = kiem_tra_bien(cho_phep, cua_so)
    for ten, ky_vong, thuc_te in bien:
        out(f"  [{'ĐẠT' if ky_vong == thuc_te else 'LỖI'}] {ten}: kỳ vọng "
            f"{'cảnh báo' if ky_vong else 'không'}, thực tế {'cảnh báo' if thuc_te else 'không'}")
    out(f"  Kết quả: {sum(k == t for _, k, t in bien)}/{len(bien)} đạt")
    out("")
    out("GHI CHÚ: Tám ca được thiết kế trước để kiểm tra logic quy tắc. Precision/Recall không đo")
    out("hiệu quả production và không dùng để hiệu chỉnh EF hoặc ARO trong mục 4.2 của báo cáo.")
    out("=" * 78)

    van_ban = "\n".join(dong)
    print(van_ban)
    if not args.khong_ghi:
        NHAT_KY.mkdir(exist_ok=True)
        (NHAT_KY / "ket_qua_kiem_chung.log").write_text(van_ban + "\n", encoding="utf-8")
        with (NHAT_KY / "canh_bao.jsonl").open("w", encoding="utf-8") as f:
            for muc in canh_bao + thieu_du_lieu:
                f.write(json.dumps(muc, ensure_ascii=False) + "\n")
    return 0 if khop_bang == len(nhan) or args.cua_so != 30 else 1


if __name__ == "__main__":
    raise SystemExit(main())
