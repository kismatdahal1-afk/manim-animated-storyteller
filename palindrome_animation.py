import re
from xml.sax.saxutils import escape as xml_escape

import numpy as np
from manim import *
from pygments import lex
from pygments.lexers import CLexer
from pygments.token import Token


config.background_color = "#071221"

BG = "#071221"
PANEL = "#0C1B2E"
PANEL_DARK = "#081626"
PANEL_EDGE = "#1F3B5C"
SOFT_WHITE = "#E8F0FA"
MUTED = "#8197B3"
DIM = "#526A86"

CYAN_C = "#22D3EE"
CYAN_L = "#A5F3FC"
BLUE_C = "#3B82F6"
BLUE_L = "#93C5FD"
YELLOW_C = "#FACC15"
YELLOW_L = "#FDE68A"
GREEN_C = "#34D399"
GREEN_L = "#86EFAC"
RED_C = "#F87171"
RED_L = "#FCA5A5"
ORANGE_C = "#FB923C"
ORANGE_L = "#FDBA74"
PINK_C = "#F472B6"

FONT_SANS = "Segoe UI"
FONT_HEAD = "Bahnschrift"
FONT_MONO = "Cascadia Mono"
FONT_NEPALI = "Nirmala UI"

LESSON_DURATION = 60.0
TOTAL_DURATION = 63.0
CODE_FONT_SIZE = 14.0
CODE_ROW_H = 0.30
CODE_MAX_COLS = 32
CODE_X_CENTER = -4.65
CODE_Y_CENTER = 0.285
CODE_W = 4.30
CODE_H = 5.67
TILE_CENTER = np.array([0.45, 1.56, 0.0])
TILE_W = 0.82
TILE_H = 0.82
TILE_GAP = 0.10
STAGE_LEFT = -2.15
STAGE_RIGHT = 6.75
STAGE_CENTER = 2.30
SUB_CENTER_Y = -3.39

CUES = [
    {
        "id": "C01",
        "start": 0.80,
        "end": 5.70,
        "narration": "[Curious] के 121 उल्टो बनाउँदा पनि 121 नै आउँछ? [Excited] हो! यही हो Palindrome Number!",
        "subtitle": "के 121 उल्टो बनाउँदा पनि 121 नै आउँछ?\nहो! यही हो Palindrome Number!",
    },
    {
        "id": "C02",
        "start": 6.45,
        "end": 9.75,
        "narration": "[Explaining] main भित्र x र m declare; scanf ले x मा 121 राख्छ।",
        "subtitle": "main भित्र x र m declare;\nscanf ले x मा 121 राख्छ।",
    },
    {
        "id": "C03",
        "start": 9.95,
        "end": 14.55,
        "narration": "[Explaining] अब m equals reverse x ले x को value, reverse function लाई argument को रूपमा पठाउँछ।",
        "subtitle": "m = reverse(x) ले x को value,\nreverse function लाई argument पठाउँछ।",
    },
    {
        "id": "C04",
        "start": 15.45,
        "end": 19.05,
        "narration": "[Confident] reverse function मा x को copy आउँछ; main को original x 121 नै रहन्छ।",
        "subtitle": "reverse function मा x को copy आउँछ;\nmain को original x 121 नै रहन्छ।",
    },
    {
        "id": "C05",
        "start": 19.25,
        "end": 22.70,
        "narration": "[Explaining] rev बराबर 0 बाट सुरु। अब while loop भित्र छिरौं।",
        "subtitle": "rev = 0 बाट सुरु।\nअब while loop भित्र छिरौं।",
    },
    {
        "id": "C06",
        "start": 23.40,
        "end": 27.05,
        "narration": "[Explaining] x modulo 10 ले 121 बाट 1 निकाल्छ; rev बराबर 0 गुणा 10 प्लस 1, बराबर 1।",
        "subtitle": "x % 10 ले 121 बाट 1 निकाल्छ;\nrev = 0 × 10 + 1 = 1।",
    },
    {
        "id": "C07",
        "start": 27.10,
        "end": 30.85,
        "narration": "[Explaining] x divided by 10 ले 121 लाई 12 बनाउँछ; 12 modulo 10 बराबर 2, rev बराबर 12।",
        "subtitle": "x / 10 ले 121 लाई 12 बनाउँछ;\n12 % 10 = 2, rev = 12।",
    },
    {
        "id": "C08",
        "start": 30.90,
        "end": 35.00,
        "narration": "[Explaining] 1 modulo 10 बराबर 1; rev बराबर 12 गुणा 10 प्लस 1, बराबर 121; र x बराबर 0।",
        "subtitle": "1 % 10 = 1; rev = 12 × 10 + 1 = 121,\nर x = 0।",
    },
    {
        "id": "C09",
        "start": 35.20,
        "end": 39.65,
        "narration": "[Confident] x greater than zero अब false; loop रोकियो। return rev ले 121, main को m मा फर्काउँछ।",
        "subtitle": "x > 0 अब false; loop रोकियो।\nreturn rev ले 121, main को m मा फर्काउँछ।",
    },
    {
        "id": "C10",
        "start": 40.55,
        "end": 45.00,
        "narration": "[Explaining] अब m equals x: 121 बराबर 121! [Excited] त्यसैले यो Palindrome Number हो!",
        "subtitle": "अब m == x: 121 == 121, बराबर!\nत्यसैले यो Palindrome Number हो!",
    },
    {
        "id": "C11",
        "start": 45.15,
        "end": 49.20,
        "narration": "[Explaining] तर 123 को reverse 321 हुन्छ; बराबर छैन, त्यो Palindrome होइन।",
        "subtitle": "तर 123 को reverse 321 हुन्छ;\nबराबर छैन, त्यो Palindrome होइन।",
    },
    {
        "id": "C12",
        "start": 52.50,
        "end": 56.10,
        "narration": "[Confident] Recap: 121, reverse भएर फेरि 121; m equals x, अनि Palindrome!",
        "subtitle": "Recap: 121 → reverse → 121\n→ m == x → Palindrome!",
    },
    {
        "id": "C13",
        "start": 56.25,
        "end": 59.70,
        "narration": "[Confident] उल्टो बनाउँदा पनि उही रहने संख्या नै Palindrome Number हो।",
        "subtitle": "उल्टो बनाउँदा पनि उही रहने संख्या नै\nPalindrome Number हो।",
    },
]

CUES_BY_ID = {cue["id"]: cue for cue in CUES}

MAIN_CALL_CODE = r"""int main()
{
    int x, m;

    printf("Enter a number to check for palindrome: ");
    scanf("%d", &x);

    m = reverse(x);"""

MAIN_IF_CODE = r"""    if (m == x)
    {
        printf("%d The number is palindrome\n", m);
    }
    else
    {
        printf("%d The number is not palindrome\n", m);
    }

    return 0;
}"""

REVERSE_CODE = r"""int reverse(int x)
{
    int rem, rev = 0, z;

    while (x > 0)
    {
        rem = x % 10;
        rev = rev * 10 + rem;
        x = x / 10;
    }

    return rev;
}"""


def srt_timestamp(seconds):
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3600000)
    minutes, millis = divmod(millis, 60000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_srt():
    blocks = []
    for index, cue in enumerate(CUES, start=1):
        blocks.append(
            f"{index}\n{srt_timestamp(cue['start'])} --> {srt_timestamp(cue['end'])}\n{cue['subtitle']}\n"
        )
    return "\n".join(blocks)


def make_text(text, size=20, color=SOFT_WHITE, font=FONT_SANS, weight="NORMAL", **kwargs):
    return Text(text, font=font, font_size=size, color=color, weight=weight, **kwargs)


def make_panel(width, height, center, fill_color=PANEL, fill_opacity=0.94, stroke_color=PANEL_EDGE, stroke_width=1.4, radius=0.14):
    center = np.array(center, dtype=float)
    if center.shape == (2,):
        center = np.append(center, 0.0)
    panel = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=radius,
        fill_color=fill_color,
        fill_opacity=fill_opacity,
        stroke_color=stroke_color,
        stroke_width=stroke_width,
    )
    panel.move_to(center)
    return panel


def make_pill(text, color, width=None, height=0.44, font_size=17, font=FONT_MONO, fill_opacity=0.10, text_color=None, pad=0.24, weight="BOLD"):
    label = Text(text, font=font, font_size=font_size, color=text_color or color, weight=weight)
    if width is None:
        width = label.width + 2 * pad
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.11,
        fill_color=color,
        fill_opacity=fill_opacity,
        stroke_color=color,
        stroke_width=1.2,
    )
    label.move_to(box)
    return VGroup(box, label)


def make_fixed_pill(text, color, width, height=0.44, font_size=17, font=FONT_MONO, fill_opacity=0.10, text_color=None, weight="BOLD"):
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.11,
        fill_color=color,
        fill_opacity=fill_opacity,
        stroke_color=color,
        stroke_width=1.2,
    )
    label = Text(text, font=font, font_size=font_size, color=text_color or color, weight=weight)
    label.move_to(box)
    group = VGroup(box, label)
    group.box = box
    group.label = label
    return group


def make_chapter_chip(label):
    text = make_text(label, size=15, color=CYAN_L, weight="BOLD")
    width = text.width + 0.46
    height = 0.38
    bg = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.10,
        fill_color=CYAN_C,
        fill_opacity=0.10,
        stroke_color=CYAN_C,
        stroke_width=1.1,
    )
    text.move_to(bg)
    group = VGroup(bg, text)
    group.move_to([6.72 - width / 2, 3.70, 0])
    return group


def make_subtitle_box(text):
    label = Text(text, font=FONT_NEPALI, font_size=26, color=SOFT_WHITE, line_spacing=1.05, weight="NORMAL")
    if label.width > 12.2:
        label.scale_to_fit_width(12.2)
    width = min(label.width + 0.72, 13.1)
    height = label.height + 0.20
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.14,
        fill_color="#040D19",
        fill_opacity=0.95,
        stroke_color="#23415F",
        stroke_width=1.0,
    )
    box.move_to([0, SUB_CENTER_Y, 0])
    label.move_to(box)
    return VGroup(box, label)


