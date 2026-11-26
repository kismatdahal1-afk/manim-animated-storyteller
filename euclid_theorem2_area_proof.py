"""
Geometry Proof — Area of a Parallelogram and a Triangle
=======================================================

Class 10 geometry proof:

    ABCD is a parallelogram, AC || DE, and B, C, E are collinear.
    Prove that  ar(ABCD) = ar(triangle ABE).

The animation keeps a geometry panel on the left and a two-column proof
table on the right.  It recreates the reference figure with Manim shapes
(no image is displayed), then walks through the three proof steps.

Narration
---------
Scene-by-scene narration is generated with the ElevenLabs API and cached in
``audio/``.  Keys are read from ``.env``:

    ELEVENLABS_API_KEY=...
    ENGLISH_VOICE_ID=...

If the API key is unavailable (or the request fails), the script gracefully
falls back to estimated timings, so the animation still renders.

Render with Manim Community Edition:

    manim -pqh euclid_theorem2_area_proof.py ParallelogramAreaProof

Fast preview:

    manim -ql euclid_theorem2_area_proof.py ParallelogramAreaProof
"""

import hashlib
import os
import wave as wave_module

import numpy as np
from dotenv import load_dotenv
from manim import *
from mutagen.mp3 import MP3

try:
    from elevenlabs.client import ElevenLabs
except Exception:  # pragma: no cover - the package is optional for offline use
    ElevenLabs = None


# ===========================================================================
# 1. COLOUR PALETTE  (only valid Manim colours are used)
# ===========================================================================
BACKGROUND = "#0E1116"
PANEL_FILL = "#141A22"

OUTLINE = WHITE
PARALLEL_LINE = TEAL_B
PARALLEL_MARK = GOLD

BLUE_TRI = BLUE_B
BLUE_TRI_LIGHT = BLUE_A
BLUE_FILL = BLUE_C

YELLOW_TRI = YELLOW_B
YELLOW_TRI_LIGHT = YELLOW_A
YELLOW_FILL = YELLOW

PURPLE_TRI = PURPLE_B
PURPLE_TRI_LIGHT = PURPLE_A
PURPLE_FILL = PURPLE_C

GREEN_OK = GREEN_B
TABLE_ROW_FILL = GREY_B


# ===========================================================================
# 2. AUDIO HELPERS — ElevenLabs narration cache + procedural SFX
# ===========================================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(SCRIPT_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

load_dotenv(os.path.join(SCRIPT_DIR, ".env"))

_API_KEY = os.environ.get("ELEVENLABS_API_KEY")
_VOICE_ID = os.environ.get("ENGLISH_VOICE_ID") or "JBFqnCBsd6RMkjVDRZzb"
_CLIENT = ElevenLabs(api_key=_API_KEY) if (ElevenLabs and _API_KEY) else None


def estimate_duration(text: str) -> float:
    """Rough speaking-time estimate used when narration audio is unavailable."""
    return max(2.5, len(text.split()) / 2.4 + 0.8)


