"""
Venn Diagrams and the Inclusion-Exclusion Principle
===================================================

A complete Manim Community Edition scene that

  1. introduces the universal set and two overlapping sets,
  2. derives the two-set inclusion-exclusion formula,
  3. solves the "Mathematics / Science" problem step by step,
  4. fills the four regions of the diagram with smoothly counting numbers
     (ValueTracker + always_redraw), and
  5. ends on a practice question that stays on screen for the viewer.

Render with (Community Edition):

    manim -pqh venn_diagram_lesson.py VennDiagramLesson

For a fast preview:

    manim -ql venn_diagram_lesson.py VennDiagramLesson
"""

from manim import *

# ---------------------------------------------------------------------------
# Colour palette (kept together so the whole video can be re-themed easily)
# ---------------------------------------------------------------------------
BACKGROUND = "#0E1116"
MATH_COLOR = BLUE_B
SCIENCE_COLOR = GREEN_B
BOTH_COLOR = YELLOW
NEITHER_COLOR = GREY_B


class VennDiagramLesson(Scene):
    """A guided animation of two-set Venn diagrams and inclusion-exclusion."""

    def construct(self):
        self.camera.background_color = BACKGROUND

        # ===================================================================
        # 1. TITLE
        # ===================================================================
        title = Text("Sets & Venn Diagrams", font_size=46, weight=BOLD)
        title.to_edge(UP, buff=0.35)

        # A simple hand-drawn-looking accent under the title.
        underline = Line(LEFT, RIGHT, color=MATH_COLOR, stroke_width=4)
        underline.set_width(title.width).next_to(title, DOWN, buff=0.12)

        self.play(Write(title), Create(underline), run_time=1.2)
        self.wait(0.5)

        # ===================================================================
        # 2. BUILD THE UNIVERSAL SET AND THE TWO OVERLAPPING CIRCLES
        # ===================================================================
        # The rectangle is the universal set U: all 100 students.
        universe = Rectangle(
            width=9.4,
            height=4.6,
            color=WHITE,
            stroke_width=2,
        ).move_to(DOWN * 0.45)

        u_label = MathTex("U", font_size=34).next_to(
            universe.get_corner(UL), DR, buff=0.12
        )

        # Two circles of radius r = 1.8 whose centres are d = 2.8 apart.
        # Because d < 2r (2.8 < 3.6), the circles overlap, creating a
        # lens-shaped region that represents M ∩ S.  The lens is wide
        # enough (2r - d = 0.8 units) to hold the "10" label comfortably.
        r = 1.8
        d = 2.8
        math_circle = Circle(
            radius=r, color=MATH_COLOR, stroke_width=4
        ).move_to(LEFT * (d / 2) + DOWN * 0.45)
        science_circle = Circle(
            radius=r, color=SCIENCE_COLOR, stroke_width=4
        ).move_to(RIGHT * (d / 2) + DOWN * 0.45)

        # Light fills make the two sets visible without hiding the numbers.
        math_circle.set_fill(MATH_COLOR, opacity=0.16)
        science_circle.set_fill(SCIENCE_COLOR, opacity=0.16)

        # The geometric intersection of the two circles is exactly M ∩ S.
        overlap = Intersection(
            math_circle, science_circle, color=BOTH_COLOR, stroke_width=0
        )
        overlap.set_fill(BOTH_COLOR, opacity=0.38)

        m_label = MathTex("M", font_size=38, color=MATH_COLOR).move_to(
            LEFT * 1.85 + UP * 0.95
        )
        s_label = MathTex("S", font_size=38, color=SCIENCE_COLOR).move_to(
            RIGHT * 1.85 + UP * 0.95
        )

        self.play(
            Create(universe),
            FadeIn(u_label),
            Create(math_circle),
            Create(science_circle),
            run_time=1.8,
        )
        self.play(
            FadeIn(overlap),
            FadeIn(m_label),
            FadeIn(s_label),
            run_time=0.8,
        )

        # -------------------------------------------------------------------
        # Given information written above the diagram.
        # M^c ∩ S^c is the set of students who like neither subject.
        # -------------------------------------------------------------------
        given = MathTex(
            r"|U| = 100,\quad |M| = 60,\quad |S| = 40,"
            r"\quad |M^{c}\cap S^{c}| = 10",
            font_size=30,
        ).move_to(UP * 2.55)

        self.play(Write(given), run_time=1.2)
        self.play(
            Indicate(m_label, color=MATH_COLOR, scale_factor=1.3),
            Indicate(s_label, color=SCIENCE_COLOR, scale_factor=1.3),
        )
        self.wait(0.6)

        # ===================================================================
        # 3. DERIVE THE INCLUSION-EXCLUSION RELATIONSHIP
        # ===================================================================
        # Adding |M| + |S| counts every student in the overlap twice.
        # To obtain the union we must subtract the overlap once:
        #     |M ∪ S| = |M| + |S| - |M ∩ S|.
        formula = MathTex(
            r"|M\cup S| = |M| + |S| - |M\cap S|",
            font_size=36,
        ).move_to(DOWN * 3.3)

        self.play(Write(formula), run_time=1.2)
        self.wait(0.8)

        # -------------------------------------------------------------------
        # The universal set is split into "in the union" and "in neither".
        # Therefore |M ∪ S| = |U| - |M^c ∩ S^c| = 100 - 10 = 90.
        # -------------------------------------------------------------------
        union_step = MathTex(
            r"|M\cup S| = |U| - |M^{c}\cap S^{c}|"
            r"= 100 - 10 = 90",
            font_size=32,
        ).move_to(DOWN * 3.3)

        self.play(
            ReplacementTransform(formula, union_step),
            run_time=1.2,
        )
        self.wait(0.6)

        # -------------------------------------------------------------------
        # Substitute the known values into inclusion-exclusion.
        # 90 = 60 + 40 - x  =>  x = 60 + 40 - 90 = 10.
        # -------------------------------------------------------------------
        both_step = MathTex(
            r"90 = 60 + 40 - |M\cap S|",
            font_size=36,
        ).move_to(DOWN * 3.3)

        self.play(
            ReplacementTransform(union_step, both_step),
            run_time=1.0,
        )
        self.wait(0.5)

        answer = MathTex(
            r"|M\cap S| = 60 + 40 - 90 = 10",
            font_size=36,
            color=BOTH_COLOR,
        ).move_to(DOWN * 3.3)

        self.play(
            ReplacementTransform(both_step, answer),
            overlap.animate.set_fill(BOTH_COLOR, opacity=0.55),
            run_time=1.0,
        )
        self.play(Indicate(overlap, color=BOTH_COLOR, scale_factor=1.06))
        self.wait(0.8)

        # ===================================================================
        # 4. FILL IN ALL FOUR REGIONS WITH SMOOTHLY COUNTING NUMBERS
        # ===================================================================
        # The three ValueTrackers hold the integer counts.  Each frame,
        # always_redraw rebuilds the matching DecimalNumber from the current
        # tracker value, so the displayed digits change continuously.
        only_math_count = ValueTracker(0)
        only_science_count = ValueTracker(0)
        both_count = ValueTracker(0)

        only_math_number = always_redraw(
            lambda: DecimalNumber(
                only_math_count.get_value(), num_decimal_places=0
            )
            .set_color(MATH_COLOR)
            .scale(1.0)
            .move_to(LEFT * 2.65 + DOWN * 0.45)
        )

        only_science_number = always_redraw(
            lambda: DecimalNumber(
                only_science_count.get_value(), num_decimal_places=0
            )
            .set_color(SCIENCE_COLOR)
            .scale(1.0)
            .move_to(RIGHT * 2.65 + DOWN * 0.45)
        )

        both_number = always_redraw(
            lambda: DecimalNumber(
                both_count.get_value(), num_decimal_places=0
            )
            .set_color(BOTH_COLOR)
            .scale(0.8)
            .move_to(DOWN * 0.45)
        )

        # The region outside both circles is given directly: 10 students.
        neither_note = Text(
            "neither = 10", font_size=22, color=NEITHER_COLOR
        ).move_to(DOWN * 2.48)

        self.add(only_math_number, only_science_number, both_number)
        self.play(FadeIn(neither_note), run_time=0.5)

        # The four region counts satisfy:
        #   only M = |M| - |M ∩ S| = 60 - 10 = 50
        #   only S = |S| - |M ∩ S| = 40 - 10 = 30
        #   both   = |M ∩ S| = 10
        #   neither = 10
        self.play(
            only_math_count.animate.set_value(50),
            only_science_count.animate.set_value(30),
            both_count.animate.set_value(10),
            run_time=2.5,
            rate_func=smooth,
        )
        self.wait(1.5)

        # A final visual check: 50 + 10 + 30 + 10 = 100 students in total.
        total_check = MathTex(
            r"50 + 10 + 30 + 10 = 100",
            font_size=30,
            color=WHITE,
        ).move_to(DOWN * 3.3)

        self.play(
            ReplacementTransform(answer, total_check),
            run_time=1.0,
        )
        self.wait(1.5)

        # ===================================================================
        # 5. FINAL PRACTICE QUESTION
        # ===================================================================
        # Stop every always_redraw updater before fading, otherwise the
        # updater would immediately redraw the numbers while they fade out.
        for mob in self.mobjects:
            mob.clear_updaters()

        self.play(
            *[FadeOut(mob) for mob in self.mobjects],
            run_time=1.2,
        )
        self.wait(0.3)

        question_lines = [
            "In a class of 100 students, 60 like Mathematics,",
            "40 like Science, and 10 do not like either subject.",
            "Using a Venn diagram, find the number of students",
            "who like both subjects.",
        ]
        question = Paragraph(
            *question_lines,
            alignment="center",
            font_size=30,
            line_spacing=0.9,
        ).move_to(UP * 0.15)

        card = (
            RoundedRectangle(
                corner_radius=0.25,
                width=12.0,
                height=3.3,
                color=MATH_COLOR,
                stroke_width=2.5,
            )
            .set_fill(BACKGROUND, opacity=0.65)
            .move_to(question)
        )

        heading = Text(
            "Try It Yourself",
            font_size=34,
            color=BOTH_COLOR,
            weight=BOLD,
        ).next_to(card, UP, buff=0.35)

        prompt = Text(
            "Pause here and solve it with a Venn diagram.",
            font_size=24,
            color=GREY_A,
        ).next_to(card, DOWN, buff=0.35)

        self.play(
            Create(card),
            FadeIn(question, shift=UP * 0.1),
            FadeIn(heading),
            FadeIn(prompt),
            run_time=1.4,
        )

        # Leave the question on screen long enough for the viewer to think.
        self.wait(10)
