"""behind-ai.ch Design System for Manim.

Colors, typography, and reusable UI primitives derived directly from
`src/app/globals.css` and `src/app/layout.tsx` (Inter font, Sky accent,
and the 8-color chart palette).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import manimpango
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Dot,
    RoundedRectangle,
    Text,
    VGroup,
    config,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT_DIR / "fonts"

# Register bundled fonts so every machine renders exact Inter & JetBrains Mono.
_FONTS_REGISTERED = False


def register_behind_ai_fonts() -> None:
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return
    for font_file in sorted(FONTS_DIR.glob("*.ttf")):
        manimpango.register_font(str(font_file))
    _FONTS_REGISTERED = True


@dataclass(frozen=True)
class ThemePalette:
    name: str
    bg: str
    card: str
    muted: str
    border: str
    fg: str
    muted_fg: str
    primary: str
    primary_deep: str
    primary_fg: str
    # 8-color data visualization palette from src/app/globals.css
    chart_1: str  # Blue   (Tiere)
    chart_2: str  # Emerald (Essen)
    chart_3: str  # Amber  (Orte)
    chart_4: str  # Purple (Gefühle)
    chart_5: str  # Rose   (Berufe)
    chart_6: str  # Cyan   (Sport)
    chart_7: str  # Lime   (Musik)
    chart_8: str  # Red    (Fahrzeuge)

    @property
    def chart(self) -> tuple[str, ...]:
        return (
            self.chart_1,
            self.chart_2,
            self.chart_3,
            self.chart_4,
            self.chart_5,
            self.chart_6,
            self.chart_7,
            self.chart_8,
        )


# Exact conversions of `.dark` HSL tokens from src/app/globals.css
BEHIND_AI_DARK = ThemePalette(
    name="dark",
    bg="#1A1B1E",           # --background: 224 8% 11%
    card="#212327",         # --card: 224 7% 14%
    muted="#2E3034",        # --muted: 222 6% 19%
    border="#3E4147",       # --border: 220 6% 26%
    fg="#E8EBEF",           # --foreground: 210 14% 92%
    muted_fg="#9CA2AC",     # --muted-foreground: 218 8% 64%
    primary="#7DD3FC",      # --primary (Sky dark): 199 95% 74%
    primary_deep="#0284C7", # --primary (Sky light): 200 98% 39%
    primary_fg="#0F172A",   # --primary-foreground: 222 47% 11%
    chart_1="#78B2FA",      # --chart-1: 214 90% 72%
    chart_2="#4EC99E",      # --chart-2: 160 55% 55%
    chart_3="#F7B945",      # --chart-3: 38 90% 62%
    chart_4="#C48BE3",      # --chart-4: 280 60% 72%
    chart_5="#ED789F",      # --chart-5: 340 75% 70%
    chart_6="#47C4D4",      # --chart-6: 186 65% 56%
    chart_7="#93C95F",      # --chart-7: 92 50% 58%
    chart_8="#ED6E69",      # --chart-8: 2 78% 67%
)

# Exact conversions of `:root` HSL tokens from src/app/globals.css
BEHIND_AI_LIGHT = ThemePalette(
    name="light",
    bg="#FFFFFF",           # --background: 0 0% 100%
    card="#F8FAFC",         # subtle elevated card
    muted="#F0F2F5",        # --muted: 210 16% 96%
    border="#DCE0E6",       # --border: 220 13% 88%
    fg="#202227",           # --foreground: 225 9% 14%
    muted_fg="#63676F",     # --muted-foreground: 220 6% 41%
    primary="#0284C7",      # --primary (Sky light): 200 98% 39%
    primary_deep="#0369A1",
    primary_fg="#FFFFFF",
    chart_1="#1C75E8",      # --chart-1: 214 82% 51%
    chart_2="#2AA67B",      # --chart-2: 160 60% 41%
    chart_3="#F59E0B",      # --chart-3: 38 92% 50%
    chart_4="#A85CD6",      # --chart-4: 280 60% 60%
    chart_5="#E03E72",      # --chart-5: 340 72% 56%
    chart_6="#1B99A7",      # --chart-6: 186 72% 38%
    chart_7="#5E932E",      # --chart-7: 92 52% 38%
    chart_8="#DD322C",      # --chart-8: 2 72% 52%
)


def get_theme() -> ThemePalette:
    mode = os.environ.get("BEHIND_AI_THEME", "dark").strip().lower()
    return BEHIND_AI_LIGHT if mode == "light" else BEHIND_AI_DARK


THEME = get_theme()
FONT_SANS = "Inter"
FONT_MONO = "JetBrains Mono"


# ---------------------------------------------------------------------------
# Typography helpers
# ---------------------------------------------------------------------------

def heading(
    text: str,
    font_size: float = 42,
    color: str | None = None,
    weight: str = "BOLD",
    **kwargs,
) -> Text:
    register_behind_ai_fonts()
    return Text(
        text,
        font=FONT_SANS,
        font_size=font_size,
        color=color or THEME.fg,
        weight=weight,
        **kwargs,
    )


def body(
    text: str,
    font_size: float = 26,
    color: str | None = None,
    weight: str = "NORMAL",
    line_spacing: float = 1.25,
    **kwargs,
) -> Text:
    register_behind_ai_fonts()
    return Text(
        text,
        font=FONT_SANS,
        font_size=font_size,
        color=color or THEME.muted_fg,
        weight=weight,
        line_spacing=line_spacing,
        **kwargs,
    )


def mono(
    text: str,
    font_size: float = 22,
    color: str | None = None,
    weight: str = "MEDIUM",
    **kwargs,
) -> Text:
    register_behind_ai_fonts()
    return Text(
        text,
        font=FONT_MONO,
        font_size=font_size,
        color=color or THEME.fg,
        weight=weight,
        **kwargs,
    )


def kicker(text: str, color: str | None = None) -> Text:
    """Small uppercase section eyebrow matching behind-ai headings."""
    return heading(
        text.upper(),
        font_size=18,
        color=color or THEME.primary,
        weight="SEMIBOLD",
    )


# ---------------------------------------------------------------------------
# UI Primitives (cards, pills, word tokens, watermark)
# ---------------------------------------------------------------------------

def ui_card(
    width: float,
    height: float,
    corner_radius: float = 0.22,
    fill_color: str | None = None,
    stroke_color: str | None = None,
    stroke_width: float = 1.6,
    fill_opacity: float = 1.0,
) -> RoundedRectangle:
    return RoundedRectangle(
        width=width,
        height=height,
        corner_radius=corner_radius,
        fill_color=fill_color or THEME.card,
        fill_opacity=fill_opacity,
        stroke_color=stroke_color or THEME.border,
        stroke_width=stroke_width,
    )


def word_pill(
    label: str,
    accent: str | None = None,
    font_size: float = 26,
    pad_x: float = 0.36,
    pad_y: float = 0.18,
    filled: bool = False,
) -> VGroup:
    """Rounded word chip matching behind-ai interactive pills."""
    c = accent or THEME.primary
    txt = heading(
        label,
        font_size=font_size,
        color=THEME.primary_fg if filled else THEME.fg,
        weight="SEMIBOLD",
    )
    box = RoundedRectangle(
        width=txt.width + 2 * pad_x,
        height=txt.height + 2 * pad_y,
        corner_radius=0.18,
        fill_color=c if filled else THEME.card,
        fill_opacity=1.0 if filled else 0.96,
        stroke_color=c,
        stroke_width=2.0,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def legend_chip(label: str, color: str, font_size: float = 18) -> VGroup:
    dot = Dot(radius=0.075, color=color)
    txt = body(label, font_size=font_size, color=THEME.muted_fg, weight="MEDIUM")
    txt.next_to(dot, RIGHT, buff=0.12)
    return VGroup(dot, txt)


def brand_watermark() -> VGroup:
    """Subtle bottom-right brand badge matching behind-ai.ch."""
    dot = Circle(radius=0.055, fill_color=THEME.primary, fill_opacity=0.85, stroke_width=0)
    txt = body("behind-ai.ch", font_size=16, color=THEME.muted_fg, weight="MEDIUM")
    txt.set_opacity(0.65)
    txt.next_to(dot, RIGHT, buff=0.09)
    grp = VGroup(dot, txt)
    grp.to_corner(DOWN + RIGHT, buff=0.32)
    return grp


def top_bar(section_label: str) -> VGroup:
    """Subtle top-left chapter indicator."""
    pill_dot = Dot(radius=0.055, color=THEME.primary)
    lbl = kicker(section_label, color=THEME.primary)
    lbl.next_to(pill_dot, RIGHT, buff=0.12)
    grp = VGroup(pill_dot, lbl)
    grp.to_corner(UP + LEFT, buff=0.38)
    return grp


def apply_default_config() -> None:
    config.background_color = THEME.bg
