"""
वर्गाकार आधार भएको पिरामिड — नेपाली शैक्षिक एनिमेसन
=====================================================

Given:
    square base side  a = 10 cm
    vertical height   h = 12 cm

Find:
    1. slant height      l = sqrt(h^2 + (a/2)^2) = 13 cm
    2. total surface area = base + 4 triangles  = 360 cm^2
    3. volume             = (1/3) a^2 h         = 400 cm^3

Render:
    manim -pqh pyramid_lesson_nepali.py SquarePyramidLesson
    manim -ql  pyramid_lesson_nepali.py SquarePyramidLesson   # quick preview

The scene uses a real ThreeDScene camera for the pyramid, while all readable
text/formula cards are fixed in the camera frame so that they never distort.
"""

from manim import *
import numpy as np

# ---------------------------------------------------------------------------
# Theme / typography
# ---------------------------------------------------------------------------
BG = "#0B1020"
PANEL_BG = "#111827"
GOLD = "#F4C542"
CYAN = "#4CC9F0"
GREEN = "#80ED99"
PINK = "#F72585"
ORANGE = "#FF9F1C"
SOFT_WHITE = "#E8EEF7"
SAND = "#E9B44C"
NEPALI_FONT = "Nirmala UI"


def np_text(text, size=28, color=SOFT_WHITE, weight=NORMAL):
    """Nepali text with a font that has Devanagari glyphs on Windows."""
    return Text(
        text,
        font=NEPALI_FONT,
        font_size=size,
        color=color,
        weight=weight,
        line_spacing=1.08,
    )


def fit_width(mob, max_width):
    """Shrink a mobject only when it is wider than the available space."""
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def fit_height(mob, max_height):
    """Shrink a mobject only when it is taller than the available space."""
    if mob.height > max_height:
        mob.scale_to_fit_height(max_height)
    return mob


