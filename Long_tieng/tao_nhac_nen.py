#!/usr/bin/env python3
"""Tạo nhạc nền ambient tự sáng tác (không bản quyền) cho video demo SolarWinds/SUNBURST.

Hòa âm đổi theo 4 chương của video:
  0:00–1:40  Mô phỏng tấn công   – Am F Dm E, chỉ có pad và bass, không khí căng
  1:40–3:20  Phát lại có phòng thủ – C G Am F, thêm arpeggio nhẹ, sáng hơn
  3:20–4:15  Ứng cứu và phục hồi  – Am F C G, arpeggio tiếp tục
  4:15–4:45  So sánh kết quả      – F G C, lắng lại và kết ở hợp âm Đô trưởng

Chạy:  python3 tao_nhac_nen.py            → nhac_nen_tu_tao.m4a
       python3 tao_nhac_nen.py --giay 285 --output ten_khac.m4a
"""
from __future__ import annotations

import argparse
import subprocess as sp
from pathlib import Path

import numpy as np

SR = 48000
THU_MUC = Path(__file__).resolve().parent

# Hợp âm: (nốt pad MIDI, nốt bass MIDI)
HOP_AM = {
    "Am": ([57, 60, 64], 45), "F": ([57, 60, 65], 41), "Dm": ([57, 62, 65], 38),
    "E": ([56, 59, 64], 40), "C": ([55, 60, 64], 36), "G": ([55, 59, 62], 43),
}
CHUONG = [  # (bắt đầu, kết thúc, vòng hợp âm, độ dài mỗi hợp âm, có arpeggio)
    (0, 100, ["Am", "F", "Dm", "E"], 10.0, False),
    (100, 200, ["C", "G", "Am", "F"], 10.0, True),
    (200, 255, ["Am", "F", "C", "G"], 11.0, True),
    (255, 285, ["F", "G", "C"], None, True),
]


def tan_so(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def lich_hop_am(tong: float):
    lich = []
    for bd, kt, vong, dai, arp in CHUONG:
        kt = min(kt, tong)
        if bd >= tong:
            break
        if dai is None:  # chương cuối: F 8s, G 8s, C giữ tới hết
            moc = [bd, bd + 8, bd + 16, kt]
            for i, ten in enumerate(vong):
                lich.append((moc[i], moc[i + 1], ten, arp))
            continue
        t, i = bd, 0
        while t < kt - 0.5:
            lich.append((t, min(t + dai, kt), vong[i % len(vong)], arp))
            t += dai; i += 1
    return lich


def bao_hinh(n: int, len_xuong: int) -> np.ndarray:
    """Đường bao raised-cosine: lên và xuống trong len_xuong mẫu."""
    e = np.ones(n, dtype=np.float32)
    k = min(len_xuong, n // 2)
    ramp = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))).astype(np.float32)
    e[:k] = ramp; e[n - k:] = ramp[::-1]
    return e


def pad(t: np.ndarray, f: float, pha: float) -> np.ndarray:
    """Pad ấm: vài họa âm, hai lớp lệch nhẹ (chorus)."""
    s = np.zeros_like(t)
    for lech in (-0.0025, 0.0025):          # ±4 cent
        ff = f * (1 + lech)
        for h, a in ((1, 1.0), (2, 0.30), (3, 0.12), (4, 0.05)):
            s += a * np.sin(2 * np.pi * ff * h * t + pha * h)
    return s


def tao(tong: float) -> np.ndarray:
    n = int(tong * SR)
    trai = np.zeros(n, dtype=np.float32); phai = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(2026)
    xf = 2.0  # giây chồng lấn giữa hai hợp âm
    for bd, kt, ten, arp in lich_hop_am(tong):
        notes, bass = HOP_AM[ten]
        a, b = max(0, int((bd - xf / 2) * SR)), min(n, int((kt + xf / 2) * SR))
        t = (np.arange(a, b) / SR).astype(np.float32)
        env = bao_hinh(b - a, int(xf * SR))
        lfo = 1 + 0.08 * np.sin(2 * np.pi * 0.07 * t)
        for k, m in enumerate(notes):
            p1, p2 = rng.uniform(0, 2 * np.pi, 2)
            trai[a:b] += 0.16 * env * lfo * pad(t, tan_so(m), p1)
            phai[a:b] += 0.16 * env * lfo * pad(t, tan_so(m) * 1.001, p2)
        sb = 0.22 * env * np.sin(2 * np.pi * tan_so(bass) * t)
        trai[a:b] += sb; phai[a:b] += sb
        if arp:  # arpeggio 8 phách / 80 BPM, nốt lên một quãng tám
            buoc = 60 / 80 / 2
            mau = [0, 1, 2, 1]
            tt = bd
            j = 0
            while tt < kt - 0.05:
                m = notes[mau[j % 4]] + 12
                c, d = int(tt * SR), min(n, int((tt + 1.2) * SR))
                tp = (np.arange(d - c) / SR).astype(np.float32)
                env_p = np.exp(-tp / 0.35) * np.minimum(1, tp / 0.005)
                note = env_p * (np.sin(2 * np.pi * tan_so(m) * tp) + 0.25 * np.sin(4 * np.pi * tan_so(m) * tp))
                pan = 0.35 if j % 2 else -0.35
                trai[c:d] += 0.07 * (1 - pan) * note
                phai[c:d] += 0.07 * (1 + pan) * note
                tt += buoc; j += 1
    st = np.stack([trai, phai], axis=1)
    st /= np.max(np.abs(st)) + 1e-9
    return (st * 0.7).astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--giay", type=float, default=285.0)
    ap.add_argument("--output", type=Path, default=THU_MUC / "nhac_nen_tu_tao.m4a")
    args = ap.parse_args()
    am = tao(args.giay)
    pcm = (am * 32767).astype("<i2").tobytes()
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
            "-af", f"aecho=0.8:0.6:70|140:0.22|0.12,lowpass=f=7000,afade=t=in:d=3,"
                   f"afade=t=out:st={args.giay - 5:.2f}:d=5",
            "-c:a", "aac", "-b:a", "192k", str(args.output)], input=pcm, check=True)
    print("Đã tạo:", args.output)


if __name__ == "__main__":
    main()
