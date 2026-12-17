import argparse
import asyncio
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import edge_tts
from pydub import AudioSegment

ROOT = Path(__file__).resolve().parent
SRT_PATH = ROOT / "palindrome_nepali.srt"
VIDEO_PATH = ROOT / "media" / "videos" / "palindrome_animation" / "1080p60" / "PalindromeNumberLesson.mp4"
AUDIO_DIR = ROOT / "audio" / "palindrome_vo_sagar"
OUTPUT_DIR = ROOT / "output"
VOICE = "ne-NP-SagarNeural"
TOTAL_MS = 63_000
FIT_BUFFER_MS = 100
FFMPEG = r"C:\ffmpeg\bin\ffmpeg.exe"
FFPROBE = r"C:\ffmpeg\bin\ffprobe.exe"
SPEECH_OVERRIDES = {
    3: "m बराबर reverse x ले x को value, reverse function लाई argument पठाउँछ।",
    5: "rev बराबर 0 बाट सुरु। अब while loop भित्र छिरौं।",
    6: "x मोड 10 ले 1 निकाल्छ; rev बराबर 0 गुणा 10 जोड 1 बराबर 1।",
    7: "x भाग 10 ले 121, 12 बन्छ; 12 मोड 10 बराबर 2, rev बराबर 12।",
    8: "1 मोड 10 बराबर 1; rev बराबर 12 गुणा 10 जोड 1 बराबर 121, र x जीरो।",
    9: "x शून्यभन्दा ठूलो छैन, false; loop रोकियो। return rev ले 121, main को m मा फर्काउँछ।",
    10: "अब m बराबर x: 121 बराबर 121, बराबर! त्यसैले यो Palindrome Number हो!",
    12: "Recap: 121 को reverse 121, m बराबर x, Palindrome!",
}


def parse_timestamp(value):
    hours, minutes, rest = value.split(":")
    seconds, millis = rest.split(",")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def parse_srt(path):
    raw = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
    cues = []
    for block in re.split(r"\n\s*\n", raw):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        match = re.match(r"^(\d+:\d+:\d+,\d+)\s*-->\s*(\d+:\d+:\d+,\d+)$", lines[1])
        if not match:
            raise ValueError(f"Bad SRT timing line: {lines[1]}")
        cues.append(
            {
                "index": int(lines[0]),
                "start": parse_timestamp(match.group(1)),
                "end": parse_timestamp(match.group(2)),
                "text": " ".join(lines[2:]),
            }
        )
    return cues


async def synthesize(text, destination, rate_percent):
    last_error = None
    for attempt in range(1, 4):
        try:
            communicate = edge_tts.Communicate(
                text,
                VOICE,
                rate=f"{rate_percent:+d}%",
            )
            await communicate.save(str(destination))
            if destination.exists() and destination.stat().st_size > 1000:
                return
            raise RuntimeError("Edge TTS returned an empty audio file")
        except Exception as exc:
            last_error = exc
            print(f"[retry {attempt}/3] {destination.name}: {type(exc).__name__}: {exc}")
            await asyncio.sleep(1.5 * attempt)
    raise RuntimeError(f"Voice generation failed for {destination.name}: {last_error}")


def load_trimmed(path):
    segment = AudioSegment.from_file(path)
    return segment.strip_silence(silence_len=80, silence_thresh=-45, padding=40)


