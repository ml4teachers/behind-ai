"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/mlp.

Covers:
1. Title + Why a single perceptron fails on XOR (no single straight line works).
2. The Hidden Layer (2 -> 4 -> 1): glowing forward pulses, individual hidden cuts
   combining into a curved XOR boundary, plus backpropagation error flow.
3. Why Non-Linearity matters: tanh (smooth S-curve) vs. ReLU (crisp kink at 0).
4. Overfitting vs. Generalization on the noisy dataset (3 neurons vs. 8 neurons,
   filled training dots vs. hollow test rings).
5. Same core machine from XOR to LLMs + interactive MLP Lab CTA.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from manim import (
    DL,
    DOWN,
    DR,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    UR,
    Arrow,
    Axes,
    Circle,
    Create,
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
    NumberPlane,
    Polygon,
    RoundedRectangle,
    Transform,
    VGroup,
    VMobject,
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

SCENE_CLASS = "MlpExplainer"
POSTER_AT = {"de": 43.0, "en": 40.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  ML-Grundlagen",
        "title": "Das MLP: XOR lösen",
        "subtitle": "Wie geschichtete Neuronen krumme Grenzen lernen",
        # Act 1: XOR problem
        "ch1": "01  ·  Das XOR-Problem",
        "a1_card_title": "Einzelnes Perzeptron",
        "a1_card_sub": "Zieht genau eine gerade Linie",
        "a1_cls1": "Klasse 1  (genau eines)",
        "a1_cls0": "Klasse 0  (beide gleich)",
        "a1_try": "Suche gerade Linie …",
        "a1_fail": "3 / 4  ·  mit einer Linie unmöglich",
        "vo1": (
            "Ein einzelnes Perzeptron zieht genau eine gerade Linie. "
            "Doch bei XOR – also genau eines von beidem – liegen die blauen "
            "und gelben Punkte über Kreuz."
        ),
        "vo2": (
            "Egal wie man die Gerade dreht oder verschiebt: "
            "Mindestens ein Punkt bleibt immer auf der falschen Seite. "
            "Für dieses Problem braucht es mehr als ein einzelnes Neuron."
        ),
        # Act 2: Hidden layer + Backprop
        "ch2": "02  ·  Die versteckte Schicht",
        "a2_net_title": "Netzwerk  (2 → 4 → 1)",
        "a2_net_sub": "Jedes Neuron zieht seinen Schnitt",
        "a2_in": "Eingabe",
        "a2_hid": "Versteckt",
        "a2_out": "Ausgabe",
        "a2_plane_title": "Entscheidungsfläche",
        "a2_solved": "4 / 4 getrennt ✓",
        "a2_bp_tag": "Backpropagation passt alle Gewichte an",
        "vo3": (
            "Die Lösung heisst versteckte Schicht. Zwischen Eingabe und Ausgabe "
            "schalten wir vier versteckte Neuronen. Jedes davon ist selbst ein kleines "
            "Perzeptron und zieht eine eigene gerade Trennlinie."
        ),
        "vo4": (
            "Die Ausgabeschicht kombiniert ihre Antworten zu einer gekrümmten Grenze – "
            "und trennt XOR mühelos. Per Backpropagation wandert der Fehler rückwärts "
            "durch alle Schichten und feilt an jedem Gewicht."
        ),
        # Act 3: Non-linearity (tanh vs ReLU)
        "ch3": "03  ·  Aktivierung: tanh vs. ReLU",
        "a3_tanh_badge": "Glatte S-Kurve",
        "a3_tanh_note": "Runde, weiche Grenzen",
        "a3_relu_badge": "Knick bei 0",
        "a3_relu_note": "Stückweise gerade Grenzen",
        "a3_lin_lbl": "Ohne Knick = nur gerade",
        "a3_insight": "Erst die Nichtlinearität lässt das Netz den Raum krümmen",
        "vo5": (
            "Warum braucht jedes Neuron eine Aktivierungsfunktion? "
            "Würde man nur gewichtete Summen stapeln, bliebe alles eine einzige Gerade. "
            "Erst die Quetschfunktion biegt den Raum."
        ),
        "vo6": (
            "tanh presst Werte sanft in eine S-Kurve und erzeugt runde Grenzen. "
            "ReLU kappt alles unter null mit einem scharfen Knick – das ergibt "
            "stückweise gerade Grenzen und ist heute der Standard."
        ),
        # Act 4: Overfitting vs Generalization
        "ch4": "04  ·  Überanpassung vs. Generalisierung",
        "a4_leg_train": "Training (gefüllt)",
        "a4_leg_test": "Test (hohler Ring)",
        "a4_small_title": "3 Neuronen",
        "a4_small_badge": "Generalisiert",
        "a4_small_stat": "Training 86 %  ·  Test 100 %",
        "a4_big_title": "8 Neuronen",
        "a4_big_badge": "Überanpassung",
        "a4_big_stat": "Training 100 %  ·  Test 63 %",
        "vo7": (
            "Mehr Neuronen sind aber nicht automatisch besser. "
            "Beim Datensatz Rauschen sind gefüllte Punkte die Trainingsdaten und "
            "hohle Ringe ungesehene Testpunkte. Drei Neuronen ziehen eine glatte Regel "
            "und treffen alle Testringe."
        ),
        "vo8": (
            "Mit acht Neuronen schlängelt sich die Grenze um jeden einzelnen Ausreisser. "
            "Das Netz lernt das Rauschen auswendig – Training perfekt, Test schwach. "
            "Genau diese Überanpassung ist die zentrale Abwägung im Machine Learning."
        ),
        # Act 5: From XOR to LLMs + CTA
        "ch5": "05  ·  Vom XOR-Netz zum Sprachmodell",
        "a5_s1_t": "XOR-MLP",
        "a5_s1_d": "2 → 4 → 1\nGekrümmte Grenze",
        "a5_s2_t": "Zeichen-Netz",
        "a5_s2_d": "Embeddings + Softmax\nNächster Buchstabe",
        "a5_s3_t": "Sprachmodell",
        "a5_s3_d": "Milliarden Gewichte\nTiefe Schichten",
        "a5_formula": "∑ Gewichtete Summe   →   Aktivierung   →   Schichten   →   Backprop",
        "cta_title": "Probier es oben im MLP-Labor selbst aus",
        "cta_sub": "Teste XOR oder Rauschen, ändere die Neuronenzahl und schalte tanh ↔ ReLU um.",
        "cta_chip_1": "XOR · Kreis · Rauschen",
        "cta_chip_2": "2 … 8 Neuronen",
        "cta_chip_3": "tanh ↔ ReLU",
        "vo9": (
            "Gewichtete Summen, eine Aktivierung, in Schichten gestapelt und per Backprop "
            "trainiert – mehr braucht es im Kern nicht. Vom kleinen XOR-Netz bis zum "
            "Sprachmodell arbeitet dieselbe Maschine, nur viel grösser."
        ),
        "vo10": (
            "Probier es oben im MLP-Labor gleich selbst aus: Wähle XOR oder Rauschen, "
            "verändere die Neuronenzahl und schalte zwischen tanh und ReLU um."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  ML Basics",
        "title": "The MLP: Solving XOR",
        "subtitle": "How layered neurons learn curved boundaries",
        # Act 1: XOR problem
        "ch1": "01  ·  The XOR Problem",
        "a1_card_title": "Single Perceptron",
        "a1_card_sub": "Draws exactly one straight line",
        "a1_cls1": "Class 1  (exactly one)",
        "a1_cls0": "Class 0  (both equal)",
        "a1_try": "Searching straight line …",
        "a1_fail": "3 / 4  ·  impossible with one line",
        "vo1": (
            "A single perceptron draws exactly one straight line. "
            "Yet in XOR — meaning exactly one of the two — the blue "
            "and amber points sit crosswise."
        ),
        "vo2": (
            "No matter how you rotate or shift that straight line, "
            "at least one point always ends up on the wrong side. "
            "Solving this takes more than a single neuron."
        ),
        # Act 2: Hidden layer + Backprop
        "ch2": "02  ·  The Hidden Layer",
        "a2_net_title": "Network  (2 → 4 → 1)",
        "a2_net_sub": "Each neuron draws its own cut",
        "a2_in": "Input",
        "a2_hid": "Hidden",
        "a2_out": "Output",
        "a2_plane_title": "Decision Surface",
        "a2_solved": "4 / 4 separated ✓",
        "a2_bp_tag": "Backpropagation updates every weight",
        "vo3": (
            "The solution is a hidden layer. Between input and output, "
            "we place four hidden neurons. Each one acts like a mini-perceptron, "
            "drawing its own straight dividing line."
        ),
        "vo4": (
            "The output layer combines their answers into a curved boundary — "
            "separating XOR cleanly. Through backpropagation, the error flows backward "
            "across every layer, nudging all weights toward a better fit."
        ),
        # Act 3: Non-linearity (tanh vs ReLU)
        "ch3": "03  ·  Activation: tanh vs. ReLU",
        "a3_tanh_badge": "Smooth S-curve",
        "a3_tanh_note": "Smooth, rounded boundaries",
        "a3_relu_badge": "Kink at 0",
        "a3_relu_note": "Piecewise-straight boundaries",
        "a3_lin_lbl": "No bend = stays straight",
        "a3_insight": "Non-linearity is what lets the network bend space",
        "vo5": (
            "Why does every neuron need an activation function? "
            "Stacking weighted sums alone only produces another straight line. "
            "It takes a non-linear bend to curve space."
        ),
        "vo6": (
            "tanh squashes values into a smooth S-curve, creating rounded boundaries. "
            "ReLU zeroes out negatives with a crisp kink at zero — making piecewise-straight "
            "boundaries, and it's today's default."
        ),
        # Act 4: Overfitting vs Generalization
        "ch4": "04  ·  Overfitting vs. Generalization",
        "a4_leg_train": "Train (filled)",
        "a4_leg_test": "Test (hollow ring)",
        "a4_small_title": "3 Neurons",
        "a4_small_badge": "Generalizes",
        "a4_small_stat": "Train 86 %  ·  Test 100 %",
        "a4_big_title": "8 Neurons",
        "a4_big_badge": "Overfitting",
        "a4_big_stat": "Train 100 %  ·  Test 63 %",
        "vo7": (
            "More neurons are not automatically better. "
            "In the noisy dataset, filled dots are training data and hollow rings are "
            "unseen test points. Three neurons draw a smooth rule and nail every test ring."
        ),
        "vo8": (
            "With eight neurons, the boundary twists wildly around every noisy outlier. "
            "It memorizes the noise instead of the rule — perfect on training, weak on test. "
            "That overfitting trade-off sits behind all of machine learning."
        ),
        # Act 5: From XOR to LLMs + CTA
        "ch5": "05  ·  From XOR to Language Models",
        "a5_s1_t": "XOR MLP",
        "a5_s1_d": "2 → 4 → 1\nCurved boundary",
        "a5_s2_t": "Next-Letter Net",
        "a5_s2_d": "Embeddings + Softmax\nNext character",
        "a5_s3_t": "Language Model",
        "a5_s3_d": "Billions of weights\nDeep layers",
        "a5_formula": "∑ Weighted Sum   →   Activation   →   Layers   →   Backprop",
        "cta_title": "Try it yourself in the MLP Lab above",
        "cta_sub": "Switch between XOR and Noise, vary neuron count, and toggle tanh ↔ ReLU.",
        "cta_chip_1": "XOR · Circle · Noise",
        "cta_chip_2": "2 … 8 Neurons",
        "cta_chip_3": "tanh ↔ ReLU",
        "vo9": (
            "Weighted sums, a non-linear activation, stacked in layers and learned by "
            "backpropagation — that's the entire engine. From a tiny XOR network to "
            "modern language models, it's the exact same machine, only vastly larger."
        ),
        "vo10": (
            "Try it yourself in the MLP Lab right above: test XOR or the noisy dataset, "
            "adjust the hidden neurons, and toggle between tanh and ReLU."
        ),
    },
}


def _status_pill(label: str, accent: str, font_size: float = 16) -> VGroup:
    """Compact dynamic-width status badge."""
    txt = heading(label, font_size=font_size, color=accent, weight="SEMIBOLD")
    box = RoundedRectangle(
        width=txt.width + 0.36,
        height=txt.height + 0.18,
        corner_radius=0.14,
        fill_color=accent,
        fill_opacity=0.14,
        stroke_color=accent,
        stroke_width=1.4,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def _clipped_line_endpoints(
    a: float, b: float, c: float, lo: float, hi: float
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Intersect a*x + b*y + c = 0 with square [lo, hi]^2."""
    corners = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)]
    pts: list[tuple[float, float]] = []
    for i in range(4):
        px, py = corners[i]
        qx, qy = corners[(i + 1) % 4]
        fp = a * px + b * py + c
        fq = a * qx + b * qy + c
        if (fp > 0) != (fq > 0) and fp != fq:
            t = fp / (fp - fq)
            pts.append((px + t * (qx - px), py + t * (qy - py)))
    if len(pts) < 2:
        return None
    return pts[0], pts[1]


class MlpExplainer(BehindAIScene):
    """Studio-grade 5-act bilingual explainer video for /mlp (~95s)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_xor_problem()
        self._act2_hidden_layer_and_backprop()
        self._act3_nonlinear_activations()
        self._act4_overfitting_vs_generalization()
        self._act5_scale_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Why a single perceptron fails on XOR
    # ------------------------------------------------------------------
    def _act1_title_and_xor_problem(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=58, color=THEME.fg)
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
        self.wait(0.4)

        self.chapter = top_bar(self.t("ch1"))

        # Left XOR coordinate card + plane
        plane_card = ui_card(width=5.85, height=4.85)
        plane_card.move_to(LEFT * 2.75 + DOWN * 0.18)

        plane = NumberPlane(
            x_range=[-0.35, 1.35, 0.5],
            y_range=[-0.35, 1.35, 0.5],
            x_length=4.75,
            y_length=4.05,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.4,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.4,
                "stroke_opacity": 0.65,
            },
        ).move_to(plane_card.get_center() + UP * 0.06 + RIGHT * 0.05)

        x_lbl = mono("x₁", font_size=18, color=THEME.muted_fg).next_to(
            plane.c2p(1.26, 0), UP, buff=0.14
        )
        y_lbl = mono("x₂", font_size=18, color=THEME.muted_fg).next_to(
            plane.c2p(0, 1.24), RIGHT, buff=0.14
        )

        # 4 XOR corner points
        xor_spec = [
            ((0.0, 0.0), 0, THEME.chart_3, "(0, 0)", DL),
            ((1.0, 1.0), 0, THEME.chart_3, "(1, 1)", UR),
            ((0.0, 1.0), 1, THEME.chart_1, "(0, 1)", UL),
            ((1.0, 0.0), 1, THEME.chart_1, "(1, 0)", DR),
        ]
        xor_nodes = VGroup()
        dot_map: dict[tuple[float, float], Dot] = {}
        for (gx, gy), cls, col, coord_str, dvec in xor_spec:
            pos = plane.c2p(gx, gy)
            glow = Circle(
                radius=0.22,
                fill_color=col,
                fill_opacity=0.18,
                stroke_width=0,
            ).move_to(pos)
            dot = Dot(pos, radius=0.125, color=col)
            lbl = mono(coord_str, font_size=16, color=THEME.muted_fg)
            lbl.next_to(dot, dvec, buff=0.12)
            xor_nodes.add(VGroup(glow, dot, lbl))
            dot_map[(gx, gy)] = dot

        # Right explanation card
        info_card = ui_card(width=5.15, height=4.85)
        info_card.move_to(RIGHT * 3.18 + DOWN * 0.18)

        c_title = heading(self.t("a1_card_title"), font_size=24, color=THEME.fg)
        c_title.next_to(info_card.get_top(), DOWN, buff=0.38).align_to(
            info_card.get_left(), LEFT
        ).shift(RIGHT * 0.36)
        c_sub = body(self.t("a1_card_sub"), font_size=17, color=THEME.muted_fg)
        c_sub.next_to(c_title, DOWN, buff=0.1, aligned_edge=LEFT)

        c_div = Line(
            info_card.get_left() + RIGHT * 0.36,
            info_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div.set_y(c_sub.get_bottom()[1] - 0.24)
        c_div.set_x(info_card.get_x())

        def legend_row(col: str, label: str, tag: str) -> VGroup:
            d = Dot(radius=0.095, color=col)
            t_lbl = body(label, font_size=18, color=THEME.fg, weight="MEDIUM")
            t_lbl.next_to(d, RIGHT, buff=0.18)
            t_tag = mono(tag, font_size=15, color=col)
            t_tag.next_to(t_lbl, DOWN, buff=0.08, aligned_edge=LEFT)
            return VGroup(d, t_lbl, t_tag)

        row1 = legend_row(THEME.chart_1, self.t("a1_cls1"), "(0,1)  (1,0)  →  1")
        row0 = legend_row(THEME.chart_3, self.t("a1_cls0"), "(0,0)  (1,1)  →  0")
        rows = VGroup(row1, row0).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        rows.next_to(c_div, DOWN, buff=0.42).align_to(c_title, LEFT)

        status_try = _status_pill(self.t("a1_try"), THEME.primary, font_size=16)
        status_try.move_to(info_card.get_bottom() + UP * 0.62)
        status_fail = _status_pill(self.t("a1_fail"), THEME.chart_8, font_size=16)
        status_fail.move_to(status_try.get_center())

        # Helper to build a separating line + wrong-point marker inside plane
        def make_sep_line(p1: tuple[float, float], p2: tuple[float, float], col: str) -> Line:
            return Line(
                plane.c2p(*p1),
                plane.c2p(*p2),
                color=col,
                stroke_width=3.6,
            )

        line_1 = make_sep_line((-0.22, 0.52), (1.22, 0.52), THEME.primary)
        line_2 = make_sep_line((0.52, -0.22), (0.52, 1.22), THEME.primary)
        line_3 = make_sep_line((-0.18, 0.86), (0.86, -0.18), THEME.chart_8)

        wrong_ring = Circle(
            radius=0.21,
            stroke_color=THEME.chart_8,
            stroke_width=3.2,
            fill_opacity=0.0,
        )

        with self.speak(self.t("vo1"), pad_after=0.25):
            self.play(
                FadeOut(hero, shift=UP * 0.28),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(plane_card, info_card),
                Create(plane),
                FadeIn(x_lbl, y_lbl, c_title, c_sub, c_div),
                run_time=0.95,
            )
            self.play(
                LaggedStart(*[FadeIn(n, scale=0.8) for n in xor_nodes], lag_ratio=0.18),
                FadeIn(rows, status_try, shift=UP * 0.12),
                run_time=1.35,
            )

        with self.speak(self.t("vo2"), pad_after=0.35):
            # Attempt 1: horizontal cut -> misses (1,0) and (1,1)
            self.play(Create(line_1), run_time=0.75)
            wrong_ring.move_to(dot_map[(1.0, 1.0)].get_center())
            self.play(FadeIn(wrong_ring, scale=1.2), run_time=0.4)
            # Attempt 2: vertical cut -> misses (0,1)
            self.play(
                Transform(line_1, line_2),
                wrong_ring.animate.move_to(dot_map[(0.0, 1.0)].get_center()),
                run_time=0.9,
                rate_func=smooth,
            )
            # Attempt 3: diagonal cut -> misses (1,1) -> turns red!
            self.play(
                Transform(line_1, line_3),
                wrong_ring.animate.move_to(dot_map[(1.0, 1.0)].get_center()),
                Transform(status_try, status_fail),
                info_card.animate.set_stroke(THEME.chart_8, width=1.8),
                run_time=1.0,
                rate_func=smooth,
            )
            self.play(
                Indicate(wrong_ring, color=THEME.chart_8, scale_factor=1.22),
                run_time=0.7,
            )

        self._act1_objects = VGroup(
            plane_card,
            plane,
            x_lbl,
            y_lbl,
            xor_nodes,
            line_1,
            wrong_ring,
            info_card,
            c_title,
            c_sub,
            c_div,
            rows,
            status_try,
        )

    # ------------------------------------------------------------------
    # ACT 2: Hidden Layer (2 -> 4 -> 1) + Curved XOR Boundary + Backprop
    # ------------------------------------------------------------------
    def _act2_hidden_layer_and_backprop(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Left card: 3-layer network diagram (2 -> 4 -> 1)
        net_card = ui_card(width=5.65, height=4.75)
        net_card.move_to(LEFT * 3.05 + DOWN * 0.12)

        net_title = heading(self.t("a2_net_title"), font_size=21, color=THEME.fg)
        net_title.next_to(net_card.get_top(), DOWN, buff=0.28).align_to(
            net_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)
        net_sub = body(self.t("a2_net_sub"), font_size=15, color=THEME.muted_fg)
        net_sub.next_to(net_title, DOWN, buff=0.06, aligned_edge=LEFT)

        net_div = Line(
            net_card.get_left() + RIGHT * 0.32,
            net_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.1,
        )
        net_div.set_y(net_sub.get_bottom()[1] - 0.15)
        net_div.set_x(net_card.get_x())

        # Node positions inside net_card
        cy = net_card.get_y() - 0.42
        x_in = net_card.get_x() - 1.85
        x_hid = net_card.get_x()
        x_out = net_card.get_x() + 1.85

        in_pos = [np.array([x_in, cy + 0.65, 0.0]), np.array([x_in, cy - 0.65, 0.0])]
        hid_ys = [1.2, 0.4, -0.4, -1.2]
        hid_pos = [np.array([x_hid, cy + dy, 0.0]) for dy in hid_ys]
        out_pos = np.array([x_out, cy, 0.0])

        hid_colors = [THEME.chart_4, THEME.chart_6, THEME.chart_5, THEME.chart_7]

        # Layer column captions
        lbl_y = cy + 1.72
        col_in = body(self.t("a2_in"), font_size=14, color=THEME.muted_fg, weight="MEDIUM").move_to([x_in, lbl_y, 0])
        col_hid = body(self.t("a2_hid"), font_size=14, color=THEME.primary, weight="SEMIBOLD").move_to([x_hid, lbl_y, 0])
        col_out = body(self.t("a2_out"), font_size=14, color=THEME.muted_fg, weight="MEDIUM").move_to([x_out, lbl_y, 0])
        col_lbls = VGroup(col_in, col_hid, col_out)

        # Edges (rim-to-rim via buff so lines never cross node interiors)
        edges_in_hid = VGroup()
        edge_list_1: list[Line] = []
        for ip in in_pos:
            for j, hp in enumerate(hid_pos):
                e = Line(
                    ip, hp, buff=0.25, color=THEME.border, stroke_width=1.8, stroke_opacity=0.65
                ).set_z_index(1)
                edges_in_hid.add(e)
                edge_list_1.append(e)

        edges_hid_out = VGroup()
        edge_list_2: list[Line] = []
        for j, hp in enumerate(hid_pos):
            e = Line(
                hp, out_pos, buff=0.27, color=hid_colors[j], stroke_width=2.2, stroke_opacity=0.68
            ).set_z_index(1)
            edges_hid_out.add(e)
            edge_list_2.append(e)

        def make_node(pos: np.ndarray, label: str, stroke_col: str, radius: float = 0.24) -> VGroup:
            circ = Circle(
                radius=radius,
                fill_color=THEME.bg,
                fill_opacity=1.0,
                stroke_color=stroke_col,
                stroke_width=2.5,
            ).move_to(pos).set_z_index(4)
            txt = mono(label, font_size=16, color=THEME.fg, weight="SEMIBOLD").move_to(pos).set_z_index(5)
            return VGroup(circ, txt)

        in_nodes = VGroup(
            make_node(in_pos[0], "x₁", THEME.muted_fg),
            make_node(in_pos[1], "x₂", THEME.muted_fg),
        )
        hid_nodes = VGroup(
            *[make_node(hid_pos[j], f"h{j + 1}", hid_colors[j]) for j in range(4)]
        )
        out_node = make_node(out_pos, "y", THEME.primary, radius=0.27)

        # Right card: 2D XOR Decision Surface
        surf_card = ui_card(width=5.65, height=4.75)
        surf_card.move_to(RIGHT * 3.05 + DOWN * 0.12)

        surf_title = heading(self.t("a2_plane_title"), font_size=20, color=THEME.fg)
        surf_title.next_to(surf_card.get_top(), DOWN, buff=0.3).align_to(
            surf_card.get_left(), LEFT
        ).shift(RIGHT * 0.28)

        solved_badge = _status_pill(self.t("a2_solved"), THEME.chart_2, font_size=14)
        solved_badge.next_to(surf_card.get_top(), DOWN, buff=0.27).align_to(
            surf_card.get_right(), RIGHT
        ).shift(LEFT * 0.26)

        d_lo, d_hi = -0.25, 1.25
        s_plane = NumberPlane(
            x_range=[d_lo, d_hi, 0.5],
            y_range=[d_lo, d_hi, 0.5],
            x_length=4.55,
            y_length=3.68,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.85,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.2,
                "stroke_opacity": 0.55,
            },
        ).move_to(surf_card.get_center() + DOWN * 0.3)

        # Curved XOR decision regions inside [d_lo, d_hi]^2
        # Bottom-left amber arc: (x + 0.45)^2 + (y + 0.45)^2 = 1.02^2
        # Top-right amber arc:  (1.45 - x)^2 + (1.45 - y)^2 = 1.02^2
        r_arc = 1.02
        xs_bl = np.linspace(-0.25, 0.55, 28)
        bl_arc_pts = [
            s_plane.c2p(float(x), float(-0.45 + math.sqrt(max(0.0, r_arc**2 - (x + 0.45) ** 2))))
            for x in xs_bl
        ]
        xs_tr = np.linspace(0.45, 1.25, 28)
        tr_arc_pts = [
            s_plane.c2p(float(x), float(1.45 - math.sqrt(max(0.0, r_arc**2 - (1.45 - x) ** 2))))
            for x in xs_tr
        ]

        bl_poly = Polygon(
            s_plane.c2p(d_lo, d_lo),
            *bl_arc_pts,
            fill_color=THEME.chart_3,
            fill_opacity=0.22,
            stroke_width=0,
        )
        tr_poly = Polygon(
            s_plane.c2p(d_hi, d_hi),
            *tr_arc_pts,
            fill_color=THEME.chart_3,
            fill_opacity=0.22,
            stroke_width=0,
        )
        blue_band = Polygon(
            s_plane.c2p(d_lo, d_hi),
            s_plane.c2p(0.45, d_hi),
            *tr_arc_pts,
            s_plane.c2p(d_hi, d_lo),
            s_plane.c2p(0.55, d_lo),
            *list(reversed(bl_arc_pts)),
            fill_color=THEME.chart_1,
            fill_opacity=0.24,
            stroke_width=0,
        )

        bl_curve = VMobject(color=THEME.primary, stroke_width=3.2).set_points_smoothly(bl_arc_pts)
        tr_curve = VMobject(color=THEME.primary, stroke_width=3.2).set_points_smoothly(tr_arc_pts)
        xor_surface = VGroup(bl_poly, tr_poly, blue_band, bl_curve, tr_curve)

        # 4 Hidden neuron dashed cuts (tangent envelopes of the curved XOR regions!)
        cut_specs = [
            (1.30, 1.00, -0.52, THEME.chart_4),  # h1 bottom-left steep
            (0.75, 1.00, -0.44, THEME.chart_6),  # h2 bottom-left gentle
            (1.30, 1.00, -1.78, THEME.chart_5),  # h3 top-right steep
            (0.75, 1.00, -1.31, THEME.chart_7),  # h4 top-right gentle
        ]
        hidden_lines = VGroup()
        for a, b, c, col in cut_specs:
            ends = _clipped_line_endpoints(a, b, c, d_lo, d_hi)
            assert ends is not None
            dl = DashedLine(
                s_plane.c2p(*ends[0]),
                s_plane.c2p(*ends[1]),
                color=col,
                stroke_width=2.4,
                dash_length=0.12,
                stroke_opacity=0.88,
            )
            hidden_lines.add(dl)

        # 4 XOR dots on the right plane
        surf_dots = VGroup()
        for (gx, gy), col in [
            ((0.0, 0.0), THEME.chart_3),
            ((1.0, 1.0), THEME.chart_3),
            ((0.0, 1.0), THEME.chart_1),
            ((1.0, 0.0), THEME.chart_1),
        ]:
            pos = s_plane.c2p(gx, gy)
            ring = Circle(
                radius=0.145,
                fill_color=col,
                fill_opacity=1.0,
                stroke_color=THEME.bg,
                stroke_width=2.2,
            ).move_to(pos)
            surf_dots.add(ring)

        # Backprop banner at bottom center (clears watermark)
        bp_pill = _status_pill(self.t("a2_bp_tag"), THEME.chart_5, font_size=16)
        bp_pill.move_to(DOWN * 3.0)

        with self.speak(self.t("vo3"), pad_after=0.25):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(net_card, net_title, net_sub, net_div, col_lbls),
                FadeIn(surf_card, surf_title),
                Create(s_plane),
                FadeIn(surf_dots),
                run_time=0.95,
            )
            self.play(
                FadeIn(in_nodes, scale=0.85),
                LaggedStart(*[Create(e) for e in edge_list_1], lag_ratio=0.05),
                LaggedStart(*[FadeIn(n, scale=0.85) for n in hid_nodes], lag_ratio=0.12),
                run_time=1.35,
            )
            # Each hidden neuron lights up and draws its dashed cut on the 2D plane!
            for j in range(4):
                pulse_a = Dot(in_pos[0], radius=0.065, color=hid_colors[j])
                pulse_b = Dot(in_pos[1], radius=0.065, color=hid_colors[j])
                path_a = Line(in_pos[0], hid_pos[j])
                path_b = Line(in_pos[1], hid_pos[j])
                self.play(
                    MoveAlongPath(pulse_a, path_a, rate_func=smooth),
                    MoveAlongPath(pulse_b, path_b, rate_func=smooth),
                    Create(hidden_lines[j]),
                    hid_nodes[j][0].animate.set_fill(hid_colors[j], opacity=0.25),
                    run_time=0.72,
                )
                self.remove(pulse_a, pulse_b)

        with self.speak(self.t("vo4"), pad_after=0.45):
            # Connect hidden -> output + glowing forward pulses
            self.play(
                LaggedStart(*[Create(e) for e in edge_list_2], lag_ratio=0.1),
                FadeIn(out_node, scale=0.85),
                run_time=0.85,
            )
            fwd_pulses = [Dot(hid_pos[j], radius=0.075, color=THEME.primary) for j in range(4)]
            fwd_paths = [Line(hid_pos[j], out_pos) for j in range(4)]
            self.play(
                *[MoveAlongPath(p, path, rate_func=smooth) for p, path in zip(fwd_pulses, fwd_paths)],
                out_node[0].animate.set_fill(THEME.primary, opacity=0.28),
                run_time=0.9,
            )
            self.remove(*fwd_pulses)

            # Reveal the combined curved XOR boundary + 4/4 badge!
            self.play(
                FadeIn(bl_poly, tr_poly, blue_band),
                Create(bl_curve),
                Create(tr_curve),
                FadeIn(solved_badge, shift=LEFT * 0.15),
                surf_card.animate.set_stroke(THEME.chart_2, width=1.8),
                run_time=1.25,
            )
            # Bring XOR dots cleanly to front
            self.bring_to_front(surf_dots)

            # Subtle backpropagation error wave flowing backward (Output -> Hidden -> Input)
            self.wait(0.45)
            bp_pulses_1 = [Dot(out_pos, radius=0.07, color=THEME.chart_5) for _ in range(4)]
            bp_paths_1 = [Line(out_pos, hid_pos[j]) for j in range(4)]
            self.play(
                FadeIn(bp_pill, shift=UP * 0.15),
                *[MoveAlongPath(p, path, rate_func=smooth) for p, path in zip(bp_pulses_1, bp_paths_1)],
                run_time=0.95,
            )
            self.remove(*bp_pulses_1)
            bp_pulses_2 = [
                Dot(hid_pos[j], radius=0.06, color=THEME.chart_5) for j in range(4)
            ]
            bp_paths_2 = [Line(hid_pos[j], in_pos[j % 2]) for j in range(4)]
            self.play(
                *[MoveAlongPath(p, path, rate_func=smooth) for p, path in zip(bp_pulses_2, bp_paths_2)],
                run_time=0.8,
            )
            self.remove(*bp_pulses_2)

        self._act2_objects = VGroup(
            net_card,
            net_title,
            net_sub,
            net_div,
            col_lbls,
            edges_in_hid,
            edges_hid_out,
            in_nodes,
            hid_nodes,
            out_node,
            surf_card,
            surf_title,
            solved_badge,
            s_plane,
            xor_surface,
            hidden_lines,
            surf_dots,
            bp_pill,
        )

    # ------------------------------------------------------------------
    # ACT 3: Why Non-Linearity Matters — tanh vs. ReLU
    # ------------------------------------------------------------------
    def _act3_nonlinear_activations(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left card: tanh (smooth S-curve, chart_1)
        left_card = ui_card(width=5.65, height=4.62)
        left_card.move_to(LEFT * 3.05 + DOWN * 0.02)

        l_title = mono("tanh(z)", font_size=24, color=THEME.chart_1, weight="BOLD")
        l_title.next_to(left_card.get_top(), DOWN, buff=0.32).align_to(
            left_card.get_left(), LEFT
        ).shift(RIGHT * 0.34)
        l_badge = _status_pill(self.t("a3_tanh_badge"), THEME.chart_1, font_size=15)
        l_badge.next_to(left_card.get_top(), DOWN, buff=0.28).align_to(
            left_card.get_right(), RIGHT
        ).shift(LEFT * 0.32)

        l_div = Line(
            left_card.get_left() + RIGHT * 0.34,
            left_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.1,
        )
        l_div.set_y(l_title.get_bottom()[1] - 0.22)
        l_div.set_x(left_card.get_x())

        tanh_axes = Axes(
            x_range=[-3.4, 3.4, 1],
            y_range=[-1.45, 1.45, 1],
            x_length=4.75,
            y_length=2.45,
            tips=False,
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.3,
                "stroke_opacity": 0.65,
            },
        ).move_to(left_card.get_center() + UP * 0.05)

        asym_top = DashedLine(
            tanh_axes.c2p(-3.3, 1.0),
            tanh_axes.c2p(3.3, 1.0),
            color=THEME.border,
            stroke_width=1.2,
            dash_length=0.1,
        )
        asym_bot = DashedLine(
            tanh_axes.c2p(-3.3, -1.0),
            tanh_axes.c2p(3.3, -1.0),
            color=THEME.border,
            stroke_width=1.2,
            dash_length=0.1,
        )
        lbl_p1 = mono("+1", font_size=14, color=THEME.muted_fg).next_to(
            tanh_axes.c2p(-3.3, 1.0), UP, buff=0.06, aligned_edge=LEFT
        )
        lbl_m1 = mono("−1", font_size=14, color=THEME.muted_fg).next_to(
            tanh_axes.c2p(-3.3, -1.0), DOWN, buff=0.06, aligned_edge=LEFT
        )

        # Linear reference line first, then morph into tanh!
        linear_curve = tanh_axes.plot(
            lambda x: 0.36 * x,
            x_range=[-3.2, 3.2],
            color=THEME.muted_fg,
            stroke_width=2.6,
        )
        lin_tag = body(self.t("a3_lin_lbl"), font_size=15, color=THEME.muted_fg)
        lin_tag.next_to(tanh_axes.c2p(0.5, 1.05), UP, buff=0.04)

        tanh_curve = tanh_axes.plot(
            lambda x: math.tanh(x),
            x_range=[-3.3, 3.3],
            color=THEME.chart_1,
            stroke_width=4.0,
        )

        # Mini curved boundary icon + caption at bottom of left card
        l_mini_box = RoundedRectangle(
            width=0.62,
            height=0.46,
            corner_radius=0.08,
            fill_color=THEME.bg,
            fill_opacity=1.0,
            stroke_color=THEME.border,
            stroke_width=1.2,
        )
        l_mini_curve = VMobject(color=THEME.chart_1, stroke_width=2.4).set_points_smoothly(
            [
                l_mini_box.get_left() + RIGHT * 0.08 + DOWN * 0.14,
                l_mini_box.get_center() + LEFT * 0.06 + UP * 0.08,
                l_mini_box.get_center() + RIGHT * 0.08 + DOWN * 0.06,
                l_mini_box.get_right() + LEFT * 0.08 + UP * 0.14,
            ]
        )
        l_note = body(self.t("a3_tanh_note"), font_size=17, color=THEME.fg, weight="MEDIUM")
        l_footer = VGroup(VGroup(l_mini_box, l_mini_curve), l_note).arrange(RIGHT, buff=0.22)
        l_footer.move_to(left_card.get_bottom() + UP * 0.5)

        # Right card: ReLU (crisp hinge at 0, primary Sky)
        right_card = ui_card(width=5.65, height=4.62)
        right_card.move_to(RIGHT * 3.05 + DOWN * 0.02)

        r_title = mono("ReLU(z)", font_size=24, color=THEME.primary, weight="BOLD")
        r_title.next_to(right_card.get_top(), DOWN, buff=0.32).align_to(
            right_card.get_left(), LEFT
        ).shift(RIGHT * 0.34)
        r_badge = _status_pill(self.t("a3_relu_badge"), THEME.primary, font_size=15)
        r_badge.next_to(right_card.get_top(), DOWN, buff=0.28).align_to(
            right_card.get_right(), RIGHT
        ).shift(LEFT * 0.32)

        r_div = Line(
            right_card.get_left() + RIGHT * 0.34,
            right_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.1,
        )
        r_div.set_y(r_title.get_bottom()[1] - 0.22)
        r_div.set_x(right_card.get_x())

        relu_axes = Axes(
            x_range=[-3.4, 3.4, 1],
            y_range=[-0.65, 3.3, 1],
            x_length=4.75,
            y_length=2.45,
            tips=False,
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.3,
                "stroke_opacity": 0.65,
            },
        ).move_to(right_card.get_center() + UP * 0.05)

        relu_curve = VMobject(color=THEME.primary, stroke_width=4.0).set_points_as_corners(
            [
                relu_axes.c2p(-3.3, 0.0),
                relu_axes.c2p(0.0, 0.0),
                relu_axes.c2p(3.1, 3.1),
            ]
        )
        kink_ring = Circle(
            radius=0.16,
            stroke_color=THEME.chart_3,
            stroke_width=2.6,
            fill_color=THEME.chart_3,
            fill_opacity=0.22,
        ).move_to(relu_axes.c2p(0.0, 0.0))
        kink_dot = Dot(relu_axes.c2p(0.0, 0.0), radius=0.075, color=THEME.chart_3)
        relu_formula = mono("max(0, z)", font_size=16, color=THEME.primary).move_to(
            relu_axes.c2p(-1.65, 2.05)
        )

        # Mini piecewise-straight boundary icon + caption at bottom of right card
        r_mini_box = RoundedRectangle(
            width=0.62,
            height=0.46,
            corner_radius=0.08,
            fill_color=THEME.bg,
            fill_opacity=1.0,
            stroke_color=THEME.border,
            stroke_width=1.2,
        )
        r_mini_curve = VMobject(color=THEME.primary, stroke_width=2.4).set_points_as_corners(
            [
                r_mini_box.get_left() + RIGHT * 0.08 + DOWN * 0.14,
                r_mini_box.get_center() + LEFT * 0.05 + UP * 0.10,
                r_mini_box.get_center() + RIGHT * 0.08 + DOWN * 0.04,
                r_mini_box.get_right() + LEFT * 0.08 + UP * 0.14,
            ]
        )
        r_note = body(self.t("a3_relu_note"), font_size=17, color=THEME.fg, weight="MEDIUM")
        r_footer = VGroup(VGroup(r_mini_box, r_mini_curve), r_note).arrange(RIGHT, buff=0.22)
        r_footer.move_to(right_card.get_bottom() + UP * 0.5)

        # Bottom takeaway bar
        insight_txt = body(self.t("a3_insight"), font_size=18, color=THEME.primary, weight="MEDIUM")
        insight_box = ui_card(
            width=insight_txt.width + 0.8,
            height=0.62,
            corner_radius=0.16,
            stroke_color=THEME.primary,
            stroke_width=1.5,
        )
        insight_box.move_to(DOWN * 2.86)
        insight_txt.move_to(insight_box.get_center())
        insight = VGroup(insight_box, insight_txt)

        with self.speak(self.t("vo5"), pad_after=0.25):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(left_card, l_title, l_div, asym_top, asym_bot, lbl_p1, lbl_m1),
                Create(tanh_axes),
                run_time=0.95,
            )
            # Show straight line first, then bend it into tanh!
            self.play(Create(linear_curve), FadeIn(lin_tag), run_time=0.85)
            self.wait(0.6)
            self.play(
                Transform(linear_curve, tanh_curve),
                FadeOut(lin_tag),
                FadeIn(l_badge, shift=LEFT * 0.12),
                left_card.animate.set_stroke(THEME.chart_1, width=1.8),
                run_time=1.15,
                rate_func=smooth,
            )
            self.play(FadeIn(l_footer, shift=UP * 0.12), run_time=0.65)

        with self.speak(self.t("vo6"), pad_after=0.4):
            # Trace dot along tanh
            t_dot = Dot(tanh_axes.c2p(-3.2, math.tanh(-3.2)), radius=0.08, color=THEME.chart_1)
            self.play(MoveAlongPath(t_dot, tanh_curve, rate_func=smooth), run_time=1.1)
            self.play(FadeOut(t_dot), run_time=0.25)

            # Reveal ReLU card on the right
            self.play(
                FadeIn(right_card, r_title, r_div, r_badge),
                Create(relu_axes),
                right_card.animate.set_stroke(THEME.primary, width=1.8),
                run_time=0.9,
            )
            self.play(Create(relu_curve), FadeIn(relu_formula), run_time=1.0)
            self.play(
                FadeIn(kink_ring, kink_dot, scale=0.8),
                FadeIn(r_footer, shift=UP * 0.12),
                run_time=0.7,
            )
            self.play(
                Indicate(kink_ring, color=THEME.chart_3, scale_factor=1.3),
                FadeIn(insight, shift=UP * 0.14),
                run_time=0.85,
            )

        self._act3_objects = VGroup(
            left_card,
            l_title,
            l_badge,
            l_div,
            tanh_axes,
            asym_top,
            asym_bot,
            lbl_p1,
            lbl_m1,
            linear_curve,
            l_footer,
            right_card,
            r_title,
            r_badge,
            r_div,
            relu_axes,
            relu_curve,
            kink_ring,
            kink_dot,
            relu_formula,
            r_footer,
            insight,
        )

    # ------------------------------------------------------------------
    # ACT 4: Overfitting vs. Generalization (Noise dataset, 3 vs 8 neurons)
    # ------------------------------------------------------------------
    def _act4_overfitting_vs_generalization(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Top-right legend: filled = Train, hollow ring = Test
        leg_train_dot = Dot(radius=0.075, color=THEME.fg)
        leg_train_txt = body(self.t("a4_leg_train"), font_size=16, color=THEME.muted_fg, weight="MEDIUM")
        leg_train_txt.next_to(leg_train_dot, RIGHT, buff=0.1)
        leg_train = VGroup(leg_train_dot, leg_train_txt)

        leg_test_ring = Circle(
            radius=0.08,
            fill_color=THEME.bg,
            fill_opacity=1.0,
            stroke_color=THEME.fg,
            stroke_width=2.2,
        )
        leg_test_txt = body(self.t("a4_leg_test"), font_size=16, color=THEME.muted_fg, weight="MEDIUM")
        leg_test_txt.next_to(leg_test_ring, RIGHT, buff=0.1)
        leg_test = VGroup(leg_test_ring, leg_test_txt)

        legend = VGroup(leg_train, leg_test).arrange(RIGHT, buff=0.45)
        legend.to_corner(UP + RIGHT, buff=0.38)

        # Shared noisy dataset in [0, 1]^2
        # True rule: y > 0.48 + 0.16 * sin(pi * x) => Class 1 (Blue), else Class 0 (Amber)
        # 14 Training dots (7 Blue, 7 Amber), including 2 noisy outliers!
        train_pts = [
            # Blue true (6)
            (0.10, 0.84, 1),
            (0.24, 0.72, 1),
            (0.38, 0.88, 1),
            (0.56, 0.80, 1),
            (0.75, 0.86, 1),
            (0.90, 0.72, 1),
            # Blue NOISY outlier sitting inside Amber territory (1)
            (0.32, 0.28, 1),
            # Amber true (6)
            (0.12, 0.34, 0),
            (0.20, 0.16, 0),
            (0.46, 0.30, 0),
            (0.62, 0.22, 0),
            (0.80, 0.34, 0),
            (0.90, 0.18, 0),
            # Amber NOISY outlier sitting inside Blue territory (1)
            (0.68, 0.72, 0),
        ]

        # 8 Test rings (4 Blue, 4 Amber) following the true rule;
        # 3 of them sit near the outliers so the wiggly boundary misclassifies them!
        test_pts = [
            # Blue test (4): index 2 & 3 get caught by Amber outlier bulge!
            (0.16, 0.66, 1, False),
            (0.46, 0.72, 1, False),
            (0.64, 0.66, 1, True),   # missed by 8-neuron wiggle
            (0.73, 0.65, 1, True),   # missed by 8-neuron wiggle
            # Amber test (4): index 5 gets caught by Blue outlier bulge!
            (0.30, 0.38, 0, True),   # missed by 8-neuron wiggle
            (0.54, 0.40, 0, False),
            (0.74, 0.24, 0, False),
            (0.86, 0.44, 0, False),
        ]

        def build_model_panel(
            center_x: float,
            title_str: str,
            badge_str: str,
            badge_col: str,
            stat_str: str,
            is_overfit: bool,
        ) -> dict:
            card = ui_card(width=5.65, height=5.0)
            card.move_to(RIGHT * center_x + DOWN * 0.22)

            ttl = heading(title_str, font_size=23, color=THEME.fg)
            ttl.next_to(card.get_top(), DOWN, buff=0.3).align_to(card.get_left(), LEFT).shift(RIGHT * 0.34)

            bdg = _status_pill(badge_str, badge_col, font_size=15)
            bdg.next_to(card.get_top(), DOWN, buff=0.27).align_to(card.get_right(), RIGHT).shift(LEFT * 0.32)

            plane = NumberPlane(
                x_range=[0.0, 1.0, 0.25],
                y_range=[0.0, 1.0, 0.25],
                x_length=4.85,
                y_length=3.35,
                background_line_style={
                    "stroke_color": THEME.border,
                    "stroke_width": 0.8,
                    "stroke_opacity": 0.32,
                },
                axis_config={
                    "stroke_color": THEME.border,
                    "stroke_width": 1.1,
                    "stroke_opacity": 0.5,
                },
            ).move_to(card.get_center() + DOWN * 0.06)

            # Build decision curve & shaded regions
            xs = np.linspace(0.0, 1.0, 120)
            if not is_overfit:
                # Smooth generalizing curve
                ys = [0.47 + 0.12 * math.sin(math.pi * x) for x in xs]
                curve_col = THEME.chart_2
            else:
                # Overfit curve: plunges deep down to grab Blue outlier (0.32, 0.28)
                # and spikes high up to grab Amber outlier (0.68, 0.72),
                # sweeping 3 nearby test rings onto the wrong side!
                ys = []
                for x in xs:
                    base = 0.47 + 0.12 * math.sin(math.pi * x)
                    dip_blue = -0.35 * math.exp(-((x - 0.31) / 0.085) ** 2)
                    spike_amber = 0.32 * math.exp(-((x - 0.68) / 0.095) ** 2)
                    wiggle = 0.03 * math.sin(18.0 * x)
                    y_val = max(0.06, min(0.94, base + dip_blue + spike_amber + wiggle))
                    ys.append(y_val)
                curve_col = THEME.chart_8

            curve_pts = [plane.c2p(float(x), float(y)) for x, y in zip(xs, ys)]
            curve = VMobject(color=curve_col, stroke_width=3.2).set_points_smoothly(curve_pts)

            blue_poly = Polygon(
                plane.c2p(0.0, 1.0),
                plane.c2p(1.0, 1.0),
                *list(reversed(curve_pts)),
                fill_color=THEME.chart_1,
                fill_opacity=0.2,
                stroke_width=0,
            )
            amber_poly = Polygon(
                plane.c2p(0.0, 0.0),
                *curve_pts,
                plane.c2p(1.0, 0.0),
                fill_color=THEME.chart_3,
                fill_opacity=0.2,
                stroke_width=0,
            )

            # Filled training dots
            tr_group = VGroup()
            for x, y, lbl in train_pts:
                col = THEME.chart_1 if lbl == 1 else THEME.chart_3
                d = Circle(
                    radius=0.09,
                    fill_color=col,
                    fill_opacity=1.0,
                    stroke_color=THEME.bg,
                    stroke_width=1.4,
                ).move_to(plane.c2p(x, y))
                tr_group.add(d)

            # Hollow test rings
            te_group = VGroup()
            wrong_rings = VGroup()
            for x, y, lbl, missed_overfit in test_pts:
                col = THEME.chart_1 if lbl == 1 else THEME.chart_3
                pos = plane.c2p(x, y)
                ring = Circle(
                    radius=0.095,
                    fill_color=THEME.bg,
                    fill_opacity=0.65,
                    stroke_color=col,
                    stroke_width=2.3,
                ).move_to(pos)
                te_group.add(ring)
                if is_overfit and missed_overfit:
                    err_halo = Circle(
                        radius=0.165,
                        fill_color=THEME.chart_8,
                        fill_opacity=0.18,
                        stroke_color=THEME.chart_8,
                        stroke_width=2.6,
                    ).move_to(pos)
                    wrong_rings.add(err_halo)

            stat = mono(stat_str, font_size=16, color=badge_col, weight="SEMIBOLD")
            stat.move_to(card.get_bottom() + UP * 0.4)

            return {
                "card": card,
                "title": ttl,
                "badge": bdg,
                "plane": plane,
                "shade": VGroup(blue_poly, amber_poly),
                "curve": curve,
                "train": tr_group,
                "test": te_group,
                "wrong": wrong_rings,
                "stat": stat,
                "all": VGroup(
                    card,
                    ttl,
                    bdg,
                    plane,
                    blue_poly,
                    amber_poly,
                    curve,
                    tr_group,
                    te_group,
                    wrong_rings,
                    stat,
                ),
            }

        p_small = build_model_panel(
            center_x=-3.05,
            title_str=self.t("a4_small_title"),
            badge_str=self.t("a4_small_badge"),
            badge_col=THEME.chart_2,
            stat_str=self.t("a4_small_stat"),
            is_overfit=False,
        )
        p_big = build_model_panel(
            center_x=3.05,
            title_str=self.t("a4_big_title"),
            badge_str=self.t("a4_big_badge"),
            badge_col=THEME.chart_8,
            stat_str=self.t("a4_big_stat"),
            is_overfit=True,
        )

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                FadeIn(legend, shift=LEFT * 0.15),
                run_time=0.75,
            )
            self.play(
                FadeIn(p_small["card"], p_small["title"]),
                Create(p_small["plane"]),
                run_time=0.8,
            )
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.7) for d in p_small["train"]], lag_ratio=0.04),
                run_time=1.0,
            )
            self.play(
                LaggedStart(*[FadeIn(r, scale=0.7) for r in p_small["test"]], lag_ratio=0.06),
                run_time=0.85,
            )
            self.play(
                FadeIn(p_small["shade"]),
                Create(p_small["curve"]),
                FadeIn(p_small["badge"], p_small["stat"]),
                p_small["card"].animate.set_stroke(THEME.chart_2, width=1.8),
                run_time=1.2,
            )
            self.bring_to_front(p_small["train"], p_small["test"])

        with self.speak(self.t("vo8"), pad_after=0.45):
            self.play(
                FadeIn(p_big["card"], p_big["title"]),
                Create(p_big["plane"]),
                FadeIn(p_big["train"], p_big["test"]),
                run_time=0.9,
            )
            self.play(
                FadeIn(p_big["shade"]),
                Create(p_big["curve"]),
                run_time=1.45,
                rate_func=smooth,
            )
            self.bring_to_front(p_big["train"], p_big["test"])
            self.play(
                FadeIn(p_big["wrong"], scale=1.25),
                FadeIn(p_big["badge"], p_big["stat"]),
                p_big["card"].animate.set_stroke(THEME.chart_8, width=1.8),
                run_time=0.9,
            )
            self.play(
                *[Indicate(w, color=THEME.chart_8, scale_factor=1.22) for w in p_big["wrong"]],
                run_time=0.85,
            )

        self._act4_objects = VGroup(legend, p_small["all"], p_big["all"])

    # ------------------------------------------------------------------
    # ACT 5: Same Core Machine (XOR -> Next-Letter -> LLM) + Interactive CTA
    # ------------------------------------------------------------------
    def _act5_scale_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def stage_card(
            title_str: str, desc_str: str, accent: str, layer_counts: list[int]
        ) -> VGroup:
            c = ui_card(width=3.45, height=3.15, stroke_color=THEME.border)
            # Mini schematic network icon in upper half
            icon_center = c.get_center() + UP * 0.58
            n_layers = len(layer_counts)
            xs = np.linspace(-0.92, 0.92, n_layers)
            layer_dots: list[list[Dot]] = []
            edges = VGroup()
            nodes = VGroup()
            for li, count in enumerate(layer_counts):
                ys = np.linspace(-0.48, 0.48, count) if count > 1 else [0.0]
                col_dots: list[Dot] = []
                for yv in ys:
                    p = icon_center + np.array([xs[li], yv, 0.0])
                    col = accent if li > 0 else THEME.muted_fg
                    d = Dot(p, radius=0.065, color=col).set_z_index(4)
                    nodes.add(d)
                    col_dots.append(d)
                layer_dots.append(col_dots)
            for li in range(n_layers - 1):
                for a in layer_dots[li]:
                    for b in layer_dots[li + 1]:
                        edges.add(
                            Line(
                                a.get_center(),
                                b.get_center(),
                                color=accent,
                                stroke_width=1.0,
                                stroke_opacity=0.35,
                            ).set_z_index(1)
                        )

            div = Line(
                c.get_left() + RIGHT * 0.28,
                c.get_right() + LEFT * 0.28,
                color=THEME.border,
                stroke_width=1.0,
            )
            div.set_y(c.get_y() - 0.16)
            div.set_x(c.get_x())

            t_lbl = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            t_lbl.next_to(div, DOWN, buff=0.22)
            desc_lines = VGroup(
                *[body(line, font_size=15, color=THEME.muted_fg) for line in desc_str.split("\n")]
            ).arrange(DOWN, buff=0.07)
            desc_lines.next_to(t_lbl, DOWN, buff=0.14)
            return VGroup(c, edges, nodes, div, t_lbl, desc_lines)

        s1 = stage_card(self.t("a5_s1_t"), self.t("a5_s1_d"), THEME.chart_1, [2, 4, 1])
        s2 = stage_card(self.t("a5_s2_t"), self.t("a5_s2_d"), THEME.chart_2, [3, 5, 4])
        s3 = stage_card(self.t("a5_s3_t"), self.t("a5_s3_d"), THEME.primary, [4, 6, 6, 4])

        stages = VGroup(s1, s2, s3).arrange(RIGHT, buff=0.65)
        stages.move_to(UP * 0.42)

        arr1 = Arrow(
            s1.get_right(),
            s2.get_left(),
            buff=0.1,
            color=THEME.primary,
            stroke_width=3.2,
            tip_length=0.2,
        )
        arr2 = Arrow(
            s2.get_right(),
            s3.get_left(),
            buff=0.1,
            color=THEME.primary,
            stroke_width=3.2,
            tip_length=0.2,
        )

        # Core recipe strip below stages
        formula_txt = mono(self.t("a5_formula"), font_size=17, color=THEME.primary, weight="SEMIBOLD")
        formula_box = ui_card(
            width=min(11.6, formula_txt.width + 0.85),
            height=0.76,
            corner_radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=1.6,
        )
        formula_box.move_to(DOWN * 2.02)
        formula_txt.move_to(formula_box.get_center())
        formula_strip = VGroup(formula_box, formula_txt)

        # Final CTA card
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.muted_fg, weight="MEDIUM")
        cta_chips = VGroup(
            word_pill(self.t("cta_chip_1"), accent=THEME.chart_1, font_size=17, pad_x=0.24, pad_y=0.12),
            word_pill(self.t("cta_chip_2"), accent=THEME.chart_2, font_size=17, pad_x=0.24, pad_y=0.12),
            word_pill(self.t("cta_chip_3"), accent=THEME.primary, font_size=17, pad_x=0.24, pad_y=0.12),
        ).arrange(RIGHT, buff=0.28)

        cta_content = VGroup(cta_title, cta_sub, cta_chips).arrange(DOWN, buff=0.26)
        cta_box = ui_card(
            width=max(10.0, cta_content.width + 1.0),
            height=cta_content.height + 0.85,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_content.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_content)

        with self.speak(self.t("vo9"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(s1, shift=UP * 0.2), run_time=0.85)
            self.play(GrowArrow(arr1), FadeIn(s2, shift=UP * 0.2), run_time=0.95)
            self.play(GrowArrow(arr2), FadeIn(s3, shift=UP * 0.2), run_time=0.95)
            self.play(FadeIn(formula_strip, shift=UP * 0.18), run_time=0.85)

        with self.speak(self.t("vo10"), pad_after=0.75) as vo:
            self.play(
                FadeOut(stages, arr1, arr2, formula_strip, shift=UP * 0.22),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )
            self.wait(max(0.4, vo.remaining - 2.2))
            self.play(
                LaggedStart(
                    *[Indicate(ch, color=THEME.primary, scale_factor=1.06) for ch in cta_chips],
                    lag_ratio=0.3,
                ),
                run_time=1.35,
            )

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