def make_check_icon(color=GREEN_C, light=GREEN_L, radius=0.32):
    circle = Circle(radius=radius, stroke_color=color, stroke_width=3.2, fill_color=color, fill_opacity=0.15)
    check = VMobject(color=light, stroke_width=5.0)
    check.set_points_as_corners([
        np.array([-0.15, 0.01, 0.0]),
        np.array([-0.04, -0.11, 0.0]),
        np.array([0.17, 0.13, 0.0]),
    ])
    group = VGroup(circle, check)
    group.check = check
    group.circle = circle
    return group


def make_cross_icon(color=RED_C, light=RED_L, radius=0.32):
    circle = Circle(radius=radius, stroke_color=color, stroke_width=3.2, fill_color=color, fill_opacity=0.15)
    line1 = Line([-0.13, 0.13, 0], [0.13, -0.13, 0], color=light, stroke_width=5.0)
    line2 = Line([-0.13, -0.13, 0], [0.13, 0.13, 0], color=light, stroke_width=5.0)
    return VGroup(circle, line1, line2)


def make_result_card(ok, center=(STAGE_CENTER, -1.28, 0.0), width=7.7, height=1.14):
    center = np.array(center, dtype=float)
    if center.shape == (2,):
        center = np.append(center, 0.0)
    color = GREEN_C if ok else RED_C
    light = GREEN_L if ok else RED_L
    bg = make_panel(width, height, center, fill_color="#0A1A2E", fill_opacity=0.95, stroke_color=color, stroke_width=1.5, radius=0.14)
    icon = make_check_icon() if ok else make_cross_icon()
    title = make_text("PALINDROME NUMBER!" if ok else "NOT A PALINDROME", size=28, color=light, weight="BOLD")
    sub = make_text("121 == 121 · condition is true" if ok else "123 ≠ 321 · condition is false", size=16, color="#B6C9DF", font=FONT_MONO)
    text_group = VGroup(title, sub).arrange(DOWN, buff=0.10, aligned_edge=LEFT)
    content = VGroup(icon, text_group).arrange(RIGHT, buff=0.32).move_to(center)
    group = VGroup(bg, content)
    group.bg = bg
    group.icon = icon
    group.title = title
    group.sub = sub
    return group


def token_color(ttype):
    name = str(ttype)
    mapping = [
        ("Token.Comment", "#6F86A3"),
        ("Token.Literal.String", YELLOW_L),
        ("Token.Literal.Number", ORANGE_L),
        ("Token.Keyword.Type", CYAN_L),
        ("Token.Keyword", PINK_C),
        ("Token.Name.Function", GREEN_L),
        ("Token.Name.Builtin", CYAN_L),
        ("Token.Name", SOFT_WHITE),
        ("Token.Operator", BLUE_L),
        ("Token.Punctuation", "#AFC3DA"),
        ("Token.Text", SOFT_WHITE),
    ]
    for prefix, color in mapping:
        if name == prefix or name.startswith(prefix + "."):
            return color
    return SOFT_WHITE


def tokenize_c(source):
    lines = [[]]
    for ttype, value in lex(source, CLexer()):
        parts = value.split("\n")
        for index, part in enumerate(parts):
            if index > 0:
                lines.append([])
            if part:
                lines[-1].append((part, token_color(ttype)))
    while lines and not lines[-1]:
        lines.pop()
    return lines


def chars_to_runs(chars):
    runs = []
    for ch, color in chars:
        if runs and runs[-1][1] == color:
            runs[-1] = (runs[-1][0] + ch, color)
        else:
            runs.append((ch, color))
    return runs


