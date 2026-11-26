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

API_KEY = os.environ.get("ELEVENLABS_API_KEY")
VOICE_ID = os.environ.get("ENGLISH_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
CLIENT = ElevenLabs(api_key=API_KEY) if API_KEY else None


def get_voice_audio(text: str, key: str) -> str:
    """Generates and caches an ElevenLabs MP3 for a dialogue line."""
    digest = hashlib.md5(f"{VOICE_ID}:{text}".encode("utf-8")).hexdigest()[:8]
    filepath = os.path.join(AUDIO_DIR, f"{key}_{digest}.mp3")

    if not os.path.exists(filepath):
        if not CLIENT:
            raise ValueError("ELEVENLABS_API_KEY not found in .env")

        audio_stream = CLIENT.text_to_speech.convert(
            text=text,
            voice_id=VOICE_ID,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
        with open(filepath, "wb") as f:
            for chunk in audio_stream:
                if chunk:
                    f.write(chunk)

    return filepath


def get_sfx_wav(kind: str) -> str:
    """Generates and caches lightweight procedural WAV sound effects in audio/."""
    filepath = os.path.join(AUDIO_DIR, f"sfx_{kind}.wav")
    if os.path.exists(filepath):
        return filepath

    sr = 44100
    samples = []

    def add_tone(freq: float, dur: float, amp: float = 0.4, decay: float = 4.0, wave_type: str = "sine"):
        n = max(1, int(sr * dur))
        for i in range(n):
            t = i / sr
            frac = i / n
            env = min(1.0, t / 0.01) * math.exp(-decay * frac)
            phase = 2 * math.pi * freq * t
            if wave_type == "tri":
                val = 2.0 * abs(2.0 * ((freq * t) - math.floor(freq * t + 0.5))) - 1.0
            elif wave_type == "noise":
                p = math.sin((i + 1) * 12.9898 * 78.233) * 43758.5453
                val = (p - math.floor(p)) * 2.0 - 1.0
            else:
                val = math.sin(phase)
            samples.append(int(32767 * amp * env * val))

    def add_silence(dur: float):
        samples.extend([0] * max(1, int(sr * dur)))

    if kind == "tick":
        add_tone(1200.0, 0.05, amp=0.28, decay=8.0)
        add_silence(0.18)
        add_tone(950.0, 0.05, amp=0.25, decay=8.0)
    elif kind == "sparkle":
        for f in [660.0, 880.0, 1174.66, 1567.98]:
            add_tone(f, 0.11, amp=0.24, decay=4.5)
            add_silence(0.03)
    elif kind == "boing":
        n = int(sr * 0.35)
        phase = 0.0
        for i in range(n):
            t = i / sr
            frac = i / n
            freq = 160.0 + 340.0 * math.sin(math.pi * frac) + 120.0 * math.sin(2 * math.pi * 18 * t)
            phase += 2 * math.pi * freq / sr
            env = (1.0 - frac) ** 1.3
            samples.append(int(32767 * 0.35 * env * math.sin(phase)))
    elif kind == "pop":
        n = int(sr * 0.10)
        phase = 0.0
        for i in range(n):
            frac = i / n
            freq = 240.0 + 520.0 * frac
            phase += 2 * math.pi * freq / sr
            env = 1.0 - frac
            samples.append(int(32767 * 0.35 * env * math.sin(phase)))
    elif kind == "boom":
        add_tone(95.0, 0.45, amp=0.55, decay=3.2)
    elif kind == "scratch":
        n = int(sr * 0.28)
        phase = 0.0
        for i in range(n):
            t = i / sr
            frac = i / n
            freq = 900.0 - 650.0 * frac + 220.0 * math.sin(2 * math.pi * 35 * t)
            phase += 2 * math.pi * max(80.0, freq) / sr
            env = math.sin(math.pi * frac)
            samples.append(int(32767 * 0.32 * env * math.sin(phase)))
    elif kind == "rising":
        n = int(sr * 0.65)
        phase = 0.0
        for i in range(n):
            frac = i / n
            freq = 220.0 * (2.0 ** (1.5 * frac))
            phase += 2 * math.pi * freq / sr
            env = min(1.0, frac * 3.0) * (1.0 - 0.3 * frac)
            samples.append(int(32767 * 0.30 * env * math.sin(phase)))
    elif kind == "click":
        add_tone(780.0, 0.04, amp=0.25, decay=9.0)
    elif kind == "victory":
        for f, d in [(523.25, 0.14), (659.25, 0.14), (783.99, 0.14), (1046.50, 0.42)]:
            add_tone(f, d, amp=0.35, decay=2.5, wave_type="tri")
            add_silence(0.03)
    else:
        add_tone(440.0, 0.15, amp=0.25, decay=4.0)

    with wave.open(filepath, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sr)
        wav_file.writeframes(struct.pack("<" + "h" * len(samples), *samples))

    return filepath


def get_media_duration(filepath: str) -> float:
    if filepath.lower().endswith(".mp3"):
        return float(MP3(filepath).info.length)
    with wave.open(filepath, "r") as w:
        return w.getnframes() / float(w.getframerate())


def make_triangle_char(scale: float = 1.0) -> VGroup:
    """Creates the cute orange right-angled triangle character."""
    tri = Polygon(
        LEFT * 0.85 + DOWN * 0.65,
        RIGHT * 0.85 + DOWN * 0.65,
        LEFT * 0.85 + UP * 0.95,
        color=ORANGE,
        fill_color=ORANGE,
        fill_opacity=0.38,
        stroke_width=4,
    )
    center = tri.get_center_of_mass()
    eye_l = Dot(radius=0.07, color=WHITE).move_to(center + LEFT * 0.25 + UP * 0.05)
    eye_r = Dot(radius=0.07, color=WHITE).move_to(center + RIGHT * 0.08 + UP * 0.05)
    mouth = Arc(radius=0.14, start_angle=PI * 1.15, angle=PI * 0.7, color=WHITE).move_to(
        center + LEFT * 0.08 + DOWN * 0.16
    )
    arm_l = Line(tri.get_left() + UP * 0.05, tri.get_left() + LEFT * 0.35 + DOWN * 0.1, color=ORANGE, stroke_width=4)
    arm_r = Line(tri.get_right() + UP * 0.05, tri.get_right() + RIGHT * 0.35 + DOWN * 0.1, color=ORANGE, stroke_width=4)
    leg_l = Line(tri.get_bottom() + LEFT * 0.3, tri.get_bottom() + LEFT * 0.3 + DOWN * 0.32, color=ORANGE, stroke_width=4)
    leg_r = Line(tri.get_bottom() + RIGHT * 0.3, tri.get_bottom() + RIGHT * 0.3 + DOWN * 0.32, color=ORANGE, stroke_width=4)

    grp = VGroup(arm_l, arm_r, leg_l, leg_r, tri, eye_l, eye_r, mouth)
    grp.scale(scale)
    return grp


def make_square_char(label_text: str, color: ManimColor, size: float = 1.35, mood: str = "confident") -> VGroup:
    """Creates a stylized square character with expressive eyes and mouth."""
    box = RoundedRectangle(
        width=size,
        height=size,
        corner_radius=0.14,
        color=color,
        fill_color=color,
        fill_opacity=0.32,
        stroke_width=4,
    )
    c = box.get_center()
    eye_offset_x = size * 0.18
    eye_offset_y = size * 0.10
    eye_r = max(0.05, size * 0.055)

    eye_l = Dot(radius=eye_r, color=WHITE).move_to(c + LEFT * eye_offset_x + UP * eye_offset_y)
    eye_er = Dot(radius=eye_r, color=WHITE).move_to(c + RIGHT * eye_offset_x + UP * eye_offset_y)

    if mood == "shock":
        mouth = Circle(radius=max(0.07, size * 0.09), color=WHITE).move_to(c + DOWN * (size * 0.14))
    else:
        mouth = Arc(
            radius=max(0.10, size * 0.14),
            start_angle=PI * 1.15,
            angle=PI * 0.7,
            color=WHITE,
        ).move_to(c + DOWN * (size * 0.08))

    tag = Text(label_text, font_size=22, color=color, weight=BOLD).next_to(box, DOWN, buff=0.12)
    return VGroup(box, eye_l, eye_er, mouth, tag)


def build_unit_grid(rows: int, cols: int, tile_size: float, fill_color: ManimColor, stroke_color: ManimColor = WHITE) -> VGroup:
    """Builds a geometrically accurate rows x cols grid of individual unit squares."""
    tiles = VGroup()
    for r in range(rows):
        for c in range(cols):
            sq = Square(
                side_length=tile_size,
                color=stroke_color,
                fill_color=fill_color,
                fill_opacity=0.55,
                stroke_width=2,
            )
            x = (c - (cols - 1) / 2.0) * tile_size
            y = ((rows - 1) / 2.0 - r) * tile_size
            sq.move_to([x, y, 0])
            tiles.add(sq)
    return tiles


class MysteryOfTheMissingSquare(Scene):
    def sfx(self, kind: str, wait_after: float = 0.05):
        path = get_sfx_wav(kind)
        dur = get_media_duration(path)
        self.add_sound(path)
        self.wait(min(dur, 0.65) + wait_after)

    def make_subtitle(self, speaker: str, text: str, color: ManimColor) -> VGroup:
        bg = RoundedRectangle(
            width=7.1,
            height=1.55,
            corner_radius=0.18,
            color=color,
            fill_color="#0D111C",
            fill_opacity=0.92,
            stroke_width=2.5,
        ).move_to(DOWN * 7.8)

        header = Text(speaker.upper(), font_size=20, color=color, weight=BOLD)
        header.move_to(bg.get_top() + DOWN * 0.28)

        body = Text(text, font_size=24, color=WHITE)
        if body.width > bg.width - 0.6:
            body.scale_to_fit_width(bg.width - 0.6)
        body.move_to(bg.get_center() + DOWN * 0.14)
        return VGroup(bg, header, body)

    def speak(self, speaker: str, line: str, key: str, color: ManimColor = YELLOW_B, pad: float = 0.2):
        audio_path = get_voice_audio(line, key)
        duration = get_media_duration(audio_path)
        sub = self.make_subtitle(speaker, line, color)
        self.play(FadeIn(sub, shift=UP * 0.15), run_time=0.22)
        self.add_sound(audio_path)
        rem = max(0.08, duration - 0.22)
        self.wait(rem + pad)
        self.play(FadeOut(sub, shift=DOWN * 0.12), run_time=0.18)

    def construct(self):
        # =========================================================
        # SCENE 01: THE MYSTERIOUS BEGINNING (~00:00 - 00:08)
        # =========================================================
        self.camera.background_color = "#05070E"
        self.sfx("tick", wait_after=0.1)

        title = Text("THE MYSTERY OF\nTHE MISSING SQUARE", font_size=44, color=GOLD, weight=BOLD).move_to(UP * 5.6)
        self.play(FadeIn(title, scale=0.9), run_time=0.5)

        tri = make_triangle_char(scale=1.35).move_to(UP * 1.2)
        self.play(FadeIn(tri, scale=0.7), run_time=0.6)

        sq_b_mini = make_square_char("3x3", BLUE_B, size=0.85).move_to(LEFT * 2.4 + UP * 2.6)
        sq_y_mini = make_square_char("4x4", YELLOW_B, size=1.0).move_to(RIGHT * 2.4 + UP * 2.5)
        sq_g_mini = make_square_char("5x5", GREEN_B, size=1.15).move_to(DOWN * 1.2)

        self.sfx("sparkle", wait_after=0.0)
        self.play(FadeIn(sq_b_mini), FadeIn(sq_y_mini), FadeIn(sq_g_mini), run_time=0.5)

        self.speak(
            "Narrator",
            "What if... three squares held the biggest mystery in mathematics?",
            "sc01_n1",
            color=PURPLE_B,
        )

        # Triangle looks left, right, and shakes curiously
        self.play(tri.animate.shift(LEFT * 0.35), run_time=0.22)
        self.play(tri.animate.shift(RIGHT * 0.70), run_time=0.25)
        self.play(tri.animate.move_to(UP * 1.2), Wiggle(tri), run_time=0.35)

        self.speak(
            "Triangle",
            "Wait... why are these squares following me?!",
            "sc01_t1",
            color=ORANGE,
        )

        self.play(FadeOut(title), FadeOut(sq_b_mini), FadeOut(sq_y_mini), FadeOut(sq_g_mini), FadeOut(tri), run_time=0.35)

        # =========================================================
        # SCENE 02: MEET THE SUSPECTS (~00:08 - 00:18)
        # =========================================================
        self.camera.background_color = "#10172A"
        act2 = Text("SCENE 2: THE SUSPECTS", font_size=28, color=TEAL, weight=BOLD).move_to(UP * 7.6)
        self.play(FadeIn(act2), run_time=0.25)

        blue_sq = make_square_char("Blue\n3 x 3", BLUE_B, size=1.35, mood="confident").move_to(LEFT * 5.0 + UP * 2.5)
        self.sfx("boing", wait_after=0.0)
        self.play(blue_sq.animate.move_to(LEFT * 2.3 + UP * 2.5), run_time=0.45)
        self.play(blue_sq.animate.scale(1.12), run_time=0.14)
        self.play(blue_sq.animate.scale(1 / 1.12), run_time=0.14)
        self.speak("Blue Square", "I'm 3 by 3! Nine little squares! Easy!", "sc02_b1", color=BLUE_B)

        yellow_sq = make_square_char("Yellow\n4 x 4", YELLOW_B, size=1.65, mood="confident").move_to(RIGHT * 2.1 + UP * 6.5)
        self.sfx("pop", wait_after=0.0)
        self.play(yellow_sq.animate.move_to(RIGHT * 2.1 + UP * 2.5), run_time=0.4)
        self.play(yellow_sq.animate.scale(1.12), run_time=0.14)
        self.play(yellow_sq.animate.scale(1 / 1.12), run_time=0.14)
        self.speak("Yellow Square", "I'm 4 by 4! SIXTEEN! I'm bigger!", "sc02_y1", color=YELLOW_B)

        green_sq = make_square_char("Green\n5 x 5", GREEN_B, size=2.05, mood="confident").move_to(RIGHT * 5.5 + DOWN * 2.2)
        self.sfx("boom", wait_after=0.0)
        self.play(green_sq.animate.move_to(ORIGIN + DOWN * 2.2), run_time=0.45)
        self.play(green_sq.animate.scale(1.12), run_time=0.16)
        self.play(green_sq.animate.scale(1 / 1.12), run_time=0.16)
        self.speak("Green Square", "And I'm 5 by 5! I'm the boss!", "sc02_g1", color=GREEN_B)

        self.play(FadeOut(act2), FadeOut(blue_sq), FadeOut(yellow_sq), FadeOut(green_sq), run_time=0.35)

        # =========================================================
        # SCENE 03: THE INVESTIGATION (~00:18 - 00:30)
        # =========================================================
        self.camera.background_color = "#131A2E"
        act3 = Text("SCENE 3: THE INVESTIGATION", font_size=28, color=GOLD, weight=BOLD).move_to(UP * 7.6)
        self.play(FadeIn(act3), run_time=0.25)

        grid3 = build_unit_grid(3, 3, 0.58, BLUE_B).move_to(LEFT * 2.1 + UP * 3.8)
        eq3 = Text("3 x 3 = 9", font_size=30, color=BLUE_B, weight=BOLD).next_to(grid3, DOWN, buff=0.22)
        self.play(FadeIn(grid3), Write(eq3), run_time=0.4)
        self.sfx("pop", wait_after=0.0)
        self.play(grid3.animate.set_fill(BLUE_B, opacity=0.88), run_time=0.25)

        grid4 = build_unit_grid(4, 4, 0.50, YELLOW_B).move_to(RIGHT * 2.0 + UP * 3.8)
        eq4 = Text("4 x 4 = 16", font_size=30, color=YELLOW_B, weight=BOLD).next_to(grid4, DOWN, buff=0.22)
        self.play(FadeIn(grid4), Write(eq4), run_time=0.4)
        self.sfx("pop", wait_after=0.0)
        self.play(grid4.animate.set_fill(YELLOW_B, opacity=0.88), run_time=0.25)

        grid5 = build_unit_grid(5, 5, 0.46, GREEN_B).move_to(ORIGIN + DOWN * 1.9)
        eq5 = Text("5 x 5 = 25", font_size=32, color=GREEN_B, weight=BOLD).next_to(grid5, DOWN, buff=0.22)
        self.play(FadeIn(grid5), Write(eq5), run_time=0.45)
        self.sfx("boom", wait_after=0.0)
        self.play(grid5.animate.set_fill(GREEN_B, opacity=0.88), run_time=0.25)

        self.speak(
            "Narrator",
            "Blue has nine! Yellow has sixteen! And Green has twenty-five!",
            "sc03_n1",
            color=TEAL,
        )

        tri_shock = make_triangle_char(scale=0.85).move_to(DOWN * 5.3)
        self.play(FadeIn(tri_shock), run_time=0.2)
        self.speak("Triangle", "Hold on! Nine plus sixteen equals twenty-five?!", "sc03_t1", color=ORANGE)

        self.sfx("scratch", wait_after=0.0)
        self.speak("Green Square", "EXCUSE ME?! THEY ADDED UP TO ME?!", "sc03_g1", color=GREEN_B)

        self.play(
            FadeOut(act3),
            FadeOut(grid3),
            FadeOut(eq3),
            FadeOut(grid4),
            FadeOut(eq4),
            FadeOut(grid5),
            FadeOut(eq5),
            FadeOut(tri_shock),
            run_time=0.35,
        )

        # =========================================================
        # SCENE 04: THE BIG MATHEMATICAL REVEAL (~00:30 - 00:48)
        # =========================================================
        self.camera.background_color = "#0C1322"
        act4 = Text("SCENE 4: THE BIG REVEAL", font_size=28, color=YELLOW_B, weight=BOLD).move_to(UP * 7.6)
        self.play(FadeIn(act4), run_time=0.25)

        tile_s = 0.52
        source_blue = build_unit_grid(3, 3, tile_s, BLUE_B).move_to(LEFT * 2.1 + UP * 4.4)
        source_yellow = build_unit_grid(4, 4, tile_s, YELLOW_B).move_to(RIGHT * 1.9 + UP * 4.4)
        lbl_b = Text("9 tiles", font_size=24, color=BLUE_B, weight=BOLD).next_to(source_blue, DOWN, buff=0.16)
        lbl_y = Text("16 tiles", font_size=24, color=YELLOW_B, weight=BOLD).next_to(source_yellow, DOWN, buff=0.16)

        self.play(FadeIn(source_blue), Write(lbl_b), FadeIn(source_yellow), Write(lbl_y), run_time=0.45)

        # Target 5x5 grid centered in lower-mid area (9 blue tiles + 16 yellow tiles = 25 tiles)
        target_center = ORIGIN + DOWN * 1.65
        target_slots = []
        for r in range(5):
            for c in range(5):
                x = target_center[0] + (c - 2.0) * tile_s
                y = target_center[1] + (2.0 - r) * tile_s
                target_slots.append([x, y, 0])

        all_moving_tiles = list(source_blue) + list(source_yellow)  # 9 + 16 = 25 tiles
        self.sfx("rising", wait_after=0.0)
        move_anims = [
            tile.animate.move_to(target_slots[idx]) for idx, tile in enumerate(all_moving_tiles)
        ]
        self.play(*move_anims, run_time=1.0)
        self.sfx("click", wait_after=0.0)

        glow_box = SurroundingRectangle(VGroup(*all_moving_tiles), color=GREEN_B, buff=0.10, stroke_width=5)
        count_txt = Text("9 + 16 = 25 (Perfect 5 x 5!)", font_size=28, color=GREEN_B, weight=BOLD).next_to(
            glow_box, DOWN, buff=0.22
        )
        self.play(Create(glow_box), Write(count_txt), run_time=0.4)

        self.speak(
            "Narrator",
            "Watch closely! Nine plus sixteen... perfectly equals twenty-five!",
            "sc04_n1",
            color=GOLD,
        )
        self.speak(
            "Narrator",
            "Two smaller square areas... equal one larger square area!",
            "sc04_n2",
            color=GOLD,
        )

        tri_reveal = make_triangle_char(scale=0.85).move_to(DOWN * 5.3)
        self.play(FadeIn(tri_reveal), run_time=0.2)
        self.speak(
            "Triangle",
            "OH! So that's the secret! I've been carrying the answer all along!",
            "sc04_t1",
            color=ORANGE,
        )

        self.play(
            FadeOut(act4),
            FadeOut(source_blue),
            FadeOut(source_yellow),
            FadeOut(lbl_b),
            FadeOut(lbl_y),
            FadeOut(glow_box),
            FadeOut(count_txt),
            FadeOut(tri_reveal),
            run_time=0.35,
        )

        # =========================================================
        # SCENE 05: THE FINAL REVEAL (~00:48 - 01:00)
        # =========================================================
        self.camera.background_color = "#162038"
        hero_tri = make_triangle_char(scale=1.25).move_to(ORIGIN + UP * 3.4)
        s_blue = make_square_char("a^2 = 9", BLUE_B, size=1.15).move_to(LEFT * 2.4 + UP * 0.4)
        s_yel = make_square_char("b^2 = 16", YELLOW_B, size=1.35).move_to(ORIGIN + UP * 0.4)
        s_grn = make_square_char("c^2 = 25", GREEN_B, size=1.55).move_to(RIGHT * 2.3 + UP * 0.4)

        self.sfx("victory", wait_after=0.0)
        self.play(FadeIn(hero_tri, scale=1.15), FadeIn(s_blue), FadeIn(s_yel), FadeIn(s_grn), run_time=0.55)

        a_sq = Text("a²", font_size=46, color=BLUE_B, weight=BOLD)
        plus1 = Text(" + ", font_size=46, color=WHITE)
        b_sq = Text("b²", font_size=46, color=YELLOW_B, weight=BOLD)
        eq_sign = Text(" = ", font_size=46, color=WHITE)
        c_sq = Text("c²", font_size=46, color=GREEN_B, weight=BOLD)
        formula = VGroup(a_sq, plus1, b_sq, eq_sign, c_sq).arrange(RIGHT, buff=0.12).move_to(DOWN * 2.3)

        self.play(Write(a_sq), run_time=0.25)
        self.play(Indicate(a_sq, color=WHITE), run_time=0.25)
        self.play(Write(plus1), Write(b_sq), run_time=0.25)
        self.play(Indicate(b_sq, color=WHITE), run_time=0.25)
        self.play(Write(eq_sign), Write(c_sq), run_time=0.25)
        self.play(Indicate(c_sq, color=WHITE), run_time=0.25)

        formula_glow = SurroundingRectangle(formula, color=GOLD, buff=0.16, stroke_width=4)
        self.play(Create(formula_glow), run_time=0.3)

        self.speak(
            "Narrator",
            "And that's the Pythagorean Theorem!",
            "sc05_n1",
            color=GOLD,
        )
        self.speak(
            "Narrator",
            "The square of the hypotenuse equals the sum of the squares of the other two sides!",
            "sc05_n2",
            color=GOLD,
        )
        self.speak(
            "Triangle",
            "Basically... I'm a walking calculator!",
            "sc05_t1",
            color=ORANGE,
        )
        self.speak(
            "Narrator",
            "Case closed! Mathematics never lies!",
            "sc05_n3",
            color=GREEN_B,
        )

        final_card = VGroup(
            RoundedRectangle(
                width=6.8,
                height=2.2,
                corner_radius=0.22,
                color=GOLD,
                fill_color="#090D16",
                fill_opacity=0.95,
                stroke_width=4,
            ),
            Text("THE MYSTERY IS SOLVED!", font_size=32, color=GOLD, weight=BOLD).shift(UP * 0.42),
            Text("a² + b² = c²", font_size=38, color=GREEN_B, weight=BOLD).shift(DOWN * 0.38),
        ).move_to(DOWN * 4.7)

        self.play(FadeIn(final_card, scale=1.05), run_time=0.45)
        self.wait(0.8)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.7)