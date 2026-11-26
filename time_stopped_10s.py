import hashlib
import math
import os
import struct
import wave
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from manim import *
from mutagen.mp3 import MP3

load_dotenv()

AUDIO_DIR = "audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

api_key = os.environ.get("ELEVENLABS_API_KEY")
voice_id = os.environ.get("ENGLISH_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
client = ElevenLabs(api_key=api_key) if api_key else None


def get_voice_audio(text: str, key: str) -> str:
    """Generates and caches an ElevenLabs MP3 for a dialogue line."""
    digest = hashlib.md5(f"{voice_id}:{text}".encode("utf-8")).hexdigest()[:8]
    filepath = os.path.join(AUDIO_DIR, f"{key}_{digest}.mp3")

    if not os.path.exists(filepath):
        if not client:
            raise ValueError("ELEVENLABS_API_KEY not found in .env")

        audio_stream = client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
        with open(filepath, "wb") as f:
            for chunk in audio_stream:
                if chunk:
                    f.write(chunk)

    return filepath


def get_sfx_wav(kind: str) -> str:
    """Generates lightweight local sound effects ('dramatic' or 'whoosh') in audio/."""
    filepath = os.path.join(AUDIO_DIR, f"sfx_{kind}.wav")
    if os.path.exists(filepath):
        return filepath

    sample_rate = 44100
    samples = []

    if kind == "dramatic":
        # Three punchy low brass/bass hits: DUN DUN DUUUN!
        notes = [(110.0, 0.22), (110.0, 0.22), (82.41, 0.75)]
        for freq, dur in notes:
            n_samples = int(sample_rate * dur)
            for i in range(n_samples):
                t = i / sample_rate
                env = min(1.0, t / 0.02) * math.exp(-3.2 * t / dur)
                val = (
                    0.55 * math.sin(2 * math.pi * freq * t)
                    + 0.30 * math.sin(2 * math.pi * freq * 2 * t)
                    + 0.15 * math.sin(2 * math.pi * freq * 3 * t)
                )
                samples.append(int(16000 * env * val))
            # Short gap between hits
            gap_samples = int(sample_rate * 0.06)
            samples.extend([0] * gap_samples)

    elif kind == "whoosh":
        # Sweeping whoosh effect: WHOOSHHH!
        dur = 0.75
        n_samples = int(sample_rate * dur)
        phase = 0.0
        for i in range(n_samples):
            frac = i / n_samples
            t = i / sample_rate
            # Rise in middle, fade out at end
            env = math.sin(math.pi * frac) ** 1.4
            freq = 140.0 + 520.0 * (frac ** 1.7)
            phase += 2 * math.pi * freq / sample_rate
            # Mix filtered-like harmonic + pseudo-noise
            pseudo_noise = math.sin(12.9898 * (i + 1) * 78.233) * 43758.5453
            noise_val = (pseudo_noise - math.floor(pseudo_noise)) * 2.0 - 1.0
            val = 0.45 * math.sin(phase) + 0.55 * noise_val
            samples.append(int(14000 * env * val))

    with wave.open(filepath, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        packed = struct.pack("<" + "h" * len(samples), *samples)
        wav_file.writeframes(packed)

    return filepath


def get_media_duration(filepath: str) -> float:
    if filepath.lower().endswith(".mp3"):
        return float(MP3(filepath).info.length)
    with wave.open(filepath, "r") as w:
        return w.getnframes() / float(w.getframerate())


def make_character(name: str, color: ManimColor, mood: str = "neutral") -> VGroup:
    """Creates a clean stylized cartoon character badge + head + body."""
    body = RoundedRectangle(width=1.25, height=1.35, corner_radius=0.25, color=color, fill_opacity=0.22)
    head = Circle(radius=0.58, color=color, fill_opacity=0.35).next_to(body, UP, buff=0.08)

    left_eye = Dot(radius=0.06, color=WHITE).shift(head.get_center() + LEFT * 0.18 + UP * 0.08)
    right_eye = Dot(radius=0.06, color=WHITE).shift(head.get_center() + RIGHT * 0.18 + UP * 0.08)

    if mood == "shock":
        mouth = Circle(radius=0.11, color=WHITE).shift(head.get_center() + DOWN * 0.18)
    elif mood == "grin":
        mouth = Arc(radius=0.18, start_angle=PI * 1.15, angle=PI * 0.7, color=WHITE).shift(
            head.get_center() + DOWN * 0.12
        )
    elif mood == "angry":
        mouth = Arc(radius=0.16, start_angle=PI * 0.15, angle=PI * 0.7, color=RED_B).shift(
            head.get_center() + DOWN * 0.25
        )
    else:
        mouth = Line(LEFT * 0.14, RIGHT * 0.14, color=WHITE).shift(head.get_center() + DOWN * 0.18)

    label = Text(name, font_size=22, color=color).next_to(body, DOWN, buff=0.12)
    return VGroup(body, head, left_eye, right_eye, mouth, label)


class TimeStopped10Seconds(Scene):
    def make_subtitle_box(self, speaker: str, line: str, speaker_color: ManimColor) -> VGroup:
        panel = RoundedRectangle(
            width=12.4,
            height=1.35,
            corner_radius=0.18,
            color=speaker_color,
            fill_color="#101522",
            fill_opacity=0.92,
        ).to_edge(DOWN, buff=0.25)

        tag = Text(f"{speaker}:", font_size=24, color=speaker_color, weight=BOLD)
        tag.move_to(panel.get_left() + RIGHT * 1.15 + UP * 0.26)

        wrapped = line
        if len(line) > 78:
            words = line.split()
            mid = len(words) // 2
            wrapped = " ".join(words[:mid]) + "\n" + " ".join(words[mid:])

        txt = Text(wrapped, font_size=22, color=WHITE).next_to(tag, RIGHT, buff=0.25).align_to(tag, UP)
        # Keep text nicely inside panel
        if txt.get_right()[0] > panel.get_right()[0] - 0.35:
            txt.scale_to_fit_width(panel.width - 2.6)
        return VGroup(panel, tag, txt)

    def speak_line(
        self,
        speaker: str,
        line: str,
        key: str,
        speaker_color: ManimColor = YELLOW,
        pad: float = 0.25,
    ):
        audio_path = get_voice_audio(line, key)
        duration = get_media_duration(audio_path)
        sub = self.make_subtitle_box(speaker, line, speaker_color)
        self.play(FadeIn(sub, shift=UP * 0.12), run_time=0.25)
        self.add_sound(audio_path)
        rem = max(0.1, duration - 0.25)
        self.wait(rem + pad)
        self.play(FadeOut(sub, shift=DOWN * 0.1), run_time=0.2)

    def play_sfx(self, kind: str, banner_text: str, color: ManimColor = RED):
        sfx_path = get_sfx_wav(kind)
        duration = get_media_duration(sfx_path)
        banner = VGroup(
            RoundedRectangle(width=6.6, height=1.0, corner_radius=0.16, color=color, fill_opacity=0.25),
            Text(banner_text, font_size=34, color=color, weight=BOLD),
        )
        banner[1].move_to(banner[0])
        self.play(FadeIn(banner, scale=1.15), run_time=0.18)
        self.add_sound(sfx_path)
        self.wait(duration + 0.15)
        self.play(FadeOut(banner), run_time=0.15)

    def construct(self):
        # Clock HUD in top-right
        clock_box = RoundedRectangle(width=3.2, height=0.72, corner_radius=0.14, color=TEAL, fill_opacity=0.2)
        clock_txt = Text("TIMER: 10.0s", font_size=24, color=TEAL, weight=BOLD)
        clock_hud = VGroup(clock_box, clock_txt).to_corner(UR, buff=0.3)

        # ---------------------------------------------------------
        # [0:00–0:08] THE MYSTERY
        # ---------------------------------------------------------
        act1 = Text("ACT I: THE MYSTERY", font_size=28, color=PURPLE_B).to_corner(UL, buff=0.3)
        title = Text("WHAT IF TIME STOPPED\nFOR 10 SECONDS?", font_size=50, color=GOLD, weight=BOLD)
        self.play(Write(title), FadeIn(act1))
        self.speak_line(
            "Narrator",
            "What if... time suddenly stopped for TEN seconds? No movement. No sound. No life...",
            "s1_n1",
            speaker_color=PURPLE_B,
        )
        self.play(FadeOut(title), FadeIn(clock_hud))

        # ---------------------------------------------------------
        # [0:08–0:18] THE DISCOVERY
        # ---------------------------------------------------------
        self.play(Transform(act1, Text("ACT II: THE DISCOVERY", font_size=28, color=BLUE_B).to_corner(UL, buff=0.3)))
        alex = make_character("Alex", BLUE_B, mood="shock").shift(LEFT * 3.2 + DOWN * 0.2)
        frozen_teacher = make_character("Teacher (FROZEN)", GREY_B, mood="neutral").shift(RIGHT * 3.2 + DOWN * 0.2)
        freeze_tag = Text("FROZEN IN TIME", font_size=22, color=TEAL).next_to(frozen_teacher, UP, buff=0.15)

        self.play(FadeIn(alex), FadeIn(frozen_teacher), FadeIn(freeze_tag))
        self.speak_line(
            "Narrator",
            "Well, Alex was just walking to school when suddenly... EVERYTHING FROZE!",
            "s2_n1",
            speaker_color=BLUE_B,
        )
        self.speak_line(
            "Alex",
            "WHAT?! Even my teacher's lecture stopped? FINALLY! GOD IS REAL!",
            "s2_a1",
            speaker_color=YELLOW,
        )

        # ---------------------------------------------------------
        # [0:18–0:30] THE CHAOS
        # ---------------------------------------------------------
        self.play(Transform(act1, Text("ACT III: THE CHAOS", font_size=28, color=ORANGE).to_corner(UL, buff=0.3)))
        alex_grin = make_character("Alex", GREEN_B, mood="grin").move_to(alex)
        self.play(Transform(alex, alex_grin))

        self.speak_line(
            "Alex",
            "Ten seconds? That's enough time to become a LEGEND!",
            "s3_a1",
            speaker_color=GREEN_B,
        )

        chaos_items = VGroup(
            Text("1. Grabbed a Pizza", font_size=28, color=YELLOW),
            Text("2. Changed Hairstyle", font_size=28, color=PINK),
            Text("3. Stole Yesterday's Homework", font_size=28, color=TEAL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(ORIGIN + UP * 0.35)

        self.play(LaggedStart(*[FadeIn(item, shift=RIGHT * 0.3) for item in chaos_items], lag_ratio=0.25))
        self.speak_line(
            "Narrator",
            "He ran to the fridge, grabbed a pizza, changed his hairstyle, and even stole his own homework from yesterday!",
            "s3_n1",
            speaker_color=ORANGE,
        )
        self.speak_line(
            "Alex",
            "HAHA! I'm a genius!",
            "s3_a2",
            speaker_color=GREEN_B,
        )
        self.play(FadeOut(chaos_items), FadeOut(frozen_teacher), FadeOut(freeze_tag))

        # ---------------------------------------------------------
        # [0:30–0:42] THE TWIST
        # ---------------------------------------------------------
        self.play(Transform(act1, Text("ACT IV: THE TWIST", font_size=28, color=RED_B).to_corner(UL, buff=0.3)))
        alex_center = alex.animate.move_to(ORIGIN + UP * 0.25)
        self.play(alex_center)

        self.speak_line(
            "Narrator",
            "But wait... there was ONE problem.",
            "s4_n1",
            speaker_color=RED_B,
        )
        self.speak_line(
            "Alex",
            "If time is stopped... HOW AM I MOVING?",
            "s4_a1",
            speaker_color=YELLOW,
        )
        self.play_sfx("dramatic", "DUN DUN DUUUN!", color=RED_B)

        # ---------------------------------------------------------
        # [0:42–0:53] THE PANIC
        # ---------------------------------------------------------
        self.play(Transform(act1, Text("ACT V: THE PANIC", font_size=28, color=MAROON_B).to_corner(UL, buff=0.3)))
        alex_panic = make_character("Alex", RED_B, mood="shock").move_to(alex)
        self.play(Transform(alex, alex_panic), Wiggle(alex))

        self.speak_line(
            "Alex",
            "WAIT... AM I THE MAIN CHARACTER?!",
            "s5_a1",
            speaker_color=RED_B,
        )

        countdown = Text("3... 2... 1...", font_size=54, color=GOLD, weight=BOLD).shift(UP * 0.4)
        self.play(FadeOut(alex), FadeIn(countdown))
        self.speak_line(
            "Narrator",
            "Three... Two... One...",
            "s5_n1",
            speaker_color=GOLD,
        )
        self.play(FadeOut(countdown))
        self.play_sfx("whoosh", "WHOOSHHH!", color=TEAL)

        # ---------------------------------------------------------
        # [0:53–1:00] THE PUNCHLINE
        # ---------------------------------------------------------
        self.play(Transform(act1, Text("ACT VI: THE PUNCHLINE", font_size=28, color=GREEN_B).to_corner(UL, buff=0.3)))
        new_clock = Text("TIME: RESUMED", font_size=24, color=GREEN_B, weight=BOLD).move_to(clock_txt)
        angry_teacher = make_character("Teacher", RED_B, mood="angry").shift(LEFT * 3.0 + DOWN * 0.15)
        pizza_alex = make_character("Alex + Pizza", YELLOW, mood="grin").shift(RIGHT * 3.0 + DOWN * 0.15)

        self.play(Transform(clock_txt, new_clock), FadeIn(angry_teacher), FadeIn(pizza_alex))
        self.speak_line(
            "Narrator",
            "TIME RESUMED!",
            "s6_n1",
            speaker_color=GREEN_B,
        )
        self.speak_line(
            "Teacher",
            "ALEX! WHY ARE YOU HOLDING A PIZZA IN CLASS?!",
            "s6_t1",
            speaker_color=RED_B,
        )
        self.speak_line(
            "Alex",
            "Sir... time management.",
            "s6_a1",
            speaker_color=YELLOW,
        )
        self.speak_line(
            "Narrator",
            "Bro stopped time... but couldn't stop his teacher!",
            "s6_n2",
            speaker_color=GOLD,
        )
