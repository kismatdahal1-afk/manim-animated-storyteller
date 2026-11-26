# Manim ElevenLabs Voice Sync

Automate educational and comedic animated videos in **Manim Community Edition** with scene-by-scene **ElevenLabs** narration, local audio caching, duration-matched timing, and procedural sound effects—all run directly from VS Code.

## Features

- **Scene-Synced AI Narration:** Generates speech via the ElevenLabs API (`eleven_multilingual_v2`), measures audio length with `mutagen`, and syncs animations using `self.add_sound(...)` and `self.wait(...)`.
- **Smart Local Caching:** Saves generated `.mp3` files in `audio/` using content + voice hashes so re-renders do not waste API credits.
- **Procedural Sound Effects:** Synthesizes lightweight `.wav` cues (`tick`, `sparkle`, `boing`, `pop`, `boom`, `scratch`, `rising`, `click`, `victory`) locally in `audio/` without needing external SFX assets.
- **Rich Visuals & Layouts:** Supports both standard widescreen and vertical `9:16` (`1080×1920`) animations with custom characters, unit grids, equations, and on-screen subtitles.