def wrap_code_runs(runs, max_cols=CODE_MAX_COLS):
    chars = []
    for text, color in runs:
        chars.extend((ch, color) for ch in text)
    if not chars:
        return [(None, 0)]
    indent = 0
    while indent < len(chars) and chars[indent][0] == " ":
        indent += 1
    content = chars[indent:]
    if not content:
        return [(None, 0)]
    rows = []
    first = True
    while content:
        row_indent = indent if first else min(indent + 2, max_cols - 12)
        width = max(8, max_cols - row_indent)
        if len(content) <= width:
            chunk = content
            content = []
        else:
            cut = width
            space_at = -1
            for idx in range(width, max(width // 2, 1) - 1, -1):
                if content[idx][0] == " ":
                    space_at = idx
                    break
            if space_at != -1:
                cut = space_at
            chunk = content[:cut]
            content = content[cut:]
            while content and content[0][0] == " ":
                content.pop(0)
        while chunk and chunk[-1][0] == " ":
            chunk.pop()
        if not chunk:
            break
        rows.append((chars_to_runs(chunk), row_indent))
        first = False
    return rows or [(None, 0)]


def runs_to_markup(runs):
    pieces = []
    for text, color in runs:
        safe = xml_escape(text).replace(" ", "\u00a0")
        pieces.append(f'<span foreground="{color}">{safe}</span>')
    return "".join(pieces)


def code_char_width(size=None):
    probe_size = CODE_FONT_SIZE if size is None else size
    probe = Text("MMMMMMMMMM", font=FONT_MONO, font_size=probe_size, weight="NORMAL")
    return probe.width / 10.0


class CodeView(VGroup):
    def __init__(self, source, title, start_line=1, x_center=CODE_X_CENTER, y_center=CODE_Y_CENTER, width=CODE_W, height=CODE_H, max_cols=CODE_MAX_COLS):
        super().__init__()
        self.panel = make_panel(width, height, [x_center, y_center, 0], fill_color=PANEL, fill_opacity=0.96, stroke_color=PANEL_EDGE, stroke_width=1.4, radius=0.14)
        left = x_center - width / 2
        right = x_center + width / 2
        top = y_center + height / 2
        header = make_text(title, size=15, color="#9FC3EA", weight="BOLD")
        header.move_to([left + 0.24, top - 0.29, 0], aligned_edge=LEFT)
        badge = RoundedRectangle(width=0.30, height=0.30, corner_radius=0.07, fill_color=YELLOW_C, fill_opacity=0.12, stroke_color=YELLOW_C, stroke_width=1.0)
        badge.move_to([right - 0.30, top - 0.29, 0])
        badge_text = make_text("C", size=13, color=YELLOW_L, font=FONT_MONO, weight="BOLD").move_to(badge)
        divider = Line([left + 0.20, top - 0.49, 0], [right - 0.20, top - 0.49, 0], color="#1D3550", stroke_width=1.2)
        self.add(self.panel, header, badge, badge_text, divider)
        self.panel_left = left
        self.panel_right = right
        self.panel_top = top
        self.panel_bottom = y_center - height / 2
        self.char_w = code_char_width()
        self.max_cols = max_cols
        self.code_left = left + 0.52
        self.number_x = left + 0.27
        self.top_row_y = top - 0.80
        self.rows = []
        self.line_nums = VGroup()
        self.logical_rows = []
        self.row_ys = []
        visual_index = 0
        logical_lines = tokenize_c(source)
        for li, runs in enumerate(logical_lines):
            wrapped = wrap_code_runs(runs, max_cols=max_cols)
            start_visual = visual_index
            for row_runs, row_indent in wrapped:
                y = self.top_row_y - visual_index * CODE_ROW_H
                self.row_ys.append(y)
                if row_runs is not None:
                    markup = runs_to_markup(row_runs)
                    row_mob = MarkupText(markup, font=FONT_MONO, font_size=CODE_FONT_SIZE, weight="NORMAL")
                    row_mob.move_to([self.code_left + row_indent * self.char_w, y, 0], aligned_edge=LEFT)
                    self.rows.append(row_mob)
                    self.add(row_mob)
                visual_index += 1
            end_visual = visual_index - 1
            self.logical_rows.append((start_visual, end_visual))
            line_y = self.row_ys[start_visual]
            num = make_text(str(start_line + li), size=13, color="#4F6784", font=FONT_MONO)
            num.move_to([self.number_x, line_y, 0])
            self.line_nums.add(num)
        self.add(self.line_nums)
        self.row_count = visual_index

    def highlight_rect(self, logical_line, color=YELLOW_L, fill_opacity=0.08):
        start_row, end_row = self.logical_rows[logical_line]
        top_y = self.row_ys[start_row] + CODE_ROW_H * 0.50
        bottom_y = self.row_ys[end_row] - CODE_ROW_H * 0.50
        height = top_y - bottom_y + 0.02
        center_y = (top_y + bottom_y) / 2.0
        return RoundedRectangle(
            width=self.panel.width - 0.16,
            height=height,
            corner_radius=0.07,
            fill_color=color,
            fill_opacity=fill_opacity,
            stroke_color=color,
            stroke_width=1.6,
        ).move_to([(self.panel_left + self.panel_right) / 2, center_y, 0])


class DigitTiles(VGroup):
    def __init__(self, value, center, tile_w=TILE_W, tile_h=TILE_H, gap=TILE_GAP, digit_size=42, digit_colors=None, fill_color="#0D2138", stroke_color="#2C537A", active_last=False):
        super().__init__()
        self.value = str(value)
        self.center = np.array(center, dtype=float)
        n = len(self.value)
        total_w = n * tile_w + (n - 1) * gap
        start_x = center[0] - total_w / 2 + tile_w / 2
        self.tiles = []
        for idx, ch in enumerate(self.value):
            x = start_x + idx * (tile_w + gap)
            fill = fill_color
            stroke = stroke_color
            if active_last and idx == n - 1:
                fill = "#453510"
                stroke = YELLOW_C
            tile = RoundedRectangle(
                width=tile_w,
                height=tile_h,
                corner_radius=0.12,
                fill_color=fill,
                fill_opacity=1.0,
                stroke_color=stroke,
                stroke_width=2.0 if active_last and idx == n - 1 else 1.5,
            ).move_to([x, center[1], 0])
            if digit_colors:
                digit_color = digit_colors[idx % len(digit_colors)]
            else:
                digit_color = SOFT_WHITE
            d = make_text(ch, size=digit_size, color=digit_color, font=FONT_MONO, weight="BOLD").move_to(tile)
            self.tiles.append(tile)
            self.add(tile, d)
        self.tile_w = tile_w
        self.tile_h = tile_h


class ValueCard(VGroup):
    def __init__(self, label, value, color, center, width=3.2, height=0.88, value_size=30, label_size=15, value_color=None, fill_opacity=0.07, radius=0.12, placeholder=False):
        bg = make_panel(width, height, center, fill_color=color, fill_opacity=fill_opacity, stroke_color=color, stroke_width=1.3, radius=radius)
        lab = Text(label, font=FONT_MONO, font_size=label_size, color=color, weight="BOLD").move_to([center[0], center[1] + height * 0.25, 0])
        val_color = value_color or (MUTED if placeholder else color)
        val = Text(str(value), font=FONT_MONO, font_size=value_size, color=val_color, weight="BOLD").move_to([center[0], center[1] - height * 0.14, 0])
        super().__init__(bg, lab, val)
        self.bg = bg
        self.label_mob = lab
        self.value_mob = val
        self.value_color = val_color
        self.value_size = value_size
        self.color = color

    def value_target(self, value, color=None, size=None):
        target = Text(str(value), font=FONT_MONO, font_size=size or self.value_size, color=color or self.value_color, weight="BOLD")
        target.move_to(self.value_mob.get_center())
        return target

    def set_value_anim(self, value, color=None, size=None):
        return Transform(self.value_mob, self.value_target(value, color=color, size=size))


class EquationCard(VGroup):
    def __init__(self, badge, equation, color, light_color, center, width=4.85, height=0.64, font_size=19):
        bg = make_panel(width, height, center, fill_color=color, fill_opacity=0.035, stroke_color=color, stroke_width=1.1, radius=0.10)
        badge_box = RoundedRectangle(width=0.44, height=0.36, corner_radius=0.08, fill_color=color, fill_opacity=0.14, stroke_color=color, stroke_width=1.1)
        badge_box.move_to([center[0] - width / 2 + 0.35, center[1], 0])
        badge_text = Text(badge, font=FONT_MONO, font_size=15, color=light_color, weight="BOLD").move_to(badge_box)
        text_x = center[0] - width / 2 + 0.72
        text = Text(equation, font=FONT_MONO, font_size=font_size, color=MUTED, weight="NORMAL")
        text.move_to([text_x, center[1], 0], aligned_edge=LEFT)
        super().__init__(bg, badge_box, badge_text, text)
        self.color = color
        self.light_color = light_color
        self.font_size = font_size
        self.center = np.array(center, dtype=float)
        self.text_x = text_x
        self.bg = bg
        self.text = text

    def set_equation_anim(self, equation):
        target = Text(equation, font=FONT_MONO, font_size=self.font_size, color=self.light_color, weight="NORMAL")
        target.move_to([self.text_x, self.center[1], 0], aligned_edge=LEFT)
        return Transform(self.text, target)


class CompareExpr(VGroup):
    def __init__(self, left, right, center=(STAGE_CENTER, -0.25, 0.0), font_size=42, op_color=YELLOW_L):
        left_mob = Text(left, font=FONT_MONO, font_size=font_size, color=BLUE_L, weight="BOLD")
        op_mob = Text("==", font=FONT_MONO, font_size=font_size, color=op_color, weight="BOLD")
        right_mob = Text(right, font=FONT_MONO, font_size=font_size, color=GREEN_L, weight="BOLD")
        super().__init__(left_mob, op_mob, right_mob)
        self.font_size = font_size
        self.op_color = op_color
        self.left = left_mob
        self.op = op_mob
        self.right = right_mob
        self.arrange(RIGHT, buff=0.24).move_to(center)

    def update_anims(self, left, right, op_color=YELLOW_L):
        new_left = Text(left, font=FONT_MONO, font_size=self.font_size, color=BLUE_L, weight="BOLD").move_to(self.left.get_center())
        new_right = Text(right, font=FONT_MONO, font_size=self.font_size, color=GREEN_L, weight="BOLD").move_to(self.right.get_center())
        return [Transform(self.left, new_left), self.op.animate.set_color(op_color), Transform(self.right, new_right)]


class CompareCard(VGroup):
    def __init__(self, title, subtitle, value, color, light, center, width=3.6, height=2.15, value_color=None):
        value_size = 62
        value_c = value_color or light
        bg = make_panel(width, height, center, fill_color=color, fill_opacity=0.06, stroke_color=color, stroke_width=1.5, radius=0.16)
        label = Text(title, font=FONT_SANS, font_size=17, color=light, weight="BOLD").move_to([center[0], center[1] + height * 0.34, 0])
        sub = Text(subtitle, font=FONT_MONO, font_size=14, color="#9DB9D8", weight="NORMAL").move_to([center[0], center[1] + height * 0.20, 0])
        val = Text(str(value), font=FONT_MONO, font_size=value_size, color=value_c, weight="BOLD").move_to([center[0], center[1] - height * 0.16, 0])
        super().__init__(bg, label, sub, val)
        self.color = color
        self.light = light
        self.value_color = value_c
        self.value_size = value_size
        self.bg = bg
        self.label_mob = label
        self.sub_mob = sub
        self.value_mob = val

    def set_value_anim(self, value):
        target = Text(str(value), font=FONT_MONO, font_size=self.value_size, color=self.value_color, weight="BOLD")
        target.move_to(self.value_mob.get_center())
        return Transform(self.value_mob, target)


class FlowNode(VGroup):
    def __init__(self, text, color, center, width=3.4, height=0.62, font=FONT_MONO, font_size=22, filled=False, text_color=None):
        bg = make_panel(width, height, center, fill_color=color, fill_opacity=0.90 if filled else 0.08, stroke_color=color, stroke_width=1.5, radius=0.14)
        label = Text(text, font=font, font_size=font_size, color=text_color or (("#052117") if filled else color), weight="BOLD").move_to(center)
        super().__init__(bg, label)
        self.bg = bg
        self.label_mob = label


class PalindromeNumberLesson(Scene):
    def construct(self):
        self.subtitle_mob = None
        self.init_hud()
        self.add(*self.atmosphere)
        self.scene_1_mystery()
        self.scene_2_main()
        self.scene_3_reverse()
        self.scene_4_iterations()
        self.scene_5_compare()
        self.scene_6_recap()
        self.scene_7_credits()
        self.wait_until(TOTAL_DURATION, "end")
        print(f"[timeline] final scene time: {self.time:.3f}s")

    def init_hud(self):
        self.atmosphere = VGroup(
            Circle(radius=3.8, stroke_width=0, fill_color="#0E2944", fill_opacity=0.34).move_to([0.6, 0.5, 0]),
            Circle(radius=2.4, stroke_width=0, fill_color="#123552", fill_opacity=0.22).move_to([-4.7, 2.7, 0]),
            Circle(radius=2.1, stroke_width=0, fill_color="#0D2C4B", fill_opacity=0.25).move_to([5.0, -2.5, 0]),
        )
        self.atmosphere.set_z_index(-10)
        brand = make_text("C FUNCTIONS  ·  PALINDROME", size=16, color="#9DB9D8", weight="BOLD")
        brand.move_to([-6.72, 3.70, 0], aligned_edge=LEFT)
        self.progress_bg = Line([-6.72, 3.38, 0], [6.72, 3.38, 0], color="#18314B", stroke_width=3.2)
        self.progress_fill = Line([-6.72, 3.38, 0], [-6.72 + 13.44 * (6.0 / LESSON_DURATION), 3.38, 0], color=CYAN_C, stroke_width=3.2)
        self.chapter_chip = make_chapter_chip("01 · THE MYSTERY")
        self.brand_mob = brand
        self.hud_group = VGroup(brand, self.progress_bg, self.progress_fill, self.chapter_chip)
        self.add(self.hud_group)

    def update_chapter(self, label, end_time, extra=(), run_time=0.35):
        chip = make_chapter_chip(label)
        fill = Line([-6.72, 3.38, 0], [-6.72 + 13.44 * (end_time / LESSON_DURATION), 3.38, 0], color=CYAN_C, stroke_width=3.2)
        self.play(
            Transform(self.chapter_chip, chip),
            Transform(self.progress_fill, fill),
            *extra,
            run_time=run_time,
        )

    def wait_until(self, target, label="", tolerance=0.002):
        remaining = target - self.time
        if remaining > tolerance:
            self.wait(remaining)
        elif remaining < -tolerance:
            print(f"[timeline] WARNING: late for {label or 'checkpoint'} by {-remaining:.3f}s (target {target:.2f}, now {self.time:.2f})")
        return self.time

    def cue_in(self, cue_id):
        cue = CUES_BY_ID[cue_id]
        self.wait_until(cue["start"], f"cue_in {cue_id}")
        mob = make_subtitle_box(cue["subtitle"])
        self.add(mob)
        self.subtitle_mob = mob
        self.play(FadeIn(mob, shift=UP * 0.07), run_time=0.22)

    def cue_out(self, cue_id):
        cue = CUES_BY_ID[cue_id]
        self.wait_until(cue["end"] - 0.18, f"cue_out {cue_id}")
        if self.subtitle_mob is not None:
            mob = self.subtitle_mob
            self.subtitle_mob = None
            self.play(FadeOut(mob, shift=DOWN * 0.05), run_time=0.18)
            self.remove(mob)

    def go_highlight(self, line_idx, color=CYAN_L, extra=(), run_time=0.30):
        target = self.code_view.highlight_rect(line_idx, color=color)
        if self.active_rect is None:
            self.scene_group.add(target)
            self.active_rect = target
            self.play(FadeIn(target, scale=0.97), *extra, run_time=run_time)
        else:
            self.play(Transform(self.active_rect, target), *extra, run_time=run_time)

    def scene_1_mystery(self):
        self.active_rect = None
        tile_colors = [CYAN_L, YELLOW_L, CYAN_L]
        tiles = DigitTiles("121", center=[0, 0.90, 0], tile_w=1.55, tile_h=1.95, gap=0.25, digit_size=112, digit_colors=tile_colors, fill_color="#0C2138", stroke_color="#2B5A86")
        scene_group = VGroup(tiles)
        self.add(scene_group)
        self.play(FadeIn(scene_group, shift=UP * 0.20), run_time=0.80)
        self.cue_in("C01")

        self.wait_until(1.05, "s1 flip 1")
        center = np.array([0.0, 0.90, 0.0])
        self.play(Rotate(tiles, angle=PI / 2, axis=UP, about_point=center), run_time=0.55)

        new_tiles = DigitTiles("121", center=[0, 0.90, 0], tile_w=1.55, tile_h=1.95, gap=0.25, digit_size=112, digit_colors=tile_colors, fill_color="#0C2138", stroke_color="#2B5A86")
        new_tiles.rotate(-PI / 2, axis=UP, about_point=center)
        scene_group.remove(tiles)
        scene_group.add(new_tiles)
        self.play(Rotate(new_tiles, angle=PI / 2, axis=UP, about_point=center), run_time=0.55)

        result_line = VGroup(
            Text("reverse(", font=FONT_MONO, font_size=30, color=CYAN_L, weight="BOLD"),
            Text("121", font=FONT_MONO, font_size=30, color=BLUE_L, weight="BOLD"),
            Text(")", font=FONT_MONO, font_size=30, color=CYAN_L, weight="BOLD"),
            Text("=", font=FONT_MONO, font_size=30, color=YELLOW_L, weight="BOLD"),
            Text("121", font=FONT_MONO, font_size=30, color=GREEN_L, weight="BOLD"),
        ).arrange(RIGHT, buff=0.08).move_to([0, -0.58, 0])
        scene_group.add(result_line)
        self.wait_until(2.15, "s1 result")
        self.play(FadeIn(result_line, shift=UP * 0.12), run_time=0.40)

        title = Text("PALINDROME NUMBER", font=FONT_HEAD, font_size=44, color=SOFT_WHITE, weight="BOLD", t2c={"PALINDROME": CYAN_L, "NUMBER": "#F8FAFC"})
        title.move_to([0, -1.42, 0])
        underline = Line([-3.05, -1.72, 0], [3.05, -1.72, 0], color=YELLOW_C, stroke_width=3.0)
        scene_group.add(title, underline)
        self.wait_until(2.55, "s1 title")
        self.play(FadeIn(title, shift=UP * 0.15), GrowFromCenter(underline), run_time=0.60)

        sub = make_text("Reverse a number using a C function.", size=26, color="#B8CDE6")
        sub.move_to([0, -2.13, 0])
        scene_group.add(sub)
        self.wait_until(3.15, "s1 sub")
        self.play(FadeIn(sub, shift=UP * 0.10), run_time=0.40)

        self.wait_until(3.68, "s1 pulse1")
        self.play(Indicate(new_tiles, scale_factor=1.04, color=CYAN_L), run_time=0.62)
        self.wait_until(4.44, "s1 pulse2")
        self.play(Indicate(result_line, scale_factor=1.04, color=YELLOW_L), run_time=0.40)
        self.wait_until(4.94, "s1 pulse3")
        self.play(Indicate(title, scale_factor=1.02, color=CYAN_L), run_time=0.38)
        self.wait_until(5.34, "s1 pulse4")
        self.play(Indicate(sub, scale_factor=1.015, color="#D7E6F7"), run_time=0.18)
        self.wait_until(5.52, "s1 cue out target")

        self.cue_out("C01")
        self.wait_until(5.70, "s1 out")
        self.play(FadeOut(scene_group, shift=LEFT * 0.30), run_time=0.30)
        self.remove(scene_group)

    def scene_2_main(self):
        self.active_rect = None
        code_view = CodeView(MAIN_CALL_CODE, "main() · CALL SITE")
        stage_title = make_text("main() · INPUT & MEMORY", size=18, color="#9FC3EA", weight="BOLD")
        stage_title.move_to([-1.95, 2.80, 0], aligned_edge=LEFT)

        terminal = make_panel(7.7, 1.20, [1.10, 1.95, 0], fill_color=PANEL_DARK, fill_opacity=0.96, stroke_color=PANEL_EDGE, stroke_width=1.3, radius=0.12)
        dot1 = Circle(radius=0.055, stroke_width=0, fill_color=RED_C, fill_opacity=0.85).move_to([-2.30, 2.34, 0])
        dot2 = Circle(radius=0.055, stroke_width=0, fill_color=YELLOW_C, fill_opacity=0.85).move_to([-2.11, 2.34, 0])
        dot3 = Circle(radius=0.055, stroke_width=0, fill_color=GREEN_C, fill_opacity=0.85).move_to([-1.92, 2.34, 0])
        term_label = make_text("TERMINAL", size=14, color=MUTED, font=FONT_SANS, weight="BOLD").move_to([-2.62, 2.56, 0], aligned_edge=LEFT)
        prompt = Text("Enter a number to check for palindrome:", font=FONT_MONO, font_size=16, color=CYAN_L, weight="NORMAL")
        prompt.move_to([-2.40, 2.02, 0], aligned_edge=LEFT)
        chevron = Text(">", font=FONT_MONO, font_size=26, color=CYAN_C, weight="BOLD").move_to([-2.43, 1.62, 0])
        input_mob = Text("121", font=FONT_MONO, font_size=28, color=SOFT_WHITE, weight="BOLD").move_to([-2.12, 1.62, 0], aligned_edge=LEFT)
        cursor = Rectangle(width=0.035, height=0.34, stroke_width=0, fill_color=CYAN_C, fill_opacity=1.0)
        cursor.next_to(input_mob, RIGHT, buff=0.07).align_to(input_mob, DOWN)

        mem_panel = make_panel(7.7, 1.95, [1.10, 0.05, 0], fill_color=PANEL, fill_opacity=0.95, stroke_color=PANEL_EDGE, radius=0.12)
        mem_title = make_text("VARIABLES · main()", size=15, color="#9FC3EA", weight="BOLD").move_to([-2.45, 0.80, 0], aligned_edge=LEFT)
        hdr_var = make_text("VARIABLE", size=13, color=MUTED, weight="BOLD").move_to([-2.45, 0.56, 0], aligned_edge=LEFT)
        hdr_val = make_text("VALUE", size=13, color=MUTED, weight="BOLD").move_to([2.40, 0.56, 0])
        mem_div = Line([-2.45, 0.42, 0], [4.65, 0.42, 0], color="#1D3550", stroke_width=1.2)
        x_name = Text("x", font=FONT_MONO, font_size=24, color=BLUE_L, weight="BOLD").move_to([-2.34, 0.15, 0], aligned_edge=LEFT)
        x_val = Text("—", font=FONT_MONO, font_size=26, color=MUTED, weight="BOLD").move_to([2.40, 0.15, 0])
        row_div = Line([-2.45, -0.10, 0], [4.65, -0.10, 0], color="#162C45", stroke_width=1.0)
        m_name = Text("m", font=FONT_MONO, font_size=24, color=GREEN_L, weight="BOLD").move_to([-2.34, -0.34, 0], aligned_edge=LEFT)
        m_val = Text("Not assigned yet", font=FONT_MONO, font_size=20, color=MUTED, weight="BOLD").move_to([2.40, -0.34, 0])
        mem_note = make_text("m waits for reverse(x) to return.", size=15, color=MUTED).move_to([1.10, -0.76, 0])

        target_panel = make_panel(7.7, 1.15, [1.10, -1.55, 0], fill_color=PANEL, fill_opacity=0.95, stroke_color=PANEL_EDGE, radius=0.12)
        target_title = Text("int reverse(int x)", font=FONT_MONO, font_size=23, color=CYAN_L, weight="BOLD").move_to([-2.35, -1.40, 0], aligned_edge=LEFT)
        target_status = Text("waiting for argument", font=FONT_MONO, font_size=16, color=MUTED, weight="NORMAL").move_to([-2.35, -1.82, 0], aligned_edge=LEFT)
        pass_note = make_text("pass by value → reverse receives a copy of x", size=17, color=CYAN_L, weight="BOLD").move_to([1.10, -2.45, 0])

        scene_group = VGroup(code_view, stage_title, terminal, dot1, dot2, dot3, term_label, prompt, chevron, mem_panel, mem_title, hdr_var, hdr_val, mem_div, x_name, x_val, row_div, m_name, m_val, mem_note, target_panel, target_title, target_status)
        self.scene_group = scene_group
        self.update_chapter("02 · MAIN FUNCTION", 15.0, extra=[FadeIn(scene_group, shift=LEFT * 0.18)], run_time=0.35)
        self.code_view = code_view

        self.cue_in("C02")
        self.wait_until(6.70, "s2 decl")
        self.go_highlight(2, color=BLUE_L, run_time=0.35)

        self.wait_until(7.15, "s2 printf")
        prompt_group = VGroup(prompt)
        scene_group.add(prompt_group)
        self.go_highlight(4, color=CYAN_L, extra=[FadeIn(prompt_group, shift=RIGHT * 0.10)], run_time=0.40)

        self.wait_until(7.75, "s2 scanf")
        scene_group.add(chevron, input_mob, cursor)
        self.go_highlight(5, color=CYAN_L, extra=[FadeIn(chevron, shift=RIGHT * 0.08), Write(input_mob), FadeIn(cursor)], run_time=0.60)

        self.wait_until(8.55, "s2 x update")
        new_x_val = Text("121", font=FONT_MONO, font_size=26, color=BLUE_L, weight="BOLD").move_to(x_val.get_center())
        self.play(Transform(x_val, new_x_val), FadeOut(cursor), run_time=0.28)

        self.wait_until(8.95, "s2 pulse x")
        self.play(Indicate(x_val, scale_factor=1.12, color=BLUE_L), run_time=0.45)
        self.cue_out("C02")

        self.wait_until(9.80, "s2 call highlight")
        self.go_highlight(7, color=YELLOW_L, run_time=0.20)

        self.cue_in("C03")
        self.wait_until(10.20, "s2 chip in")
        start_point = np.array([2.78, 0.10, 0.0])
        end_point = np.array([1.10, -1.33, 0.0])
        call_arrow = CurvedArrow(start_point, end_point, angle=-TAU / 5, color=CYAN_C, stroke_width=3.0, tip_length=0.17)
        call_chip = VGroup(
            RoundedRectangle(width=0.72, height=0.46, corner_radius=0.10, fill_color=BLUE_C, fill_opacity=0.95, stroke_color=BLUE_L, stroke_width=1.2),
            Text("121", font=FONT_MONO, font_size=23, color="#061426", weight="BOLD"),
        )
        call_chip[1].move_to(call_chip[0])
        call_chip.move_to(start_point)
        scene_group.add(call_arrow, call_chip)
        self.play(FadeIn(call_chip, scale=0.85), Indicate(x_val, scale_factor=1.08, color=CYAN_L), run_time=0.28)
        self.wait_until(10.65, "s2 chip move")
        self.play(Create(call_arrow), MoveAlongPath(call_chip, call_arrow), run_time=0.90, rate_func=smooth)

        self.wait_until(11.62, "s2 arrive")
        new_status = Text("argument received: x = 121", font=FONT_MONO, font_size=16, color=GREEN_L, weight="BOLD").move_to(target_status.get_center())
        self.play(
            FadeOut(call_chip, scale=0.80),
            Transform(target_status, new_status),
            target_panel.animate.set_stroke(color=CYAN_C, width=2.0).set_fill(opacity=0.10),
            run_time=0.38,
        )
        scene_group.add(pass_note)
        self.wait_until(12.10, "s2 pass note")
        self.play(FadeIn(pass_note, shift=UP * 0.08), run_time=0.35)

        self.wait_until(12.75, "s2 hold")
        self.play(Indicate(target_panel, scale_factor=1.02, color=CYAN_L), run_time=0.65)
        self.wait_until(13.60, "s2 hold2")
        self.play(Indicate(x_val, scale_factor=1.10, color=BLUE_L), run_time=0.50)
        self.cue_out("C03")
        self.wait_until(14.70, "s2 out")
        self.play(FadeOut(scene_group, shift=LEFT * 0.28), run_time=0.30)
        self.remove(scene_group)

    def scene_3_reverse(self):
        self.active_rect = None
        code_view = CodeView(REVERSE_CODE, "reverse() · FUNCTION BODY")
        stage_title = make_text("reverse() · CALL FRAME", size=18, color="#9FC3EA", weight="BOLD")
        stage_title.move_to([-1.95, 2.80, 0], aligned_edge=LEFT)

        left_card = make_panel(3.7, 1.85, [-0.30, 1.655, 0], fill_color=PANEL, fill_opacity=0.95, stroke_color=BLUE_C, stroke_width=1.4, radius=0.14)
        left_title = Text("main()", font=FONT_MONO, font_size=23, color=BLUE_L, weight="BOLD").move_to([-1.83, 2.30, 0], aligned_edge=LEFT)
        left_badge = make_text("ORIGINAL", size=12, color=BLUE_L, weight="BOLD").move_to([1.25, 2.31, 0], aligned_edge=RIGHT)
        left_x_label = Text("x", font=FONT_MONO, font_size=21, color=BLUE_L, weight="BOLD").move_to([-1.83, 1.92, 0], aligned_edge=LEFT)
        left_x_val = Text("121", font=FONT_MONO, font_size=30, color=BLUE_L, weight="BOLD").move_to([0.73, 1.92, 0])
        left_m_label = Text("m", font=FONT_MONO, font_size=21, color=GREEN_L, weight="BOLD").move_to([-1.83, 1.47, 0], aligned_edge=LEFT)
        left_m_val = Text("—", font=FONT_MONO, font_size=28, color=MUTED, weight="BOLD").move_to([0.73, 1.47, 0])
        left_note = make_text("original · stays 121", size=14, color="#9DB9D8").move_to([-0.30, 0.98, 0])

        right_card = make_panel(3.7, 1.85, [4.90, 1.655, 0], fill_color=PANEL, fill_opacity=0.95, stroke_color=CYAN_C, stroke_width=1.4, radius=0.14)
        right_title = Text("reverse()", font=FONT_MONO, font_size=23, color=CYAN_L, weight="BOLD").move_to([3.37, 2.30, 0], aligned_edge=LEFT)
        right_badge = make_text("COPY", size=12, color=CYAN_L, weight="BOLD").move_to([6.45, 2.31, 0], aligned_edge=RIGHT)
        right_x_label = Text("x", font=FONT_MONO, font_size=21, color=BLUE_L, weight="BOLD").move_to([3.37, 1.92, 0], aligned_edge=LEFT)
        right_x_val = Text("—", font=FONT_MONO, font_size=30, color=MUTED, weight="BOLD").move_to([5.90, 1.92, 0])
        right_rem_label = Text("rem", font=FONT_MONO, font_size=21, color=YELLOW_L, weight="BOLD").move_to([3.37, 1.49, 0], aligned_edge=LEFT)
        right_rem_val = Text("—", font=FONT_MONO, font_size=28, color=MUTED, weight="BOLD").move_to([5.90, 1.49, 0])
        right_rev_label = Text("rev", font=FONT_MONO, font_size=21, color=GREEN_L, weight="BOLD").move_to([3.37, 1.06, 0], aligned_edge=LEFT)
        right_rev_val = Text("0", font=FONT_MONO, font_size=28, color=GREEN_L, weight="BOLD").move_to([5.90, 1.06, 0])

        lower_panel = make_panel(8.9, 2.55, [STAGE_CENTER, -1.0, 0], fill_color=PANEL, fill_opacity=0.92, stroke_color=PANEL_EDGE, radius=0.14)
        lower_title = make_text("LOCAL STATE · reverse()", size=15, color="#9FC3EA", weight="BOLD").move_to([-1.85, 0.12, 0], aligned_edge=LEFT)

        tile_x = ValueCard("x", "121", BLUE_C, [-0.05, -0.72, 0], width=2.1, height=0.98, value_size=32, label_size=16, value_color=BLUE_L)
        tile_rem = ValueCard("rem", "—", YELLOW_C, [2.30, -0.72, 0], width=2.1, height=0.98, value_size=32, label_size=16, value_color=MUTED, placeholder=True)
        tile_rev = ValueCard("rev", "0", GREEN_C, [4.65, -0.72, 0], width=2.1, height=0.98, value_size=32, label_size=16, value_color=GREEN_L)

        cond_box = make_panel(7.9, 0.58, [STAGE_CENTER, -1.88, 0], fill_color="#0A1A2E", fill_opacity=0.96, stroke_color=CYAN_C, stroke_width=1.4, radius=0.13)
        cond_while = Text("while (x > 0)", font=FONT_MONO, font_size=21, color=CYAN_L, weight="BOLD")
        cond_arrow1 = Text("→", font=FONT_MONO, font_size=22, color=MUTED, weight="BOLD")
        cond_eval = Text("121 > 0", font=FONT_MONO, font_size=21, color=SOFT_WHITE, weight="BOLD")
        cond_arrow2 = Text("→", font=FONT_MONO, font_size=22, color=MUTED, weight="BOLD")
        cond_true = Text("true", font=FONT_MONO, font_size=21, color=GREEN_L, weight="BOLD")
        cond_line = VGroup(cond_while, cond_arrow1, cond_eval, cond_arrow2, cond_true).arrange(RIGHT, buff=0.22).move_to([STAGE_CENTER, -1.88, 0])

        base = VGroup(
            code_view, stage_title,
            left_card, left_title, left_badge, left_x_label, left_x_val, left_m_label, left_m_val, left_note,
            right_card, right_title, right_badge, right_x_label, right_x_val, right_rem_label, right_rem_val, right_rev_label, right_rev_val,
            lower_panel, lower_title,
        )
        local_tiles = VGroup(tile_x, tile_rem, tile_rev)
        condition_group = VGroup(cond_box, cond_line)
        self.scene_group = base
        self.update_chapter("03 · REVERSE FUNCTION", 23.0, extra=[FadeIn(base, shift=RIGHT * 0.18)], run_time=0.35)
        self.code_view = code_view
        self.active_rect = None

        self.cue_in("C04")
        self.wait_until(15.72, "s3 copy setup")
        copy_arrow = CurvedArrow([1.60, 1.92, 0], [3.00, 1.94, 0], angle=-PI / 2, color=CYAN_C, stroke_width=3.0, tip_length=0.18)
        copy_chip = VGroup(
            RoundedRectangle(width=0.66, height=0.42, corner_radius=0.09, fill_color=BLUE_C, fill_opacity=0.95, stroke_color=BLUE_L, stroke_width=1.2),
            Text("121", font=FONT_MONO, font_size=21, color="#061426", weight="BOLD"),
        )
        copy_chip[1].move_to(copy_chip[0])
        copy_chip.move_to(copy_arrow.get_start())
        copy_label = make_text("copy", size=15, color=CYAN_L, weight="BOLD").move_to([STAGE_CENTER, 1.20, 0])
        self.scene_group.add(copy_arrow, copy_chip, copy_label)
        self.go_highlight(2, color=YELLOW_L, extra=[Create(copy_arrow), FadeIn(copy_chip, scale=0.85), FadeIn(copy_label)], run_time=0.36)

        self.wait_until(16.08, "s3 copy move")
        self.play(MoveAlongPath(copy_chip, copy_arrow), run_time=0.85, rate_func=smooth)

        self.wait_until(16.96, "s3 copy arrive")
        new_right_x = Text("121", font=FONT_MONO, font_size=30, color=BLUE_L, weight="BOLD").move_to(right_x_val.get_center())
        self.play(
            FadeOut(copy_chip, scale=0.80),
            FadeOut(copy_arrow, scale=0.96),
            FadeOut(copy_label),
            Transform(right_x_val, new_right_x),
            right_card.animate.set_stroke(color=CYAN_C, width=1.8).set_fill(opacity=0.09),
            run_time=0.36,
        )

        self.scene_group.add(local_tiles)
        self.wait_until(17.36, "s3 local tiles")
        self.play(FadeIn(local_tiles, shift=UP * 0.10), run_time=0.36)

        self.wait_until(17.80, "s3 pulse original")
        self.play(Indicate(left_x_val, scale_factor=1.14, color=CYAN_L), run_time=0.44)
        self.wait_until(18.38, "s3 pulse rev")
        self.play(Indicate(tile_rev, scale_factor=1.05, color=GREEN_L), run_time=0.40)
        self.cue_out("C04")

        self.wait_until(19.46, "s3 while")
        self.scene_group.add(condition_group)
        self.go_highlight(4, color=CYAN_L, extra=[FadeIn(condition_group, shift=UP * 0.10)], run_time=0.42)

        self.wait_until(19.92, "s3 pulse cond")
        self.play(Indicate(cond_line, scale_factor=1.04, color=GREEN_L), run_time=0.52)
        self.wait_until(20.50, "s3 pulse tiles")
        self.play(Indicate(tile_x, scale_factor=1.05, color=BLUE_L), run_time=0.40)
        self.wait_until(20.98, "s3 pulse loop")
        self.play(Indicate(cond_box, scale_factor=1.02, color=CYAN_L), run_time=0.52)
        self.wait_until(21.58, "s3 pulse rem")
        self.play(Indicate(tile_rem, scale_factor=1.05, color=YELLOW_L), run_time=0.40)
        self.wait_until(22.08, "s3 pulse rev2")
        self.play(Indicate(tile_rev, scale_factor=1.05, color=GREEN_L), run_time=0.38)
        self.cue_out("C05")

        self.wait_until(22.70, "s3 out")
        self.play(FadeOut(self.scene_group, shift=RIGHT * 0.26), run_time=0.30)
        self.remove(self.scene_group)

    def eq_active_anims(self, active_card):
        anims = []
        for card in (self.eq_rem, self.eq_rev, self.eq_x):
            if card is active_card:
                anims.append(card.bg.animate.set_stroke(color=card.color, width=2.2).set_fill(color=card.color, opacity=0.13))
            else:
                anims.append(card.bg.animate.set_stroke(color=card.color, width=1.1).set_fill(color=card.color, opacity=0.035))
        return anims

    def condition_anims(self, x_value, truth):
        color = GREEN_C if truth else RED_C
        light = GREEN_L if truth else RED_L
        target_text = Text(f"{x_value} > 0 → {'true' if truth else 'false'}", font=FONT_MONO, font_size=18, color=light, weight="BOLD")
        target_text.move_to(self.cond_text.get_center())
        return [
            Transform(self.cond_text, target_text),
            self.cond_pill.box.animate.set_stroke(color=color, width=1.3).set_fill(color=color, opacity=0.12),
        ]

    def start_rem_visuals(self, digit, run_time=0.38):
        last_tile = self.tiles_group.tiles[-1]
        ring = RoundedRectangle(
            width=TILE_W + 0.14,
            height=TILE_H + 0.14,
            corner_radius=0.16,
            fill_color=YELLOW_C,
            fill_opacity=0.08,
            stroke_color=YELLOW_C,
            stroke_width=2.6,
        ).move_to(last_tile.get_center())
        start = np.array([self.tiles_group.get_right()[0] + 0.08, TILE_CENTER[1], 0.0])
        end = np.array([self.rem_card.get_left()[0] - 0.06, TILE_CENTER[1], 0.0])
        arrow = CurvedArrow(start, end, angle=-TAU / 8, color=YELLOW_C, stroke_width=3.0, tip_length=0.16)
        mid_x = (start[0] + end[0]) / 2.0
        label = Text("x % 10", font=FONT_MONO, font_size=17, color=YELLOW_L, weight="BOLD").move_to([mid_x, TILE_CENTER[1] + 0.44, 0])
        arrow_group = VGroup(arrow, label)
        chip_bg = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.12, fill_color=YELLOW_C, fill_opacity=1.0, stroke_color=YELLOW_L, stroke_width=1.2)
        chip_text = Text(str(digit), font=FONT_MONO, font_size=29, color="#1B1400", weight="BOLD").move_to(chip_bg)
        chip = VGroup(chip_bg, chip_text).move_to(start)
        self.scene_group.add(ring, arrow_group, chip)
        self.ring = ring
        self.extract_arrow = arrow_group
        self.extract_curve = arrow
        self.digit_chip = chip
        target_rect = self.code_view.highlight_rect(6, color=YELLOW_L)
        if self.active_rect is None:
            self.scene_group.add(target_rect)
            self.active_rect = target_rect
            rect_anim = FadeIn(target_rect, scale=0.97)
        else:
            rect_anim = Transform(self.active_rect, target_rect)
        self.play(
            rect_anim,
            Create(arrow),
            FadeIn(label, shift=DOWN * 0.05),
            FadeIn(ring, scale=1.05),
            FadeIn(chip, scale=0.85),
            last_tile.animate.set_fill("#453510", opacity=1.0).set_stroke(YELLOW_C, width=2.2),
            run_time=run_time,
        )

    def run_iteration(self, x_before, digit, rev_before, x_after, eqs, times):
        t_rem_hl, t_move, t_rem_set, t_rev_hl, t_rev_set, t_x_hl, t_x_set = times
        self.wait_until(t_rem_hl, "iter rem hl")
        self.start_rem_visuals(digit, run_time=0.38)

        self.wait_until(t_move, "iter chip move")
        self.play(MoveAlongPath(self.digit_chip, self.extract_curve), run_time=0.50, rate_func=smooth)

        self.wait_until(t_rem_set, "iter rem set")
        self.play(
            FadeOut(self.ring, scale=0.94),
            FadeOut(self.extract_arrow, shift=DOWN * 0.05),
            FadeOut(self.digit_chip, scale=0.82),
            self.rem_card.set_value_anim(str(digit), YELLOW_L, size=31),
            self.eq_rem.set_equation_anim(eqs["rem"]),
            *self.eq_active_anims(self.eq_rem),
            run_time=0.33,
        )

        self.wait_until(t_rev_hl, "iter rev hl")
        self.go_highlight(
            7,
            color=GREEN_L,
            extra=[self.eq_rev.set_equation_anim(eqs["rev"]), *self.eq_active_anims(self.eq_rev)],
            run_time=0.35,
        )

        self.wait_until(t_rev_set, "iter rev set")
        self.play(
            self.rev_card.set_value_anim(str(rev_before * 10 + digit), GREEN_L, size=31),
            self.rev_card.bg.animate.set_fill(opacity=0.12),
            run_time=0.33,
        )

        self.wait_until(t_x_hl, "iter x hl")
        self.go_highlight(
            8,
            color=BLUE_L,
            extra=[self.eq_x.set_equation_anim(eqs["x"]), *self.eq_active_anims(self.eq_x)],
            run_time=0.35,
        )

        self.wait_until(t_x_set, "iter x set")
        new_tiles = DigitTiles(str(x_after), center=TILE_CENTER)
        self.scene_group.add(new_tiles)
        self.play(
            FadeOut(self.tiles_group, shift=UP * 0.14, scale=0.90),
            FadeIn(new_tiles, shift=UP * 0.14, scale=1.05),
            self.x_card.set_value_anim(str(x_after), BLUE_L, size=31),
            *self.condition_anims(x_after, x_after > 0),
            run_time=0.40,
        )
        self.tiles_group = new_tiles

    def scene_4_iterations(self):
        self.active_rect = None
        code_view = CodeView(REVERSE_CODE, "reverse() · TRACE THE LOOP")
        code_view.y_center = 0.285
        lock_pill = make_fixed_pill("main() · x = 121  |  m = ?", BLUE_C, width=5.9, height=0.42, font_size=17, fill_opacity=0.08, text_color=BLUE_L)
        lock_pill.move_to([STAGE_CENTER, 2.74, 0])
        lock_group = lock_pill

        tiles_group = DigitTiles("121", center=TILE_CENTER)
        tiles_label = make_text("reverse() · local x", size=15, color=BLUE_L, weight="BOLD")
        tiles_label.move_to([TILE_CENTER[0], 2.19, 0])

        x_card = ValueCard("local x", "121", BLUE_C, [5.05, 1.56, 0], width=2.45, height=1.04, value_size=31, label_size=14, value_color=BLUE_L)
        rem_card = ValueCard("rem", "—", YELLOW_C, [2.30, 0.56, 0], width=2.45, height=1.00, value_size=31, label_size=15, value_color=MUTED, placeholder=True)
        rev_card = ValueCard("rev", "—", GREEN_C, [4.90, 0.56, 0], width=2.45, height=1.00, value_size=31, label_size=15, value_color=MUTED, placeholder=True)

        eq_rem = EquationCard("1", "rem = x % 10", YELLOW_C, YELLOW_L, [0.05, -0.38, 0], width=4.55, height=0.62)
        eq_rev = EquationCard("2", "rev = rev * 10 + rem", GREEN_C, GREEN_L, [0.05, -1.08, 0], width=4.55, height=0.62)
        eq_x = EquationCard("3", "x = x / 10", BLUE_C, BLUE_L, [0.05, -1.78, 0], width=4.55, height=0.62)

        cond_pill = make_fixed_pill("while (x > 0)  →  121 > 0  →  true", GREEN_C, width=8.90, height=0.44, font_size=18, fill_opacity=0.10, text_color=GREEN_L)
        cond_pill.move_to([STAGE_CENTER, -2.53, 0])
        cond_text = cond_pill.label

        iteration_title = make_text("iteration 1", size=15, color="#9FC3EA", weight="BOLD")
        iteration_title.move_to([-1.92, 2.45, 0], aligned_edge=LEFT)

        base = VGroup(
            code_view, lock_group, tiles_label, tiles_group,
            x_card, rem_card, rev_card,
            eq_rem, eq_rev, eq_x,
            cond_pill,
            iteration_title,
        )
        self.scene_group = base
        self.update_chapter("04 · STEP BY STEP", 40.0, extra=[FadeIn(base, shift=RIGHT * 0.16)], run_time=0.35)
        self.code_view = code_view
        self.active_rect = None
        self.tiles_group = tiles_group
        self.x_card = x_card
        self.rem_card = rem_card
        self.rev_card = rev_card
        self.eq_rem = eq_rem
        self.eq_rev = eq_rev
        self.eq_x = eq_x
        self.cond_pill = cond_pill
        self.cond_text = cond_text
        self.lock_group = lock_group
        self.iteration_title = iteration_title

        self.cue_in("C06")
        self.run_iteration(
            121, 1, 0, 12,
            {
                "rem": "rem = 121 % 10 = 1",
                "rev": "rev = 0 * 10 + 1 = 1",
                "x": "x = 121 / 10 = 12",
            },
            (23.65, 24.05, 24.62, 25.00, 25.40, 25.80, 26.20),
        )
        self.cue_out("C06")

        self.cue_in("C07")
        new_iter_title = make_text("iteration 2", size=15, color="#9FC3EA", weight="BOLD")
        new_iter_title.move_to(iteration_title.get_center())
        self.wait_until(27.34, "iter2 title")
        self.play(Transform(iteration_title, new_iter_title), run_time=0.22)
        self.run_iteration(
            12, 2, 1, 1,
            {
                "rem": "rem = 12 % 10 = 2",
                "rev": "rev = 1 * 10 + 2 = 12",
                "x": "x = 12 / 10 = 1",
            },
            (27.62, 28.03, 28.57, 28.92, 29.30, 29.66, 30.04),
        )
        self.cue_out("C07")

        self.cue_in("C08")
        new_iter_title = make_text("iteration 3", size=15, color="#9FC3EA", weight="BOLD")
        new_iter_title.move_to(iteration_title.get_center())
        self.wait_until(31.16, "iter3 title")
        self.play(Transform(iteration_title, new_iter_title), run_time=0.18)
        self.run_iteration(
            1, 1, 12, 0,
            {
                "rem": "rem = 1 % 10 = 1",
                "rev": "rev = 12 * 10 + 1 = 121",
                "x": "x = 1 / 10 = 0",
            },
            (31.37, 31.75, 32.27, 32.62, 32.99, 33.34, 33.71),
        )

        self.wait_until(34.14, "return hl")
        self.go_highlight(11, color=GREEN_L, run_time=0.30)
        self.wait_until(34.48, "false cond pulse")
        self.play(
            Indicate(cond_pill, scale_factor=1.02, color=RED_L),
            Indicate(self.rev_card, scale_factor=1.04, color=GREEN_L),
            run_time=0.28,
        )
        self.cue_out("C08")

        self.cue_in("C09")
        self.wait_until(35.50, "s4 false")
        self.play(
            Indicate(cond_pill, scale_factor=1.03, color=RED_L),
            Indicate(iteration_title, scale_factor=1.06, color=RED_L),
            run_time=0.38,
        )

        self.wait_until(35.95, "s4 return chip")
        ret_chip_bg = RoundedRectangle(width=0.78, height=0.52, corner_radius=0.11, fill_color=GREEN_C, fill_opacity=1.0, stroke_color=GREEN_L, stroke_width=1.2)
        ret_chip_text = Text("121", font=FONT_MONO, font_size=25, color="#052117", weight="BOLD").move_to(ret_chip_bg)
        ret_chip = VGroup(ret_chip_bg, ret_chip_text).move_to([4.90, 1.06, 0])
        ret_arrow = CurvedArrow([4.90, 1.10, 0], [4.90, 2.48, 0], angle=TAU / 9, color=GREEN_C, stroke_width=3.0, tip_length=0.17)
        ret_label = Text("return 121", font=FONT_MONO, font_size=17, color=GREEN_L, weight="BOLD").move_to([5.92, 1.80, 0])
        self.scene_group.add(ret_arrow, ret_chip, ret_label)
        self.play(Create(ret_arrow), FadeIn(ret_chip, scale=0.85), FadeIn(ret_label, shift=UP * 0.05), run_time=0.28)
        self.wait_until(36.30, "s4 return move")
        self.play(MoveAlongPath(ret_chip, ret_arrow), run_time=0.68, rate_func=smooth)

        self.wait_until(37.08, "s4 m set")
        new_lock = make_fixed_pill("main() · x = 121  |  m = 121", GREEN_C, width=5.9, height=0.42, font_size=17, fill_opacity=0.10, text_color=GREEN_L)
        new_lock.move_to(lock_pill.get_center())
        self.play(
            FadeOut(ret_chip, scale=0.82),
            FadeOut(ret_arrow, scale=0.96),
            FadeOut(ret_label),
            Transform(self.lock_group, new_lock),
            run_time=0.38,
        )

        self.wait_until(37.75, "s4 lock pulse")
        self.play(Indicate(self.lock_group, scale_factor=1.04, color=GREEN_L), run_time=0.48)
        self.wait_until(38.38, "s4 rev pulse")
        self.play(Indicate(self.rev_card, scale_factor=1.05, color=GREEN_L), run_time=0.48)
        self.wait_until(38.98, "s4 x pulse")
        self.play(Indicate(self.x_card, scale_factor=1.05, color=BLUE_L), run_time=0.42)
        self.cue_out("C09")

        self.wait_until(39.80, "s4 out")
        self.play(FadeOut(self.scene_group, shift=RIGHT * 0.26), run_time=0.30)
        self.remove(self.scene_group)

    def scene_5_compare(self):
        self.active_rect = None
        code_view = CodeView(MAIN_IF_CODE, "main() · COMPARE & DECIDE")
        stage_title = make_text("main() · COMPARE THE VALUES", size=18, color="#9FC3EA", weight="BOLD")
        stage_title.move_to([-1.95, 2.82, 0], aligned_edge=LEFT)

        orig_card = CompareCard("ORIGINAL NUMBER", "main() · x", "121", BLUE_C, BLUE_L, [0.55, 1.72, 0], width=3.3, height=1.42, value_color=BLUE_L)
        rev_card = CompareCard("REVERSED NUMBER", "function return value", "121", GREEN_C, GREEN_L, [4.55, 1.72, 0], width=3.3, height=1.42, value_color=GREEN_L)
        compare_expr = CompareExpr("121", "121", center=(2.55, 0.35, 0.0), font_size=42)

        result_card = make_result_card(True, center=(2.50, -0.82), width=7.7, height=1.10)

        out_box = make_panel(7.7, 0.70, [2.50, -2.03, 0], fill_color=PANEL_DARK, fill_opacity=0.96, stroke_color=PANEL_EDGE, stroke_width=1.2, radius=0.12)
        out_tag = Text("OUTPUT", font=FONT_SANS, font_size=13, color=MUTED, weight="BOLD").move_to([-1.20, -2.03, 0], aligned_edge=LEFT)
        out_div = Line([-0.28, -2.25, 0], [-0.28, -1.81, 0], color="#24415F", stroke_width=1.1)
        out_text = Text("121 The number is palindrome", font=FONT_MONO, font_size=19, color=GREEN_L, weight="BOLD").move_to([-0.08, -2.03, 0], aligned_edge=LEFT)
        output_group = VGroup(out_box, out_tag, out_div, out_text)

        base = VGroup(code_view, stage_title, orig_card, rev_card, compare_expr, result_card, output_group)
        self.scene_group = base
        self.update_chapter("05 · COMPARE", 52.0, extra=[FadeIn(base, shift=LEFT * 0.16)], run_time=0.35)
        self.code_view = code_view
        self.active_rect = None
        self.compare_expr = compare_expr
        self.orig_card = orig_card
        self.rev_card = rev_card
        self.result_card = result_card
        self.out_text = out_text
        self.output_group = output_group

        self.cue_in("C10")
        self.wait_until(40.82, "s5 if hl")
        self.go_highlight(0, color=YELLOW_L, run_time=0.32)

        self.wait_until(41.24, "s5 cards slide")
        self.play(
            orig_card.animate.shift(RIGHT * 0.20),
            rev_card.animate.shift(LEFT * 0.20),
            run_time=0.46,
            rate_func=smooth,
        )
        self.wait_until(41.86, "s5 expr in")
        self.scene_group.add(compare_expr)
        self.play(FadeIn(compare_expr, shift=UP * 0.10), run_time=0.42)

        self.wait_until(42.42, "s5 expr pulse")
        self.play(Indicate(compare_expr, scale_factor=1.05, color=YELLOW_L), run_time=0.42)

        self.wait_until(42.95, "s5 palindrome result")
        self.go_highlight(2, color=GREEN_L, run_time=0.42, extra=[FadeIn(result_card, shift=UP * 0.10)])
        self.scene_group.add(result_card)

        self.wait_until(43.58, "s5 result pulse")
        self.play(Indicate(result_card, scale_factor=1.025, color=GREEN_L), run_time=0.42)

        self.wait_until(44.20, "s5 output in")
        self.scene_group.add(output_group)
        self.play(FadeIn(output_group, shift=UP * 0.08), run_time=0.38)
        self.cue_out("C10")

        self.cue_in("C11")
        self.wait_until(45.48, "s5 alt cards")
        self.play(
            orig_card.set_value_anim("123"),
            rev_card.set_value_anim("321"),
            run_time=0.46,
        )
        self.wait_until(46.05, "s5 alt expr")
        self.play(
            *compare_expr.update_anims("123", "321", op_color=RED_L),
            run_time=0.42,
        )
        self.wait_until(46.58, "s5 alt expr pulse")
        self.play(Indicate(compare_expr, scale_factor=1.04, color=RED_L), run_time=0.40)

        self.wait_until(47.08, "s5 alt result")
        false_result = make_result_card(False, center=(2.50, -0.82), width=7.7, height=1.10)
        self.go_highlight(6, color=RED_L, run_time=0.42, extra=[Transform(result_card, false_result)])

        self.wait_until(47.68, "s5 alt result pulse")
        self.play(Indicate(result_card, scale_factor=1.025, color=RED_L), run_time=0.42)

        self.wait_until(48.25, "s5 alt output")
        new_out = Text("321 The number is not palindrome", font=FONT_MONO, font_size=19, color=RED_L, weight="BOLD")
        new_out.move_to([-0.08, -2.03, 0], aligned_edge=LEFT)
        self.play(
            Transform(out_text, new_out),
            out_box.animate.set_stroke(color=RED_C, width=1.3),
            run_time=0.38,
        )
        self.wait_until(48.66, "s5 alt hold")
        self.play(Indicate(output_group, scale_factor=1.015, color=RED_L), run_time=0.34)
        self.cue_out("C11")

        self.wait_until(49.35, "s5 restore")
        true_result = make_result_card(True, center=(2.50, -0.82), width=7.7, height=1.10)
        restore_out = Text("121 The number is palindrome", font=FONT_MONO, font_size=19, color=GREEN_L, weight="BOLD")
        restore_out.move_to([-0.08, -2.03, 0], aligned_edge=LEFT)
        self.play(
            orig_card.set_value_anim("121"),
            rev_card.set_value_anim("121"),
            *compare_expr.update_anims("121", "121", op_color=YELLOW_L),
            Transform(result_card, true_result),
            Transform(out_text, restore_out),
            out_box.animate.set_stroke(color=PANEL_EDGE, width=1.2),
            run_time=0.55,
        )

        self.wait_until(50.18, "s5 final pulse")
        self.play(Indicate(result_card, scale_factor=1.02, color=GREEN_L), run_time=0.42)
        self.wait_until(50.76, "s5 final eq pulse")
        self.play(Indicate(compare_expr, scale_factor=1.04, color=YELLOW_L), run_time=0.38)
        self.wait_until(51.35, "s5 out")
        self.play(FadeOut(self.scene_group, shift=LEFT * 0.24), run_time=0.35)
        self.remove(self.scene_group)

    def scene_6_recap(self):
        self.active_rect = None
        title = Text("RECAP · THE BIG PICTURE", font=FONT_HEAD, font_size=24, color=SOFT_WHITE, weight="BOLD", t2c={"RECAP": CYAN_L})
        title.move_to([0, 2.82, 0])

        flow_specs = [
            ("Input: 121", BLUE_C, BLUE_L, 3.9, False),
            ("reverse(x)", CYAN_C, CYAN_L, 3.9, False),
            ("Return: 121", GREEN_C, GREEN_L, 3.9, False),
            ("Compare: m == x  →  true", YELLOW_C, YELLOW_L, 5.7, False),
            ("PALINDROME!", GREEN_C, "#052117", 4.4, True),
        ]
        node_ys = [2.12, 1.43, 0.74, 0.05, -0.64]
        nodes = []
        flow = VGroup()
        for (text, color, text_color, width, filled), y in zip(flow_specs, node_ys):
            node = FlowNode(text, color, [0, y, 0], width=width, height=0.50, font=FONT_MONO, font_size=21, filled=filled, text_color=text_color)
            nodes.append(node)
            flow.add(node)
        arrows = VGroup()
        for idx in range(len(node_ys) - 1):
            y_start = node_ys[idx] - 0.255
            y_end = node_ys[idx + 1] + 0.255
            arrow = Arrow([0, y_start, 0], [0, y_end, 0], buff=0.0, color="#3D6A94", stroke_width=3.0, tip_length=0.15)
            arrows.add(arrow)
            flow.add(arrow)

        def_sentence = "A number that remains the same when reversed is called a Palindrome Number."
        def_text = Text(
            def_sentence,
            font=FONT_SANS,
            font_size=20,
            color=SOFT_WHITE,
            weight="NORMAL",
            t2c={"same when reversed": YELLOW_L, "Palindrome Number": CYAN_L},
        )
        if def_text.width > 11.55:
            def_text.scale_to_fit_width(11.55)
        def_bg = make_panel(12.35, 0.68, [0, -1.48, 0], fill_color=PANEL, fill_opacity=0.94, stroke_color=CYAN_C, stroke_width=1.2, radius=0.13)
        def_text.move_to(def_bg)
        def_group = VGroup(def_bg, def_text)

        final_title = Text(
            "Learn C Programming – Functions",
            font=FONT_HEAD,
            font_size=31,
            color=SOFT_WHITE,
            weight="BOLD",
            t2c={"C Programming": YELLOW_L, "Functions": CYAN_L},
        )
        final_title.move_to([0, -2.18, 0])
        final_line = Line([-2.72, -2.45, 0], [2.72, -2.45, 0], color=YELLOW_C, stroke_width=2.6)
        final_group = VGroup(final_title, final_line)

        base = VGroup(title, flow)
        self.scene_group = base
        self.update_chapter("06 · RECAP", 60.0, extra=[FadeIn(base, shift=UP * 0.12)], run_time=0.35)
        self.flow = flow
        self.nodes = nodes
        self.arrows = arrows
        self.def_group = def_group
        self.final_group = final_group

        self.cue_in("C12")
        self.wait_until(52.85, "s6 node1")
        self.play(Indicate(nodes[0], scale_factor=1.05, color=BLUE_L), run_time=0.42)
        self.wait_until(53.30, "s6 node2")
        self.play(Indicate(nodes[1], scale_factor=1.05, color=CYAN_L), run_time=0.42)
        self.wait_until(53.75, "s6 node3")
        self.play(Indicate(nodes[2], scale_factor=1.05, color=GREEN_L), run_time=0.42)
        self.wait_until(54.20, "s6 node4")
        self.play(Indicate(nodes[3], scale_factor=1.04, color=YELLOW_L), run_time=0.45)
        self.wait_until(54.72, "s6 node5")
        self.play(Indicate(nodes[4], scale_factor=1.06, color=GREEN_L), run_time=0.55)
        self.wait_until(55.36, "s6 node5 again")
        self.play(Indicate(nodes[4], scale_factor=1.05, color=GREEN_L), run_time=0.45)
        self.cue_out("C12")

        self.cue_in("C13")
        self.wait_until(56.52, "s6 definition in")
        self.scene_group.add(def_group)
        self.play(FadeIn(def_group, shift=UP * 0.10), run_time=0.50)
        self.wait_until(57.14, "s6 definition pulse")
        self.play(Indicate(def_text, scale_factor=1.02, color=CYAN_L), run_time=0.42)

        self.wait_until(58.00, "s6 final title")
        self.scene_group.add(final_group)
        self.play(FadeIn(final_title, shift=UP * 0.12), GrowFromCenter(final_line), run_time=0.55)
        self.wait_until(58.72, "s6 final pulse")
        self.play(Indicate(final_title, scale_factor=1.03, color=YELLOW_L), run_time=0.40)
        self.cue_out("C13")
        self.wait_until(59.70, "s6 out")
        self.play(
            FadeOut(self.scene_group, shift=UP * 0.08),
            FadeOut(self.hud_group),
            FadeOut(self.atmosphere),
            run_time=0.28,
        )
        self.remove(self.scene_group, self.hud_group, self.atmosphere)

    def scene_7_credits(self):
        self.wait_until(60.0, "credits start")

        glow_core = VGroup(
            Circle(radius=4.3, stroke_width=0, fill_color="#0B2A46", fill_opacity=0.22).move_to([0.0, 0.25, 0]),
            Circle(radius=3.2, stroke_width=0, fill_color="#0F3556", fill_opacity=0.20).move_to([0.0, 0.25, 0]),
            Circle(radius=2.2, stroke_width=0, fill_color="#124263", fill_opacity=0.16).move_to([0.0, 0.25, 0]),
        )
        glow_blue = VGroup(
            Circle(radius=4.8, stroke_width=0, fill_color=BLUE_C, fill_opacity=0.060).move_to([-2.75, 0.65, 0]),
            Circle(radius=3.8, stroke_width=0, fill_color=BLUE_C, fill_opacity=0.042).move_to([-2.75, 0.65, 0]),
            Circle(radius=2.8, stroke_width=0, fill_color=BLUE_C, fill_opacity=0.032).move_to([-2.75, 0.65, 0]),
        )
        glow_cyan = VGroup(
            Circle(radius=4.5, stroke_width=0, fill_color=CYAN_C, fill_opacity=0.050).move_to([3.0, -0.75, 0]),
            Circle(radius=3.5, stroke_width=0, fill_color=CYAN_C, fill_opacity=0.036).move_to([3.0, -0.75, 0]),
            Circle(radius=2.55, stroke_width=0, fill_color=CYAN_C, fill_opacity=0.028).move_to([3.0, -0.75, 0]),
        )
        glow = VGroup(glow_core, glow_blue, glow_cyan)
        glow.set_z_index(-5)

        created_by = Text("CREATED BY", font=FONT_SANS, font_size=21, color=CYAN_L, weight="BOLD").move_to([0, 1.64, 0])
        side_left = Line(
            [created_by.get_left()[0] - 0.62, 1.64, 0],
            [created_by.get_left()[0] - 0.18, 1.64, 0],
            color=CYAN_C,
            stroke_width=1.7,
        )
        side_right = Line(
            [created_by.get_right()[0] + 0.18, 1.64, 0],
            [created_by.get_right()[0] + 0.62, 1.64, 0],
            color=CYAN_C,
            stroke_width=1.7,
        )

        name = Text(
            "Kismat Dahal",
            font=FONT_HEAD,
            font_size=68,
            color="#F4F8FD",
            weight="BOLD",
            t2c={"Dahal": CYAN_L},
        ).move_to([0, 0.78, 0])
        accent_line = Line([-1.25, -0.04, 0], [1.25, -0.04, 0], color=CYAN_C, stroke_width=2.6)

        specs = [
            ("Concept & Programming:", "Kismat Dahal"),
            ("Animation:", "Manim Community Edition"),
            ("Voice & Editing:", "AI-Assisted Production"),
        ]
        label_size = 19
        value_size = 19
        max_label_w = max(Text(label, font=FONT_SANS, font_size=label_size, weight="BOLD").width for label, _ in specs)
        max_value_w = max(Text(value, font=FONT_SANS, font_size=value_size, weight="NORMAL").width for _, value in specs)
        gap = 0.18
        block_w = max_label_w + gap + max_value_w
        block_left = -block_w / 2.0
        label_right_x = block_left + max_label_w
        value_left_x = label_right_x + gap
        credit_ys = [-0.72, -1.18, -1.64]
        credit_rows = []
        for (label, value), y in zip(specs, credit_ys):
            lab = Text(label, font=FONT_SANS, font_size=label_size, color="#8FB6DF", weight="BOLD")
            lab.move_to([label_right_x, y, 0], aligned_edge=RIGHT)
            val = Text(value, font=FONT_SANS, font_size=value_size, color=SOFT_WHITE, weight="NORMAL")
            val.move_to([value_left_x, y, 0], aligned_edge=LEFT)
            row = VGroup(lab, val)
            credit_rows.append(row)
        credits_block = VGroup(*credit_rows)

        tagline = Text(
            "Learn • Create • Explore",
            font=FONT_HEAD,
            font_size=28,
            color=YELLOW_L,
            weight="BOLD",
            t2c={"•": CYAN_C},
        ).move_to([0, -2.38, 0])

        self.play(FadeIn(glow, scale=1.035), run_time=0.32)

        self.wait_until(60.34, "credits created by")
        self.play(
            FadeIn(created_by, shift=UP * 0.14),
            GrowFromCenter(side_left),
            GrowFromCenter(side_right),
            glow_core.animate.scale(1.04),
            run_time=0.30,
        )

        self.wait_until(60.68, "credits name")
        self.play(
            FadeIn(name, shift=UP * 0.18, scale=1.03),
            GrowFromCenter(accent_line),
            glow_blue.animate.scale(1.065),
            glow_cyan.animate.scale(1.045),
            run_time=0.40,
        )

        self.wait_until(61.12, "credits block")
        self.play(
            LaggedStart(*[FadeIn(row, shift=UP * 0.08) for row in credit_rows], lag_ratio=0.20),
            glow_core.animate.scale(0.985),
            glow_cyan.animate.scale(1.035),
            run_time=0.46,
        )

        self.wait_until(61.64, "credits tagline")
        self.play(
            FadeIn(tagline, shift=UP * 0.10),
            glow_blue.animate.scale(0.975),
            glow_core.animate.scale(1.015),
            run_time=0.30,
        )

        self.wait_until(62.06, "credits pulse")
        self.play(
            Indicate(name, scale_factor=1.015, color=CYAN_L),
            glow_core.animate.scale(1.02),
            glow_cyan.animate.scale(1.02),
            run_time=0.36,
        )

        self.wait_until(62.55, "credits fade out")
        credits_all = VGroup(glow, created_by, side_left, side_right, name, accent_line, credits_block, tagline)
        self.play(FadeOut(credits_all, shift=DOWN * 0.05), run_time=0.45)
