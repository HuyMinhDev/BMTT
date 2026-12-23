#!/usr/bin/env python3
"""Ghép giọng đọc thật vào video demo SolarWinds/SUNBURST, kèm nhạc nền nhẹ tự hạ khi có lời.

Cách B – thu từng câu (01.m4a … 36.m4a trong ban_ghi/):
    python3 ghep_giong.py --kiem-tra               # báo câu thiếu hoặc quá dài
    python3 ghep_giong.py                          # ghép giọng + nhạc nền tự tạo
    python3 ghep_giong.py --am-luong-nhac -30      # nhạc nhỏ hơn (mặc định -27; số càng âm càng nhỏ)
    python3 ghep_giong.py --nhac bai_khac.mp3      # dùng bản nhạc khác (tự lặp nếu ngắn)
    python3 ghep_giong.py --khong-nhac             # chỉ có giọng

Cách A – thu một lần cả video:
    python3 ghep_giong.py --mot-file ban_ghi/toan_bo.m4a [--lech -0.4]

Xử lý giọng cho mỗi câu: đo ồn nền → cắt lặng đầu/cuối → giảm ồn → EQ (bớt ù 250 Hz, tăng rõ
3,5 kHz) → giảm xì → cân âm lượng giữa các câu → nén nhẹ + gate mềm → fade vào/ra. Mỗi câu được nén nhẹ và qua gate mềm để dìm tiếng xì giữa các từ.
Nhạc nền được hạ nhẹ khoảng 6 dB khi có lời (sidechain ducking), luôn thấp hơn giọng khoảng 20 dB. Kết quả chuẩn hóa về −16 LUFS.
Không ghi đè video gốc. Cần ffmpeg/ffprobe và numpy.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess as sp
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

THU_MUC = Path(__file__).resolve().parent
# Video nền: bản đã sửa font chữ hoa tiếng Việt, không có tiếng (chỉ lấy hình, phụ đề và mốc chương)
VIDEO_GOC = THU_MUC / "Video_tat_tieng_de_thu_am.mp4"
DAU_RA = THU_MUC.parent / "04_Video_demo_SolarWinds_SUNBURST_giong_that.mp4"
NHAC_MAC_DINH = THU_MUC / "nhac_nen_tu_tao.m4a"
MOC = json.loads((THU_MUC / "moc_thoi_gian.json").read_text(encoding="utf-8"))
RATE = 48000
DUOI = (".m4a", ".wav", ".mp3", ".aiff", ".aif", ".aac", ".flac", ".ogg", ".mp4", ".mov")
TANG_TOC_TOI_DA = 1.20
GIONG_LUFS = -16.0

# EQ và giảm xì cho giọng nói
EQ_GIONG = ("highpass=f=85,equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3500:t=q:w=1.0:g=2.5,"
            "equalizer=f=9000:t=h:w=2000:g=-1.5,deesser=i=0.4,lowpass=f=13000")
NEN_GIONG = "acompressor=threshold=-20dB:ratio=2:attack=10:release=200:makeup=1"


def gate_mem(nguong_db: float) -> str:
    """Gate mềm: dìm tối đa ~14 dB tiếng xì ở khoảng nghỉ giữa các từ, không cắt cụt chữ."""
    return (f"agate=threshold={10 ** (nguong_db / 20):.5f}:ratio=3:range=0.2:"
            "attack=8:release=150:knee=4")


# ---------------- tiện ích âm thanh ----------------
def ffmpeg_pcm(nguon: list[str], loc: str, dau_vao: bytes | None = None, kenh: int = 1) -> np.ndarray:
    out = sp.run(["ffmpeg", "-nostdin", "-v", "error", *nguon, "-af", loc,
                  "-ar", str(RATE), "-ac", str(kenh), "-f", "f32le", "-"],
                 input=dau_vao, capture_output=True, check=True).stdout
    a = np.frombuffer(out, dtype="<f4").copy()
    return a.reshape(-1, kenh) if kenh > 1 else a


def xu_ly_pcm(am: np.ndarray, loc: str) -> np.ndarray:
    return ffmpeg_pcm(["-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-"], loc, am.astype("<f4").tobytes())


def db_khung(am: np.ndarray, khung: int) -> np.ndarray:
    n = len(am) // khung
    if n == 0:
        return np.array([-120.0])
    k = am[: n * khung].reshape(n, khung)
    return 20 * np.log10(np.sqrt(np.mean(k * k, axis=1)) + 1e-9)


def do_on_va_cat(am: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Đo ồn nền (phân vị 10% khung 20 ms) và cắt lặng đầu/cuối. Trả về (âm, ồn nền dB, ngưỡng dB)."""
    khung = int(RATE * 0.02)
    db = db_khung(am, khung)
    on_nen = float(np.percentile(db, 10))
    nguong = max(-50.0, min(-25.0, on_nen + 10))
    co = np.nonzero(db > nguong)[0]
    if len(co) == 0:
        return am, on_nen, nguong
    dau = max(0, co[0] * khung - int(RATE * 0.06))
    cuoi = min(len(am), (co[-1] + 1) * khung + int(RATE * 0.12))
    return am[dau:cuoi], on_nen, nguong


