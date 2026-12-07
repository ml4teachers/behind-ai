"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/backpropagation.

Explains Backpropagation in 5 crisp visual acts (~90-105s):
1. Title + Why Gradient Descent needs a slope for every weight (millions of them).
2. Clean horizontal computational graph (x -> [× w₁] -> h -> [× w₂] -> ŷ -> Loss)
   with real numbers and a Sky Forward Pass pulse.
3. Backward Pass (Chain Rule neatly organized): glowing amber/rose gradient pulses
   traveling right-to-left, multiplying local derivatives so every weight gets its
   exact share of blame.
4. Simultaneous weight update (w <- w - η · ∇w) and a second forward pass showing
   the loss shrinking by ~99% in emerald.
5. The 4-step loop that powers every neural net & LLM + CTA to the interactive lab.
"""

from __future__ import annotations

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
    MoveAlongPath,
    RoundedRectangle,
    Transform,
    VGroup,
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

SCENE_CLASS = "BackpropagationExplainer"
POSTER_AT = {"de": 62.0, "en": 62.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  ML-Grundlagen",
        "title": "Backpropagation",
        "subtitle": "Wie ein neuronales Netz aus Fehlern lernt",
        # Act 1
        "ch1": "01  ·  Das Problem",
        "net_title": "Neuronales Netz",
        "net_sub": "Jede Kante = ein Gewicht w",
        "loss_title": "Fehlerkurve L(w)",
        "loss_sub": "Gradientenabstieg braucht jede Steigung",
        "slope_lbl": "Steigung",
        "scale_badge": "Millionen bis Milliarden Gewichte",
        "naive_txt": "Jedes Gewicht einzeln testen  →  viel zu langsam",
        "bp_badge": "Backpropagation: alle Gradienten in einem Rückwärtslauf",
        "vo1": (
            "Um zu lernen, muss ein neuronales Netz jedes Gewicht anpassen. "
            "Gradientenabstieg zeigt die Richtung – aber nur, wenn wir für jedes Gewicht "
            "seine Steigung kennen."
        ),
        "vo2": (
            "Moderne Netze haben Millionen oder Milliarden Gewichte. "
            "Jedes einzeln zu testen, wäre viel zu langsam. "
            "Backpropagation liefert alle Steigungen in einem einzigen Rückwärtslauf."
        ),
        # Act 2
        "ch2": "02  ·  Der Vorwärtslauf",
        "lbl_input": "Eingabe",
        "lbl_hidden": "Versteckt",
        "lbl_pred": "Ausgabe",
        "lbl_loss": "Fehler L",
        "target_pill": "Ziel  y = 1.00",
        "fwd_tag": "Vorwärtslauf",
        "err_diff": "ŷ − y = −0.70",
        "err_loss": "L = ½(ŷ − y)² = 0.245",
        "bar_pred": "Vorhersage ŷ",
        "bar_target": "Ziel y",
        "bar_gap": "Abweichung: −0.70",
        "vo3": (
            "Schauen wir uns das an einer kleinen Kette mit zwei Gewichten an. "
            "Im Vorwärtslauf fliesst die Eingabe zwei durch w eins und w zwei – "
            "heraus kommt null Komma drei."
        ),
        "vo4": (
            "Das Ziel wäre aber eins. "
            "Die Abweichung beträgt minus null Komma sieben, der Fehler "
            "null Komma zwei vier fünf. Welches Gewicht ist daran schuld?"
        ),
        # Act 3
        "ch3": "03  ·  Der Rückwärtslauf (Kettenregel)",
        "bwd_tag": "Rückwärtslauf",
        "step_out_t": "1. Start an der Ausgabe",
        "step_w2_t": "2. Anteil von w₂",
        "step_w1_t": "3. Anteil von w₁ (tief im Netz)",
        "chain_lbl": "Kettenregel",
        "blame_w2": "∇w₂ = −0.42",
        "blame_w1": "∇w₁ = −0.70",
        "vo5": (
            "Jetzt drehen wir die Richtung um. Der Fehler startet rechts mit Steigung "
            "minus null Komma sieben. An w zwei multiplizieren wir mit h – "
            "das gibt den Gradienten minus null Komma vier zwei."
        ),
        "vo6": (
            "Das Signal fliesst weiter nach links – multipliziert mit jedem "
            "lokalen Faktor unterwegs. Per Kettenregel bekommt auch w eins tief im Netz "
            "seinen exakten Anteil: minus null Komma sieben."
        ),
        # Act 4
        "ch4": "04  ·  Alle Gewichte zugleich anpassen",
        "update_rule": "w  ←  w − η · ∇w    (η = 0.50)",
        "upd_w1_title": "Gewicht w₁ anpassen",
        "upd_w2_title": "Gewicht w₂ anpassen",
        "before_lbl": "Vorher  (ŷ = 0.30)",
        "after_lbl": "Nach 1 Schritt  (ŷ = 0.92)",
        "drop_badge": "Fehler −99 %",
        "vo7": (
            "Minus heisst: Erhöhen senkt den Fehler. "
            "Mit Lernrate null Komma fünf passen wir beide Gewichte zugleich an – "
            "w eins steigt auf null Komma sechs fünf, w zwei auf null Komma sieben eins."
        ),
        "vo8": (
            "Ein neuer Vorwärtslauf zeigt sofort den Effekt: "
            "Die Vorhersage springt von null Komma drei auf null Komma neun zwei – "
            "der Fehler schrumpft um fast neunundneunzig Prozent."
        ),
        # Act 5
        "ch5": "05  ·  Der Motor moderner KI",
        "loop_1": "1. Vorwärts",
        "loop_2": "2. Fehler",
        "loop_3": "3. Rückwärts",
        "loop_4": "4. Anpassen",
        "loop_sub": "Gleiche Kettenregel – auf jeder Skala",
        "scale_1_t": "2-2-1 Labor",
        "scale_1_d": "6 Gewichte",
        "scale_2_t": "Tiefe Netze",
        "scale_2_d": "Millionen Gewichte",
        "scale_3_t": "Sprachmodelle",
        "scale_3_d": "Milliarden Gewichte",
        "cta_title": "Probier es oben im interaktiven Netz selbst aus",
        "cta_sub": "Verstell Eingabe, Ziel & Lernrate – klick eine Kante für ihre Kettenregel.",
        "vo9": (
            "Vorwärts rechnen, Fehler messen, rückwärts Gradienten holen, Gewichte anpassen. "
            "Genau diese Schleife trainiert jedes tiefe Netz – "
            "bis hin zu Sprachmodellen mit Milliarden Parametern."
        ),
        "vo10": (
            "Probier es oben im Labor selbst aus: Verstell Eingabe, Ziel oder Lernrate "
            "und klick auf eine Kante – dann siehst du die Kettenregel live."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  ML Basics",
        "title": "Backpropagation",
        "subtitle": "How a neural network learns from errors",
        # Act 1
        "ch1": "01  ·  The Problem",
        "net_title": "Neural Network",
        "net_sub": "Every edge = a weight w",
        "loss_title": "Loss Curve L(w)",
        "loss_sub": "Gradient descent needs every slope",
        "slope_lbl": "slope",
        "scale_badge": "Millions to billions of weights",
        "naive_txt": "Testing each weight separately  →  far too slow",
        "bp_badge": "Backpropagation: all gradients in one backward pass",
        "vo1": (
            "To learn, a neural network must adjust every weight. "
            "Gradient descent shows the direction — but only if we know the slope "
            "for every single weight."
        ),
        "vo2": (
            "Modern networks have millions or billions of weights. "
            "Testing each one separately would be far too slow. "
            "Backpropagation computes all slopes in a single backward pass."
        ),
        # Act 2
        "ch2": "02  ·  The Forward Pass",
        "lbl_input": "Input",
        "lbl_hidden": "Hidden",
        "lbl_pred": "Output",
        "lbl_loss": "Loss L",
        "target_pill": "Target  y = 1.00",
        "fwd_tag": "Forward pass",
        "err_diff": "ŷ − y = −0.70",
        "err_loss": "L = ½(ŷ − y)² = 0.245",
        "bar_pred": "Prediction ŷ",
        "bar_target": "Target y",
        "bar_gap": "Error: −0.70",
        "vo3": (
            "Let's trace a tiny chain with just two weights. "
            "In the forward pass, the input two flows through w one and w two — "
            "producing zero point three."
        ),
        "vo4": (
            "The target, however, is one. "
            "That leaves an error of minus zero point seven, and a loss of "
            "zero point two four five. Which weight is to blame?"
        ),
        # Act 3
        "ch3": "03  ·  The Backward Pass (Chain Rule)",
        "bwd_tag": "Backward pass",
        "step_out_t": "1. Start at output",
        "step_w2_t": "2. Blame on w₂",
        "step_w1_t": "3. Blame on w₁ (deep inside)",
        "chain_lbl": "Chain rule",
        "blame_w2": "∇w₂ = −0.42",
        "blame_w1": "∇w₁ = −0.70",
        "vo5": (
            "Now we reverse direction. The error starts on the right with slope "
            "minus zero point seven. At w two, we multiply by h — "
            "giving a gradient of minus zero point four two."
        ),
        "vo6": (
            "The signal keeps flowing left — multiplied by each local factor "
            "along the way. By the chain rule, even w one deep inside gets its exact "
            "share of the blame: minus zero point seven."
        ),
        # Act 4
        "ch4": "04  ·  Updating All Weights at Once",
        "update_rule": "w  ←  w − η · ∇w    (η = 0.50)",
        "upd_w1_title": "Update weight w₁",
        "upd_w2_title": "Update weight w₂",
        "before_lbl": "Before  (ŷ = 0.30)",
        "after_lbl": "After 1 step  (ŷ = 0.92)",
        "drop_badge": "Loss −99 %",
        "vo7": (
            "A negative gradient means raising the weight lowers the loss. "
            "With learning rate zero point five, we update both weights at once — "
            "w one rises to zero point six five, w two to zero point seven one."
        ),
        "vo8": (
            "A fresh forward pass shows the payoff right away: "
            "the prediction jumps from zero point three to zero point nine two — "
            "cutting the loss by nearly ninety-nine percent."
        ),
        # Act 5
        "ch5": "05  ·  The Engine of Modern AI",
        "loop_1": "1. Forward",
        "loop_2": "2. Error",
        "loop_3": "3. Backward",
        "loop_4": "4. Update",
        "loop_sub": "The exact same chain rule — at every scale",
        "scale_1_t": "2-2-1 Lab",
        "scale_1_d": "6 weights",
        "scale_2_t": "Deep Nets",
        "scale_2_d": "Millions of weights",
        "scale_3_t": "Language Models",
        "scale_3_d": "Billions of weights",
        "cta_title": "Try it yourself in the interactive network above",
        "cta_sub": "Tweak inputs, target & learning rate — click any edge to see its chain rule.",
        "vo9": (
            "Compute forward, measure the error, pull gradients backward, update the weights. "
            "This exact loop trains every deep network — "
            "all the way up to language models with billions of parameters."
        ),
        "vo10": (
            "Try it yourself in the lab above: tweak inputs, target, or learning rate, "
            "and click any edge to watch the chain rule live."
        ),
    },
}


class BackpropagationExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /backpropagation (~90-105s)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_challenge()
        self._act2_forward_pass_and_loss()
        self._act3_backward_chain_rule()
        self._act4_weight_update_and_drop()
        self._act5_scaling_and_cta()

    # ------------------------------------------------------------------
    # Shared helper: computational graph nodes & weight boxes
    # ------------------------------------------------------------------
    def _make_value_node(
        self,
        center: np.ndarray,
        symbol: str,
        value_str: str,
        sub_label: str,
        stroke_color: str,
        fill_color: str | None = None,
        radius: float = 0.48,
    ) -> VGroup:
        circle = Circle(
            radius=radius,
            fill_color=fill_color or THEME.card,
            fill_opacity=0.98,
            stroke_color=stroke_color,
            stroke_width=2.4,
        ).move_to(center)
        val_txt = mono(value_str, font_size=22, color=THEME.fg, weight="BOLD").move_to(center)
        sym_txt = heading(symbol, font_size=21, color=stroke_color, weight="BOLD").next_to(
            circle, UP, buff=0.14
        )
        sub_txt = body(sub_label, font_size=15, color=THEME.muted_fg, weight="MEDIUM").next_to(
            circle, DOWN, buff=0.12
        )
        # indices: [0]=circle, [1]=val_txt, [2]=sym_txt, [3]=sub_txt
        return VGroup(circle, val_txt, sym_txt, sub_txt)

    def _make_weight_box(
        self,
        center: np.ndarray,
        name: str,
        val_str: str,
        accent: str,
    ) -> VGroup:
        top_lbl = mono(f"× {name}", font_size=16, color=accent, weight="BOLD")
        bot_val = mono(val_str, font_size=22, color=THEME.fg, weight="BOLD")
        content = VGroup(top_lbl, bot_val).arrange(DOWN, buff=0.07)
        box = RoundedRectangle(
            width=max(1.52, content.width + 0.46),
            height=0.92,
            corner_radius=0.18,
            fill_color=THEME.card,
            fill_opacity=0.98,
            stroke_color=accent,
            stroke_width=2.2,
        ).move_to(center)
        content.move_to(box.get_center())
        # indices: [0]=box, [1]=top_lbl, [2]=bot_val
        return VGroup(box, top_lbl, bot_val)

    def _build_comp_graph(self, y_pos: float = 0.55) -> dict:
        """Build the crisp horizontal chain x -> [× w₁] -> h -> [× w₂] -> ŷ -> Loss."""
        pos_x = np.array([-5.10, y_pos, 0.0])
        pos_w1 = np.array([-3.25, y_pos, 0.0])
        pos_h = np.array([-1.40, y_pos, 0.0])
        pos_w2 = np.array([0.45, y_pos, 0.0])
        pos_yhat = np.array([2.30, y_pos, 0.0])
        pos_loss = np.array([4.65, y_pos, 0.0])

        node_x = self._make_value_node(pos_x, "x", "2.0", self.t("lbl_input"), THEME.muted_fg)
        box_w1 = self._make_weight_box(pos_w1, "w₁", "0.30", THEME.chart_1)
        node_h = self._make_value_node(pos_h, "h", "?", self.t("lbl_hidden"), THEME.primary)
        box_w2 = self._make_weight_box(pos_w2, "w₂", "0.50", THEME.chart_1)
        node_yhat = self._make_value_node(pos_yhat, "ŷ", "?", self.t("lbl_pred"), THEME.primary)

        loss_title = heading(self.t("lbl_loss"), font_size=18, color=THEME.chart_8, weight="BOLD")
        loss_eq1 = mono(self.t("err_diff"), font_size=16, color=THEME.fg)
        loss_eq2 = mono("L = 0.245", font_size=20, color=THEME.chart_8, weight="BOLD")
        loss_inner = VGroup(loss_title, loss_eq1, loss_eq2).arrange(DOWN, buff=0.11)
        loss_box = ui_card(
            width=max(2.55, loss_inner.width + 0.44),
            height=1.50,
            stroke_color=THEME.chart_8,
            stroke_width=2.2,
        ).move_to(pos_loss)
        loss_inner.move_to(loss_box.get_center())
        loss_card = VGroup(loss_box, loss_title, loss_eq1, loss_eq2)

        def edge_arrow(left_mob, right_mob, color=THEME.border) -> Arrow:
            return Arrow(
                left_mob.get_right() + RIGHT * 0.04,
                right_mob.get_left() + LEFT * 0.04,
                buff=0.04,
                color=color,
                stroke_width=2.8,
                tip_length=0.16,
            )

        arr_x_w1 = edge_arrow(node_x[0], box_w1[0])
        arr_w1_h = edge_arrow(box_w1[0], node_h[0])
        arr_h_w2 = edge_arrow(node_h[0], box_w2[0])
        arr_w2_y = edge_arrow(box_w2[0], node_yhat[0])
        arr_y_l = edge_arrow(node_yhat[0], loss_box, color=THEME.chart_8)

        return {
            "node_x": node_x,
            "box_w1": box_w1,
            "node_h": node_h,
            "box_w2": box_w2,
            "node_yhat": node_yhat,
            "loss_card": loss_card,
            "arr_x_w1": arr_x_w1,
            "arr_w1_h": arr_w1_h,
            "arr_h_w2": arr_h_w2,
            "arr_w2_y": arr_w2_y,
            "arr_y_l": arr_y_l,
        }

    # ------------------------------------------------------------------
    # ACT 1: Title + Gradient Descent needs EVERY weight's slope
    # ------------------------------------------------------------------
    def _act1_title_and_challenge(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=62, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=28, color=THEME.muted_fg)
        accent_bar = RoundedRectangle(
            width=1.45,
            height=0.07,
            corner_radius=0.035,
            fill_color=THEME.primary,
            fill_opacity=1.0,
            stroke_width=0,
        )
        hero = VGroup(eyebrow, title, accent_bar, subtitle).arrange(DOWN, buff=0.28)
        hero.move_to(ORIGIN + UP * 0.15)

        self.play(
            FadeIn(eyebrow, shift=DOWN * 0.15),
            FadeIn(title, shift=UP * 0.2),
            GrowFromCenter(accent_bar),
            run_time=0.9,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Left card: Miniature 3-4-4-2 neural network
        net_card = ui_card(width=6.05, height=4.15, stroke_color=THEME.border)
        net_card.move_to(LEFT * 2.85 + UP * 0.35)
        net_title = heading(self.t("net_title"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        net_title.next_to(net_card.get_top(), DOWN, buff=0.26).align_to(net_card.get_left(), LEFT).shift(RIGHT * 0.32)
        net_sub = body(self.t("net_sub"), font_size=15, color=THEME.muted_fg)
        net_sub.next_to(net_title, DOWN, buff=0.06, aligned_edge=LEFT)
        net_div = Line(
            net_card.get_left() + RIGHT * 0.32,
            net_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.1,
        )
        net_div.set_y(net_sub.get_bottom()[1] - 0.16)
        net_div.set_x(net_card.get_x())

        layer_sizes = [3, 4, 4, 2]
        layer_xs = [-4.95, -3.55, -2.15, -0.75]
        net_center_y = 0.08
        nodes_by_layer: list[list[Dot]] = []
        all_nodes = VGroup()
        all_edges = VGroup()

        for lx, count in zip(layer_xs, layer_sizes):
            ys = np.linspace(net_center_y + 0.88, net_center_y - 0.88, count) if count > 1 else [net_center_y]
            col_nodes = []
            for ly in ys:
                n = Circle(
                    radius=0.145,
                    fill_color=THEME.card,
                    fill_opacity=1.0,
                    stroke_color=THEME.primary,
                    stroke_width=2.0,
                ).move_to(np.array([lx, ly, 0.0]))
                col_nodes.append(n)
                all_nodes.add(n)
            nodes_by_layer.append(col_nodes)

        highlight_edges = VGroup()
        for li in range(len(nodes_by_layer) - 1):
            for idx_a, na in enumerate(nodes_by_layer[li]):
                for idx_b, nb in enumerate(nodes_by_layer[li + 1]):
                    edge = Line(
                        na.get_center(),
                        nb.get_center(),
                        color=THEME.border,
                        stroke_width=1.35,
                        stroke_opacity=0.72,
                    )
                    all_edges.add(edge)
                    if (li == 0 and idx_a == 0 and idx_b == 1) or (
                        li == 1 and idx_a == 2 and idx_b == 1
                    ) or (li == 2 and idx_a == 1 and idx_b == 0):
                        highlight_edges.add(edge)

        # Little "?" slope badges floating on selected weights
        q_badges = VGroup()
        for edge in highlight_edges:
            mid = edge.get_center()
            q_txt = mono("∇?", font_size=14, color=THEME.chart_3, weight="BOLD")
            q_bg = RoundedRectangle(
                width=q_txt.width + 0.22,
                height=q_txt.height + 0.14,
                corner_radius=0.09,
                fill_color=THEME.bg,
                fill_opacity=0.95,
                stroke_color=THEME.chart_3,
                stroke_width=1.4,
            ).move_to(mid)
            q_txt.move_to(q_bg.get_center())
            q_badges.add(VGroup(q_bg, q_txt))

        # Right card: Smooth parabolic loss curve L(w) with tangent slope arrow
        loss_card = ui_card(width=5.35, height=4.15, stroke_color=THEME.border)
        loss_card.move_to(RIGHT * 3.20 + UP * 0.35)
        l_title = heading(self.t("loss_title"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        l_title.next_to(loss_card.get_top(), DOWN, buff=0.26).align_to(loss_card.get_left(), LEFT).shift(RIGHT * 0.32)
        l_sub = body(self.t("loss_sub"), font_size=15, color=THEME.muted_fg)
        l_sub.next_to(l_title, DOWN, buff=0.06, aligned_edge=LEFT)
        l_div = Line(
            loss_card.get_left() + RIGHT * 0.32,
            loss_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.1,
        )
        l_div.set_y(l_sub.get_bottom()[1] - 0.16)
        l_div.set_x(loss_card.get_x())

        # Mini axes & parabola inside right card
        cx, cy = 3.20, -0.35
        ax_x = Arrow(
            np.array([cx - 2.15, cy - 0.95, 0.0]),
            np.array([cx + 2.25, cy - 0.95, 0.0]),
            buff=0,
            color=THEME.muted_fg,
            stroke_width=1.6,
            tip_length=0.14,
        )
        ax_y = Arrow(
            np.array([cx - 1.95, cy - 1.10, 0.0]),
            np.array([cx - 1.95, cy + 1.35, 0.0]),
            buff=0,
            color=THEME.muted_fg,
            stroke_width=1.6,
            tip_length=0.14,
        )
        lbl_w = mono("w", font_size=16, color=THEME.muted_fg).next_to(ax_x.get_end(), DOWN, buff=0.08)
        lbl_l = mono("L", font_size=16, color=THEME.muted_fg).next_to(ax_y.get_end(), LEFT, buff=0.10)

        # Parabola points: y = 0.58 * u^2 shifted into card
        us = np.linspace(-1.75, 1.75, 48)
        curve_pts = [np.array([cx + u, cy - 0.65 + 0.58 * (u ** 2), 0.0]) for u in us]
        curve_segs = VGroup(
            *[
                Line(curve_pts[i], curve_pts[i + 1], color=THEME.primary, stroke_width=3.2)
                for i in range(len(curve_pts) - 1)
            ]
        )

        # Point on left slope (u = -1.15) with tangent line & downhill arrow
        u0 = -1.15
        p0 = np.array([cx + u0, cy - 0.65 + 0.58 * (u0 ** 2), 0.0])
        slope_val = 2 * 0.58 * u0  # negative slope
        tang_dir = np.array([1.0, slope_val, 0.0])
        tang_dir = tang_dir / np.linalg.norm(tang_dir)
        tangent = DashedLine(
            p0 - tang_dir * 0.85,
            p0 + tang_dir * 0.95,
            color=THEME.chart_3,
            stroke_width=2.4,
            dash_length=0.08,
        )
        step_arrow = Arrow(
            p0 + RIGHT * 0.06 + DOWN * 0.08,
            p0 + tang_dir * 0.95 + RIGHT * 0.04,
            buff=0.02,
            color=THEME.chart_2,
            stroke_width=3.6,
            tip_length=0.18,
        )
        ball = Dot(p0, radius=0.10, color=THEME.chart_3)
        slope_tag = mono(f"∂L/∂w ({self.t('slope_lbl')})", font_size=15, color=THEME.chart_3, weight="BOLD")
        slope_tag.next_to(p0, UR, buff=0.18).shift(RIGHT * 0.12)

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.28),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(net_card, net_title, net_sub, net_div, loss_card, l_title, l_sub, l_div),
                run_time=0.75,
            )
            self.play(
                LaggedStart(*[Create(e) for e in all_edges], lag_ratio=0.015),
                FadeIn(all_nodes),
                Create(ax_x),
                Create(ax_y),
                FadeIn(lbl_w, lbl_l),
                Create(curve_segs),
                run_time=1.35,
            )
            self.play(
                FadeIn(ball, scale=0.6),
                Create(tangent),
                GrowArrow(step_arrow),
                FadeIn(slope_tag, shift=UP * 0.1),
                run_time=0.95,
            )
            self.play(
                *[e.animate.set_color(THEME.chart_3).set_stroke(width=3.0, opacity=1.0) for e in highlight_edges],
                LaggedStart(*[FadeIn(b, scale=0.8) for b in q_badges], lag_ratio=0.18),
                run_time=0.95,
            )

        # Bottom banner sequence for vo2: Millions of weights -> Naive crossed out -> Backprop badge
        naive_txt = body(self.t("naive_txt"), font_size=20, color=THEME.chart_8, weight="MEDIUM")
        naive_box = ui_card(
            width=max(8.2, naive_txt.width + 0.9),
            height=0.84,
            stroke_color=THEME.chart_8,
            stroke_width=1.8,
        ).move_to(DOWN * 2.40)
        naive_txt.move_to(naive_box.get_center())
        naive_grp = VGroup(naive_box, naive_txt)

        bp_txt = heading(self.t("bp_badge"), font_size=21, color=THEME.primary, weight="SEMIBOLD")
        bp_box = ui_card(
            width=max(9.0, bp_txt.width + 0.95),
            height=0.88,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        ).move_to(DOWN * 2.40)
        bp_txt.move_to(bp_box.get_center())
        bp_grp = VGroup(bp_box, bp_txt)

        scale_pill = word_pill(self.t("scale_badge"), accent=THEME.chart_3, font_size=16, pad_x=0.24, pad_y=0.10)
        scale_pill.move_to(np.array([-2.85, -1.36, 0.0]))

        with self.speak(self.t("vo2"), pad_after=0.3) as vo:
            self.play(
                *[e.animate.set_color(THEME.chart_1).set_stroke(width=2.1, opacity=0.88) for e in all_edges],
                FadeIn(scale_pill, shift=UP * 0.15),
                run_time=0.95,
            )
            self.play(FadeIn(naive_grp, shift=UP * 0.18), run_time=0.75)
            self.wait(max(0.35, vo.remaining - 2.2))
            self.play(
                FadeOut(naive_grp, shift=UP * 0.15),
                FadeIn(bp_grp, shift=UP * 0.18),
                run_time=0.85,
            )

        self._act1_objects = VGroup(
            net_card, net_title, net_sub, net_div, all_edges, all_nodes, q_badges, scale_pill,
            loss_card, l_title, l_sub, l_div, ax_x, ax_y, lbl_w, lbl_l,
            curve_segs, tangent, step_arrow, ball, slope_tag, bp_grp,
        )

    # ------------------------------------------------------------------
    # ACT 2: Computational Graph + Forward Pass + Red Loss Card
    # ------------------------------------------------------------------
    def _act2_forward_pass_and_loss(self) -> None:
        new_chapter = top_bar(self.t("ch2"))
        self.g = self._build_comp_graph(y_pos=0.68)

        fwd_chip = word_pill(f"→  {self.t('fwd_tag')}", accent=THEME.primary, font_size=18, pad_x=0.26, pad_y=0.11)
        fwd_chip.to_corner(UR, buff=0.38)

        # Crisp calculation pills beneath w1->h and w2->yhat
        eq_h_txt = mono("2.0 × 0.30 = 0.60", font_size=18, color=THEME.primary, weight="BOLD")
        eq_h_box = ui_card(width=eq_h_txt.width + 0.44, height=0.60, stroke_color=THEME.primary, stroke_width=1.5)
        eq_h_box.move_to(np.array([-2.32, -0.78, 0.0]))
        eq_h_txt.move_to(eq_h_box.get_center())
        eq_h = VGroup(eq_h_box, eq_h_txt)

        eq_y_txt = mono("0.60 × 0.50 = 0.30", font_size=18, color=THEME.primary, weight="BOLD")
        eq_y_box = ui_card(width=eq_y_txt.width + 0.44, height=0.60, stroke_color=THEME.primary, stroke_width=1.5)
        eq_y_box.move_to(np.array([1.38, -0.78, 0.0]))
        eq_y_txt.move_to(eq_y_box.get_center())
        eq_y = VGroup(eq_y_box, eq_y_txt)

        # Glowing pulse dot for forward pass
        pulse = Dot(self.g["node_x"][0].get_center(), radius=0.11, color=THEME.primary)
        pulse_ring = Circle(radius=0.22, stroke_color=THEME.primary, stroke_width=2.5, fill_opacity=0.18, fill_color=THEME.primary).move_to(pulse.get_center())
        pulse_grp = VGroup(pulse_ring, pulse)

        val_h_filled = mono("0.60", font_size=22, color=THEME.primary, weight="BOLD").move_to(self.g["node_h"][0].get_center())
        val_y_filled = mono("0.30", font_size=22, color=THEME.primary, weight="BOLD").move_to(self.g["node_yhat"][0].get_center())

        with self.speak(self.t("vo3"), pad_after=0.35):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(
                    self.g["node_x"], self.g["box_w1"], self.g["node_h"],
                    self.g["box_w2"], self.g["node_yhat"],
                    self.g["arr_x_w1"], self.g["arr_w1_h"], self.g["arr_h_w2"], self.g["arr_w2_y"],
                    fwd_chip,
                ),
                run_time=0.95,
            )
            # Pulse segment 1: x -> w1 -> h
            self.play(FadeIn(pulse_grp, scale=0.6), run_time=0.25)
            path1 = Line(self.g["node_x"][0].get_center(), self.g["node_h"][0].get_center())
            self.play(
                MoveAlongPath(pulse_grp, path1),
                self.g["arr_x_w1"].animate.set_color(THEME.primary),
                self.g["arr_w1_h"].animate.set_color(THEME.primary),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(
                Transform(self.g["node_h"][1], val_h_filled),
                FadeIn(eq_h, shift=UP * 0.14),
                run_time=0.65,
            )
            # Pulse segment 2: h -> w2 -> yhat
            path2 = Line(self.g["node_h"][0].get_center(), self.g["node_yhat"][0].get_center())
            self.play(
                MoveAlongPath(pulse_grp, path2),
                self.g["arr_h_w2"].animate.set_color(THEME.primary),
                self.g["arr_w2_y"].animate.set_color(THEME.primary),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(
                Transform(self.g["node_yhat"][1], val_y_filled),
                FadeIn(eq_y, shift=UP * 0.14),
                FadeOut(pulse_grp),
                run_time=0.65,
            )

        # Visual error comparison bar card below the graph
        target_pill = word_pill(self.t("target_pill"), accent=THEME.chart_2, font_size=18, pad_x=0.26, pad_y=0.11)
        target_pill.next_to(self.g["loss_card"], UP, buff=0.22)

        err_panel = ui_card(width=11.4, height=1.42, stroke_color=THEME.chart_8, stroke_width=1.6)
        err_panel.move_to(DOWN * 2.18)

        bar_w = 5.6
        bar_track = RoundedRectangle(
            width=bar_w, height=0.28, corner_radius=0.14,
            fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0,
        ).align_to(err_panel.get_left() + RIGHT * 0.48, LEFT).set_y(err_panel.get_center()[1] - 0.04)

        pred_fill = RoundedRectangle(
            width=bar_w * 0.30, height=0.28, corner_radius=0.14,
            fill_color=THEME.primary, fill_opacity=1.0, stroke_width=0,
        ).align_to(bar_track, LEFT).set_y(bar_track.get_y())

        gap_bar = RoundedRectangle(
            width=bar_w * 0.70 - 0.06, height=0.22, corner_radius=0.11,
            fill_color=THEME.chart_8, fill_opacity=0.35, stroke_color=THEME.chart_8, stroke_width=1.8,
        ).align_to(bar_track, RIGHT).set_y(bar_track.get_y())

        lbl_pred_b = mono("ŷ = 0.30", font_size=16, color=THEME.primary, weight="BOLD").next_to(pred_fill, UP, buff=0.12)
        lbl_targ_b = mono("y = 1.00", font_size=16, color=THEME.chart_2, weight="BOLD").next_to(bar_track.get_right(), UP, buff=0.12).shift(LEFT * 0.32)
        lbl_gap_b = mono(self.t("bar_gap"), font_size=16, color=THEME.chart_8, weight="BOLD").next_to(gap_bar, DOWN, buff=0.11)

        loss_formula = mono(self.t("err_loss"), font_size=18, color=THEME.chart_8, weight="BOLD")
        loss_formula.move_to(
            np.array([(bar_track.get_right()[0] + err_panel.get_right()[0]) / 2.0, err_panel.get_center()[1], 0.0])
        )

        err_panel_grp = VGroup(err_panel, bar_track, pred_fill, gap_bar, lbl_pred_b, lbl_targ_b, lbl_gap_b, loss_formula)

        with self.speak(self.t("vo4"), pad_after=0.35):
            self.play(
                FadeIn(target_pill, shift=DOWN * 0.15),
                GrowArrow(self.g["arr_y_l"]),
                FadeIn(self.g["loss_card"], shift=LEFT * 0.2),
                run_time=1.0,
            )
            self.play(FadeIn(err_panel_grp, shift=UP * 0.2), run_time=0.9)
            self.play(Indicate(self.g["loss_card"][0], color=THEME.chart_8, scale_factor=1.05), run_time=0.75)

        self._act2_ephemera = VGroup(fwd_chip, eq_h, eq_y, err_panel_grp)
        self._target_pill = target_pill

    # ------------------------------------------------------------------
    # ACT 3: Backward Pass (Chain Rule organized right-to-left)
    # ------------------------------------------------------------------
    def _act3_backward_chain_rule(self) -> None:
        new_chapter = top_bar(self.t("ch3"))
        bwd_chip = word_pill(f"←  {self.t('bwd_tag')}", accent=THEME.chart_3, font_size=18, pad_x=0.26, pad_y=0.11)
        bwd_chip.to_corner(UR, buff=0.38)

        # Shift entire persistent computational graph up by +0.37 (excluding sublabels which fade out cleanly)
        sub_labels = VGroup(self.g["node_x"][3], self.g["node_h"][3], self.g["node_yhat"][3])
        graph_all = VGroup(
            self.g["node_x"][0], self.g["node_x"][1], self.g["node_x"][2],
            self.g["box_w1"],
            self.g["node_h"][0], self.g["node_h"][1], self.g["node_h"][2],
            self.g["box_w2"],
            self.g["node_yhat"][0], self.g["node_yhat"][1], self.g["node_yhat"][2],
            self.g["loss_card"],
            self.g["arr_x_w1"], self.g["arr_w1_h"], self.g["arr_h_w2"],
            self.g["arr_w2_y"], self.g["arr_y_l"], self._target_pill,
        )

        # Target shifted y coordinate for backward arrows below the chain
        # Current y = 0.68, shifted by +0.37 -> new y = 1.05
        shift_vec = UP * 0.37

        # We'll create backward arrows relative to shifted positions
        def shifted(pt: np.ndarray) -> np.ndarray:
            return pt + shift_vec

        p_loss = shifted(self.g["loss_card"][0].get_left())
        p_yhat = shifted(self.g["node_yhat"][0].get_center())
        p_w2 = shifted(self.g["box_w2"][0].get_center())
        p_h = shifted(self.g["node_h"][0].get_center())
        p_w1 = shifted(self.g["box_w1"][0].get_center())

        # Curved backward arrows arcing cleanly underneath the chain (sublabels faded out)
        bwd_l_y = CurvedArrow(
            p_loss + DOWN * 0.62 + RIGHT * 0.85,
            p_yhat + DOWN * 0.56 + RIGHT * 0.14,
            angle=-0.42,
            color=THEME.chart_5,
            stroke_width=3.6,
            tip_length=0.18,
        )
        lbl_dl_dy = mono("∂L/∂ŷ = −0.70", font_size=16, color=THEME.chart_5, weight="BOLD")
        lbl_dl_dy.next_to(bwd_l_y, DOWN, buff=0.12).shift(RIGHT * 0.22)

        bwd_y_h = CurvedArrow(
            p_yhat + DOWN * 0.56 + LEFT * 0.16,
            p_h + DOWN * 0.56 + RIGHT * 0.14,
            angle=-0.34,
            color=THEME.chart_3,
            stroke_width=3.6,
            tip_length=0.18,
        )
        lbl_dl_dh = mono("× w₂ (0.50)  →  ∂L/∂h = −0.35", font_size=15, color=THEME.chart_3, weight="BOLD")
        lbl_dl_dh.next_to(bwd_y_h, DOWN, buff=0.12).shift(LEFT * 0.18)

        # Gradient badges popping ABOVE w2 and w1
        grad_w2_pill = word_pill(self.t("blame_w2"), accent=THEME.chart_3, font_size=17, pad_x=0.22, pad_y=0.10, filled=True)
        grad_w2_pill.move_to(p_w2 + UP * 0.96)

        grad_w1_pill = word_pill(self.t("blame_w1"), accent=THEME.chart_3, font_size=17, pad_x=0.22, pad_y=0.10, filled=True)
        grad_w1_pill.move_to(p_w1 + UP * 0.96)

        # 3 clean calculation cards at y ≈ -1.25 (left-to-right ordered right-to-left visually: w1 | w2 | output)
        def make_step_card(title_str: str, line1: str, line2: str, accent: str, w: float = 3.75) -> VGroup:
            t_mob = heading(title_str, font_size=16, color=accent, weight="SEMIBOLD")
            l1 = mono(line1, font_size=15, color=THEME.muted_fg)
            l2 = mono(line2, font_size=17, color=THEME.fg, weight="BOLD")
            inner = VGroup(t_mob, l1, l2).arrange(DOWN, buff=0.09, aligned_edge=LEFT)
            c = ui_card(width=max(w, inner.width + 0.50), height=1.28, stroke_color=accent, stroke_width=1.7)
            inner.move_to(c.get_center())
            return VGroup(c, inner)

        card_out = make_step_card(
            self.t("step_out_t"),
            "∂L/∂ŷ = ŷ − y",
            "= 0.30 − 1.00 = −0.70",
            THEME.chart_5,
            w=3.55,
        )
        card_w2 = make_step_card(
            self.t("step_w2_t"),
            "∂L/∂w₂ = (∂L/∂ŷ) × h",
            "= (−0.70) × 0.60 = −0.42",
            THEME.chart_3,
            w=3.85,
        )
        card_w1 = make_step_card(
            self.t("step_w1_t"),
            "∂L/∂w₁ = (∂L/∂h) × x",
            "= (−0.35) × 2.0 = −0.70",
            THEME.chart_3,
            w=3.85,
        )
        step_cards = VGroup(card_w1, card_w2, card_out).arrange(RIGHT, buff=0.26)
        step_cards.move_to(DOWN * 1.38)

        # Chain Rule Ribbon at bottom y = -2.62
        chain_parts = VGroup(
            heading(f"{self.t('chain_lbl')}:", font_size=18, color=THEME.primary, weight="BOLD"),
            mono("∂L/∂w₁", font_size=18, color=THEME.chart_3, weight="BOLD"),
            mono("=", font_size=18, color=THEME.muted_fg),
            mono("∂L/∂ŷ", font_size=18, color=THEME.chart_5, weight="BOLD"),
            mono("×", font_size=18, color=THEME.muted_fg),
            mono("∂ŷ/∂h", font_size=18, color=THEME.chart_1, weight="BOLD"),
            mono("×", font_size=18, color=THEME.muted_fg),
            mono("∂h/∂w₁", font_size=18, color=THEME.primary, weight="BOLD"),
            mono("= (−0.70) × 0.50 × 2.0 =", font_size=17, color=THEME.muted_fg),
            mono("−0.70", font_size=19, color=THEME.chart_3, weight="BOLD"),
        ).arrange(RIGHT, buff=0.14)
        chain_box = ui_card(
            width=min(12.2, chain_parts.width + 0.64),
            height=0.76,
            stroke_color=THEME.chart_3,
            stroke_width=1.8,
        ).move_to(DOWN * 2.60)
        if chain_parts.width > chain_box.width - 0.4:
            chain_parts.scale_to_fit_width(chain_box.width - 0.45)
        chain_parts.move_to(chain_box.get_center())
        chain_ribbon = VGroup(chain_box, chain_parts)

        # Glowing amber backward pulse
        b_pulse = Dot(p_loss, radius=0.11, color=THEME.chart_5)
        b_ring = Circle(radius=0.22, stroke_color=THEME.chart_5, stroke_width=2.5, fill_opacity=0.2, fill_color=THEME.chart_5).move_to(p_loss)
        b_pulse_grp = VGroup(b_ring, b_pulse)

        with self.speak(self.t("vo5"), pad_after=0.25):
            self.play(
                FadeOut(self._act2_ephemera, shift=DOWN * 0.15),
                FadeOut(sub_labels, shift=DOWN * 0.12),
                Transform(self.chapter, new_chapter),
                graph_all.animate.shift(shift_vec),
                FadeIn(bwd_chip),
                run_time=0.85,
            )
            # Step 1: Loss -> yhat
            self.play(
                Create(bwd_l_y),
                FadeIn(lbl_dl_dy, shift=DOWN * 0.1),
                FadeIn(card_out, shift=UP * 0.16),
                run_time=1.05,
            )
            # Step 2: yhat -> w2
            b_pulse_grp.move_to(p_yhat)
            self.play(FadeIn(b_pulse_grp, scale=0.6), run_time=0.2)
            self.play(
                MoveAlongPath(b_pulse_grp, Line(p_yhat, p_w2)),
                self.g["box_w2"][0].animate.set_stroke(color=THEME.chart_3, width=3.0),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(
                FadeIn(grad_w2_pill, shift=UP * 0.14),
                FadeIn(card_w2, shift=UP * 0.16),
                run_time=0.85,
            )

        with self.speak(self.t("vo6"), pad_after=0.45):
            # Step 3: Continue right-to-left past w2 to h, then to w1
            self.play(
                Create(bwd_y_h),
                FadeIn(lbl_dl_dh, shift=DOWN * 0.1),
                b_pulse.animate.set_color(THEME.chart_3),
                b_ring.animate.set_stroke(color=THEME.chart_3).set_fill(color=THEME.chart_3, opacity=0.2),
                MoveAlongPath(b_pulse_grp, Line(p_w2, p_h)),
                self.g["node_h"][0].animate.set_stroke(color=THEME.chart_3, width=3.0),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(
                MoveAlongPath(b_pulse_grp, Line(p_h, p_w1)),
                self.g["box_w1"][0].animate.set_stroke(color=THEME.chart_3, width=3.0),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(
                FadeOut(b_pulse_grp),
                FadeIn(grad_w1_pill, shift=UP * 0.14),
                FadeIn(card_w1, shift=UP * 0.16),
                run_time=0.85,
            )
            self.play(FadeIn(chain_ribbon, shift=UP * 0.18), run_time=0.85)

        self._act3_ephemera = VGroup(
            bwd_chip, bwd_l_y, lbl_dl_dy, bwd_y_h, lbl_dl_dh,
            step_cards, chain_ribbon,
        )
        self._grad_pills = VGroup(grad_w1_pill, grad_w2_pill)

    # ------------------------------------------------------------------
    # ACT 4: Simultaneous Weight Update + Second Forward Pass
    # ------------------------------------------------------------------
    def _act4_weight_update_and_drop(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        rule_pill = word_pill(self.t("update_rule"), accent=THEME.chart_2, font_size=17, pad_x=0.26, pad_y=0.11)
        rule_pill.to_corner(UR, buff=0.38)

        # Two crisp side-by-side update cards at y = -0.82
        def make_update_card(title_str: str, eq_str: str, new_val: str) -> VGroup:
            t_mob = heading(title_str, font_size=18, color=THEME.chart_2, weight="SEMIBOLD")
            eq_mob = mono(eq_str, font_size=17, color=THEME.muted_fg)
            res_mob = mono(new_val, font_size=22, color=THEME.chart_2, weight="BOLD")
            inner = VGroup(t_mob, eq_mob, res_mob).arrange(DOWN, buff=0.11)
            c = ui_card(width=max(5.25, inner.width + 0.65), height=1.52, stroke_color=THEME.chart_2, stroke_width=1.8)
            inner.move_to(c.get_center())
            return VGroup(c, inner)

        upd_w1_card = make_update_card(
            self.t("upd_w1_title"),
            "0.30 − 0.50 × (−0.70)",
            "w₁ = 0.65  (↑ +0.35)",
        )
        upd_w2_card = make_update_card(
            self.t("upd_w2_title"),
            "0.50 − 0.50 × (−0.42)",
            "w₂ = 0.71  (↑ +0.21)",
        )
        upd_cards = VGroup(upd_w1_card, upd_w2_card).arrange(RIGHT, buff=0.55)
        upd_cards.move_to(DOWN * 1.15)

        new_w1_val = mono("0.65", font_size=22, color=THEME.chart_2, weight="BOLD").move_to(self.g["box_w1"][2].get_center())
        new_w2_val = mono("0.71", font_size=22, color=THEME.chart_2, weight="BOLD").move_to(self.g["box_w2"][2].get_center())

        with self.speak(self.t("vo7"), pad_after=0.25):
            self.play(
                FadeOut(self._act3_ephemera, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                self.g["node_h"][0].animate.set_stroke(color=THEME.primary, width=2.4),
                FadeIn(rule_pill),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(upd_w1_card, shift=UP * 0.18),
                    FadeIn(upd_w2_card, shift=UP * 0.18),
                    lag_ratio=0.22,
                ),
                run_time=1.05,
            )
            # Simultaneously nudge BOTH weights on the graph!
            self.play(
                Transform(self.g["box_w1"][2], new_w1_val),
                Transform(self.g["box_w2"][2], new_w2_val),
                self.g["box_w1"][0].animate.set_stroke(color=THEME.chart_2, width=3.0),
                self.g["box_w2"][0].animate.set_stroke(color=THEME.chart_2, width=3.0),
                self.g["box_w1"][1].animate.set_color(THEME.chart_2),
                self.g["box_w2"][1].animate.set_color(THEME.chart_2),
                FadeOut(self._grad_pills, shift=UP * 0.15),
                run_time=1.15,
            )

        # Second Forward Pass + dramatic Before/After Loss comparison bar card
        comp_card = ui_card(width=11.4, height=1.82, stroke_color=THEME.chart_2, stroke_width=1.8)
        comp_card.move_to(DOWN * 1.62)

        # Row 1: Before (red)
        bar_max_w = 4.65
        before_lbl = body(self.t("before_lbl"), font_size=17, color=THEME.muted_fg, weight="MEDIUM")
        before_track = RoundedRectangle(width=bar_max_w, height=0.26, corner_radius=0.13, fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0)
        before_fill = RoundedRectangle(width=bar_max_w * 0.96, height=0.26, corner_radius=0.13, fill_color=THEME.chart_8, fill_opacity=0.9, stroke_width=0)
        before_val = mono("L = 0.245", font_size=17, color=THEME.chart_8, weight="BOLD")

        # Row 2: After 1 step (emerald)
        after_lbl = heading(self.t("after_lbl"), font_size=17, color=THEME.fg, weight="SEMIBOLD")
        after_track = RoundedRectangle(width=bar_max_w, height=0.26, corner_radius=0.13, fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0)
        after_fill_start = RoundedRectangle(width=bar_max_w * 0.96, height=0.26, corner_radius=0.13, fill_color=THEME.chart_8, fill_opacity=0.9, stroke_width=0)
        after_fill_end = RoundedRectangle(width=0.22, height=0.26, corner_radius=0.11, fill_color=THEME.chart_2, fill_opacity=1.0, stroke_width=0)
        after_val = mono("L = 0.003", font_size=18, color=THEME.chart_2, weight="BOLD")

        # Position cleanly inside comp_card with generous label/bar separation
        row_x_lbl = comp_card.get_left()[0] + 0.36
        row_x_bar = comp_card.get_center()[0] + 0.85
        y_row1 = comp_card.get_center()[1] + 0.38
        y_row2 = comp_card.get_center()[1] - 0.38

        before_lbl.move_to(np.array([row_x_lbl, y_row1, 0.0]), aligned_edge=LEFT)
        before_track.move_to(np.array([row_x_bar, y_row1, 0.0]))
        before_fill.align_to(before_track, LEFT).set_y(y_row1)
        before_val.next_to(before_track, RIGHT, buff=0.30)

        after_lbl.move_to(np.array([row_x_lbl, y_row2, 0.0]), aligned_edge=LEFT)
        after_track.move_to(np.array([row_x_bar, y_row2, 0.0]))
        after_fill_start.align_to(after_track, LEFT).set_y(y_row2)
        after_fill_end.align_to(after_track, LEFT).set_y(y_row2)
        after_val.next_to(after_track, RIGHT, buff=0.30)

        drop_pill = word_pill(self.t("drop_badge"), accent=THEME.chart_2, font_size=16, pad_x=0.20, pad_y=0.08, filled=True)
        drop_pill.next_to(after_fill_end, RIGHT, buff=0.24)

        # Updated values on the computational graph
        h_new_txt = mono("1.30", font_size=22, color=THEME.chart_2, weight="BOLD").move_to(self.g["node_h"][0].get_center())
        y_new_txt = mono("0.92", font_size=22, color=THEME.chart_2, weight="BOLD").move_to(self.g["node_yhat"][0].get_center())
        loss_eq1_new = mono("ŷ − y = −0.08", font_size=16, color=THEME.fg).move_to(self.g["loss_card"][2].get_center())
        loss_eq2_new = mono("L = 0.003", font_size=20, color=THEME.chart_2, weight="BOLD").move_to(self.g["loss_card"][3].get_center())

        em_pulse = Dot(self.g["node_x"][0].get_center(), radius=0.11, color=THEME.chart_2)
        em_ring = Circle(radius=0.22, stroke_color=THEME.chart_2, stroke_width=2.5, fill_opacity=0.2, fill_color=THEME.chart_2).move_to(em_pulse.get_center())
        em_pulse_grp = VGroup(em_ring, em_pulse)

        with self.speak(self.t("vo8"), pad_after=0.35):
            self.play(
                FadeOut(upd_cards, shift=UP * 0.15),
                FadeIn(comp_card, before_lbl, before_track, before_fill, before_val, after_lbl, after_track, after_fill_start),
                run_time=0.75,
            )
            # Second forward pass pulse in emerald
            self.play(FadeIn(em_pulse_grp, scale=0.6), run_time=0.2)
            self.play(
                MoveAlongPath(em_pulse_grp, Line(self.g["node_x"][0].get_center(), self.g["node_h"][0].get_center())),
                self.g["arr_x_w1"].animate.set_color(THEME.chart_2),
                self.g["arr_w1_h"].animate.set_color(THEME.chart_2),
                run_time=0.85,
                rate_func=smooth,
            )
            self.play(
                Transform(self.g["node_h"][1], h_new_txt),
                self.g["node_h"][0].animate.set_stroke(color=THEME.chart_2, width=2.8),
                run_time=0.45,
            )
            self.play(
                MoveAlongPath(em_pulse_grp, Line(self.g["node_h"][0].get_center(), self.g["node_yhat"][0].get_center())),
                self.g["arr_h_w2"].animate.set_color(THEME.chart_2),
                self.g["arr_w2_y"].animate.set_color(THEME.chart_2),
                run_time=0.85,
                rate_func=smooth,
            )
            self.play(
                FadeOut(em_pulse_grp),
                Transform(self.g["node_yhat"][1], y_new_txt),
                self.g["node_yhat"][0].animate.set_stroke(color=THEME.chart_2, width=2.8),
                self.g["arr_y_l"].animate.set_color(THEME.chart_2),
                self.g["loss_card"][0].animate.set_stroke(color=THEME.chart_2, width=2.6),
                self.g["loss_card"][1].animate.set_color(THEME.chart_2),
                Transform(self.g["loss_card"][2], loss_eq1_new),
                Transform(self.g["loss_card"][3], loss_eq2_new),
                run_time=0.85,
            )
            # Dramatically shrink the loss bar into emerald!
            self.play(
                Transform(after_fill_start, after_fill_end),
                FadeIn(after_val, shift=LEFT * 0.12),
                FadeIn(drop_pill, shift=LEFT * 0.15),
                run_time=0.95,
                rate_func=smooth,
            )

        self._act4_objects = VGroup(
            self.g["node_x"][0], self.g["node_x"][1], self.g["node_x"][2],
            self.g["box_w1"],
            self.g["node_h"][0], self.g["node_h"][1], self.g["node_h"][2],
            self.g["box_w2"],
            self.g["node_yhat"][0], self.g["node_yhat"][1], self.g["node_yhat"][2],
            self.g["loss_card"],
            self.g["arr_x_w1"], self.g["arr_w1_h"], self.g["arr_h_w2"],
            self.g["arr_w2_y"], self.g["arr_y_l"], self._target_pill,
            rule_pill, comp_card, before_lbl, before_track, before_fill, before_val,
            after_lbl, after_track, after_fill_start, after_val, drop_pill,
        )

    # ------------------------------------------------------------------
    # ACT 5: The 4-Step Loop at Every Scale + CTA to Interactive Lab
    # ------------------------------------------------------------------
    def _act5_scaling_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Top row: 4-step training loop matching BackpropLab's 4 tabs
        p1 = word_pill(self.t("loop_1"), accent=THEME.primary, font_size=21, pad_x=0.30, pad_y=0.14)
        p2 = word_pill(self.t("loop_2"), accent=THEME.chart_8, font_size=21, pad_x=0.30, pad_y=0.14)
        p3 = word_pill(self.t("loop_3"), accent=THEME.chart_3, font_size=21, pad_x=0.30, pad_y=0.14)
        p4 = word_pill(self.t("loop_4"), accent=THEME.chart_2, font_size=21, pad_x=0.30, pad_y=0.14)
        loop_pills = VGroup(p1, p2, p3, p4).arrange(RIGHT, buff=0.62)
        loop_pills.move_to(UP * 1.48)

        la1 = Arrow(p1.get_right(), p2.get_left(), buff=0.10, color=THEME.muted_fg, stroke_width=2.4, tip_length=0.15)
        la2 = Arrow(p2.get_right(), p3.get_left(), buff=0.10, color=THEME.muted_fg, stroke_width=2.4, tip_length=0.15)
        la3 = Arrow(p3.get_right(), p4.get_left(), buff=0.10, color=THEME.muted_fg, stroke_width=2.4, tip_length=0.15)
        loop_back = CurvedArrow(
            p4.get_bottom() + DOWN * 0.08,
            p1.get_bottom() + DOWN * 0.08,
            angle=-0.20,
            color=THEME.primary,
            stroke_width=2.2,
            tip_length=0.15,
        )
        loop_sub = body(self.t("loop_sub"), font_size=18, color=THEME.muted_fg, weight="MEDIUM")
        loop_sub.next_to(loop_back, DOWN, buff=0.14)

        # Bottom row: 3 scaling cards with mini network icons inside
        def scale_card(title_str: str, desc_str: str, col: str, layer_counts: list[int]) -> VGroup:
            c = ui_card(width=3.68, height=2.28, stroke_color=THEME.border, stroke_width=1.6)
            bar = RoundedRectangle(
                width=0.08, height=0.58, corner_radius=0.04,
                fill_color=col, fill_opacity=1.0, stroke_width=0,
            ).next_to(c.get_top(), DOWN, buff=0.22).align_to(c.get_left(), LEFT).shift(RIGHT * 0.24)
            t_mob = heading(title_str, font_size=20, color=THEME.fg, weight="SEMIBOLD")
            d_mob = mono(desc_str, font_size=15, color=col, weight="BOLD")
            txt = VGroup(t_mob, d_mob).arrange(DOWN, buff=0.06, aligned_edge=LEFT)
            txt.next_to(bar, RIGHT, buff=0.18).align_to(bar, UP)

            # Mini neural net graphic in lower half of card
            net_g = VGroup()
            xs = np.linspace(-1.15, 1.15, len(layer_counts))
            cols_nodes: list[list[Dot]] = []
            for lx, cnt in zip(xs, layer_counts):
                ys = np.linspace(0.36, -0.36, cnt) if cnt > 1 else [0.0]
                col_n = [Dot(np.array([lx, ly, 0.0]), radius=0.055 if cnt <= 4 else 0.042, color=col) for ly in ys]
                cols_nodes.append(col_n)
            for li in range(len(cols_nodes) - 1):
                for na in cols_nodes[li]:
                    for nb in cols_nodes[li + 1]:
                        net_g.add(Line(na.get_center(), nb.get_center(), color=col, stroke_width=0.85, stroke_opacity=0.42))
            for col_n in cols_nodes:
                for n in col_n:
                    net_g.add(n)
            net_g.move_to(c.get_center() + DOWN * 0.48)
            return VGroup(c, bar, txt, net_g)

        sc1 = scale_card(self.t("scale_1_t"), self.t("scale_1_d"), THEME.primary, [2, 2, 1])
        sc2 = scale_card(self.t("scale_2_t"), self.t("scale_2_d"), THEME.chart_3, [3, 4, 4, 3])
        sc3 = scale_card(self.t("scale_3_t"), self.t("scale_3_d"), THEME.chart_2, [4, 5, 5, 5, 4])
        scales = VGroup(sc1, sc2, sc3).arrange(RIGHT, buff=0.32)
        scales.move_to(DOWN * 1.48)

        with self.speak(self.t("vo9"), pad_after=0.25):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(p1, shift=UP * 0.16),
                    GrowArrow(la1),
                    FadeIn(p2, shift=UP * 0.16),
                    GrowArrow(la2),
                    FadeIn(p3, shift=UP * 0.16),
                    GrowArrow(la3),
                    FadeIn(p4, shift=UP * 0.16),
                    lag_ratio=0.14,
                ),
                run_time=1.85,
            )
            self.play(Create(loop_back), FadeIn(loop_sub), run_time=0.85)
            self.play(
                LaggedStart(
                    FadeIn(sc1, shift=UP * 0.2),
                    FadeIn(sc2, shift=UP * 0.2),
                    FadeIn(sc3, shift=UP * 0.2),
                    lag_ratio=0.22,
                ),
                run_time=1.45,
            )

        # CTA card matching behind-ai.ch embeddings.py finale
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=min(11.8, max(9.8, cta_txt.width + 1.1)),
            height=1.45,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        if cta_txt.width > cta_box.width - 0.7:
            cta_txt.scale_to_fit_width(cta_box.width - 0.75)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        act5_all = VGroup(loop_pills, la1, la2, la3, loop_back, loop_sub, scales)

        with self.speak(self.t("vo10"), pad_after=0.55) as vo:
            self.play(
                FadeOut(act5_all, shift=UP * 0.22),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )
            self.wait(max(0.4, vo.remaining - 0.4))

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.65)
