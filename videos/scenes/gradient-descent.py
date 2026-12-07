"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/gradient-descent.

Follows the behind-ai design system (Inter, JetBrains Mono, Sky accent, chart-1..8)
and synchronized Gemini TTS narration + automatic WebVTT subtitles.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    UR,
    Arrow,
    Circle,
    Create,
    CurvedArrow,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    Indicate,
    LaggedStart,
    Line,
    NumberPlane,
    RoundedRectangle,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    smooth,
)

from lib.theme import (
    THEME,
    body,
    heading,
    kicker,
    legend_chip,
    mono,
    top_bar,
    ui_card,
    word_pill,
)
from lib.voiceover import BehindAIScene

SCENE_CLASS = "GradientDescentExplainer"
POSTER_AT = {"de": 54.8, "en": 52.8}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  ML-Grundlagen",
        "title": "Gradientenabstieg",
        "subtitle": "Wie ein Netz Schritt für Schritt seinen Fehler senkt",
        # Act 1
        "ch1": "01  ·  Die Fehlerlandschaft",
        "axis_w": "Gewicht w",
        "axis_loss": "Fehler",
        "min_label": "Minimum",
        "high_err": "hoher Fehler",
        "card1_title": "Aktueller Zustand",
        "card1_sub": "Fehler als Höhe über w",
        "lbl_w": "Gewicht w",
        "lbl_loss": "Fehler L(w)",
        "lbl_grad": "Steigung ∇",
        "vo1": (
            "Ein neuronales Netz lernt, indem es seine Gewichte verändert und den Fehler senkt. "
            "Aber woher weiss es, in welche Richtung es drehen muss?"
        ),
        "vo2": (
            "Stell dir den Fehler als Höhe über dem Gewicht vor. "
            "Oben auf dem Hang ist der Fehler gross – ganz unten im Tal ist er am kleinsten."
        ),
        # Act 2
        "ch2": "02  ·  Steigung zeigt bergab",
        "tangent_lbl": "Tangente = Steigung ∇",
        "downhill_lbl": "−∇  bergab",
        "rule_title": "Ein Schritt bergab",
        "settled_badge": "∇ ≈ 0  ·  Im Minimum!",
        "vo3": (
            "An jeder Stelle messen wir die Steigung der Kurve – das ist der Gradient. "
            "Die Tangente zeigt bergauf. Das Negative davon zeigt direkt bergab."
        ),
        "vo4": (
            "Ein Schritt in diese Richtung senkt den Fehler. "
            "Je flacher die Kurve wird, desto kleiner die Schritte – bis der Ball ruhig im Tal landet."
        ),
        # Act 3
        "ch3": "03  ·  Die Lernrate",
        "lr_formula": "Schrittweite  Δw = −η · ∇",
        "lr_small_t": "Zu klein",
        "lr_small_v": "kriecht langsam",
        "lr_good_t": "Genau richtig",
        "lr_good_v": "gleitet ins Tal",
        "lr_big_t": "Zu gross",
        "lr_big_v": "überschiesst & divergiert",
        "vo5": (
            "Wie gross ein Schritt ausfällt, steuert die Lernrate. "
            "Ist sie zu klein, kriecht das Lernen in winzigen Schritten und kommt kaum voran."
        ),
        "vo6": (
            "Stimmt die Lernrate, gleitet der Ball sauber und direkt bis ganz nach unten ins Minimum."
        ),
        "vo7": (
            "Ist sie dagegen zu gross, schiesst der Ball über das Tal hinaus – "
            "der Fehler wächst mit jedem Schritt, bis alles divergiert."
        ),
        # Act 4
        "ch4": "04  ·  Lokales vs. globales Minimum",
        "start_a": "Start A",
        "start_b": "Start B",
        "local_min": "Lokales Minimum",
        "local_sub": "Sackgasse",
        "global_min": "Globales Minimum",
        "global_sub": "beste Lösung",
        "restart_note": "Zufällige Neustarts helfen aus flachen Sackgassen ins tiefste Tal",
        "vo8": (
            "Echte Fehlerlandschaften sind keine einfache Schüssel, sondern voller Hügel und Täler. "
            "Je nach Startpunkt landet der Ball in ganz verschiedenen Tälern."
        ),
        "vo9": (
            "Ein flaches Tal ist ein lokales Minimum – eine Sackgasse. "
            "Nur das tiefste Tal ist das globale Minimum. Darum testen wir beim Training oft mehrere Startpunkte."
        ),
        # Act 5
        "ch5": "05  ·  Der Motor jedes Netzes",
        "net_in": "Eingabe",
        "net_hidden": "Gewichte",
        "net_out": "Fehler",
        "backprop_tag": "Backpropagation: Fehler rückwärts → Steigung ∇ für jedes Gewicht",
        "m1_t": "Perzeptron",
        "m1_d": "wenige Gewichte,\nein Schritt bergab",
        "m2_t": "MLP",
        "m2_d": "tausende Gewichte\ngleichzeitig lernen",
        "m3_t": "Sprachmodelle",
        "m3_d": "Milliarden Gewichte,\ndasselbe Prinzip",
        "vo10": (
            "In einem echten Netz gibt es nicht ein Gewicht, sondern Millionen. "
            "Backpropagation reicht den Fehler rückwärts durch und liefert jedem Gewicht seine Steigung – "
            "derselbe Schritt bergab, nur für alle zugleich."
        ),
        "cta_title": "Roll den Ball oben im Labor selbst ins Tal",
        "cta_sub": "Dreh an der Lernrate – und vergleiche 1D-Kurve und 2D-Landschaft.",
        "vo11": (
            "Das ist der Motor hinter Perzeptron, MLP und jedem Sprachmodell. "
            "Roll den Ball oben einfach selbst ins Tal – und spiel mit der Lernrate."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  ML Basics",
        "title": "Gradient Descent",
        "subtitle": "How a network lowers its error step by step",
        # Act 1
        "ch1": "01  ·  The Error Landscape",
        "axis_w": "Weight w",
        "axis_loss": "Error",
        "min_label": "Minimum",
        "high_err": "high error",
        "card1_title": "Current State",
        "card1_sub": "Error as height above w",
        "lbl_w": "Weight w",
        "lbl_loss": "Error L(w)",
        "lbl_grad": "Slope ∇",
        "vo1": (
            "A neural network learns by turning its weights to lower its error. "
            "But how does it know which direction to turn?"
        ),
        "vo2": (
            "Picture the error as height above the weight. "
            "High up on the slope the error is large — down at the bottom of the valley it is smallest."
        ),
        # Act 2
        "ch2": "02  ·  Slope Points Downhill",
        "tangent_lbl": "Tangent = Slope ∇",
        "downhill_lbl": "−∇  downhill",
        "rule_title": "One downhill step",
        "settled_badge": "∇ ≈ 0  ·  At Minimum!",
        "vo3": (
            "At any point we measure the slope of the curve — that is the gradient. "
            "The tangent points uphill. Its negative points straight downhill."
        ),
        "vo4": (
            "A step in that direction lowers the error. "
            "As the curve flattens, the steps shrink — until the ball settles smoothly in the valley."
        ),
        # Act 3
        "ch3": "03  ·  The Learning Rate",
        "lr_formula": "Step size  Δw = −η · ∇",
        "lr_small_t": "Too small",
        "lr_small_v": "crawls slowly",
        "lr_good_t": "Just right",
        "lr_good_v": "glides into valley",
        "lr_big_t": "Too large",
        "lr_big_v": "overshoots & diverges",
        "vo5": (
            "The learning rate sets how big each step is. "
            "If it is too small, learning crawls in tiny steps and barely makes progress."
        ),
        "vo6": (
            "When the learning rate is just right, the ball glides cleanly straight down to the minimum."
        ),
        "vo7": (
            "If it is too large, the ball overshoots the valley — "
            "the error grows with every single step until everything diverges."
        ),
        # Act 4
        "ch4": "04  ·  Local vs. Global Minimum",
        "start_a": "Start A",
        "start_b": "Start B",
        "local_min": "Local Minimum",
        "local_sub": "dead end",
        "global_min": "Global Minimum",
        "global_sub": "best solution",
        "restart_note": "Random restarts help escape shallow dead ends into the deepest valley",
        "vo8": (
            "Real error landscapes aren't a simple bowl — they are full of hills and valleys. "
            "Depending on where you start, the ball lands in very different valleys."
        ),
        "vo9": (
            "A shallow valley is a local minimum — a dead end. "
            "Only the deepest valley is the global minimum. That's why training often tries several starting points."
        ),
        # Act 5
        "ch5": "05  ·  The Engine Inside Every Network",
        "net_in": "Input",
        "net_hidden": "Weights",
        "net_out": "Error",
        "backprop_tag": "Backpropagation: error flows backward → slope ∇ for every weight",
        "m1_t": "Perceptron",
        "m1_d": "a few weights,\none downhill step",
        "m2_t": "MLP",
        "m2_d": "thousands of weights\nlearning together",
        "m3_t": "Language Models",
        "m3_d": "billions of weights,\nthe exact same rule",
        "vo10": (
            "In a real network there isn't just one weight, there are millions. "
            "Backpropagation passes the error backward and gives every weight its own slope — "
            "the exact same downhill step, just for all of them at once."
        ),
        "cta_title": "Roll the ball into the valley in the lab above",
        "cta_sub": "Adjust the learning rate — and compare the 1D curve and 2D landscape.",
        "vo11": (
            "That is the engine behind the perceptron, the MLP, and every language model. "
            "Roll the ball into the valley yourself above — and play with the learning rate."
        ),
    },
}


