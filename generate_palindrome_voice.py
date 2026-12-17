import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

from palindrome_animation import CUES, TOTAL_DURATION, build_srt

ROOT = Path(__file__).resolve().parent
AUDIO_DIR = ROOT / "audio"
CUE_DIR = AUDIO_DIR / "palindrome_cues"
ALIGNED_OUTPUT = AUDIO_DIR / "palindrome_vo_aligned.mp3"
SRT_PATH = ROOT / "palindrome_nepali.srt"

DEFAULT_MODEL = "eleven_multilingual_v2"
TAG_RE = re.compile(r"\[[^\]]+\]\s*")


def resolve_ffmpeg():
    candidates = [
        os.environ.get("FFMPEG_BIN"),
        r"C:\ffmpeg\bin\ffmpeg.exe",
        shutil.which("ffmpeg"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return "ffmpeg"


def strip_tags(text):
    return TAG_RE.sub("", text).strip()


def safe_name(value):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)[:40]


def get_cache_dir(voice_id, model_id, keep_tags):
    key = f"{voice_id}|{model_id}|{'tags' if keep_tags else 'clean'}|v2"
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
    folder = f"{safe_name(voice_id)}_{safe_name(model_id)}_{'tags' if keep_tags else 'clean'}_{digest}"
    return CUE_DIR / folder


def mp3_duration(path):
    from mutagen.mp3 import MP3

    return float(MP3(str(path)).info.length)


def synthesize_cues(voice_id, model_id, api_key, keep_tags, cache_dir, force):
    from elevenlabs import VoiceSettings
    from elevenlabs.client import ElevenLabs

    client = None
    cache_dir.mkdir(parents=True, exist_ok=True)
    for cue in CUES:
        target = cache_dir / f"{cue['id']}.mp3"
        if target.exists() and target.stat().st_size > 0 and not force:
            print(f"[cache] {cue['id']} -> {target.name}")
            continue
        if client is None:
            if not api_key:
                raise SystemExit("ELEVENLABS_API_KEY is missing and some cue audio is not cached.")
            client = ElevenLabs(api_key=api_key)
        text = cue["narration"] if keep_tags else strip_tags(cue["narration"])
        print(f"[voice] {cue['id']} ({len(text)} chars) -> {target.name}")
        audio = b"".join(
            client.text_to_speech.convert(
                voice_id=voice_id,
                model_id=model_id,
                text=text,
                output_format="mp3_44100_128",
                voice_settings=VoiceSettings(
                    stability=0.45,
                    similarity_boost=0.78,
                    style=0.28,
                    use_speaker_boost=True,
                    speed=1.0,
                ),
            )
        )
        if not audio:
            raise RuntimeError(f"ElevenLabs returned no audio for {cue['id']}.")
        target.write_bytes(audio)


def check_durations(cache_dir):
    overruns = []
    for cue in CUES:
        path = cache_dir / f"{cue['id']}.mp3"
        window = cue["end"] - cue["start"]
        if path.exists() and path.stat().st_size > 0:
            try:
                duration = mp3_duration(path)
            except Exception as exc:
                print(f"[warn] {cue['id']} could not be measured: {exc}")
                overruns.append((cue["id"], window, None))
                continue
            slack = window - duration
            print(
                f"[timing] {cue['id']}  window {cue['start']:.2f}-{cue['end']:.2f} "
                f"({window:.2f}s)  audio {duration:.2f}s  slack {slack:+.2f}s"
            )
            if duration > window + 0.05:
                overruns.append((cue["id"], window, duration))
        else:
            print(f"[timing] {cue['id']}  window {cue['start']:.2f}-{cue['end']:.2f}  (not cached)")
    return overruns


def build_aligned_track(cache_dir, ffmpeg):
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    command = [ffmpeg, "-y", "-loglevel", "error"]
    filters = []
    for index, cue in enumerate(CUES):
        source = cache_dir / f"{cue['id']}.mp3"
        if not source.exists():
            raise FileNotFoundError(f"Missing cue audio: {source}")
        command.extend(["-i", str(source)])
        delay_ms = int(round(cue["start"] * 1000))
        filters.append(f"[{index}:a]aresample=48000,adelay={delay_ms}:all=1[a{index}]")
    mix_inputs = "".join(f"[a{index}]" for index in range(len(CUES)))
    filters.append(
        f"{mix_inputs}amix=inputs={len(CUES)}:normalize=0:dropout_transition=0,"
        f"apad=whole_dur={TOTAL_DURATION:.3f},atrim=0:{TOTAL_DURATION:.3f},"
        f"loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    )
    command.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[aout]",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-t",
            f"{TOTAL_DURATION:.3f}",
            str(ALIGNED_OUTPUT),
        ]
    )
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description="Generate aligned Nepali narration for the palindrome lesson.")
    parser.add_argument("--write-srt", action="store_true", help="write palindrome_nepali.srt and exit")
    parser.add_argument("--dry-run", action="store_true", help="show cache/timing status without API calls or encoding")
    parser.add_argument("--voice", default=None, help="override Nepali/English voice ID")
    parser.add_argument("--model", default=None, help="override ElevenLabs model ID")
    parser.add_argument("--no-tags", action="store_true", help="strip [delivery tags] even for a v3 model")
    parser.add_argument("--force", action="store_true", help="re-synthesize all cues")
    args = parser.parse_args()

    if args.write_srt:
        SRT_PATH.write_text(build_srt(), encoding="utf-8")
        print(f"[srt] wrote {SRT_PATH}")
        return

    load_dotenv(ROOT / ".env")
    api_key = os.getenv("ELEVENLABS_API_KEY")
    nepali_voice = os.getenv("NEPALI_VOICE_ID")
    voice_id = args.voice or nepali_voice or os.getenv("ENGLISH_VOICE_ID")
    model_id = args.model or os.getenv("ELEVENLABS_MODEL_ID") or DEFAULT_MODEL
    keep_tags = ("v3" in model_id.lower()) and not args.no_tags
    if not voice_id:
        raise SystemExit("Set NEPALI_VOICE_ID or ENGLISH_VOICE_ID in .env, or pass --voice.")
    if not args.voice and not nepali_voice:
        print("[warn] NEPALI_VOICE_ID is not set; using ENGLISH_VOICE_ID with the multilingual model.")
    cache_dir = get_cache_dir(voice_id, model_id, keep_tags)
    print(f"[config] voice={voice_id} model={model_id} tags={'kept' if keep_tags else 'stripped'}")
    print(f"[config] cache={cache_dir}")
    print(f"[config] target={TOTAL_DURATION:.2f}s (lesson cues end at {CUES[-1]['end']:.2f}s; credits outro silent)")

    if args.dry_run:
        print(f"[dry-run] wouldn't call ElevenLabs; no audio encoded to {ALIGNED_OUTPUT}")
        check_durations(cache_dir)
        return

    synthesize_cues(voice_id, model_id, api_key, keep_tags, cache_dir, args.force)
    overruns = check_durations(cache_dir)
    if overruns:
        print("[warn] Some cues exceed their windows and may overlap the next line:")
        for cue_id, window, duration in overruns:
            shown = "unknown" if duration is None else f"{duration:.2f}s"
            print(f"  - {cue_id}: window {window:.2f}s, audio {shown}")
    ffmpeg = resolve_ffmpeg()
    print(f"[ffmpeg] {ffmpeg}")
    print(f"[encode] building {TOTAL_DURATION:.2f}s aligned narration...")
    build_aligned_track(cache_dir, ffmpeg)
    print(f"[done] wrote {ALIGNED_OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(f"[error] command failed with exit code {exc.returncode}", file=sys.stderr)
        raise
