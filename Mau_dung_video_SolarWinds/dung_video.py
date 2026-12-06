#!/usr/bin/env python3
"""Dựng lại video SolarWinds/SUNBURST với lời thoại trong Markdown."""

from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from shutil import copyfileobj
import subprocess as sp
from tempfile import TemporaryDirectory
import wave

from khung_hinh import export_video, wrap


FOLDER = Path(__file__).resolve().parent.parent
SOURCE = FOLDER / "06_Kich_ban_video_SolarWinds.md"
OUTPUT = FOLDER / "05_Video_demo_SolarWinds_SUNBURST_cap_nhat.mp4"
RATE = 24000
TOTAL = 285
# Tên cảnh, thời điểm vào, thời điểm ra và số đoạn giọng đọc.
SCENES = [
    ("open", 0, 12, 2),
    ("supply", 12, 35, 2),
    ("install", 35, 53, 2),
    ("logs", 53, 76, 3),
    ("outbound", 76, 89, 2),
    ("risk", 89, 100, 2),
    ("replay", 100, 116, 3),
    ("block", 116, 140, 4),
    ("siem", 140, 166, 3),
    ("segment", 166, 200, 3),
    ("verify", 200, 214, 2),
    ("isolate", 214, 228, 2),
    ("identity", 228, 245, 2),
    ("restore", 245, 255, 1),
    ("compare", 255, 274, 2),
    ("close", 274, 285, 1),
]
ALIASES = {
    "SolarWinds": "Sô la Uyn",
    "SUNBURST": "Sân Bớt",
    "Orion": "Ô ri on",
    "DNS": "đi en ét",
    "SIEM": "xiêm",
    "SOC": "ét ô xê",
}
CHAPTERS = (
    (0, 100, "Mô phỏng cuộc tấn công"),
    (100, 200, "Phát lại với phòng thủ"),
    (200, 255, "Ứng cứu và phục hồi"),
    (255, 285, "So sánh kết quả"),
)


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def read_storyboard(markdown):
    table = markdown.partition("## Kịch bản từng cảnh\n")[2].split("\n## ", 1)[0]
    rows = [
        re.split(r"(?<!\\)\|", line.strip()[1:-1])
        for line in table.splitlines()
        if line.strip().startswith("|`") or line.strip().startswith("| `")
    ]
    if len(rows) != len(SCENES):
        raise ValueError(f"Bảng kịch bản cần {len(SCENES)} dòng cảnh. Tìm thấy {len(rows)}.")
    storyboard = []
    for row, (scene, start, end, cue_count) in zip(rows, SCENES):
        if len(row) != 5:
            raise ValueError(f"Cảnh {scene} cần đúng năm cột.")
        key, window, _, _, narration = (cell.strip() for cell in row)
        if key != f"`{scene}`" or window != f"{clock(start)}–{clock(end)}":
            raise ValueError(f"Giữ mã {scene} và mốc {clock(start)}–{clock(end)}.")
        cues = [part.strip().replace(r"\|", "|") for part in re.split(r"<br\s*/?>", narration)]
        if len(cues) != cue_count or not all(cues):
            raise ValueError(f"Cảnh {scene} cần {cue_count} đoạn lời thoại có nội dung.")
        if any(len(wrap(cue, 1342, 30, "demi")) > 2 for cue in cues):
            raise ValueError(f"Rút ngắn đoạn lời thoại ở cảnh {scene} để vừa hai dòng phụ đề.")
        storyboard.append((scene, start, end, cues))
    return storyboard


def synthesize(task):
    clip, spoken = task
    for term, pronunciation in ALIASES.items():
        spoken = spoken.replace(term, pronunciation)
    script = clip.with_suffix(".txt")
    script.write_text(spoken, encoding="utf-8")
    sp.run(["say", "-v", "Linh", "-r", "163", "-o", str(clip), "-f", str(script)], check=True)


def build_narration(storyboard, work):
    clips = {
        (scene, i): work / f"{scene}-{i}.aiff"
        for scene, _, _, narration in storyboard for i in range(len(narration))
    }
    tasks = [
        (clips[scene, i], line)
        for scene, _, _, narration in storyboard for i, line in enumerate(narration)
    ]
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(synthesize, tasks))
    waveform = bytearray(TOTAL * RATE * 2)
    timeline = []
    for scene, start, end, narration in storyboard:
        files = [clips[scene, i] for i in range(len(narration))]
        durations = [
            float(sp.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(file)]))
            for file in files
        ]
        span = end - start
        lead = 0.08 if scene == "open" else 0.35
        gap = min(1.35, max(0.32, (span - sum(durations)) * 0.15))
        if scene == "segment":
            gap = 4.6
        budget = min(span * 0.89, span - lead - 0.42) - gap * (len(narration) - 1)
        tempo = max(0.78 if scene == "close" else 0.86, sum(durations) / budget)
        position = start + lead
        cues = []
        for line, file in zip(narration, files):
            audio = sp.check_output([
                "ffmpeg", "-nostdin", "-v", "error", "-i", str(file),
                "-af", f"atempo={tempo:.6f},highpass=f=72,alimiter=limit=0.92",
                "-ar", str(RATE), "-ac", "1", "-f", "s16le", "-",
            ])
            offset = round(position * RATE) * 2
            finish = (offset + len(audio)) / (2 * RATE)
            if finish > end - 0.15:
                raise ValueError(f"Rút ngắn lời thoại cảnh {scene} để vừa mốc kết thúc.")
            waveform[offset:offset + len(audio)] = audio
            cues.append({"start": position - start, "end": finish - start, "text": line})
            position = finish + gap
        timeline.append({"scene": scene, "start": start, "end": end, "cues": cues})
    audio_path = work / "narration.wav"
    with wave.open(str(audio_path), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(waveform)
    return timeline, audio_path


def write_chapters(path):
    metadata = [";FFMETADATA1", "title=SolarWinds / SUNBURST — Mô phỏng và phòng thủ",
                "comment=Video minh họa môn Bảo mật hệ thống thông tin. Minh Hải và nhật ký đều là giả lập."]
    for start, end, title in CHAPTERS:
        metadata.extend(("[CHAPTER]", "TIMEBASE=1/1000", f"START={start * 1000}",
                         f"END={end * 1000}", f"title={title}"))
    path.write_text("\n".join(metadata) + "\n", encoding="utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--script", type=Path, default=SOURCE, help="Tệp kịch bản Markdown")
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Tên tệp MP4 mới")
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise ValueError(f"Tệp đã tồn tại. Chọn tên khác với --output. {args.output}")
        storyboard = read_storyboard(args.script.read_text(encoding="utf-8"))
        with TemporaryDirectory(prefix="solarwinds-") as workdir:
            work = Path(workdir)
            timeline, audio = build_narration(storyboard, work)
            chapter_file, video_file = work / "chapters.ffmeta", work / "video.mp4"
            write_chapters(chapter_file)
            export_video(timeline, audio, chapter_file, video_file)
            with video_file.open("rb") as source, args.output.open("xb") as target:
                copyfileobj(source, target)
    except (OSError, ValueError, sp.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