def get_voice_audio(text: str, scene_key: str):
    """
    Return ``(audio_path, duration)`` for a narration line.

    The file name is content-hashed, so re-renders reuse the same cached MP3
    and no extra ElevenLabs credits are spent.
    """
    digest = hashlib.md5(f"{_VOICE_ID}:{text}".encode("utf-8")).hexdigest()[:10]
    filepath = os.path.join(AUDIO_DIR, f"{scene_key}_{digest}.mp3")

    # --- cached file -------------------------------------------------------
    if os.path.exists(filepath):
        try:
            return filepath, MP3(filepath).info.length
        except Exception:
            try:
                os.remove(filepath)
            except OSError:
                pass

    # --- offline fallback --------------------------------------------------
    if _CLIENT is None:
        return None, estimate_duration(text)

    # --- generate and cache ------------------------------------------------
    tmp_path = filepath + ".part"
    try:
        print(f"[voice] generating narration for {scene_key} ...")
        audio_stream = _CLIENT.text_to_speech.convert(
            text=text,
            voice_id=_VOICE_ID,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
        with open(tmp_path, "wb") as f:
            for chunk in audio_stream:
                if chunk:
                    f.write(chunk)

        if os.path.getsize(tmp_path) == 0:
            raise RuntimeError("ElevenLabs returned an empty audio stream")

        os.replace(tmp_path, filepath)
        return filepath, MP3(filepath).info.length
    except Exception as exc:
        print(f"[voice] falling back to estimated timing for {scene_key}: {exc}")
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass
        return None, estimate_duration(text)


def get_sfx_wav(name: str, freqs=(660.0,), duration: float = 0.22,
                decay: float = 18.0, volume: float = 0.45) -> str:
    """
    Create (once) and return a small procedural WAV sound effect.

    This keeps the project self-contained: no external SFX assets are needed.
    """
    filepath = os.path.join(AUDIO_DIR, f"sfx_{name}.wav")
    if os.path.exists(filepath):
        return filepath

    sample_rate = 44100
    t = np.linspace(0.0, duration, int(sample_rate * duration), endpoint=False)
    data = np.zeros_like(t)

    for i, freq in enumerate(freqs):
        start = 0.30 * duration * i / max(1, len(freqs))
        envelope = np.exp(-decay * np.maximum(0.0, t - start))
        data += np.sin(2.0 * np.pi * freq * t) * envelope / (i + 1)

    # tiny fade-in / fade-out to avoid clicks
    fade = min(int(0.02 * sample_rate), len(data) // 2)
    if fade > 0:
        data[:fade] *= np.linspace(0.0, 1.0, fade)
        data[-fade:] *= np.linspace(1.0, 0.0, fade)

    peak = np.max(np.abs(data))
    if peak > 0:
        data = data / peak * volume

    pcm = (data * 32767).astype(np.int16)
    with wave_module.open(filepath, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm.tobytes())

    return filepath


# ===========================================================================
# 3. GEOMETRY CONSTANTS AND FIGURE BUILDERS
# ===========================================================================
# Exact coordinates:
#   A = (-5.3, 2.3)     D = (-2.3, 2.3)
#   B = (-6.3,-1.3)     C = (-3.3,-1.3)     E = (-0.3,-1.3)
#
# Check the given relationships:
#   AB = (1.0, 3.6) and DC = (1.0, 3.6)       -> ABCD is a parallelogram
#   AC = (2.0,-3.6) and DE = (2.0,-3.6)       -> AC is parallel to DE
#   B, C, E all have y = -1.3                 -> they are collinear
#
RAW_POINTS = {
    "A": np.array([-5.3, 2.3, 0.0]),
    "B": np.array([-6.3, -1.3, 0.0]),
    "C": np.array([-3.3, -1.3, 0.0]),
    "D": np.array([-2.3, 2.3, 0.0]),
    "E": np.array([-0.3, -1.3, 0.0]),
}
GEO_CENTER = np.array([-3.3, 0.5, 0.0])

MINI_SCALE = 0.52
LEFT_MINI_CENTER = np.array([-5.05, 0.85, 0.0])
RIGHT_MINI_CENTER = np.array([-1.75, 0.85, 0.0])


def geo_point(name: str, center=GEO_CENTER, scale: float = 1.0):
    """Map a raw reference point into the requested mini/main position."""
    return (RAW_POINTS[name] - GEO_CENTER) * scale + center


def make_parallel_mark(p1, p2, t: float = 0.5, size: float = 0.12,
                       color=PARALLEL_MARK, stroke_width: float = 3.0):
    """Chevron-style arrow mark placed on a segment (used on AC and DE)."""
    p1 = np.array(p1, dtype=float)
    p2 = np.array(p2, dtype=float)
    direction = p2 - p1
    direction = direction / np.linalg.norm(direction)
    normal = np.array([-direction[1], direction[0], 0.0])
    tip = p1 + t * (p2 - p1)
    back = tip - direction * size
    return VGroup(
        Line(back + normal * size, tip, color=color, stroke_width=stroke_width),
        Line(back - normal * size, tip, color=color, stroke_width=stroke_width),
    )


def make_checkmark(scale: float = 1.0, color=GREEN_OK, stroke_width: float = 6.0):
    """Simple custom checkmark icon."""
    mark = VGroup(
        Line(LEFT * 0.35 + DOWN * 0.05, DOWN * 0.25,
             color=color, stroke_width=stroke_width),
        Line(DOWN * 0.25, RIGHT * 0.45 + UP * 0.35,
             color=color, stroke_width=stroke_width),
    )
    return mark.scale(scale)


def make_mascot(position):
    """A tiny geometric 'area buddy' with a parallelogram graduation cap."""
    center = np.array(position, dtype=float)

    body = Circle(
        radius=0.20, color=GOLD, fill_color=GOLD, fill_opacity=0.95,
        stroke_width=2.0,
    ).move_to(center)

    eye_left = Dot(center + LEFT * 0.07 + UP * 0.04, radius=0.022, color=BACKGROUND)
    eye_right = Dot(center + RIGHT * 0.07 + UP * 0.04, radius=0.022, color=BACKGROUND)

    smile = Arc(
        radius=0.075, start_angle=PI + 0.35, angle=PI - 0.70,
        color=BACKGROUND, stroke_width=2.0,
    ).move_to(center + DOWN * 0.03)

    cap = Polygon(
        center + UP * 0.17 + LEFT * 0.20,
        center + UP * 0.17 + RIGHT * 0.20,
        center + UP * 0.27 + RIGHT * 0.13,
        center + UP * 0.27 + LEFT * 0.27,
        color=BLUE_B, fill_color=BLUE_B, fill_opacity=1.0, stroke_width=1.5,
    )
    tassel = Line(
        center + UP * 0.27 + RIGHT * 0.13,
        center + UP * 0.15 + RIGHT * 0.21,
        color=GOLD, stroke_width=2.0,
    )

    return VGroup(body, eye_left, eye_right, smile, cap, tassel)


def make_geometry(center=GEO_CENTER, scale: float = 1.0, label_font: int = 30,
                  line_width: float = 3.2, include_D: bool = True,
                  include_E: bool = True, show_labels: bool = True):
    """
    Build the reference figure (or a smaller version of it).

    Parameters allow the same builder to create:
      * the main figure          (include_D=True,  include_E=True)
      * the parallelogram mini   (include_D=True,  include_E=False)
      * the triangle mini        (include_D=False, include_E=True)
    """
    pts = {name: geo_point(name, center, scale) for name in RAW_POINTS}

    lines = VGroup()
    baseline_end = pts["E"] + RIGHT * 0.18 * scale if include_E else pts["C"] + RIGHT * 0.18 * scale
    baseline = Line(
        pts["B"] + LEFT * 0.18 * scale, baseline_end,
        color=OUTLINE, stroke_width=line_width,
    )
    lines.add(baseline)

    ab = Line(pts["A"], pts["B"], color=OUTLINE, stroke_width=line_width)
    lines.add(ab)

    cd = da = None
    if include_D:
        cd = Line(pts["C"], pts["D"], color=OUTLINE, stroke_width=line_width)
        da = Line(pts["D"], pts["A"], color=OUTLINE, stroke_width=line_width)
        lines.add(cd, da)

    ac = Line(pts["A"], pts["C"], color=PARALLEL_LINE, stroke_width=line_width)
    lines.add(ac)

    ae = None
    if include_E:
        ae = Line(pts["A"], pts["E"], color=OUTLINE, stroke_width=line_width * 0.85)
        lines.add(ae)

    de = None
    if include_D and include_E:
        de = Line(pts["D"], pts["E"], color=PARALLEL_LINE, stroke_width=line_width)
        lines.add(de)

    dot_names = ["A", "B", "C"]
    if include_D:
        dot_names.append("D")
    if include_E:
        dot_names.append("E")

    dot_radius = 0.035 * max(scale, 0.6)
    dots = VGroup(*[Dot(pts[name], radius=dot_radius, color=WHITE) for name in dot_names])

    label_directions = {"A": UL, "B": DL, "C": DOWN, "D": UR, "E": DOWN}
    labels = {}
    label_group = VGroup()
    if show_labels:
        for name in dot_names:
            label = MathTex(name, font_size=label_font, color=WHITE)
            label.next_to(
                pts[name], label_directions[name],
                buff=0.075 * max(scale, 0.6),
            )
            labels[name] = label
            label_group.add(label)

    return {
        "points": pts,
        "baseline": baseline,
        "ab": ab,
        "cd": cd,
        "da": da,
        "ac": ac,
        "ae": ae,
        "de": de,
        "lines": lines,
        "dots": dots,
        "labels": labels,
        "label_group": label_group,
        "group": VGroup(lines, dots, label_group),
    }


# ===========================================================================
# 4. THE MAIN SCENE
# ===========================================================================
class ParallelogramAreaProof(Scene):
    """Three-step proof that ar(ABCD) = ar(triangle ABE)."""

    # ------------------------------------------------------------------
    # Narration texts (also used for the on-screen subtitle cards)
    # ------------------------------------------------------------------
    TITLE_TEXT = "Geometry proof: the area of a parallelogram and a triangle."
    TITLE_SUB = ["Geometry Proof", "Area of a Parallelogram & a Triangle"]

    INTRO_TEXT = (
        "In the given figure, A B C D is a parallelogram, and A C is parallel "
        "to D E. Points B, C and E lie on the same straight line. We must prove "
        "that the area of parallelogram A B C D equals the area of triangle A B E."
    )
    INTRO_SUB = [
        "ABCD is a parallelogram, AC ∥ DE,",
        "and B, C, E are collinear.",
        "To prove: ar(ABCD) = ar(△ABE)",
    ]

    STEP1_TEXT = (
        "Step one. Triangles A C D and A C E stand on the same base A C and lie "
        "between the same parallel lines A C and D E. Therefore, their areas are equal."
    )
    STEP1_SUB = [
        "Step 1: Triangles on the same base AC",
        "and between the same parallels AC, DE",
        "have equal areas.",
    ]

    STEP2_TEXT = (
        "Step two. Add triangle A B C to both sides of the equality. Adding equals "
        "to equals gives area of A C D plus area of A B C, equals area of A C E plus "
        "area of A B C."
    )
    STEP2_SUB = [
        "Step 2: Add △ABC to both sides.",
        "Adding equals to equals.",
    ]

    STEP3_TEXT = (
        "Step three. Triangle A C D plus triangle A B C form the parallelogram "
        "A B C D. Triangle A C E plus triangle A B C form triangle A B E. So the "
        "two complete figures have equal area."
    )
    STEP3_SUB = [
        "Step 3: The two smaller triangles",
        "combine into the complete figures.",
    ]

    FINAL_TEXT = (
        "Therefore, the area of parallelogram A B C D equals the area of triangle "
        "A B E. Hence proved."
    )
    FINAL_SUB = ["ar(ABCD) = ar(△ABE)", "Hence Proved."]

    # ------------------------------------------------------------------
    # Small utilities
    # ------------------------------------------------------------------
    @staticmethod
    def centroid(p1, p2, p3):
        return (np.array(p1, dtype=float) + np.array(p2, dtype=float) + np.array(p3, dtype=float)) / 3.0

    def make_subtitle(self, lines):
        """Clean narration card pinned below both panels."""
        text = Paragraph(
            *lines, alignment="center", font_size=16,
            line_spacing=0.90, color=GREY_A,
        )
        bg = RoundedRectangle(
            width=12.6,
            height=text.height + 0.22,
            corner_radius=0.10,
            stroke_width=1.0,
            stroke_color=GREY_B,
            fill_color=BACKGROUND,
            fill_opacity=0.88,
        )
        bg.move_to([0.0, -3.45, 0.0])
        text.move_to(bg)
        group = VGroup(bg, text)
        group.set_z_index(5)
        return group

    def narrate(self, text, scene_key, build=None, subtitle_lines=None,
                pad: float = 0.55, show_subtitle: bool = True):
        """
        Start narration audio, run the visual build, then wait until the audio
        (or its estimate) has finished.  This keeps the voiceover and the
        animation on the same clock.
        """
        audio_path, duration = get_voice_audio(text, scene_key)

        subtitle = None
        if show_subtitle:
            subtitle = self.make_subtitle(subtitle_lines or [text])
            self.play(FadeIn(subtitle, shift=UP * 0.10), run_time=0.35)

        if audio_path:
            self.add_sound(audio_path)

        start_time = self.time
        if build is not None:
            build()
        elapsed = self.time - start_time

        remaining = max(0.0, duration + pad - elapsed)
        if remaining > 0:
            self.wait(remaining)

        if subtitle is not None:
            self.play(FadeOut(subtitle, shift=DOWN * 0.10), run_time=0.30)

    def sfx(self, name, gain=-14.0, **kwargs):
        """Convenience wrapper for the generated sound effects."""
        self.add_sound(get_sfx_wav(name, **kwargs), gain=gain)

    # ------------------------------------------------------------------
    # Table construction helpers
    # ------------------------------------------------------------------
    @staticmethod
    def make_fact(rows, font_size: float = 20.0):
        """Build a colour-coded multi-line equation for the 'Fact' column."""
        line_groups = []
        for row in rows:
            pieces = [
                MathTex(tex, font_size=font_size, color=color)
                for tex, color in row
            ]
            line_groups.append(VGroup(*pieces).arrange(RIGHT, buff=0.06))
        return VGroup(*line_groups).arrange(DOWN, buff=0.08)

    @staticmethod
    def make_reason(lines, font_size: float = 14.0):
        """Build a wrapped, readable explanation for the 'Reason' column."""
        return Paragraph(
            *lines, alignment="center", font_size=font_size,
            line_spacing=0.95, color=GREY_A,
        )

    def make_proof_row(self, center_y, height, fact, reason, accent_color):
        """Create one proof-table row with a subtle background and accent."""
        bg = RoundedRectangle(
            width=6.10, height=height, corner_radius=0.08,
            stroke_width=0.0,
            fill_color=TABLE_ROW_FILL, fill_opacity=0.10,
        ).move_to([3.85, center_y, 0.0])
        bg.set_z_index(-1)

        accent = Line(
            [0.0, height / 2.0, 0.0], [0.0, -height / 2.0, 0.0],
            color=accent_color, stroke_width=4.0,
        )
        accent.move_to(bg.get_left() + RIGHT * 0.06)
        accent.set_z_index(1)

        fact.move_to([2.30, center_y, 0.0])
        reason.move_to([5.50, center_y, 0.0])
        fact.set_z_index(1)
        reason.set_z_index(1)

        return VGroup(bg, accent, fact, reason)

    # ------------------------------------------------------------------
    # Layout and introduction
    # ------------------------------------------------------------------
    def build_layout(self):
        self.left_panel = RoundedRectangle(
            width=7.20, height=6.00, corner_radius=0.18,
            stroke_width=1.5, stroke_color=GREY_B,
            fill_color=PANEL_FILL, fill_opacity=0.55,
        ).move_to([-3.35, 0.05, 0.0])
        self.right_panel = RoundedRectangle(
            width=6.50, height=6.00, corner_radius=0.18,
            stroke_width=1.5, stroke_color=GREY_B,
            fill_color=PANEL_FILL, fill_opacity=0.55,
        ).move_to([3.85, 0.05, 0.0])
        self.left_panel.set_z_index(-3)
        self.right_panel.set_z_index(-3)

        self.mascot = make_mascot([-6.45, 2.62, 0.0])
        self.mascot.set_z_index(2)

        self.play(
            FadeIn(self.left_panel),
            FadeIn(self.right_panel),
            FadeIn(self.mascot),
            run_time=0.9,
        )

    def scene_title(self):
        title_main = Text("Geometry Proof", font_size=25, weight=BOLD, color=WHITE)
        title_sub = Text(
            "Area of a Parallelogram and a Triangle",
            font_size=15, color=GREY_A,
        )
        title = VGroup(title_main, title_sub).arrange(DOWN, buff=0.05)
        title.move_to([0.0, 3.50, 0.0])
        title.set_z_index(4)

        def build():
            self.play(
                Write(title_main),
                FadeIn(title_sub, shift=UP * 0.08),
                run_time=1.4,
            )

        self.narrate(
            self.TITLE_TEXT, "title", build=build,
            subtitle_lines=self.TITLE_SUB, pad=0.4,
        )

    def make_given_card(self):
        given_title = Text(
            "Given", font_size=26, color=GOLD, weight=BOLD,
        ).move_to([3.85, 2.62, 0.0])

        given_lines = VGroup(
            Text("•  ABCD is a parallelogram", font_size=19, color=WHITE),
            Text("•  AC ∥ DE", font_size=19, color=WHITE),
            Text("•  B, C and E are collinear", font_size=19, color=WHITE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        given_lines.move_to([3.85, 1.60, 0.0])

        to_prove_title = Text(
            "To Prove", font_size=20, color=GOLD, weight=BOLD,
        )
        to_prove_eq = MathTex(
            r"\mathrm{ar}(ABCD) = \mathrm{ar}(\triangle ABE)",
            font_size=28, color=WHITE,
        )
        to_prove_content = VGroup(to_prove_title, to_prove_eq).arrange(DOWN, buff=0.12)

        to_prove_box = RoundedRectangle(
            width=5.55, height=1.25, corner_radius=0.15,
            stroke_width=2.5, stroke_color=GOLD,
            fill_color=GOLD, fill_opacity=0.06,
        ).move_to([3.85, -0.55, 0.0])
        to_prove_content.move_to(to_prove_box)

        card = VGroup(given_title, given_lines, to_prove_box, to_prove_content)
        card.set_z_index(2)
        return card

    def scene_intro(self):
        self.main_geo = make_geometry(
            center=GEO_CENTER, scale=1.0, label_font=30,
            line_width=3.2, include_D=True, include_E=True,
        )
        given_card = self.make_given_card()

        def build():
            # Draw the figure gradually: baseline + sides, then the parallels.
            self.play(
                LaggedStart(
                    *[Create(line) for line in self.main_geo["lines"]],
                    lag_ratio=0.12,
                ),
                run_time=2.6,
            )
            self.sfx("whoosh", gain=-20, freqs=(320.0, 640.0), duration=0.32, decay=7.0)

            # Reveal labels one by one.
            for name in ["A", "B", "C", "D", "E"]:
                self.play(
                    FadeIn(self.main_geo["labels"][name], scale=0.8),
                    run_time=0.32,
                )
                self.sfx("tick", gain=-24, freqs=(1250.0,), duration=0.07, decay=32.0)

            self.play(FadeIn(given_card, shift=UP * 0.15), run_time=1.0)

        self.narrate(
            self.INTRO_TEXT, "intro", build=build,
            subtitle_lines=self.INTRO_SUB, pad=0.7,
        )

        # Replace the Given card with the proof-table header.
        self.play(FadeOut(given_card), run_time=0.6)
        self.show_table_header()
        self.wait(0.5)

    def show_table_header(self):
        proof_title = Text(
            "Proof Table", font_size=22, color=GOLD, weight=BOLD,
        ).move_to([3.85, 2.85, 0.0])

        header_bg = RoundedRectangle(
            width=6.10, height=0.45, corner_radius=0.08,
            stroke_width=0.0,
            fill_color=GREY_B, fill_opacity=0.12,
        ).move_to([3.85, 2.42, 0.0])

        fact_header = VGroup(
            Text("Fact", font_size=21, weight=BOLD, color=WHITE),
            Text("(तथ्य)", font_size=13, color=GREY_A, font="Nirmala UI"),
        ).arrange(RIGHT, buff=0.08).move_to([2.30, 2.42, 0.0])

        reason_header = VGroup(
            Text("Reason", font_size=21, weight=BOLD, color=WHITE),
            Text("(कारण)", font_size=13, color=GREY_A, font="Nirmala UI"),
        ).arrange(RIGHT, buff=0.08).move_to([5.50, 2.42, 0.0])

        divider = Line(
            [0.80, 2.18, 0.0], [6.90, 2.18, 0.0],
            color=GREY_B, stroke_width=1.5,
        )
        column_divider = Line(
            [3.95, 2.15, 0.0], [3.95, -1.95, 0.0],
            color=GREY_B, stroke_width=1.0,
        )

        self.play(
            FadeIn(header_bg),
            Write(proof_title),
            FadeIn(fact_header),
            FadeIn(reason_header),
            Create(divider),
            Create(column_divider),
            run_time=1.2,
        )
        self.sfx("whoosh", gain=-20, freqs=(420.0, 760.0), duration=0.28, decay=9.0)

    # ------------------------------------------------------------------
    # Scene 2 — Step 1: equal areas on the same base
    # ------------------------------------------------------------------
    def scene_step1(self):
        pts = self.main_geo["points"]

        tri_acd = Polygon(
            pts["A"], pts["C"], pts["D"],
            color=BLUE_TRI, fill_color=BLUE_FILL, fill_opacity=0.55,
            stroke_color=BLUE_TRI, stroke_width=2.0, stroke_opacity=0.90,
        ).set_z_index(-1)
        tri_ace = Polygon(
            pts["A"], pts["C"], pts["E"],
            color=YELLOW_TRI, fill_color=YELLOW_FILL, fill_opacity=0.50,
            stroke_color=YELLOW_TRI, stroke_width=2.0, stroke_opacity=0.90,
        ).set_z_index(-1)

        lbl_acd = MathTex(
            r"\triangle ACD", font_size=21, color=BLUE_TRI_LIGHT,
        ).move_to(self.centroid(pts["A"], pts["C"], pts["D"]))
        lbl_acd.add_background_rectangle(color=BACKGROUND, opacity=0.55, buff=0.05)
        lbl_acd.set_z_index(2)

        lbl_ace = MathTex(
            r"\triangle ACE", font_size=21, color=YELLOW_TRI_LIGHT,
        ).move_to(self.centroid(pts["A"], pts["C"], pts["E"]))
        lbl_ace.add_background_rectangle(color=BACKGROUND, opacity=0.55, buff=0.05)
        lbl_ace.set_z_index(2)

        self.main_fills = VGroup(tri_acd, tri_ace)
        self.main_tri_labels = VGroup(lbl_acd, lbl_ace)

        mark_ac = make_parallel_mark(pts["A"], pts["C"], t=0.55, size=0.12)
        mark_de = make_parallel_mark(pts["D"], pts["E"], t=0.55, size=0.12)
        self.parallel_marks = VGroup(mark_ac, mark_de)
        self.parallel_marks.set_z_index(1)

        badge = MathTex(
            r"AC \parallel DE", font_size=24, color=GOLD,
        ).move_to([-3.30, 2.80, 0.0])
        badge.add_background_rectangle(color=BACKGROUND, opacity=0.80, buff=0.08)
        badge.set_z_index(2)
        self.parallel_badge = badge

        # ---- live equal-area bars (ValueTracker + always_redraw) ----------
        self.bar_tracker = ValueTracker(0.0)

        def make_bar(color, x_position):
            def build_bar():
                height = max(0.01, 0.72 * self.bar_tracker.get_value())
                bar = Rectangle(
                    width=0.65, height=height,
                    color=color, fill_color=color, fill_opacity=0.70,
                    stroke_width=2.0,
                )
                bar.move_to([x_position, -2.45 + height / 2.0, 0.0])
                return bar
            return always_redraw(build_bar)

        bar_acd = make_bar(BLUE_FILL, -4.55)
        bar_ace = make_bar(YELLOW_FILL, -2.05)
        bar_lbl_acd = MathTex(
            r"\triangle ACD", font_size=18, color=BLUE_TRI_LIGHT,
        ).move_to([-4.55, -2.62, 0.0])
        bar_lbl_ace = MathTex(
            r"\triangle ACE", font_size=18, color=YELLOW_TRI_LIGHT,
        ).move_to([-2.05, -2.62, 0.0])
        bar_equals = MathTex("=", font_size=36, color=GOLD).move_to([-3.30, -2.10, 0.0])
        self.bar_group = VGroup(
            bar_acd, bar_ace, bar_lbl_acd, bar_lbl_ace, bar_equals,
        )
        self.bar_group.set_z_index(1)

        # ---- proof-table row 1 --------------------------------------------
        fact1 = self.make_fact(
            [
                [(r"\mathrm{ar}(\triangle ACD)", BLUE_TRI)],
                [("=", WHITE), (r"\mathrm{ar}(\triangle ACE)", YELLOW_TRI)],
            ],
            font_size=22,
        )
        reason1 = self.make_reason(
            [
                "Triangles on the same base AC",
                "and between the same",
                "parallel lines AC and DE",
                "are equal in area.",
            ],
            font_size=14,
        )
        row1 = self.make_proof_row(1.35, 1.30, fact1, reason1, BLUE_TRI)

        def build():
            self.play(
                FadeIn(tri_acd), FadeIn(tri_ace),
                FadeIn(lbl_acd), FadeIn(lbl_ace),
                run_time=1.1,
            )
            self.play(
                Create(mark_ac), Create(mark_de), FadeIn(badge),
                run_time=0.8,
            )
            self.sfx("tick", gain=-22, freqs=(980.0,), duration=0.09, decay=28.0)

            self.add(self.bar_group)
            self.play(
                self.bar_tracker.animate.set_value(1.0),
                run_time=1.4, rate_func=smooth,
            )
            self.play(
                Indicate(tri_acd, color=GOLD, scale_factor=1.03),
                Indicate(tri_ace, color=GOLD, scale_factor=1.03),
                run_time=1.0,
            )
            self.play(FadeIn(row1, shift=UP * 0.08), run_time=0.7)
            self.sfx("pop", gain=-14, freqs=(760.0,), duration=0.18, decay=18.0)

        self.narrate(
            self.STEP1_TEXT, "step1", build=build,
            subtitle_lines=self.STEP1_SUB, pad=0.7,
        )

        self.wait(0.5)

        # Stop the updaters before removing the bars.
        for bar in (bar_acd, bar_ace):
            bar.clear_updaters()
        self.play(FadeOut(self.bar_group), run_time=0.6)
        self.wait(0.3)

    # ------------------------------------------------------------------
    # Scene 3 — Step 2: add the common triangle ABC to both sides
    # ------------------------------------------------------------------
    def scene_step2(self):
        pts = self.main_geo["points"]

        tri_abc = Polygon(
            pts["A"], pts["B"], pts["C"],
            color=PURPLE_TRI, fill_color=PURPLE_FILL, fill_opacity=0.55,
            stroke_color=PURPLE_TRI, stroke_width=2.0, stroke_opacity=0.90,
        ).set_z_index(-1)

        lbl_abc = MathTex(
            r"\triangle ABC", font_size=21, color=PURPLE_TRI_LIGHT,
        ).move_to(self.centroid(pts["A"], pts["B"], pts["C"]))
        lbl_abc.add_background_rectangle(color=BACKGROUND, opacity=0.55, buff=0.05)
        lbl_abc.set_z_index(2)

        self.main_fills.add(tri_abc)
        self.main_tri_labels.add(lbl_abc)

        # Compact colour-coded "adding to both sides" strip.
        lhs = VGroup(
            MathTex(r"\triangle ACD", font_size=18, color=BLUE_TRI_LIGHT),
            MathTex("+", font_size=18, color=WHITE),
            MathTex(r"\triangle ABC", font_size=18, color=PURPLE_TRI_LIGHT),
        ).arrange(RIGHT, buff=0.08)
        rhs = VGroup(
            MathTex(r"\triangle ACE", font_size=18, color=YELLOW_TRI_LIGHT),
            MathTex("+", font_size=18, color=WHITE),
            MathTex(r"\triangle ABC", font_size=18, color=PURPLE_TRI_LIGHT),
        ).arrange(RIGHT, buff=0.08)
        self.eq_strip = VGroup(
            lhs,
            MathTex("=", font_size=22, color=GOLD),
            rhs,
        ).arrange(RIGHT, buff=0.15)
        self.eq_strip.move_to([-3.30, -2.35, 0.0])
        self.eq_strip.set_z_index(2)

        # ---- proof-table row 2 --------------------------------------------
        fact2 = self.make_fact(
            [
                [
                    (r"\mathrm{ar}(\triangle ACD)", BLUE_TRI),
                    ("+", WHITE),
                    (r"\mathrm{ar}(\triangle ABC)", PURPLE_TRI),
                ],
                [
                    ("=", WHITE),
                    (r"\mathrm{ar}(\triangle ACE)", YELLOW_TRI),
                    ("+", WHITE),
                    (r"\mathrm{ar}(\triangle ABC)", PURPLE_TRI),
                ],
            ],
            font_size=15,
        )
        reason2 = self.make_reason(["Adding equals to equals."], font_size=15)
        row2 = self.make_proof_row(0.10, 1.00, fact2, reason2, PURPLE_TRI)

        def build():
            self.play(FadeIn(tri_abc), FadeIn(lbl_abc), run_time=0.9)
            self.play(
                Indicate(tri_abc, color=PURPLE_TRI_LIGHT, scale_factor=1.04),
                run_time=0.8,
            )
            self.play(FadeIn(self.eq_strip, shift=UP * 0.10), run_time=0.8)
            self.play(FadeIn(row2, shift=UP * 0.08), run_time=0.7)
            self.sfx("pop", gain=-14, freqs=(720.0,), duration=0.18, decay=18.0)

        self.narrate(
            self.STEP2_TEXT, "step2", build=build,
            subtitle_lines=self.STEP2_SUB, pad=0.7,
        )

        self.wait(0.8)

    # ------------------------------------------------------------------
    # Scene 4 — Step 3: combine the smaller triangles
    # ------------------------------------------------------------------
    def make_mini_para(self, center):
        geo = make_geometry(
            center=center, scale=MINI_SCALE, label_font=18,
            line_width=2.4, include_D=True, include_E=False,
        )
        pts = geo["points"]

        fill1 = Polygon(
            pts["A"], pts["C"], pts["D"],
            color=BLUE_TRI, fill_color=BLUE_FILL, fill_opacity=0.55,
            stroke_color=BLUE_TRI, stroke_width=1.6, stroke_opacity=0.95,
        ).set_z_index(-1)
        fill2 = Polygon(
            pts["A"], pts["B"], pts["C"],
            color=PURPLE_TRI, fill_color=PURPLE_FILL, fill_opacity=0.55,
            stroke_color=PURPLE_TRI, stroke_width=1.6, stroke_opacity=0.95,
        ).set_z_index(-1)

        # Start slightly separated, then slide together.
        fill1_start = fill1.copy().shift(LEFT * 0.10 + UP * 0.14)
        fill2_start = fill2.copy().shift(RIGHT * 0.10 + DOWN * 0.14)

        title = Text(
            "Parallelogram ABCD", font_size=18, color=BLUE_TRI, weight=BOLD,
        ).move_to([center[0], 2.10, 0.0])
        caption = MathTex(
            r"\triangle ACD + \triangle ABC = ABCD",
            font_size=18, color=BLUE_TRI,
        ).move_to([center[0], -0.55, 0.0])
        check = make_checkmark(scale=0.22, color=GREEN_OK, stroke_width=5.0)
        check.move_to([center[0] + 0.85, 1.55, 0.0])

        geo["outline"] = geo["lines"]
        geo["diagonal"] = geo["ac"]
        geo["label_group"].set_z_index(2)
        geo["dots"].set_z_index(2)

        return {
            "geo": geo,
            "fill1_exact": fill1,
            "fill2_exact": fill2,
            "fill1_start": fill1_start,
            "fill2_start": fill2_start,
            "outline": geo["outline"],
            "diagonal": geo["diagonal"],
            "labels": VGroup(geo["dots"], geo["label_group"]),
            "title": title,
            "caption": caption,
            "check": check,
        }

    def make_mini_tri(self, center):
        geo = make_geometry(
            center=center, scale=MINI_SCALE, label_font=18,
            line_width=2.4, include_D=False, include_E=True,
        )
        pts = geo["points"]

        fill1 = Polygon(
            pts["A"], pts["C"], pts["E"],
            color=YELLOW_TRI, fill_color=YELLOW_FILL, fill_opacity=0.50,
            stroke_color=YELLOW_TRI, stroke_width=1.6, stroke_opacity=0.95,
        ).set_z_index(-1)
        fill2 = Polygon(
            pts["A"], pts["B"], pts["C"],
            color=PURPLE_TRI, fill_color=PURPLE_FILL, fill_opacity=0.55,
            stroke_color=PURPLE_TRI, stroke_width=1.6, stroke_opacity=0.95,
        ).set_z_index(-1)

        fill1_start = fill1.copy().shift(RIGHT * 0.10 + UP * 0.14)
        fill2_start = fill2.copy().shift(LEFT * 0.10 + DOWN * 0.14)

        title = Text(
            "Triangle ABE", font_size=18, color=YELLOW_TRI, weight=BOLD,
        ).move_to([center[0], 2.10, 0.0])
        caption = MathTex(
            r"\triangle ACE + \triangle ABC = \triangle ABE",
            font_size=18, color=YELLOW_TRI,
        ).move_to([center[0], -0.55, 0.0])
        check = make_checkmark(scale=0.22, color=GREEN_OK, stroke_width=5.0)
        check.move_to([center[0] + 1.05, 1.55, 0.0])

        geo["outline"] = geo["lines"]
        geo["diagonal"] = geo["ac"]
        geo["label_group"].set_z_index(2)
        geo["dots"].set_z_index(2)

        return {
            "geo": geo,
            "fill1_exact": fill1,
            "fill2_exact": fill2,
            "fill1_start": fill1_start,
            "fill2_start": fill2_start,
            "outline": geo["outline"],
            "diagonal": geo["diagonal"],
            "labels": VGroup(geo["dots"], geo["label_group"]),
            "title": title,
            "caption": caption,
            "check": check,
        }

    def scene_step3(self):
        # Remove the large figure; the left panel is reused for the two
        # "joining" miniatures.
        fade_out_group = VGroup(
            self.main_geo["group"],
            self.main_fills,
            self.main_tri_labels,
            self.parallel_marks,
            self.parallel_badge,
            self.eq_strip,
        )
        self.play(FadeOut(fade_out_group), run_time=1.0)

        para = self.make_mini_para(LEFT_MINI_CENTER)
        tri = self.make_mini_tri(RIGHT_MINI_CENTER)

        mini_equals = MathTex("=", font_size=52, color=GOLD)
        mini_equals.move_to([-3.93, 0.85, 0.0])

        self.final_eq = MathTex(
            r"\mathrm{ar}(ABCD) = \mathrm{ar}(\triangle ABE)",
            font_size=32, color=GOLD,
        ).move_to([-3.30, -1.45, 0.0])
        self.final_eq.set_z_index(3)

        # ---- proof-table row 3 --------------------------------------------
        fact3 = self.make_fact(
            [
                [(r"\mathrm{ar}(ABCD)", BLUE_TRI)],
                [("=", WHITE), (r"\mathrm{ar}(\triangle ABE)", YELLOW_TRI)],
            ],
            font_size=22,
        )
        reason3 = self.make_reason(
            [
                "Adding the areas of the",
                "two smaller triangles gives",
                "the areas of the complete",
                "figures.",
            ],
            font_size=14,
        )
        row3 = self.make_proof_row(-1.20, 1.30, fact3, reason3, GOLD)

        def build():
            self.play(
                FadeIn(para["title"]),
                FadeIn(tri["title"]),
                run_time=0.6,
            )

            # --- left miniature: ACD + ABC slide together -----------------
            self.play(
                FadeIn(para["fill1_start"]),
                FadeIn(para["fill2_start"]),
                FadeIn(para["caption"]),
                run_time=0.6,
            )
            self.play(
                Transform(para["fill1_start"], para["fill1_exact"]),
                Transform(para["fill2_start"], para["fill2_exact"]),
                run_time=1.4, rate_func=smooth,
            )
            self.play(
                Create(para["outline"]),
                Create(para["diagonal"]),
                FadeIn(para["labels"]),
                FadeIn(para["check"]),
                run_time=1.0,
            )
            self.sfx("pop", gain=-16, freqs=(820.0,), duration=0.18, decay=18.0)

            # --- right miniature: ACE + ABC slide together ----------------
            self.play(
                FadeIn(tri["fill1_start"]),
                FadeIn(tri["fill2_start"]),
                FadeIn(tri["caption"]),
                run_time=0.6,
            )
            self.play(
                Transform(tri["fill1_start"], tri["fill1_exact"]),
                Transform(tri["fill2_start"], tri["fill2_exact"]),
                run_time=1.4, rate_func=smooth,
            )
            self.play(
                Create(tri["outline"]),
                Create(tri["diagonal"]),
                FadeIn(tri["labels"]),
                FadeIn(tri["check"]),
                run_time=1.0,
            )
            self.sfx("pop", gain=-16, freqs=(880.0,), duration=0.18, decay=18.0)

            # --- link both sides and add the final row --------------------
            self.play(
                Write(mini_equals),
                FadeIn(self.final_eq, shift=UP * 0.08),
                run_time=0.9,
            )
            self.play(FadeIn(row3, shift=UP * 0.08), run_time=0.7)
            self.sfx("pop", gain=-12, freqs=(920.0, 1240.0), duration=0.26, decay=12.0)

        self.narrate(
            self.STEP3_TEXT, "step3", build=build,
            subtitle_lines=self.STEP3_SUB, pad=0.8,
        )

        self.wait(1.0)

    # ------------------------------------------------------------------
    # Scene 5 — conclusion
    # ------------------------------------------------------------------
    def scene_final(self):
        spotlight = Ellipse(
            width=6.20, height=1.55,
            color=GOLD, fill_color=GOLD, fill_opacity=0.08,
            stroke_width=0.0,
        ).move_to([-3.30, -1.55, 0.0])
        spotlight.set_z_index(-1)

        final_box = RoundedRectangle(
            width=5.80, height=0.78, corner_radius=0.14,
            stroke_width=2.5, stroke_color=GOLD,
            fill_color=BACKGROUND, fill_opacity=0.55,
        ).move_to(self.final_eq)

        proved_text = Text(
            "Hence Proved.", font_size=32, color=GREEN_OK, weight=BOLD,
        ).move_to([-3.15, -2.35, 0.0])
        proved_check = make_checkmark(scale=0.28, color=GREEN_OK, stroke_width=6.0)
        proved_check.next_to(proved_text, LEFT, buff=0.20)

        def build():
            self.play(
                FadeIn(spotlight),
                Create(final_box),
                Write(self.final_eq),
                run_time=1.2,
            )
            self.play(
                Write(proved_text),
                Create(proved_check),
                run_time=1.0,
            )
            self.play(
                Flash(
                    self.final_eq, color=GOLD, line_length=0.22,
                    num_lines=24, flash_radius=1.0,
                ),
                self.mascot.animate.shift(UP * 0.10),
                rate_func=there_and_back,
                run_time=0.9,
            )
            self.sfx(
                "victory", gain=-10,
                freqs=(523.25, 659.25, 783.99, 1046.50),
                duration=0.65, decay=5.0,
            )

        self.narrate(
            self.FINAL_TEXT, "final", build=build,
            subtitle_lines=self.FINAL_SUB, pad=0.8,
        )

        self.wait(3.0)

    # ------------------------------------------------------------------
    # Entry point
    # ------------------------------------------------------------------
    def construct(self):
        self.camera.background_color = BACKGROUND

        self.build_layout()
        self.scene_title()
        self.scene_intro()
        self.scene_step1()
        self.scene_step2()
        self.scene_step3()
        self.scene_final()