def can_am_luong(am: np.ndarray, nguong: float, muc_tieu: float = -20.0) -> tuple[np.ndarray, float]:
    """Đưa RMS của phần có tiếng nói về cùng một mức để các câu đều nhau."""
    khung = int(RATE * 0.02)
    db = db_khung(am, khung)
    noi = db[db > nguong + 6]
    if len(noi) == 0:
        return am, 0.0
    rms = 20 * np.log10(np.sqrt(np.mean(10 ** (noi / 10))) + 1e-12)
    tang = float(np.clip(muc_tieu - rms, -12, 12))
    return am * (10 ** (tang / 20)), tang


def fade(am: np.ndarray, vao: float = 0.015, ra: float = 0.06) -> np.ndarray:
    a, b = min(len(am) // 2, int(vao * RATE)), min(len(am) // 2, int(ra * RATE))
    am = am.copy()
    if a:
        am[:a] *= np.linspace(0, 1, a)
    if b:
        am[-b:] *= np.linspace(1, 0, b)
    return am


def thoi_luong(tep: Path) -> float:
    return float(sp.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                  "-of", "csv=p=0", str(tep)], text=True).strip())


def ghi_wav(duong: Path, am: np.ndarray) -> None:
    pcm = (np.clip(am, -1, 1) * 32767).astype("<i2")
    with wave.open(str(duong), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())


def tim_ban_ghi(thu_muc: Path, so: int) -> Path | None:
    for ten in (f"{so:02d}", f"{so}"):
        for duoi in DUOI:
            if (thu_muc / f"{ten}{duoi}").exists():
                return thu_muc / f"{ten}{duoi}"
    ung_vien = sorted(p for p in thu_muc.glob(f"{so:02d}_*") if p.suffix.lower() in DUOI)
    return ung_vien[0] if ung_vien else None


# ---------------- dựng track giọng ----------------
def track_tung_cau(thu_muc: Path, chi_kiem_tra: bool) -> np.ndarray | None:
    tong = thoi_luong(VIDEO_GOC)
    song = np.zeros(int(tong * RATE), dtype=np.float32)
    thieu, loi, canh_bao = [], [], []
    for cau in MOC:
        tep = tim_ban_ghi(thu_muc, cau["so"])
        if tep is None:
            thieu.append(cau["so"]); continue
        tho = ffmpeg_pcm(["-i", str(tep)], "highpass=f=60")
        am, on_nen, nguong = do_on_va_cat(tho)
        dai = len(am) / RATE
        cho = cau["toi_da_den"] - cau["bat_dau"]
        toc = dai / cho if dai > cho else 1.0
        if toc > TANG_TOC_TOI_DA:
            loi.append(f"  Câu {cau['so']:02d}: {dai:4.1f}s / chỗ trống {cho:4.1f}s – dài quá, cần thu lại"); continue
        if toc > 1.0:
            canh_bao.append(f"  Câu {cau['so']:02d}: {dai:4.1f}s / chỗ trống {cho:4.1f}s – tăng tốc ×{toc:.2f}")
        if chi_kiem_tra:
            continue
        loc = f"afftdn=nr=20:nf={max(-80, min(-20, on_nen)):.0f}:tn=1,{EQ_GIONG}"
        if toc > 1.0:
            loc = f"atempo={toc:.4f}," + loc
        am, tang = can_am_luong(xu_ly_pcm(am, loc), nguong)
        am = fade(xu_ly_pcm(am, f"{NEN_GIONG},{gate_mem(on_nen + tang + 12)}"))
        vt = int(cau["bat_dau"] * RATE)
        song[vt:vt + len(am)] += am[: len(song) - vt]
    print(f"Đã có {len(MOC) - len(thieu)}/{len(MOC)} câu.")
    if thieu:
        print("Thiếu câu:", ", ".join(f"{s:02d}" for s in thieu))
    for d in canh_bao + loi:
        print(d)
    if chi_kiem_tra or loi or len(thieu) == len(MOC):
        if loi:
            print("Chưa xuất video vì có câu dài quá chỗ trống.")
        return None
    return song