# ---------------------------------------------------------------------------
# Pure math helpers for deterministic, realistic loss curves
# ---------------------------------------------------------------------------

def _loss_1d(w: float) -> float:
    return 0.42 * w * w + 0.35


def _grad_1d(w: float) -> float:
    return 0.84 * w


def _loss_mini(w: float) -> float:
    return 0.85 * w * w + 0.18


def _loss_wavy(w: float) -> float:
    return 0.17 * (w ** 4) - 0.95 * (w ** 2) - 0.38 * w + 2.45


def _grad_wavy(w: float) -> float:
    return 0.68 * (w ** 3) - 1.90 * w - 0.38


def _fmt_signed(v: float) -> str:
    if abs(v) < 0.005:
        return " 0.00"
    sign = "+" if v > 0 else "−"
    return f"{sign}{abs(v):.2f}"


class GradientDescentExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /gradient-descent (~90–105s)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_landscape()
        self._act2_gradient_and_steps()
        self._act3_learning_rate_drama()
        self._act4_local_vs_global()
        self._act5_backprop_and_outro()

    # ------------------------------------------------------------------
    # ACT 1: Title + 1D Loss Curve (Error as height over Weight)
    # ------------------------------------------------------------------
    def _act1_title_and_landscape(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=60, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=27, color=THEME.muted_fg)
        accent_bar = RoundedRectangle(
            width=1.45,
            height=0.07,
            corner_radius=0.035,
            fill_color=THEME.primary,
            fill_opacity=1.0,
            stroke_width=0,
        )
        hero = VGroup(eyebrow, title, accent_bar, subtitle).arrange(DOWN, buff=0.28)
        hero.move_to(ORIGIN + UP * 0.12)

        self.play(
            FadeIn(eyebrow, shift=DOWN * 0.15),
            FadeIn(title, shift=UP * 0.2),
            GrowFromCenter(accent_bar),
            run_time=0.85,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.55)
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Left NumberPlane (x ∈ [-5.85, 1.35], y ∈ [-2.50, 2.20])
        self.plane = NumberPlane(
            x_range=[-3.2, 3.2, 1],
            y_range=[-0.4, 4.4, 1],
            x_length=7.2,
            y_length=4.7,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.4,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.6,
                "stroke_opacity": 0.72,
            },
        )
        self.plane.move_to(LEFT * 2.25 + DOWN * 0.15)

        self.curve_1d = self.plane.plot(
            _loss_1d,
            x_range=[-2.95, 2.95],
            color=THEME.chart_1,
            stroke_width=3.8,
        )

        x_lbl = body(self.t("axis_w"), font_size=17, color=THEME.muted_fg, weight="MEDIUM")
        x_lbl.next_to(self.plane.c2p(2.45, 0), DOWN, buff=0.22)
        y_lbl = body(self.t("axis_loss"), font_size=17, color=THEME.muted_fg, weight="MEDIUM")
        y_lbl.next_to(self.plane.c2p(0, 4.18), RIGHT, buff=0.14)
        self.axis_labels = VGroup(x_lbl, y_lbl)

        # Valley minimum marker
        min_pt = self.plane.c2p(0.0, _loss_1d(0.0))
        self.min_ring = Circle(
            radius=0.18,
            stroke_color=THEME.chart_2,
            stroke_width=2.4,
            fill_color=THEME.chart_2,
            fill_opacity=0.18,
        ).move_to(min_pt)
        self.min_dot = Dot(min_pt, radius=0.065, color=THEME.chart_2)
        self.min_lbl = body(self.t("min_label"), font_size=18, color=THEME.chart_2, weight="SEMIBOLD")
        self.min_lbl.next_to(self.min_ring, DOWN, buff=0.16)
        self.min_marker = VGroup(self.min_ring, self.min_dot, self.min_lbl)

        # Right-hand telemetry card (x ∈ [1.70, 6.14], y ∈ [-2.50, 2.20])
        self.info_card = ui_card(width=4.44, height=4.7)
        self.info_card.move_to(RIGHT * 3.92 + DOWN * 0.15)
        self.c_title = heading(self.t("card1_title"), font_size=22, color=THEME.fg)
        self.c_title.next_to(self.info_card.get_top(), DOWN, buff=0.34).align_to(
            self.info_card.get_left(), LEFT
        ).shift(RIGHT * 0.34)
        self.c_sub = body(self.t("card1_sub"), font_size=16, color=THEME.muted_fg)
        self.c_sub.next_to(self.c_title, DOWN, buff=0.09, aligned_edge=LEFT)
        self.c_div = Line(
            self.info_card.get_left() + RIGHT * 0.34,
            self.info_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        self.c_div.set_y(self.c_sub.get_bottom()[1] - 0.22)
        self.c_div.set_x(self.info_card.get_x())

        # Static row labels in telemetry card
        row_x_left = self.info_card.get_left()[0] + 0.34
        row_x_right = self.info_card.get_right()[0] - 0.34
        y_row1 = self.c_div.get_y() - 0.48
        y_row2 = y_row1 - 0.62
        y_row3 = y_row2 - 0.62
        self._row_ys = (y_row1, y_row2, y_row3)
        self._row_x_right = row_x_right

        lbl_w = body(self.t("lbl_w"), font_size=18, color=THEME.muted_fg, weight="MEDIUM")
        lbl_w.move_to(np.array([row_x_left + lbl_w.width / 2, y_row1, 0]))
        lbl_l = body(self.t("lbl_loss"), font_size=18, color=THEME.muted_fg, weight="MEDIUM")
        lbl_l.move_to(np.array([row_x_left + lbl_l.width / 2, y_row2, 0]))
        lbl_g = body(self.t("lbl_grad"), font_size=18, color=THEME.chart_2, weight="SEMIBOLD")
        lbl_g.move_to(np.array([row_x_left + lbl_g.width / 2, y_row3, 0]))
        self.card_row_labels = VGroup(lbl_w, lbl_l, lbl_g)

        # Ball value tracker (starts high on the left slope)
        self.w_tracker = ValueTracker(-2.45)

        def make_drop_line() -> DashedLine:
            wv = self.w_tracker.get_value()
            p_top = self.plane.c2p(wv, _loss_1d(wv))
            p_bot = self.plane.c2p(wv, 0.0)
            return DashedLine(
                p_top, p_bot, color=THEME.primary, stroke_width=1.8, stroke_opacity=0.55, dash_length=0.09
            )

        def make_ball() -> VGroup:
            wv = self.w_tracker.get_value()
            pt = self.plane.c2p(wv, _loss_1d(wv))
            glow = Circle(
                radius=0.24, fill_color=THEME.primary, fill_opacity=0.22, stroke_width=0
            ).move_to(pt)
            ring = Circle(
                radius=0.145,
                stroke_color=THEME.bg,
                stroke_width=2.6,
                fill_color=THEME.primary,
                fill_opacity=1.0,
            ).move_to(pt)
            return VGroup(glow, ring)

        def make_telemetry_vals() -> VGroup:
            wv = self.w_tracker.get_value()
            lv = _loss_1d(wv)
            gv = _grad_1d(wv)
            v_w = mono(_fmt_signed(wv), font_size=20, color=THEME.fg, weight="SEMIBOLD")
            v_l = mono(f"{lv:.2f}", font_size=20, color=THEME.chart_8 if lv > 1.8 else (THEME.chart_3 if lv > 0.7 else THEME.chart_2), weight="SEMIBOLD")
            v_g = mono(_fmt_signed(gv), font_size=20, color=THEME.chart_2, weight="BOLD")
            for mob, y_val in ((v_w, y_row1), (v_l, y_row2), (v_g, y_row3)):
                mob.move_to(np.array([row_x_right - mob.width / 2, y_val, 0]))
            return VGroup(v_w, v_l, v_g)

        self.drop_line = always_redraw(make_drop_line)
        self.ball = always_redraw(make_ball)
        self.telemetry_vals = always_redraw(make_telemetry_vals)

        # High-error indicator label near starting point
        start_pt = self.plane.c2p(-2.45, _loss_1d(-2.45))
        high_err_lbl = word_pill(self.t("high_err"), accent=THEME.chart_8, font_size=17, pad_x=0.22, pad_y=0.11)
        high_err_lbl.next_to(start_pt, RIGHT, buff=0.35).shift(UP * 0.12)

        with self.speak(self.t("vo1"), pad_after=0.3):
            self.play(
                FadeOut(hero, shift=UP * 0.28),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                Create(self.plane, run_time=1.15),
                FadeIn(self.axis_labels),
                run_time=1.15,
            )
            self.play(Create(self.curve_1d), run_time=1.25, rate_func=smooth)

        with self.speak(self.t("vo2"), pad_after=0.4) as vo:
            self.play(
                FadeIn(self.drop_line, self.ball),
                FadeIn(high_err_lbl, shift=LEFT * 0.15),
                run_time=0.85,
            )
            self.play(
                FadeIn(
                    self.info_card,
                    self.c_title,
                    self.c_sub,
                    self.c_div,
                    self.card_row_labels,
                    self.telemetry_vals,
                    shift=LEFT * 0.15,
                ),
                run_time=0.95,
            )
            self.wait(max(0.25, vo.remaining - 1.5))
            self.play(
                FadeIn(self.min_marker, scale=0.85),
                run_time=0.75,
            )
            self.play(Indicate(self.min_ring, color=THEME.chart_2, scale_factor=1.3), run_time=0.6)

        self._high_err_lbl = high_err_lbl

    # ------------------------------------------------------------------
    # ACT 2: Tangent Line, Negative Gradient Arrow, Step-by-Step Descent
    # ------------------------------------------------------------------
    def _act2_gradient_and_steps(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Dynamic tangent line centered on ball (fixed visual half-length)
        def make_tangent() -> Line:
            wv = self.w_tracker.get_value()
            g = _grad_1d(wv)
            p0 = self.plane.c2p(wv, _loss_1d(wv))
            p1 = self.plane.c2p(wv + 0.01, _loss_1d(wv) + g * 0.01)
            vec = p1 - p0
            norm = float(np.linalg.norm(vec))
            if norm < 1e-6:
                vec = np.array([1.0, 0.0, 0.0])
            else:
                vec = vec / norm
            half = 0.85
            return Line(p0 - vec * half, p0 + vec * half, color=THEME.chart_2, stroke_width=3.6)

        # Dynamic downhill arrow (−∇) horizontally from the ball toward the valley
        def make_downhill_arrow() -> VMobject:
            wv = self.w_tracker.get_value()
            g = _grad_1d(wv)
            p0 = self.plane.c2p(wv, _loss_1d(wv))
            if abs(g) < 0.14:
                return VGroup()
            direction = -1.0 if g > 0 else 1.0
            mag = min(1.35, max(0.42, abs(g) * 0.56))
            p_end = p0 + np.array([direction * mag, 0.0, 0.0])
            return Arrow(
                p0 + np.array([direction * 0.18, 0.0, 0.0]),
                p_end,
                buff=0,
                color=THEME.chart_3,
                stroke_width=4.2,
                tip_length=0.22,
                max_stroke_width_to_length_ratio=12,
                max_tip_length_to_length_ratio=0.45,
            )

        self.tangent_line = always_redraw(make_tangent)
        self.downhill_arrow = always_redraw(make_downhill_arrow)

        # Callout labels for tangent & negative gradient (positioned cleanly clear of curve)
        p_init = self.plane.c2p(-2.45, _loss_1d(-2.45))
        tangent_tag = body(self.t("tangent_lbl"), font_size=17, color=THEME.chart_2, weight="SEMIBOLD")
        tangent_tag.move_to(p_init + np.array([0.78 + tangent_tag.width / 2, -0.58, 0]))

        downhill_tag = heading(self.t("downhill_lbl"), font_size=18, color=THEME.chart_3, weight="BOLD")
        downhill_tag.move_to(p_init + np.array([0.82, 0.36, 0]))

        # Update rule box inside bottom of right telemetry card
        rule_div = Line(
            self.info_card.get_left() + RIGHT * 0.34,
            self.info_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        rule_div.set_y(self._row_ys[2] - 0.44)
        rule_div.set_x(self.info_card.get_x())

        rule_hdr = body(self.t("rule_title"), font_size=15, color=THEME.muted_fg, weight="MEDIUM")
        rule_hdr.move_to(np.array([self.info_card.get_x(), rule_div.get_y() - 0.30, 0]))

        eq_txt = mono("w ← w − η · ∇", font_size=21, color=THEME.primary, weight="BOLD")
        eq_box = RoundedRectangle(
            width=max(3.55, eq_txt.width + 0.52),
            height=0.66,
            corner_radius=0.14,
            fill_color=THEME.muted,
            fill_opacity=0.75,
            stroke_color=THEME.primary,
            stroke_width=1.5,
        )
        eq_box.move_to(np.array([self.info_card.get_x(), rule_hdr.get_y() - 0.56, 0]))
        eq_txt.move_to(eq_box.get_center())
        rule_block = VGroup(rule_div, rule_hdr, eq_box, eq_txt)

        with self.speak(self.t("vo3"), pad_after=0.35) as vo:
            self.play(
                FadeOut(self._high_err_lbl),
                Transform(self.chapter, new_chapter),
                run_time=0.65,
            )
            self.play(
                FadeIn(self.tangent_line),
                FadeIn(tangent_tag, shift=UP * 0.12),
                run_time=0.95,
            )
            self.wait(max(0.25, vo.remaining - 2.6))
            self.play(
                FadeIn(self.downhill_arrow),
                FadeIn(downhill_tag, shift=RIGHT * 0.15),
                run_time=0.85,
            )
            self.play(FadeIn(rule_block, shift=UP * 0.15), run_time=0.75)

        # Step-by-step downhill descent (w_{k+1} = w_k - lr * grad(w_k), lr = 0.42)
        step_ws = [-2.45]
        lr = 0.42
        for _ in range(6):
            cur = step_ws[-1]
            step_ws.append(cur - lr * _grad_1d(cur))
        step_ws.append(0.0)

        trail_group = VGroup()
        settled_pill = word_pill(
            self.t("settled_badge"),
            accent=THEME.chart_2,
            font_size=18,
            pad_x=0.26,
            pad_y=0.12,
        )
        settled_pill.move_to(self.plane.c2p(0.0, 2.55))

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(FadeOut(tangent_tag, downhill_tag), run_time=0.45)
            for idx in range(len(step_ws) - 1):
                w0 = step_ws[idx]
                w1 = step_ws[idx + 1]
                p0 = self.plane.c2p(w0, _loss_1d(w0))
                p1 = self.plane.c2p(w1, _loss_1d(w1))
                crumb = Dot(p0, radius=0.055, color=THEME.primary, fill_opacity=0.45)
                arc = DashedLine(
                    p0, p1, color=THEME.primary, stroke_width=1.6, stroke_opacity=0.45, dash_length=0.07
                )
                trail_group.add(crumb, arc)
                self.add(crumb, arc)
                dur = 0.68 if idx < 3 else 0.48
                self.play(self.w_tracker.animate.set_value(w1), run_time=dur, rate_func=smooth)
            self.play(FadeIn(settled_pill, shift=DOWN * 0.12), run_time=0.6)
            self.play(Indicate(self.min_ring, color=THEME.chart_2, scale_factor=1.35), run_time=0.6)

        # Clear dynamic updaters cleanly before transitioning to Act 3
        for m in (self.drop_line, self.ball, self.telemetry_vals, self.tangent_line, self.downhill_arrow):
            m.clear_updaters()

        self._act12_objects = VGroup(
            self.plane,
            self.curve_1d,
            self.axis_labels,
            self.min_marker,
            self.info_card,
            self.c_title,
            self.c_sub,
            self.c_div,
            self.card_row_labels,
            self.telemetry_vals,
            self.drop_line,
            self.ball,
            self.tangent_line,
            self.downhill_arrow,
            rule_block,
            trail_group,
            settled_pill,
        )

    # ------------------------------------------------------------------
    # ACT 3: Learning Rate Drama (Too Small / Just Right / Too Large)
    # ------------------------------------------------------------------
    def _act3_learning_rate_drama(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        formula_txt = mono(self.t("lr_formula"), font_size=19, color=THEME.primary, weight="SEMIBOLD")
        formula_box = RoundedRectangle(
            width=formula_txt.width + 0.6,
            height=0.52,
            corner_radius=0.14,
            fill_color=THEME.card,
            fill_opacity=0.95,
            stroke_color=THEME.border,
            stroke_width=1.4,
        )
        formula_box.move_to(UP * 2.58)
        formula_txt.move_to(formula_box.get_center())
        formula_badge = VGroup(formula_box, formula_txt)

        def build_lr_panel(
            title_str: str,
            eta_str: str,
            verdict_str: str,
            accent: str,
            x_center: float,
            w_steps: list[float],
        ) -> dict:
            card = ui_card(width=3.85, height=4.72, stroke_color=THEME.border, stroke_width=1.6)
            card.move_to(np.array([x_center, -0.22, 0]))

            hdr = heading(title_str, font_size=19, color=accent, weight="BOLD")
            hdr.next_to(card.get_top(), DOWN, buff=0.28).align_to(card.get_left(), LEFT).shift(RIGHT * 0.24)

            eta_lbl = mono(eta_str, font_size=15, color=THEME.fg, weight="SEMIBOLD")
            eta_bg = RoundedRectangle(
                width=eta_lbl.width + 0.26,
                height=0.36,
                corner_radius=0.1,
                fill_color=THEME.muted,
                fill_opacity=0.9,
                stroke_color=accent,
                stroke_width=1.2,
            )
            eta_bg.next_to(card.get_top(), DOWN, buff=0.25).align_to(card.get_right(), RIGHT).shift(LEFT * 0.22)
            eta_lbl.move_to(eta_bg.get_center())
            eta_chip = VGroup(eta_bg, eta_lbl)

            div = Line(
                card.get_left() + RIGHT * 0.26,
                card.get_right() + LEFT * 0.26,
                color=THEME.border,
                stroke_width=1.2,
            )
            div.set_y(hdr.get_bottom()[1] - 0.2)
            div.set_x(card.get_x())

            mini_plane = NumberPlane(
                x_range=[-1.75, 1.75, 1],
                y_range=[-0.15, 2.75, 1],
                x_length=3.3,
                y_length=2.45,
                background_line_style={
                    "stroke_color": THEME.border,
                    "stroke_width": 0.7,
                    "stroke_opacity": 0.28,
                },
                axis_config={
                    "stroke_color": THEME.border,
                    "stroke_width": 1.1,
                    "stroke_opacity": 0.5,
                },
            )
            mini_plane.move_to(np.array([x_center, -0.26, 0]))

            curve = mini_plane.plot(
                _loss_mini,
                x_range=[-1.68, 1.68],
                color=THEME.muted_fg,
                stroke_width=2.8,
            )
            valley_dot = Dot(mini_plane.c2p(0.0, _loss_mini(0.0)), radius=0.055, color=THEME.chart_2)

            verdict_txt = body(verdict_str, font_size=16, color=accent, weight="SEMIBOLD")
            verdict_box = RoundedRectangle(
                width=min(3.52, verdict_txt.width + 0.44),
                height=0.5,
                corner_radius=0.12,
                fill_color=THEME.muted,
                fill_opacity=0.6,
                stroke_color=accent,
                stroke_width=1.2,
            )
            verdict_box.next_to(card.get_bottom(), UP, buff=0.24).set_x(card.get_x())
            verdict_txt.move_to(verdict_box.get_center())
            verdict = VGroup(verdict_box, verdict_txt)

            start_pt = mini_plane.c2p(w_steps[0], _loss_mini(w_steps[0]))
            ball = Dot(start_pt, radius=0.105, color=accent)
            ball_halo = Circle(radius=0.17, fill_color=accent, fill_opacity=0.22, stroke_width=0).move_to(start_pt)
            ball_grp = VGroup(ball_halo, ball)

            return {
                "card": card,
                "static": VGroup(card, hdr, eta_chip, div, mini_plane, curve, valley_dot),
                "plane": mini_plane,
                "ball": ball_grp,
                "verdict": verdict,
                "steps": w_steps,
                "accent": accent,
                "trails": VGroup(),
            }

        # Mathematically authentic trajectories on L(w) = 0.85 * w^2 + 0.18
        # Small lr = 0.05 -> factor (1 - 1.7*0.05) = 0.915
        steps_small = [-1.25]
        for _ in range(6):
            steps_small.append(steps_small[-1] * 0.915)

        # Good lr = 0.35 -> factor (1 - 1.7*0.35) = 0.405
        steps_good = [-1.25]
        for _ in range(5):
            steps_good.append(steps_good[-1] * 0.405)
        steps_good.append(0.0)

        # Too large lr = 1.28 -> factor (1 - 1.7*1.28) = -1.176 (overshoots & diverges!)
        steps_big = [-0.70]
        for _ in range(5):
            steps_big.append(steps_big[-1] * (-1.176))

        p_small = build_lr_panel(
            self.t("lr_small_t"), "η = 0.05", self.t("lr_small_v"), THEME.chart_3, -4.15, steps_small
        )
        p_good = build_lr_panel(
            self.t("lr_good_t"), "η = 0.35", self.t("lr_good_v"), THEME.chart_2, 0.0, steps_good
        )
        p_big = build_lr_panel(
            self.t("lr_big_t"), "η = 1.28", self.t("lr_big_v"), THEME.chart_8, 4.15, steps_big
        )

        def animate_panel_steps(panel_data: dict, step_dur: float, bounce_arc: bool = False) -> None:
            pl = panel_data["plane"]
            ball_grp = panel_data["ball"]
            col = panel_data["accent"]
            ws = panel_data["steps"]
            trails = panel_data["trails"]
            for i in range(len(ws) - 1):
                p0 = pl.c2p(ws[i], _loss_mini(ws[i]))
                p1 = pl.c2p(ws[i + 1], _loss_mini(ws[i + 1]))
                crumb = Dot(p0, radius=0.048, color=col, fill_opacity=0.55)
                if bounce_arc:
                    seg = Arrow(
                        p0,
                        p1,
                        buff=0.08,
                        color=col,
                        stroke_width=2.3,
                        tip_length=0.14,
                        max_stroke_width_to_length_ratio=10,
                    )
                else:
                    seg = Line(p0, p1, color=col, stroke_width=2.2, stroke_opacity=0.75)
                trails.add(crumb, seg)
                self.add(crumb)
                self.play(
                    Create(seg),
                    ball_grp.animate.move_to(p1),
                    run_time=step_dur,
                    rate_func=smooth,
                )

        with self.speak(self.t("vo5"), pad_after=0.3):
            self.play(
                FadeOut(self._act12_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(formula_badge, shift=DOWN * 0.12),
                LaggedStart(
                    FadeIn(p_small["static"], p_small["ball"], shift=UP * 0.15),
                    FadeIn(p_good["static"], p_good["ball"], shift=UP * 0.15),
                    FadeIn(p_big["static"], p_big["ball"], shift=UP * 0.15),
                    lag_ratio=0.18,
                ),
                run_time=1.15,
            )
            self.play(p_small["card"].animate.set_stroke(THEME.chart_3, width=2.2), run_time=0.3)
            animate_panel_steps(p_small, step_dur=0.42, bounce_arc=False)
            self.play(FadeIn(p_small["verdict"], shift=UP * 0.1), run_time=0.45)

        with self.speak(self.t("vo6"), pad_after=0.3):
            self.play(
                p_small["card"].animate.set_stroke(THEME.border, width=1.6),
                p_good["card"].animate.set_stroke(THEME.chart_2, width=2.4),
                run_time=0.35,
            )
            animate_panel_steps(p_good, step_dur=0.44, bounce_arc=False)
            self.play(FadeIn(p_good["verdict"], shift=UP * 0.1), run_time=0.45)
            self.play(Indicate(p_good["ball"], color=THEME.chart_2, scale_factor=1.3), run_time=0.5)

        with self.speak(self.t("vo7"), pad_after=0.65):
            self.play(
                p_good["card"].animate.set_stroke(THEME.border, width=1.6),
                p_big["card"].animate.set_stroke(THEME.chart_8, width=2.4),
                run_time=0.35,
            )
            animate_panel_steps(p_big, step_dur=0.52, bounce_arc=True)
            self.play(FadeIn(p_big["verdict"], shift=UP * 0.1), run_time=0.45)
            self.play(Indicate(p_big["ball"], color=THEME.chart_8, scale_factor=1.35), run_time=0.55)
            self.play(
                p_small["card"].animate.set_stroke(THEME.chart_3, width=1.8),
                p_good["card"].animate.set_stroke(THEME.chart_2, width=2.2),
                p_big["card"].animate.set_stroke(THEME.chart_8, width=1.8),
                run_time=0.35,
            )

        self._act3_objects = VGroup(
            formula_badge,
            p_small["static"], p_small["ball"], p_small["verdict"], p_small["trails"],
            p_good["static"], p_good["ball"], p_good["verdict"], p_good["trails"],
            p_big["static"], p_big["ball"], p_big["verdict"], p_big["trails"],
        )

    # ------------------------------------------------------------------
    # ACT 4: Wavy Multi-Valley Landscape — Local vs. Global Minimum
    # ------------------------------------------------------------------
    def _act4_local_vs_global(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        plane = NumberPlane(
            x_range=[-2.85, 2.95, 1],
            y_range=[-0.15, 4.45, 1],
            x_length=11.4,
            y_length=4.55,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.border,
                "stroke_width": 1.1,
                "stroke_opacity": 0.55,
            },
        )
        plane.move_to(UP * 0.05)

        wavy_curve = plane.plot(
            _loss_wavy,
            x_range=[-2.52, 2.78],
            color=THEME.chart_1,
            stroke_width=4.0,
        )

        # Legend chips top-right
        legend = VGroup(
            legend_chip(self.t("local_min"), THEME.chart_3, font_size=18),
            legend_chip(self.t("global_min"), THEME.chart_2, font_size=18),
        ).arrange(RIGHT, buff=0.5)
        legend.to_corner(UP + RIGHT, buff=0.38)

        # Ridge divider line at peak w = -0.20
        ridge_x = -0.20
        ridge_line = DashedLine(
            plane.c2p(ridge_x, 0.0),
            plane.c2p(ridge_x, 3.85),
            color=THEME.muted_fg,
            stroke_width=1.4,
            stroke_opacity=0.45,
            dash_length=0.1,
        )

        # Two starting points straddling the hill ridge
        w_a_tracker = ValueTracker(-0.58)
        w_b_tracker = ValueTracker(0.22)

        def make_ball_a() -> VGroup:
            wv = w_a_tracker.get_value()
            pt = plane.c2p(wv, _loss_wavy(wv))
            return VGroup(
                Circle(radius=0.22, fill_color=THEME.chart_3, fill_opacity=0.24, stroke_width=0).move_to(pt),
                Circle(
                    radius=0.135,
                    stroke_color=THEME.bg,
                    stroke_width=2.4,
                    fill_color=THEME.chart_3,
                    fill_opacity=1.0,
                ).move_to(pt),
            )

        def make_ball_b() -> VGroup:
            wv = w_b_tracker.get_value()
            pt = plane.c2p(wv, _loss_wavy(wv))
            return VGroup(
                Circle(radius=0.22, fill_color=THEME.chart_2, fill_opacity=0.24, stroke_width=0).move_to(pt),
                Circle(
                    radius=0.135,
                    stroke_color=THEME.bg,
                    stroke_width=2.4,
                    fill_color=THEME.chart_2,
                    fill_opacity=1.0,
                ).move_to(pt),
            )

        ball_a = always_redraw(make_ball_a)
        ball_b = always_redraw(make_ball_b)

        start_a_tag = body(self.t("start_a"), font_size=17, color=THEME.chart_3, weight="SEMIBOLD")
        start_a_tag.next_to(plane.c2p(-0.58, _loss_wavy(-0.58)), UL, buff=0.18)
        start_b_tag = body(self.t("start_b"), font_size=17, color=THEME.chart_2, weight="SEMIBOLD")
        start_b_tag.next_to(plane.c2p(0.22, _loss_wavy(0.22)), UR, buff=0.18)

        # Simulate genuine gradient descent trajectories for both balls
        def sim_wavy(w0: float, lr: float = 0.18, n: int = 12) -> list[float]:
            ws = [w0]
            for _ in range(n):
                ws.append(ws[-1] - lr * _grad_wavy(ws[-1]))
            return ws

        traj_a = sim_wavy(-0.58, lr=0.17, n=10)
        traj_b = sim_wavy(0.22, lr=0.15, n=10)
        # Final resting points: local min ≈ -1.56, global min ≈ +1.76
        w_local = traj_a[-1]
        w_global = traj_b[-1]

        pt_local = plane.c2p(w_local, _loss_wavy(w_local))
        pt_global = plane.c2p(w_global, _loss_wavy(w_global))

        # Horizontal dashed baseline comparing depths
        level_local = DashedLine(
            plane.c2p(-2.55, _loss_wavy(w_local)),
            plane.c2p(2.75, _loss_wavy(w_local)),
            color=THEME.chart_3,
            stroke_width=1.4,
            stroke_opacity=0.4,
            dash_length=0.1,
        )
        level_global = DashedLine(
            plane.c2p(-2.55, _loss_wavy(w_global)),
            plane.c2p(2.75, _loss_wavy(w_global)),
            color=THEME.chart_2,
            stroke_width=1.4,
            stroke_opacity=0.45,
            dash_length=0.1,
        )

        # Callout cards for Local & Global Minimum
        def min_callout(title_str: str, sub_str: str, accent: str) -> VGroup:
            t_mob = heading(title_str, font_size=19, color=accent, weight="BOLD")
            s_mob = body(sub_str, font_size=15, color=THEME.muted_fg, weight="MEDIUM")
            txt = VGroup(t_mob, s_mob).arrange(DOWN, buff=0.06)
            box = RoundedRectangle(
                width=txt.width + 0.44,
                height=txt.height + 0.28,
                corner_radius=0.14,
                fill_color=THEME.card,
                fill_opacity=0.96,
                stroke_color=accent,
                stroke_width=1.8,
            )
            txt.move_to(box.get_center())
            return VGroup(box, txt)

        local_card = min_callout(self.t("local_min"), self.t("local_sub"), THEME.chart_3)
        local_card.move_to(plane.c2p(w_local, _loss_wavy(w_local) - 0.96))

        global_card = min_callout(self.t("global_min"), self.t("global_sub"), THEME.chart_2)
        global_card.move_to(plane.c2p(w_global - 0.05, _loss_wavy(w_global) + 1.65))

        # Subtle connector arrows from callouts to valley points
        local_arr = Arrow(
            local_card.get_top(), pt_local + DOWN * 0.19, buff=0.06, color=THEME.chart_3, stroke_width=2.2, tip_length=0.14
        )
        global_arr = Arrow(
            global_card.get_bottom(), pt_global + UP * 0.19, buff=0.06, color=THEME.chart_2, stroke_width=2.2, tip_length=0.14
        )

        # Bottom insight strip (inside y >= -3.15)
        note_txt = body(self.t("restart_note"), font_size=18, color=THEME.fg, weight="MEDIUM")
        note_box = ui_card(
            width=min(11.6, note_txt.width + 0.72),
            height=0.68,
            stroke_color=THEME.primary,
            stroke_width=1.6,
        )
        note_box.move_to(DOWN * 2.70)
        note_txt.move_to(note_box.get_center())
        note_banner = VGroup(note_box, note_txt)

        trails_a = VGroup()
        trails_b = VGroup()

        with self.speak(self.t("vo8"), pad_after=0.35):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                Create(plane),
                FadeIn(legend),
                run_time=0.85,
            )
            self.play(Create(wavy_curve), run_time=1.25, rate_func=smooth)
            self.play(
                FadeIn(ridge_line),
                FadeIn(ball_a, start_a_tag),
                FadeIn(ball_b, start_b_tag),
                run_time=0.8,
            )

            # Roll both balls simultaneously down opposite sides of the ridge
            self.play(FadeOut(start_a_tag, start_b_tag), run_time=0.3)
            for idx in range(len(traj_a) - 1):
                pa0 = plane.c2p(traj_a[idx], _loss_wavy(traj_a[idx]))
                pb0 = plane.c2p(traj_b[idx], _loss_wavy(traj_b[idx]))
                da = Dot(pa0, radius=0.045, color=THEME.chart_3, fill_opacity=0.45)
                db = Dot(pb0, radius=0.045, color=THEME.chart_2, fill_opacity=0.45)
                trails_a.add(da)
                trails_b.add(db)
                self.add(da, db)
                self.play(
                    w_a_tracker.animate.set_value(traj_a[idx + 1]),
                    w_b_tracker.animate.set_value(traj_b[idx + 1]),
                    run_time=0.28,
                    rate_func=smooth,
                )

        with self.speak(self.t("vo9"), pad_after=0.45) as vo:
            self.play(
                Create(level_local),
                FadeIn(local_card, shift=UP * 0.12),
                GrowArrow(local_arr),
                run_time=0.85,
            )
            self.wait(0.6)
            self.play(
                Create(level_global),
                FadeIn(global_card, shift=DOWN * 0.12),
                GrowArrow(global_arr),
                run_time=0.85,
            )
            self.wait(max(0.25, vo.remaining - 1.5))
            self.play(FadeIn(note_banner, shift=UP * 0.15), run_time=0.75)

        ball_a.clear_updaters()
        ball_b.clear_updaters()

        self._act4_objects = VGroup(
            plane,
            wavy_curve,
            legend,
            ridge_line,
            ball_a,
            ball_b,
            trails_a,
            trails_b,
            level_local,
            level_global,
            local_card,
            local_arr,
            global_card,
            global_arr,
            note_banner,
        )

    # ------------------------------------------------------------------
    # ACT 5: Backpropagation Bridge (All Weights at Once) + Lab CTA
    # ------------------------------------------------------------------
    def _act5_backprop_and_outro(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Top card containing a crisp mini neural network with backward gradient flow
        net_card = ui_card(width=11.6, height=3.34, stroke_color=THEME.border)
        net_card.move_to(UP * 0.94)

        layer_xs = [-3.9, -1.2, 1.5, 4.1]
        layer_ys = [
            [1.46, 0.78, 0.10],
            [1.70, 1.09, 0.48, -0.13],
            [1.46, 0.78, 0.10],
            [0.78],
        ]
        layer_cols = [THEME.chart_1, THEME.primary, THEME.primary, THEME.chart_8]

        node_layers: list[list[VGroup]] = []
        all_nodes = VGroup()
        for lx, ys, col in zip(layer_xs, layer_ys, layer_cols):
            layer_nodes: list[VGroup] = []
            for ly in ys:
                pt = np.array([lx, ly, 0.0])
                ring = Circle(
                    radius=0.19,
                    stroke_color=col,
                    stroke_width=2.4,
                    fill_color=THEME.bg,
                    fill_opacity=1.0,
                ).move_to(pt)
                core = Dot(pt, radius=0.075, color=col)
                g = VGroup(ring, core)
                layer_nodes.append(g)
                all_nodes.add(g)
            node_layers.append(layer_nodes)

        # Forward weight edges (subtle) and backward gradient arrows (bright primary/emerald)
        edges_fwd = VGroup()
        back_arrows_l3 = VGroup()
        back_arrows_l2 = VGroup()
        back_arrows_l1 = VGroup()
        back_groups = [back_arrows_l1, back_arrows_l2, back_arrows_l3]

        for l_idx in range(len(node_layers) - 1):
            src_layer = node_layers[l_idx]
            dst_layer = node_layers[l_idx + 1]
            for s in src_layer:
                for d in dst_layer:
                    p_s = s.get_center()
                    p_d = d.get_center()
                    edge = Line(p_s, p_d, color=THEME.border, stroke_width=1.4, stroke_opacity=0.65)
                    edges_fwd.add(edge)
                    # Backward gradient arrow from right node -> left node
                    b_arr = Arrow(
                        p_d,
                        p_s,
                        buff=0.24,
                        color=THEME.chart_2 if l_idx == 2 else THEME.primary,
                        stroke_width=2.2,
                        tip_length=0.13,
                        stroke_opacity=0.82,
                    )
                    back_groups[l_idx].add(b_arr)

        # Layer labels neatly aligned near top/bottom inside net_card
        lbl_in = body(self.t("net_in"), font_size=15, color=THEME.chart_1, weight="SEMIBOLD")
        lbl_in.move_to(np.array([layer_xs[0], -0.45, 0.0]))
        lbl_w = body(self.t("net_hidden"), font_size=15, color=THEME.primary, weight="SEMIBOLD")
        lbl_w.move_to(np.array([(layer_xs[1] + layer_xs[2]) / 2, -0.45, 0.0]))
        lbl_err = body(self.t("net_out"), font_size=15, color=THEME.chart_8, weight="SEMIBOLD")
        lbl_err.move_to(np.array([layer_xs[3], 0.20, 0.0]))

        # Backpropagation strip inside top of net_card
        bp_txt = mono(self.t("backprop_tag"), font_size=15, color=THEME.chart_2, weight="SEMIBOLD")
        bp_txt.next_to(net_card.get_top(), DOWN, buff=0.20).set_x(net_card.get_x())

        # 3 Model cards below (Perceptron, MLP, Language Models)
        def model_card(title_str: str, desc_str: str, col: str) -> VGroup:
            c = ui_card(width=3.65, height=1.52, stroke_color=THEME.border)
            bar = RoundedRectangle(
                width=0.08,
                height=0.92,
                corner_radius=0.04,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(c.get_left(), RIGHT, buff=0.24)
            t_mob = heading(title_str, font_size=20, color=THEME.fg, weight="SEMIBOLD")
            d_mob = body(desc_str, font_size=15, color=THEME.muted_fg)
            txt = VGroup(t_mob, d_mob).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            txt.next_to(bar, RIGHT, buff=0.22)
            return VGroup(c, bar, txt)

        c_perc = model_card(self.t("m1_t"), self.t("m1_d"), THEME.chart_1)
        c_mlp = model_card(self.t("m2_t"), self.t("m2_d"), THEME.chart_2)
        c_llm = model_card(self.t("m3_t"), self.t("m3_d"), THEME.chart_4)
        models_row = VGroup(c_perc, c_mlp, c_llm).arrange(RIGHT, buff=0.32)
        models_row.move_to(DOWN * 1.85)

        with self.speak(self.t("vo10"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(net_card),
                Create(edges_fwd),
                FadeIn(all_nodes, lbl_in, lbl_w, lbl_err),
                run_time=1.0,
            )
            self.play(FadeIn(bp_txt, shift=DOWN * 0.1), run_time=0.5)
            # Backprop wave flowing right-to-left: Error -> Layer 2 -> Layer 1 -> Input
            self.play(Indicate(node_layers[3][0][0], color=THEME.chart_8, scale_factor=1.4), run_time=0.55)
            self.play(LaggedStart(*[GrowArrow(a) for a in back_arrows_l3], lag_ratio=0.08), run_time=0.75)
            self.play(LaggedStart(*[GrowArrow(a) for a in back_arrows_l2], lag_ratio=0.04), run_time=0.85)
            self.play(LaggedStart(*[GrowArrow(a) for a in back_arrows_l1], lag_ratio=0.04), run_time=0.85)

        # CTA Card
        cta_title = heading(self.t("cta_title"), font_size=27, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.14)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.2),
            height=1.4,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        act5_stage = VGroup(
            net_card,
            edges_fwd,
            all_nodes,
            lbl_in,
            lbl_w,
            lbl_err,
            bp_txt,
            back_arrows_l3,
            back_arrows_l2,
            back_arrows_l1,
            models_row,
        )

        with self.speak(self.t("vo11"), pad_after=0.75) as vo:
            self.play(
                LaggedStart(
                    FadeIn(c_perc, shift=UP * 0.18),
                    FadeIn(c_mlp, shift=UP * 0.18),
                    FadeIn(c_llm, shift=UP * 0.18),
                    lag_ratio=0.22,
                ),
                run_time=1.3,
            )
            self.wait(max(0.45, vo.remaining - 3.4))
            self.play(
                FadeOut(act5_stage, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.9,
            )

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