class SquarePyramidLesson(ThreeDScene):
    """A complete, comedy-framed lesson on a square-based pyramid."""

    # -----------------------------------------------------------------------
    # Construction / layout helpers
    # -----------------------------------------------------------------------
    def construct(self):
        self.camera.background_color = BG

        # A three-quarter camera view gives a clear front face and a side face.
        self.set_camera_orientation(
            phi=68 * DEGREES,
            theta=-35 * DEGREES,
            zoom=0.66,
        )

        self._build_pyramid()
        self._comedy_intro()
        self._reveal_pyramid()
        self._slant_height()
        self._total_surface_area()
        self._volume()
        self._final_answers()

    def _build_pyramid(self):
        """Create the 3D square pyramid and remember useful coordinates."""
        # The real dimensions 10 cm and 12 cm are scaled to fit the frame.
        self.a_units = 4.0
        self.h_units = 4.8
        self.half = self.a_units / 2.0
        self.pyramid_shift = LEFT * 2.7 + DOWN * 0.65

        hf = self.half
        z0 = 0.0

        # Base vertices (counter-clockwise) and apex in local coordinates.
        self.p = [
            np.array([-hf, -hf, z0]),
            np.array([hf, -hf, z0]),
            np.array([hf, hf, z0]),
            np.array([-hf, hf, z0]),
        ]
        self.apex = np.array([0.0, 0.0, self.h_units])
        self.base_center = np.array([0.0, 0.0, z0])

        # Four triangular faces, alternating two friendly blues.
        self.face_colors = [TEAL, BLUE_B, TEAL, BLUE_B]
        faces = VGroup()
        for i in range(4):
            face = Polygon(
                self.p[i],
                self.p[(i + 1) % 4],
                self.apex,
                color=self.face_colors[i],
                fill_opacity=0.20,
                stroke_width=2.5,
                stroke_opacity=0.95,
            )
            faces.add(face)

        base = Polygon(
            *self.p,
            color=GOLD,
            fill_color=GOLD,
            fill_opacity=0.32,
            stroke_width=3,
        )

        self.faces = faces
        self.base_poly = base
        self.pyramid = VGroup(base, faces).shift(self.pyramid_shift)
        self.apex_dot = Dot3D(
            self.apex + self.pyramid_shift, radius=0.055, color=WHITE
        )

        # These will be filled in as the lesson progresses.
        self.reveal_objects = VGroup()
        self.slant_objects = VGroup()

    def _make_king(self):
        """A tiny cartoon king built from simple geometry."""
        face = Circle(
            radius=0.34, color="#F2C6A0", fill_opacity=1, stroke_width=0
        ).move_to(UP * 0.25)

        crown = Polygon(
            [-0.43, 0.48, 0],
            [-0.34, 0.98, 0],
            [-0.14, 0.62, 0],
            [0.00, 1.08, 0],
            [0.14, 0.62, 0],
            [0.34, 0.98, 0],
            [0.43, 0.48, 0],
            color=GOLD,
            fill_color=GOLD,
            fill_opacity=1,
            stroke_width=2,
        ).move_to(UP * 0.55)

        eyes = VGroup(
            Dot(radius=0.035, color=BLACK).move_to(face.get_center() + LEFT * 0.11 + UP * 0.04),
            Dot(radius=0.035, color=BLACK).move_to(face.get_center() + RIGHT * 0.11 + UP * 0.04),
        )

        beard = Polygon(
            [-0.25, 0.05, 0],
            [0.25, 0.05, 0],
            [0.0, -0.35, 0],
            color=WHITE,
            fill_opacity=0.9,
            stroke_width=0,
        ).move_to(face.get_center() + DOWN * 0.20)

        robe = RoundedRectangle(
            width=1.1,
            height=1.0,
            corner_radius=0.18,
            color=PURPLE_B,
            fill_color=PURPLE_E,
            fill_opacity=0.95,
            stroke_width=2,
        ).next_to(face, DOWN, buff=0.08)

        label = np_text("राजा", 18, GOLD).next_to(robe, DOWN, buff=0.10)
        return VGroup(robe, face, crown, eyes, beard, label)

    def _make_student(self, color, number):
        """A tiny cartoon student icon."""
        head = Circle(
            radius=0.24, color=color, fill_opacity=1, stroke_width=0
        ).move_to(UP * 0.52)
        body = RoundedRectangle(
            width=0.58,
            height=0.66,
            corner_radius=0.14,
            color=color,
            fill_color=color,
            fill_opacity=0.32,
            stroke_width=2,
        ).next_to(head, DOWN, buff=0.05)
        badge = np_text(number, 18, WHITE).move_to(body.get_center())
        return VGroup(body, head, badge)

    def _comedy_intro(self):
        """Title, king, three students, and the funny 'we forgot the formula' gag."""
        title = np_text("पिरामिडको रहस्य", 52, GOLD, BOLD)
        title.to_edge(UP, buff=0.45)
        subtitle = np_text(
            "वर्गाकार आधार भएको पिरामिडको कथा", 25, SOFT_WHITE
        ).next_to(title, DOWN, buff=0.15)
        accent = Line(LEFT, RIGHT, color=GOLD, stroke_width=3)
        accent.set_width(min(title.width * 0.72, 5.5)).next_to(
            subtitle, DOWN, buff=0.18
        )

        king = self._make_king().move_to(LEFT * 5.1 + DOWN * 2.55)

        students = VGroup(
            self._make_student(CYAN, "१"),
            self._make_student(GREEN, "२"),
            self._make_student(PINK, "३"),
        ).arrange(RIGHT, buff=0.38)
        students.move_to(RIGHT * 5.0 + DOWN * 2.55)

        # Speech bubble + tail.
        bubble = RoundedRectangle(
            width=9.2,
            height=2.15,
            corner_radius=0.28,
            color=GOLD,
            fill_color=WHITE,
            fill_opacity=0.07,
            stroke_width=2,
        ).move_to(UP * 0.75)
        tail = Polygon(
            [-0.28, 0, 0],
            [0.28, 0, 0],
            [0.55, -0.48, 0],
            color=GOLD,
            fill_color=WHITE,
            fill_opacity=0.07,
            stroke_width=2,
        ).move_to(bubble.get_bottom() + DOWN * 0.18 + RIGHT * 2.8)

        dialogue = VGroup(
            np_text("महाराज! हामीलाई सबै आउँछ,", 25, WHITE),
            np_text("तर एउटा समस्या छ...", 25, WHITE),
            np_text("सूत्र चाहिँ घरमै बिर्सिएर आयौँ!", 25, YELLOW),
        ).arrange(DOWN, buff=0.10)
        dialogue.move_to(bubble)

        question_card = RoundedRectangle(
            width=8.5,
            height=2.0,
            corner_radius=0.25,
            color=CYAN,
            fill_color=PANEL_BG,
            fill_opacity=0.92,
            stroke_width=2,
        ).move_to(UP * 0.65)
        q_title = np_text("राजाको प्रश्न", 25, CYAN, BOLD)
        q_values = VGroup(
            MathTex("a = 10\\,\\text{cm}", font_size=34, color=CYAN),
            MathTex("h = 12\\,\\text{cm}", font_size=34, color=GOLD),
        ).arrange(RIGHT, buff=1.0)
        q_content = VGroup(q_title, q_values).arrange(DOWN, buff=0.22)
        q_content.move_to(question_card)

        # Add fixed-in-frame objects only when they are about to appear.
        # Adding the whole intro at once would make the later question card
        # visible too early and overlap the speech bubble.
        self.add_fixed_in_frame_mobjects(title, subtitle)
        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.12), run_time=1.2)
        self.add_fixed_in_frame_mobjects(accent)
        self.play(Create(accent), run_time=0.5)
        self.add_fixed_in_frame_mobjects(king, students)
        self.play(
            FadeIn(king, shift=UP * 0.25),
            FadeIn(students, shift=UP * 0.25),
            run_time=0.9,
        )

        self.add_fixed_in_frame_mobjects(bubble, tail, dialogue)
        self.play(Create(bubble), Create(tail), run_time=0.7)
        self.play(Write(dialogue), run_time=1.8)
        self.wait(1.4)

        # Clear the speech bubble completely before showing the question card.
        self.play(
            FadeOut(bubble),
            FadeOut(tail),
            FadeOut(dialogue),
            run_time=0.7,
        )
        self.remove_fixed_in_frame_mobjects(bubble, tail, dialogue)

        self.add_fixed_in_frame_mobjects(question_card, q_content)
        self.play(
            FadeIn(question_card, shift=UP * 0.15),
            FadeIn(q_content, shift=UP * 0.15),
            run_time=0.9,
        )
        self.wait(2.2)

        intro_all = VGroup(
            title, subtitle, accent, king, students, question_card, q_content
        )
        self.play(FadeOut(intro_all), run_time=1.0)
        self.remove_fixed_in_frame_mobjects(*intro_all)

    def _panel_center(self):
        return RIGHT * 4.35 + DOWN * 0.10

    def _make_panel_background(self):
        """The fixed right-hand formula board."""
        panel = RoundedRectangle(
            width=5.75,
            height=5.15,
            corner_radius=0.20,
            color=GREY_D,
            fill_color=PANEL_BG,
            fill_opacity=0.90,
            stroke_width=2,
        ).move_to(self._panel_center())
        return panel

    def _formula_content(self, heading, equations, heading_color=GOLD):
        """Build left-aligned content that fits inside the formula board."""
        header = np_text(heading, 24, heading_color, BOLD)
        underline = Line(LEFT, RIGHT, color=heading_color, stroke_width=2)
        underline.set_width(min(header.width * 0.95, 4.6)).next_to(
            header, DOWN, buff=0.08
        )

        rows = VGroup(*equations).arrange(
            DOWN, aligned_edge=LEFT, buff=0.26
        )
        content = VGroup(VGroup(header, underline), rows).arrange(
            DOWN, aligned_edge=LEFT, buff=0.28
        )
        fit_width(content, 5.05)
        fit_height(content, 4.35)

        # Put the content comfortably inside the board.
        content.move_to(self._panel_center())
        content.align_to(
            self._panel_center() + LEFT * 2.55, LEFT
        ).shift(RIGHT * 0.28)
        return content

    def _show_formula(self, heading, equations, heading_color=GOLD):
        """Fade out any old formula content and bring in a new step."""
        content = self._formula_content(heading, equations, heading_color)
        if hasattr(self, "formula_content") and self.formula_content is not None:
            old = self.formula_content
            self.play(FadeOut(old, shift=LEFT * 0.15), run_time=0.45)
            self.remove_fixed_in_frame_mobjects(old)
        # Add the new content only after the old card has cleared, otherwise
        # both formula sets would be visible during the cross-fade.
        self.add_fixed_in_frame_mobjects(content)
        self.play(FadeIn(content, shift=LEFT * 0.20), run_time=0.8)
        self.formula_content = content
        return content

    def _reveal_pyramid(self):
        """Show the pyramid, rotate it, and label a and h."""
        self.title = np_text("वर्गाकार पिरामिड", 34, GOLD, BOLD)
        self.title.to_edge(UP, buff=0.25)
        self.add_fixed_in_frame_mobjects(self.title)
        self.play(Write(self.title), run_time=0.8)

        # Pyramid reveal and slow 3D rotation.
        self.play(
            FadeIn(self.pyramid, scale=0.88),
            FadeIn(self.apex_dot, scale=0.5),
            run_time=1.2,
        )
        self.move_camera(
            theta=-62 * DEGREES,
            run_time=3.0,
            rate_func=smooth,
        )
        self.wait(0.4)

        # Base-side dimension arrow and the vertical height line.
        base_arrow = DoubleArrow(
            self.p[0] + np.array([0, -0.34, 0]) + self.pyramid_shift,
            self.p[1] + np.array([0, -0.34, 0]) + self.pyramid_shift,
            color=CYAN,
            buff=0.04,
            stroke_width=3,
        )
        height_line = DashedLine(
            self.base_center + self.pyramid_shift,
            self.apex + self.pyramid_shift,
            color=GOLD,
            stroke_width=2.5,
            dash_length=0.11,
        )
        right_angle = Polygon(
            self.base_center + np.array([0, -0.18, 0]) + self.pyramid_shift,
            self.base_center + np.array([0, -0.18, 0.18]) + self.pyramid_shift,
            self.base_center + np.array([0, 0, 0.18]) + self.pyramid_shift,
            color=WHITE,
            stroke_width=1.6,
            fill_opacity=0,
        )

        base_label = MathTex("a=10\\,\\text{cm}", font_size=30, color=CYAN)
        base_label.move_to(
            (self.p[0] + self.p[1]) / 2
            + np.array([0, -0.72, 0])
            + self.pyramid_shift
        )
        height_label = MathTex("h=12\\,\\text{cm}", font_size=30, color=GOLD)
        height_label.move_to(
            np.array([-0.65, 0, self.h_units * 0.68]) + self.pyramid_shift
        )

        self.add_fixed_orientation_mobjects(base_label, height_label)
        self.reveal_objects = VGroup(
            base_arrow, height_line, right_angle, base_label, height_label
        )

        self.play(
            Create(base_arrow),
            Create(height_line),
            Create(right_angle),
            FadeIn(base_label, scale=0.8),
            FadeIn(height_label, scale=0.8),
            run_time=1.2,
        )
        self.wait(1.0)

        # Highlight the square base as a separate face.
        self.play(
            self.base_poly.animate.set_fill(GOLD, opacity=0.62),
            self.base_poly.animate.set_stroke(GOLD, width=4),
            run_time=0.7,
        )
        self.wait(0.7)

        # A fixed bottom information strip keeps the given values readable.
        self.info_bar = RoundedRectangle(
            width=12.2,
            height=0.62,
            corner_radius=0.18,
            color=GREY_D,
            fill_color=PANEL_BG,
            fill_opacity=0.86,
            stroke_width=1.5,
        ).to_edge(DOWN, buff=0.22)
        self.info_text = np_text(
            "दिइएको:  आधार भुजा = 10 से.मि.    |    ठाडो उचाइ = 12 से.मि.",
            21,
            SOFT_WHITE,
        ).move_to(self.info_bar)
        self.add_fixed_in_frame_mobjects(self.info_bar, self.info_text)
        self.play(FadeIn(self.info_bar), FadeIn(self.info_text), run_time=0.7)
        self.wait(1.0)

    def _slant_height(self):
        """Step 1: draw the interior right triangle and use Pythagoras."""
        # The formula board slides in only when the first calculation starts.
        self.panel_bg = self._make_panel_background()
        self.formula_content = None
        self.add_fixed_in_frame_mobjects(self.panel_bg)
        self.play(FadeIn(self.panel_bg, shift=LEFT * 0.15), run_time=0.5)

        self._show_formula(
            "१. छड्के उचाइ (Slant Height)",
            [
                MathTex(r"l=\sqrt{h^2+\left(\frac{a}{2}\right)^2}", font_size=34),
                MathTex(r"=\sqrt{12^2+5^2}", font_size=34),
                MathTex(r"=\sqrt{144+25}=\sqrt{169}", font_size=34),
                MathTex(r"\boxed{l=13\ \text{cm}}", font_size=34, color=GREEN),
            ],
            heading_color=GREEN,
        )

        # Make the outer faces slightly more transparent so the interior
        # right triangle is easy to see.
        self.play(
            self.faces.animate.set_fill(opacity=0.06),
            run_time=0.6,
        )

        M = np.array([0.0, -self.half, 0.0])  # midpoint of the front base edge
        A = self.apex
        O = self.base_center

        triangle_fill = Polygon(
            A + self.pyramid_shift,
            M + self.pyramid_shift,
            O + self.pyramid_shift,
            color=YELLOW,
            fill_color=YELLOW,
            fill_opacity=0.32,
            stroke_color=YELLOW,
            stroke_width=1.5,
        )
        half_base = Line(
            O + self.pyramid_shift,
            M + self.pyramid_shift,
            color=CYAN,
            stroke_width=3.5,
        )
        slant_line = Line(
            M + self.pyramid_shift,
            A + self.pyramid_shift,
            color=GREEN,
            stroke_width=4.5,
        )
        right_mark = Polygon(
            O + np.array([0, -0.20, 0]) + self.pyramid_shift,
            O + np.array([0, -0.20, 0.20]) + self.pyramid_shift,
            O + np.array([0, 0, 0.20]) + self.pyramid_shift,
            color=WHITE,
            stroke_width=2,
            fill_opacity=0,
        )

        half_label = MathTex(r"\frac{a}{2}=5\,\text{cm}", font_size=28, color=CYAN)
        half_label.move_to(
            np.array([0.55, -self.half / 2, 0.22]) + self.pyramid_shift
        )
        slant_label = MathTex("l=13\\,\\text{cm}", font_size=30, color=GREEN)
        slant_label.move_to(
            np.array([1.15, -self.half / 2, self.h_units * 0.42])
            + self.pyramid_shift
        )

        pyth_caption = np_text(
            "समकोण त्रिभुजमा पाइथागोरस प्रमेय", 20, YELLOW
        ).move_to(LEFT * 2.7 + DOWN * 2.62)

        self.add_fixed_orientation_mobjects(half_label, slant_label)
        self.add_fixed_in_frame_mobjects(pyth_caption)
        self.slant_objects = VGroup(
            triangle_fill, half_base, slant_line, right_mark, half_label, slant_label
        )

        self.play(
            FadeIn(triangle_fill),
            Create(half_base),
            Create(slant_line),
            Create(right_mark),
            FadeIn(half_label, scale=0.8),
            FadeIn(pyth_caption, shift=UP * 0.08),
            run_time=1.1,
        )
        self.play(FadeIn(slant_label, scale=0.8), run_time=0.7)
        self.wait(2.2)
        self.play(FadeOut(pyth_caption), run_time=0.4)
        self.remove_fixed_in_frame_mobjects(pyth_caption)

    def _make_net(self):
        """A clean 2D net: one square plus four congruent triangles."""
        s = 1.6          # side of the square in the net
        t = 1.5          # schematic triangle height in the net
        center = LEFT * 2.7 + DOWN * 0.15
        hs = s / 2

        base = Square(
            side_length=s,
            color=GOLD,
            fill_color=GOLD,
            fill_opacity=0.28,
            stroke_width=3,
        ).move_to(center)

        UL = center + np.array([-hs, hs, 0])
        UR = center + np.array([hs, hs, 0])
        DL = center + np.array([-hs, -hs, 0])
        DR = center + np.array([hs, -hs, 0])

        top = Polygon(
            UL, UR, center + np.array([0, hs + t, 0]),
            color=CYAN, fill_color=CYAN, fill_opacity=0.25, stroke_width=2.5,
        )
        bottom = Polygon(
            DL, DR, center + np.array([0, -hs - t, 0]),
            color=CYAN, fill_color=CYAN, fill_opacity=0.25, stroke_width=2.5,
        )
        left = Polygon(
            UL, DL, center + np.array([-hs - t, 0, 0]),
            color=TEAL, fill_color=TEAL, fill_opacity=0.25, stroke_width=2.5,
        )
        right = Polygon(
            UR, DR, center + np.array([hs + t, 0, 0]),
            color=TEAL, fill_color=TEAL, fill_opacity=0.25, stroke_width=2.5,
        )
        triangles = VGroup(top, bottom, left, right)

        base_value = MathTex("100\\,\\text{cm}^2", font_size=24, color=WHITE)
        base_value.move_to(center)

        triangle_values = VGroup()
        for tri in triangles:
            val = MathTex("65", font_size=24, color=WHITE)
            val.move_to(tri.get_center())
            triangle_values.add(val)

        net_title = np_text("पिरामिडको जाल (Net)", 23, GOLD, BOLD)
        net_title.next_to(center + np.array([0, hs + t, 0]), UP, buff=0.20)

        net_caption = np_text("४ त्रिभुज  +  १ वर्ग", 20, SOFT_WHITE)
        net_caption.next_to(center + np.array([0, -hs - t, 0]), DOWN, buff=0.20)

        return (
            VGroup(base, triangles),
            triangles,
            base,
            base_value,
            triangle_values,
            net_title,
            net_caption,
        )

    def _total_surface_area(self):
        """Step 2: unfold the pyramid and highlight each surface separately."""
        # Fade the 3D diagram out, keeping the title and formula board.
        self.play(
            FadeOut(self.pyramid),
            FadeOut(self.apex_dot),
            FadeOut(self.reveal_objects),
            FadeOut(self.slant_objects),
            run_time=0.9,
        )
        self.remove_fixed_orientation_mobjects(
            *[m for m in self.reveal_objects if isinstance(m, MathTex)]
        )
        self.remove_fixed_orientation_mobjects(
            *[m for m in self.slant_objects if isinstance(m, MathTex)]
        )

        net_group, triangles, base, base_value, tri_values, net_title, net_caption = (
            self._make_net()
        )
        net_all = VGroup(
            net_group, base_value, tri_values, net_title, net_caption
        )
        self.add_fixed_in_frame_mobjects(net_all)

        self.play(
            FadeIn(net_title),
            FadeIn(net_caption),
            FadeIn(base),
            LaggedStart(
                *[FadeIn(tri, scale=0.9) for tri in triangles],
                lag_ratio=0.12,
            ),
            FadeIn(base_value, scale=0.7),
            run_time=1.3,
        )
        self.wait(0.2)

        self._show_formula(
            "२. सम्पूर्ण सतहको क्षेत्रफल",
            [
                MathTex(r"A_{\text{base}}=10^2=100\ \text{cm}^2", font_size=31),
                MathTex(
                    r"A_{4\triangle}=4\times\frac12(10)(13)=260\ \text{cm}^2",
                    font_size=31,
                ),
                MathTex(
                    r"A_{\text{total}}=100+260=\boxed{360\ \text{cm}^2}",
                    font_size=31,
                    color=GREEN,
                ),
            ],
            heading_color=CYAN,
        )

        # Highlight each of the four triangular faces in turn.
        for i, (tri, val) in enumerate(zip(triangles, tri_values)):
            self.play(
                tri.animate.set_fill(GOLD, opacity=0.72).set_stroke(
                    GOLD, width=4
                ),
                FadeIn(val, scale=1.25),
                run_time=0.35,
            )
            self.play(
                tri.animate.set_fill(
                    CYAN if i in (0, 1) else TEAL, opacity=0.30
                ).set_stroke(CYAN if i in (0, 1) else TEAL, width=2.5),
                run_time=0.25,
            )
        self.wait(0.5)

        # Highlight the square base last, then emphasise the final total.
        self.play(
            base.animate.set_fill(GOLD, opacity=0.80).set_stroke(GOLD, width=4),
            Indicate(base_value, color=GOLD, scale_factor=1.18),
            run_time=0.7,
        )
        self.wait(1.2)

        self.play(
            FadeOut(net_all),
            run_time=0.8,
        )
        self.remove_fixed_in_frame_mobjects(net_all)

    def _make_sand(self):
        """A rising sand frustum (fast) plus a little grain texture."""
        rng = np.random.default_rng(11)
        hf = self.half
        h = self.h_units
        shift = self.pyramid_shift

        self.sand_tracker = ValueTracker(0.0)

        def sand_level():
            return self.sand_tracker.get_value() * h

        def make_sand_body():
            """Build the filled part of the pyramid from the base to the level."""
            level = sand_level()
            top = hf * (1.0 - level / h)
            z = level

            bottom = [
                np.array([-hf, -hf, 0.0]) + shift,
                np.array([hf, -hf, 0.0]) + shift,
                np.array([hf, hf, 0.0]) + shift,
                np.array([-hf, hf, 0.0]) + shift,
            ]
            top_pts = [
                np.array([-top, -top, z]) + shift,
                np.array([top, -top, z]) + shift,
                np.array([top, top, z]) + shift,
                np.array([-top, top, z]) + shift,
            ]

            body = VGroup()
            for i in range(4):
                body.add(
                    Polygon(
                        bottom[i],
                        bottom[(i + 1) % 4],
                        top_pts[(i + 1) % 4],
                        top_pts[i],
                        color=SAND,
                        fill_color=SAND,
                        fill_opacity=0.50,
                        stroke_width=1.0,
                        stroke_color=ORANGE,
                        stroke_opacity=0.65,
                    )
                )
            body.add(
                Polygon(
                    *top_pts,
                    color=ORANGE,
                    fill_color=SAND,
                    fill_opacity=0.85,
                    stroke_width=1.4,
                    stroke_color=ORANGE,
                )
            )
            return body

        sand_body = always_redraw(make_sand_body)

        # A handful of light 2D grains gives the sand a little texture without
        # making the 3D renderer do unnecessary sphere calculations.
        grains = VGroup()
        for _ in range(45):
            z = rng.uniform(0.03, h * 0.97)
            max_xy = hf * (1.0 - z / h) * 0.86
            x = rng.uniform(-max_xy, max_xy)
            y = rng.uniform(-max_xy, max_xy)
            grains.add(
                Dot(
                    np.array([x, y, z]) + shift,
                    radius=0.035,
                    color=ORANGE,
                    fill_opacity=0.85,
                    stroke_width=0,
                )
            )

        def update_grains(group):
            level = sand_level()
            for grain in group:
                z = grain.get_center()[2] - shift[2]
                grain.set_opacity(0.85 if z <= level else 0.0)

        grains.add_updater(update_grains)
        return grains, sand_body

    def _volume(self):
        """Step 3: fill the pyramid with sand and calculate the volume."""
        # Bring the 3D pyramid back.
        self.play(
            FadeIn(self.pyramid),
            FadeIn(self.apex_dot),
            run_time=0.8,
        )
        self.play(
            self.faces.animate.set_fill(opacity=0.10),
            self.base_poly.animate.set_fill(GOLD, opacity=0.18),
            run_time=0.5,
        )

        self._show_formula(
            "३. आयतन (Volume)",
            [
                MathTex(r"V=\frac13 A_{\text{base}}h", font_size=34),
                MathTex(r"=\frac13(100)(12)", font_size=34),
            ],
            heading_color=ORANGE,
        )

        # Keep the final result hidden until the sand has filled the pyramid.
        result_line = MathTex(
            r"\boxed{V=400\ \text{cm}^3}", font_size=34, color=ORANGE
        )
        result_line.next_to(self.formula_content, DOWN, buff=0.32)
        result_line.align_to(self.formula_content, LEFT)
        result_line.set_opacity(0)
        self.volume_result_line = result_line
        self.add_fixed_in_frame_mobjects(result_line)

        grains, surface = self._make_sand()
        self.add(grains, surface)

        sand_caption = np_text("बालुवाले भरिँदै...", 22, SAND, BOLD)
        sand_caption.move_to(LEFT * 2.7 + DOWN * 2.55)
        self.add_fixed_in_frame_mobjects(sand_caption)
        self.play(FadeIn(sand_caption), run_time=0.4)

        self.play(
            self.sand_tracker.animate.set_value(1.0),
            run_time=5.0,
            rate_func=smooth,
        )
        self.play(FadeOut(sand_caption), run_time=0.4)
        self.remove_fixed_in_frame_mobjects(sand_caption)
        self.wait(0.4)

        self.play(result_line.animate.set_opacity(1), run_time=0.4)
        self.play(
            Indicate(result_line, color=ORANGE, scale_factor=1.15),
            run_time=0.6,
        )
        self.wait(1.4)

        # Keep the sand visible for a moment, then clean up for the finale.
        self.play(
            FadeOut(grains),
            FadeOut(surface),
            run_time=0.8,
        )

    def _final_answers(self):
        """Show all three answers on colourful, well-spaced cards."""
        self.play(
            FadeOut(self.pyramid),
            FadeOut(self.apex_dot),
            FadeOut(self.info_bar),
            FadeOut(self.info_text),
            FadeOut(self.panel_bg),
            FadeOut(self.formula_content),
            FadeOut(self.volume_result_line),
            FadeOut(self.title),
            run_time=1.0,
        )
        self.remove_fixed_in_frame_mobjects(
            self.info_bar,
            self.info_text,
            self.panel_bg,
            self.formula_content,
            self.volume_result_line,
            self.title,
        )
        self.remove_fixed_orientation_mobjects(
            *[m for m in self.reveal_objects if isinstance(m, MathTex)]
        )

        final_title = np_text("तीनै उत्तर तयार!", 42, GOLD, BOLD)
        final_title.to_edge(UP, buff=0.45)
        final_sub = np_text(
            "अब राजाको निर्माण बजेट जोगियो!", 24, SOFT_WHITE
        ).next_to(final_title, DOWN, buff=0.12)

        def answer_card(label, formula, color):
            card = RoundedRectangle(
                width=3.75,
                height=2.35,
                corner_radius=0.22,
                color=color,
                fill_color=PANEL_BG,
                fill_opacity=0.94,
                stroke_width=2.5,
            )
            icon = RoundedRectangle(
                width=1.05,
                height=0.10,
                corner_radius=0.05,
                color=color,
                fill_color=color,
                fill_opacity=0.9,
                stroke_width=0,
            )
            title = np_text(label, 22, color, BOLD)
            value = MathTex(formula, font_size=34, color=color)
            body = VGroup(icon, title, value).arrange(DOWN, buff=0.18)
            body.move_to(card)
            return VGroup(card, body)

        cards = VGroup(
            answer_card("छड्के उचाइ", r"l=13\ \text{cm}", GREEN),
            answer_card("सम्पूर्ण सतह", r"A=360\ \text{cm}^2", CYAN),
            answer_card("आयतन", r"V=400\ \text{cm}^3", ORANGE),
        ).arrange(RIGHT, buff=0.38)
        cards.move_to(DOWN * 0.15)

        king = self._make_king().scale(0.75).move_to(LEFT * 5.1 + DOWN * 2.85)
        students = VGroup(
            self._make_student(CYAN, "१"),
            self._make_student(GREEN, "२"),
            self._make_student(PINK, "३"),
        ).arrange(RIGHT, buff=0.32)
        students.scale(0.75).move_to(RIGHT * 5.1 + DOWN * 2.85)
        cheer = np_text("बधाई छ, टिम!", 22, GREEN, BOLD)
        cheer.move_to(DOWN * 2.75)

        finale = VGroup(
            final_title, final_sub, cards, king, students, cheer
        )
        self.add_fixed_in_frame_mobjects(finale)

        self.play(
            Write(final_title),
            FadeIn(final_sub, shift=UP * 0.10),
            run_time=1.1,
        )
        self.play(
            LaggedStart(
                *[
                    FadeIn(card, shift=UP * 0.25, scale=0.92)
                    for card in cards
                ],
                lag_ratio=0.18,
            ),
            run_time=1.4,
        )
        self.play(
            FadeIn(king, shift=UP * 0.18),
            FadeIn(students, shift=UP * 0.18),
            FadeIn(cheer),
            run_time=0.8,
        )

        # A small celebratory pulse on each answer (scale only, so the
        # text stays readable while the card is highlighted).
        for card in cards:
            self.play(
                card.animate.scale(1.04),
                run_time=0.24,
                rate_func=smooth,
            )
            self.play(
                card.animate.scale(1 / 1.04),
                run_time=0.24,
                rate_func=smooth,
            )
        self.wait(3.0)