def track_mot_file(tep: Path, lech: float) -> np.ndarray:
    tong = thoi_luong(VIDEO_GOC)
    tho = ffmpeg_pcm(["-i", str(tep)], "highpass=f=60")
    _, on_nen, _ = do_on_va_cat(tho)
    am = xu_ly_pcm(tho, f"afftdn=nr=20:nf={max(-80, min(-20, on_nen)):.0f}:tn=1,{EQ_GIONG},{NEN_GIONG},"
                        f"{gate_mem(on_nen + 12)}")
    n = int(tong * RATE)
    d = int(abs(lech) * RATE)
    am = np.concatenate([np.zeros(d, np.float32), am]) if lech > 0 else am[d:]
    return np.pad(am, (0, max(0, n - len(am))))[:n]


# ---------------- trộn và xuất ----------------
def do_lufs(tep: Path) -> float:
    out = sp.run(["ffmpeg", "-nostdin", "-i", str(tep), "-af", "ebur128", "-f", "null", "-"],
                 capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def xuat(giong: np.ndarray, dau_ra: Path, nhac: Path | None, muc_nhac: float) -> None:
    tam = Path(tempfile.mkdtemp(prefix="long_tieng_"))
    wav_giong = tam / "giong.wav"
    ghi_wav(wav_giong, giong)
    tang_giong = GIONG_LUFS - do_lufs(wav_giong)
    tong = thoi_luong(VIDEO_GOC)
    lenh = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(VIDEO_GOC), "-i", str(wav_giong)]
    if nhac is None:
        loc = f"[1:a]volume={tang_giong:.2f}dB,alimiter=limit=0.84:level=false[out]"
    else:
        tang_nhac = muc_nhac - do_lufs(nhac)
        lenh += ["-stream_loop", "-1", "-i", str(nhac)]
        loc = (
            f"[1:a]volume={tang_giong:.2f}dB,asplit=2[g][sc];"
            f"[2:a]aresample={RATE},pan=mono|c0=0.5*c0+0.5*c1,volume={tang_nhac:.2f}dB,"
            f"equalizer=f=2500:t=q:w=1.5:g=-3,"
            f"afade=t=in:d=2,afade=t=out:st={tong - 4:.2f}:d=4,atrim=0:{tong:.3f}[m];"
            f"[m][sc]sidechaincompress=threshold=0.06:ratio=2:attack=80:release=900:makeup=1[md];"
            f"[g][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[out]"
        )
    lenh += ["-filter_complex", loc, "-map", "0:v", "-map", "[out]", "-map_chapters", "0",
             "-map_metadata", "0", "-c:v", "copy", "-ar", str(RATE), "-ac", "1", "-c:a", "aac",
             "-b:a", "192k", "-t", f"{tong:.3f}", "-movflags", "+faststart", str(dau_ra)]
    sp.run(lenh, check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Ghép giọng đọc thật và nhạc nền vào video demo.")
    ap.add_argument("--mot-file", type=Path, help="Cách A: một tệp ghi âm cả video")
    ap.add_argument("--lech", type=float, default=0.0, help="Cách A: dời giọng (giây), âm = sớm hơn")
    ap.add_argument("--thu-muc", type=Path, default=THU_MUC / "ban_ghi", help="Cách B: thư mục 01–36")
    ap.add_argument("--kiem-tra", action="store_true", help="Cách B: chỉ kiểm tra")
    ap.add_argument("--nhac", type=Path, default=NHAC_MAC_DINH, help="Tệp nhạc nền")
    ap.add_argument("--khong-nhac", action="store_true", help="Không chèn nhạc nền")
    ap.add_argument("--am-luong-nhac", type=float, default=-27.0,
                    help="Mức nhạc nền trước khi hạ, LUFS (mặc định -27: khoảng nghỉ ≈ -31, khi có lời ≈ -37; giọng -16)")
    ap.add_argument("--output", type=Path, default=DAU_RA, help="Tệp MP4 xuất ra")
    args = ap.parse_args()

    if args.output.exists() and not args.kiem_tra:
        print(f"Tệp đã tồn tại, chọn tên khác bằng --output: {args.output}")
        return 1
    giong = track_mot_file(args.mot_file, args.lech) if args.mot_file else track_tung_cau(args.thu_muc, args.kiem_tra)
    if giong is None:
        return 0 if args.kiem_tra else 1
    nhac = None
    if not args.khong_nhac:
        if not args.nhac.exists():
            print(f"Không thấy nhạc nền {args.nhac}. Chạy python3 tao_nhac_nen.py hoặc dùng --khong-nhac.")
            return 1
        nhac = args.nhac
    xuat(giong, args.output, nhac, args.am_luong_nhac)
    print("Đã xuất:", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
