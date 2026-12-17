# Palindrome Number in C — Manim Lesson

A 63-second, 1920×1080, 60 fps Manim Community Edition lesson that explains a C program checking whether a number is a palindrome. The first 60 seconds contain the lesson; 60.00–63.00 is a separate 3-second creator-credits outro.

## What Is Included

| File | Purpose |
|---|---|
| `palindrome_animation.py` | Manim scene `PalindromeNumberLesson` (63.0 s total), cue table, code constants, and SRT builder |
| `narration_nepali.md` | Timestamped Nepali voiceover script with ElevenLabs delivery tags and subtitles |
| `palindrome_nepali.srt` | Synchronized Nepali subtitles for cues C01–C13 (0.80–59.70 s) |
| `generate_palindrome_voice.py` | Optional ElevenLabs cue synthesis + FFmpeg alignment helper |
| `audio/` | Cached per-cue narration and aligned narration track |
| `output/` | Final muxed video |

## Lesson Timeline

| Scene | Time | Content |
|---|---:|---|
| 1 | 0–6 s | Mystery: 121 flips to 121; introduces “Palindrome Number” |
| 2 | 6–15 s | `main()`: `x`/`m` declarations, `scanf` input, `m = reverse(x)` call |
| 3 | 15–23 s | `reverse()` call frame, pass-by-value copy, `rev = 0`, `while (x > 0)` |
| 4 | 23–40 s | Three loop iterations: `rem`, `rev`, local `x`; `return rev` → `m = 121` |
| 5 | 40–52 s | `if (m == x)` comparison; 121 ✓ plus 123 → 321 counterexample |
| 6 | 52–60 s | Recap flow, definition, and closing title |
| 7 | 60–63 s | Creator credits outro, exactly 3.0 s, no voiceover |

The C program logic is unchanged; `z` is declared but unused. The counterexample correctly shows `m = 321` and output `321 The number is not palindrome`.

## Requirements

- Manim Community `0.22.1` in `.venv`
- Python `3.14` environment at `.venv\Scripts\python.exe`
- FFmpeg at `C:\ffmpeg\bin\ffmpeg.exe` (or set `FFMPEG_BIN` / add `ffmpeg` to `PATH`)
- Fonts: `Segoe UI`, `Bahnschrift`, `Cascadia Mono`, `Nirmala UI`
- `.env` keys: `ELEVENLABS_API_KEY`, `ENGLISH_VOICE_ID` (optional but recommended: `NEPALI_VOICE_ID`, `ELEVENLABS_MODEL_ID`)

## 1. Render the Manim Video

Full HD 60 fps render:

```powershell
& ".venv\Scripts\manim.exe" -qh --media_dir media palindrome_animation.py PalindromeNumberLesson
```

Expected video:

```text
media\videos\palindrome_animation\1080p60\PalindromeNumberLesson.mp4
```

Fast preview (480p/15 fps):

```powershell
& ".venv\Scripts\manim.exe" -ql --media_dir media_preview palindrome_animation.py PalindromeNumberLesson
```

Optional checks:

```powershell
& ".venv\Scripts\python.exe" -m py_compile palindrome_animation.py generate_palindrome_voice.py
& ".venv\Scripts\python.exe" generate_palindrome_voice.py --write-srt
```

## 2. Generate Nepali Narration (Optional)

`generate_palindrome_voice.py` reads the cue table from `palindrome_animation.py`, synthesizes each cue (cached under `audio/palindrome_cues/`), measures durations, and places cues at their exact start times.

Safe validation without API calls:

```powershell
& ".venv\Scripts\python.exe" generate_palindrome_voice.py --dry-run
```

Synthesize and build `audio\palindrome_vo_aligned.mp3`:

```powershell
& ".venv\Scripts\python.exe" generate_palindrome_voice.py
```

Useful options:

```powershell
# Use a specific Nepali voice (recommended)
& ".venv\Scripts\python.exe" generate_palindrome_voice.py --voice <NEPALI_VOICE_ID>

# Force clean text without [delivery tags]
& ".venv\Scripts\python.exe" generate_palindrome_voice.py --no-tags

# Re-synthesize all cues instead of using cached files
& ".venv\Scripts\python.exe" generate_palindrome_voice.py --force

# Rewrite the SRT file only
& ".venv\Scripts\python.exe" generate_palindrome_voice.py --write-srt
```

Behavior notes:

- Voice priority: `--voice` → `NEPALI_VOICE_ID` → `ENGLISH_VOICE_ID`.
- Model priority: `--model` → `ELEVENLABS_MODEL_ID` → `eleven_multilingual_v2`.
- Custom `[Curious]`/`[Explaining]` tags are kept only when using an Eleven `v3` model; otherwise they are stripped automatically.
- The aligned MP3 is padded/trimmed to **63.0 seconds**. There is no voiceover during 60.00–63.00.
- A neutral, natural Nepali voice is preferred over an expressive English voice. Test one cue in ElevenLabs before spending credits on all 13.

## 3. Mux Video + Audio

Create `output\` first if needed, then run from the project folder:

```powershell
New-Item -ItemType Directory -Force -Path output | Out-Null

ffmpeg -y `
  -i "media\videos\palindrome_animation\1080p60\PalindromeNumberLesson.mp4" `
  -i "audio\palindrome_vo_aligned.mp3" `
  -map 0:v:0 -map 1:a:0 `
  -vf "scale=1920:1080:flags=lanczos,fps=60" `
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p `
  -af "apad=whole_dur=63,atrim=0:63" `
  -c:a aac -b:a 192k -ar 48000 `
  -t 63 -movflags +faststart `
  "output\palindrome_number_final.mp4"
```

### Single-Track ElevenLabs Variant

If you exported one combined narration MP3 instead of per-cue files, delay it slightly so line 1 lands near 0.80 s (adjust the delay if your export already has lead-in silence):

```powershell
ffmpeg -y `
  -i "media\videos\palindrome_animation\1080p60\PalindromeNumberLesson.mp4" `
  -i "audio\narration_single.mp3" `
  -map 0:v:0 -map 1:a:0 `
  -vf "scale=1920:1080:flags=lanczos,fps=60" `
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p `
  -af "adelay=300|300,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur=63,atrim=0:63" `
  -c:a aac -b:a 192k -ar 48000 `
  -t 63 -movflags +faststart `
  "output\palindrome_number_final.mp4"
```

## 4. Final Verification

```powershell
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 "output\palindrome_number_final.mp4"
```

Expected:

- Video: H.264, `1920×1080`, `60/1` fps, exactly `63.0` seconds in the final mux
- Audio: AAC, 48 kHz, exactly `63.0` seconds in the final mux
- The raw Manim render can end a few frames past 63.0 s; `-t 63` in the mux command trims it to the exact 63.0 s deliverable
- Subtitle cues C01–C13 are embedded in the animation up to 59.70 s
- Outro (60.00–63.00 s): background glow, `CREATED BY`, **Kismat Dahal**, production credits, tagline, smooth fade-out
- No fictional company names, logos, or organizations appear anywhere

## Credits Outro Copy (60–63 s)

```text
CREATED BY
Kismat Dahal

Concept & Programming:  Kismat Dahal
Animation:  Manim Community Edition
Voice & Editing:  AI-Assisted Production

Learn • Create • Explore
```