async def generate_cue(cue, force=False):
    window_ms = round((cue["end"] - cue["start"]) * 1000)
    max_ms = max(500, window_ms - FIT_BUFFER_MS)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    caption_text = cue["text"]
    speech_text = SPEECH_OVERRIDES.get(cue["index"], caption_text)
    text_hash = hashlib.sha1(speech_text.encode("utf-8")).hexdigest()[:8]
    rate = 0
    last_path = None
    last_segment = None
    for _ in range(5):
        stem = f"cue_{cue['index']:02d}_{text_hash}_r{rate:+d}"
        mp3_path = AUDIO_DIR / f"{stem}.mp3"
        if force or not mp3_path.exists():
            print(f"[tts] cue {cue['index']:02d} rate {rate:+d}% -> {mp3_path.name}")
            await synthesize(speech_text, mp3_path, rate)
        if mp3_path == last_path and last_segment is not None:
            segment = last_segment
        else:
            segment = load_trimmed(mp3_path)
        duration_ms = len(segment)
        last_path = mp3_path
        last_segment = segment
        if duration_ms <= max_ms:
            break
        ratio = duration_ms / max_ms
        increase = max(3, math.ceil((ratio - 1) * 100) + 3)
        new_rate = min(70, rate + increase)
        if new_rate == rate:
            break
        rate = new_rate
    if len(segment) > max_ms:
        ratio = len(segment) / max_ms
        fit_path = AUDIO_DIR / f"cue_{cue['index']:02d}_fit.wav"
        segment.set_frame_rate(48000).set_channels(1).export(fit_path, format="wav")
        stretched = AUDIO_DIR / f"cue_{cue['index']:02d}_stretched.wav"
        subprocess.run(
            [FFMPEG, "-y", "-i", str(fit_path), "-filter:a", f"atempo={ratio:.5f}", str(stretched)],
            check=True,
            capture_output=True,
        )
        segment = AudioSegment.from_file(stretched)
    fit_path = AUDIO_DIR / f"cue_{cue['index']:02d}_fit.wav"
    segment.set_frame_rate(48000).set_channels(1).export(fit_path, format="wav")
    return {
        "index": cue["index"],
        "start": cue["start"],
        "end": cue["end"],
        "window_ms": window_ms,
        "max_ms": max_ms,
        "rate_percent": rate,
        "duration_ms": len(segment),
        "caption_text": caption_text,
        "speech_text": speech_text,
        "raw_path": str(last_path),
        "fit_path": str(fit_path),
    }


def build_track(results):
    track = AudioSegment.silent(duration=TOTAL_MS, frame_rate=48000).set_channels(2)
    for result in results:
        segment = AudioSegment.from_file(result["fit_path"]).set_frame_rate(48000).set_channels(2)
        position_ms = round(result["start"] * 1000)
        if position_ms + len(segment) > TOTAL_MS:
            segment = segment[: max(0, TOTAL_MS - position_ms)]
        track = track.overlay(segment, position=position_ms)
    track = (track + 2.5).set_frame_rate(48000).set_channels(2)[:TOTAL_MS]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    wav_path = OUTPUT_DIR / "palindrome_voiceover_63s.wav"
    track.export(wav_path, format="wav")
    return wav_path


def mux(video_path, wav_path, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        FFMPEG,
        "-y",
        "-i",
        str(video_path),
        "-i",
        str(wav_path),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-frames:v",
        "3780",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-t",
        "63",
        "-movflags",
        "+faststart",
        str(output_path),
    ]
    completed = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return completed.stderr


def probe(path):
    completed = subprocess.run(
        [
            FFPROBE,
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return json.loads(completed.stdout)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-mux", action="store_true")
    args = parser.parse_args()

    cues = parse_srt(SRT_PATH)
    print(f"[srt] {len(cues)} cues, first {cues[0]['start']:.3f}s, last end {cues[-1]['end']:.3f}s")
    results = []
    for cue in cues:
        result = await generate_cue(cue, force=args.force)
        results.append(result)
        status = "OK" if result["duration_ms"] <= result["max_ms"] else "OVER"
        print(
            f"[cue {result['index']:02d}] {result['start']:.3f}-{result['end']:.3f}s "
            f"window={result['window_ms']}ms audio={result['duration_ms']}ms rate={result['rate_percent']:+d}% [{status}]"
        )

    wav_path = build_track(results)
    print(f"[audio] wrote {wav_path}")

    report_path = OUTPUT_DIR / "palindrome_voiceover_report.json"
    report_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[report] wrote {report_path}")

    if not args.skip_mux:
        final_path = OUTPUT_DIR / "palindrome_number_final.mp4"
        mux(VIDEO_PATH, wav_path, final_path)
        print(f"[mux] wrote {final_path}")
        print(json.dumps(probe(final_path), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
