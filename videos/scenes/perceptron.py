"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/perceptron.

5-act studio-grade visual explanation:
- Act 1: Title + isolating a single artificial neuron inside a large network.
- Act 2: Clean neuron diagram (weighted edges -> sum + bias -> step firing 0/1).
- Act 3: 2D decision boundary rotating & shifting live as the perceptron learns.
- Act 4: The XOR wall — why a single straight line can never separate all patterns.
- Act 5: Stacking neurons (two lines + mini MLP) -> bridge to /mlp + Lab CTA.
"""

from __future__ import annotations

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
    ValueTracker,
    VGroup,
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

SCENE_CLASS = "PerceptronExplainer"
POSTER_AT = {"de": 65.5, "en": 65.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  ML-Grundlagen",
        "title": "Das Perzeptron",
        "subtitle": "Ein einzelnes künstliches Neuron – der kleinste Baustein der KI",
        # Act 1
        "ch1": "01  ·  Der kleinste Baustein",
        "net_badge": "Millionenfach in jedem grossen Modell",
        "one_neuron": "1 künstliches Neuron",
        "vo1": (
            "Hinter riesigen Sprachmodellen stecken Milliarden von Verbindungen. "
            "Doch schaut man ganz genau hin, bestehen sie alle aus demselben "
            "winzigen Grundbaustein."
        ),
        "vo2": (
            "Diesem hier: einem einzigen künstlichen Neuron – dem Perzeptron. "
            "Es nimmt Zahlen entgegen, wägt sie ab und trifft genau eine Entscheidung."
        ),
        # Act 2
        "ch2": "02  ·  Wie ein Neuron rechnet",
        "in_lbl": "Eingaben",
        "w_lbl": "Gewichte",
        "sum_lbl": "Summe + Bias",
        "step_lbl": "Schwelle",
        "out_lbl": "Ausgabe",
        "calc_title": "Rechnung",
        "calc_sub": "Gewichten → Summieren → Feuern",
        "case1_tag": "Fall 1:  x₁ = 1,  x₂ = 1",
        "case2_tag": "Fall 2:  x₁ = 0,  x₂ = 1",
        "fires_1": "1  (feuert)",
        "quiet_0": "0  (ruhig)",
        "bias_note": "Bias b = −0.5  (Schwelle)",
        "vo3": (
            "So rechnet es: Jede Eingabe wird mit einem Gewicht multipliziert. "
            "Ein grosses positives Gewicht spricht stark dafür, "
            "ein negatives spricht dagegen."
        ),
        "vo4": (
            "Alle gewichteten Eingaben werden mit einem Bias zusammengezählt. "
            "Überschreitet diese Summe die Schwelle von null, schaltet die Stufe auf eins – "
            "das Neuron feuert."
        ),
        "vo5": (
            "Ändert sich eine Eingabe und die Summe rutscht unter die Schwelle, "
            "bleibt die Ausgabe bei null. Genau so verwandelt ein Neuron Zahlen in ein Ja oder Nein."
        ),
        # Act 3
        "ch3": "03  ·  Eine gerade Linie lernt",
        "cls_1": "Klasse 1  (feuert)",
        "cls_0": "Klasse 0  (ruhig)",
        "train_title": "Lernregel live",
        "train_sub": "Korrektur nach jedem Fehler",
        "step_prefix": "Schritt",
        "correct_prefix": "Korrekt:",
        "mistake_tag": "Fehler erkannt → Gewichte anpassen",
        "solved_tag": "Alle Beispiele sauber getrennt!",
        "vo6": (
            "Geometrisch zieht das Perzeptron eine einzige gerade Linie durch den Raum. "
            "Alles auf der einen Seite bekommt eine Eins, alles auf der anderen eine Null."
        ),
        "vo7": (
            "Beim Lernen macht die Linie anfangs noch Fehler. "
            "Nach jedem falschen Punkt verschiebt die Lernregel die Gewichte ein Stück – "
            "die Linie schwenkt ein, bis sie alle Beispiele sauber trennt."
        ),
        # Act 4
        "ch4": "04  ·  Die XOR-Grenze",
        "xor_title": "Das XOR-Muster",
        "xor_sub": "Diagonal verschränkt",
        "xor_rule": "1 nur wenn genau eine\nEingabe 1 ist",
        "xor_stuck": "Maximal 3 / 4 korrekt",
        "xor_verdict": "Eine einzige gerade Linie kann XOR nie trennen!",
        "vo8": (
            "Doch ein einzelnes Perzeptron stösst an eine harte Grenze: das berühmte XOR-Muster. "
            "Die blauen und roten Punkte liegen sich genau diagonal gegenüber."
        ),
        "vo9": (
            "Egal wie man die gerade Linie dreht oder verschiebt – "
            "mindestens ein Punkt bleibt immer auf der falschen Seite. "
            "Für solche Muster reicht ein einzelnes Neuron schlicht nicht aus."
        ),
        # Act 5
        "ch5": "05  ·  Vom Neuron zum Netz",
        "two_lines": "2 Neuronen = 2 Linien  →  4 / 4 korrekt!",
        "mlp_title": "Mehrschichtiges Netz (MLP)",
        "mlp_sub": "Mehrere Neuronen in Schichten",
        "mlp_note": "Weiche Stufe (tanh) × Millionen → Sprachmodelle",
        "next_badge": "Nächster Schritt: /mlp",
        "cta_title": "Probier das Perzeptron-Labor oben selbst aus",
        "cta_sub": "Verschiebe Gewichte, stell die Schwelle ein und lass die Linie live lernen.",
        "vo10": (
            "Die Lösung ist verblüffend einfach: Man schaltet mehrere Neuronen zusammen. "
            "Zwei gerade Linien schneiden gemeinsam genau den Bereich für XOR heraus – "
            "so entsteht ein mehrschichtiges Netz, das MLP."
        ),
        "vo11": (
            "Genau dieses kleine Rechenstück steckt – mit weicher Kurve und millionenfach gestapelt – "
            "in modernen Sprachmodellen. "
            "Probier das Labor oben direkt selbst aus und lass dein eigenes Neuron lernen."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  ML Basics",
        "title": "The Perceptron",
        "subtitle": "A single artificial neuron — the smallest building block of AI",
        # Act 1
        "ch1": "01  ·  The Smallest Building Block",
        "net_badge": "Repeated millions of times inside every large model",
        "one_neuron": "1 artificial neuron",
        "vo1": (
            "Inside massive language models sit billions of connections. "
            "Yet zoom all the way in, and they are all built from the exact same "
            "tiny computing unit."
        ),
        "vo2": (
            "This one: a single artificial neuron — the perceptron. "
            "It takes in numbers, weighs them up, and makes one clean decision."
        ),
        # Act 2
        "ch2": "02  ·  How a Neuron Computes",
        "in_lbl": "Inputs",
        "w_lbl": "Weights",
        "sum_lbl": "Sum + Bias",
        "step_lbl": "Threshold",
        "out_lbl": "Output",
        "calc_title": "Computation",
        "calc_sub": "Weight → Sum → Fire",
        "case1_tag": "Case 1:  x₁ = 1,  x₂ = 1",
        "case2_tag": "Case 2:  x₁ = 0,  x₂ = 1",
        "fires_1": "1  (fires)",
        "quiet_0": "0  (quiet)",
        "bias_note": "Bias b = −0.5  (threshold)",
        "vo3": (
            "Here is how it computes: each input is multiplied by a weight. "
            "A large positive weight argues strongly in favor; "
            "a negative weight argues against."
        ),
        "vo4": (
            "All weighted inputs are added together with a bias. "
            "Once that sum crosses zero, the step threshold flips to one — "
            "and the neuron fires."
        ),
        "vo5": (
            "Change an input so the sum drops below the threshold, "
            "and the output stays at zero. That is how one neuron turns numbers into a yes or no."
        ),
        # Act 3
        "ch3": "03  ·  A Straight Line Learns",
        "cls_1": "Class 1  (fires)",
        "cls_0": "Class 0  (quiet)",
        "train_title": "Learning Rule Live",
        "train_sub": "Nudging weights after each mistake",
        "step_prefix": "Step",
        "correct_prefix": "Correct:",
        "mistake_tag": "Mistake spotted → nudge weights",
        "solved_tag": "All examples cleanly separated!",
        "vo6": (
            "Geometrically, a perceptron draws a single straight line across the space. "
            "Everything on one side outputs one; everything on the other outputs zero."
        ),
        "vo7": (
            "At first, the line makes mistakes. "
            "After each misclassified point, the learning rule nudges the weights a little — "
            "swinging the line into place until every point is separated."
        ),
        # Act 4
        "ch4": "04  ·  The XOR Wall",
        "xor_title": "The XOR Pattern",
        "xor_sub": "Diagonally entangled",
        "xor_rule": "Outputs 1 only when\nexactly one input is 1",
        "xor_stuck": "At most 3 / 4 correct",
        "xor_verdict": "No single straight line can ever separate XOR!",
        "vo8": (
            "Yet one neuron hits a famous wall: the XOR pattern. "
            "The blue and red points sit directly across from each other on the diagonals."
        ),
        "vo9": (
            "No matter how you tilt or shift a single straight line, "
            "at least one point always ends up on the wrong side. "
            "For patterns like this, one neuron simply isn't enough."
        ),
        # Act 5
        "ch5": "05  ·  From Neuron to Network",
        "two_lines": "2 neurons = 2 lines  →  4 / 4 correct!",
        "mlp_title": "Multi-Layer Network (MLP)",
        "mlp_sub": "Stacking neurons in layers",
        "mlp_note": "Smooth curve (tanh) × millions → language models",
        "next_badge": "Next step: /mlp",
        "cta_title": "Try the Perceptron Lab above yourself",
        "cta_sub": "Drag the weights, adjust the threshold, and watch the line learn live.",
        "vo10": (
            "The fix is remarkably simple: combine several neurons together. "
            "Two straight lines carve out the exact diagonal band for XOR — "
            "giving rise to a multi-layer network, the MLP."
        ),
        "vo11": (
            "This very computation — with a smooth curve and stacked millions of times — "
            "powers modern language models. "
            "Try the interactive lab above and train your own neuron live."
        ),
    },
}


# ---------------------------------------------------------------------------
# Pure geometric helpers for clipped half-planes and decision boundaries
# ---------------------------------------------------------------------------

def _clip_polygon_halfplane(
    poly: list[tuple[float, float]],
    a: float,
    b: float,
    c: float,
) -> list[tuple[float, float]]:
    """Sutherland-Hodgman clip of `poly` against `a*x + b*y + c >= 0`."""
    if not poly:
        return []

    def val(p: tuple[float, float]) -> float:
        return a * p[0] + b * p[1] + c

    out: list[tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        cur = poly[i]
        prev = poly[(i - 1) % n]
        vc = val(cur)
        vp = val(prev)
        if vc >= 0:
            if vp < 0:
                t = vp / (vp - vc)
                out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
            out.append(cur)
        elif vp >= 0:
            t = vp / (vp - vc)
            out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
    return out


def _boundary_segment(
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
    a: float,
    b: float,
    c: float,
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Return endpoints of `a*x + b*y + c = 0` clipped to `[xmin, xmax] x [ymin, ymax]`."""
    pts: list[tuple[float, float]] = []
    eps = 1e-9
    if abs(b) > eps:
        for x in (xmin, xmax):
            y = -(a * x + c) / b
            if ymin - 1e-6 <= y <= ymax + 1e-6:
                pts.append((x, max(ymin, min(ymax, y))))
    if abs(a) > eps:
        for y in (ymin, ymax):
            x = -(b * y + c) / a
            if xmin - 1e-6 <= x <= xmax + 1e-6:
                pts.append((max(xmin, min(xmax, x)), y))

    # Deduplicate corner hits
    uniq: list[tuple[float, float]] = []
    for p in pts:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 1e-5 for q in uniq):
            uniq.append(p)
    if len(uniq) >= 2:
        return uniq[0], uniq[1]
    return None


def _make_halfplane_poly(
    plane: NumberPlane,
    bounds: tuple[float, float, float, float],
    a: float,
    b: float,
    c: float,
    color: str,
    opacity: float = 0.14,
) -> Polygon:
    xmin, xmax, ymin, ymax = bounds
    rect = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
    clipped = _clip_polygon_halfplane(rect, a, b, c)
    if len(clipped) < 3:
        return Polygon(
            plane.c2p(xmin, ymin),
            plane.c2p(xmin, ymin),
            plane.c2p(xmin, ymin),
            fill_opacity=0,
            stroke_width=0,
        )
    world_pts = [plane.c2p(x, y) for x, y in clipped]
    return Polygon(
        *world_pts,
        fill_color=color,
        fill_opacity=opacity,
        stroke_width=0,
    )


class PerceptronExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /perceptron (~1:30–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_building_block()
        self._act2_neuron_computation()
        self._act3_geometric_learning()
        self._act4_xor_wall()
        self._act5_mlp_bridge_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Isolating a single artificial neuron
    # ------------------------------------------------------------------
    def _act1_title_and_building_block(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=62, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=26, color=THEME.muted_fg)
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
            run_time=0.9,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Build a clean 5-layer neural network silhouette
        layer_sizes = [4, 5, 6, 5, 3]
        layer_xs = [-4.2, -2.1, 0.0, 2.1, 4.2]
        layers: list[list[Circle]] = []
        all_nodes = VGroup()
        for lx, count in zip(layer_xs, layer_sizes):
            ys = np.linspace(1.65, -1.65, count)
            col_nodes: list[Circle] = []
            for ly in ys:
                node = Circle(
                    radius=0.22,
                    fill_color=THEME.card,
                    fill_opacity=1.0,
                    stroke_color=THEME.border,
                    stroke_width=2.0,
                ).move_to(np.array([lx, ly + 0.1, 0.0]))
                col_nodes.append(node)
                all_nodes.add(node)
            layers.append(col_nodes)

        edges = VGroup()
        for li in range(len(layers) - 1):
            for n1 in layers[li]:
                for n2 in layers[li + 1]:
                    e = Line(
                        n1.get_center(),
                        n2.get_center(),
                        color=THEME.border,
                        stroke_width=1.1,
                        stroke_opacity=0.45,
                    )
                    edges.add(e)

        # Target neuron in middle layer (index 2, node 2)
        target_node = layers[2][2]
        other_nodes = VGroup(*[n for n in all_nodes if n is not target_node])

        # Highlighted incoming edges to target_node from layer 1
        target_in_edges = VGroup()
        other_edges = VGroup()
        target_c = target_node.get_center()
        for e in edges:
            if np.linalg.norm(e.get_end() - target_c) < 0.05:
                target_in_edges.add(e)
            else:
                other_edges.add(e)

        net_badge = word_pill(self.t("net_badge"), accent=THEME.border, font_size=20)
        net_badge.move_to(DOWN * 2.55)

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.28),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(edges, run_time=1.0),
                LaggedStart(*[GrowFromCenter(n) for n in all_nodes], lag_ratio=0.03, run_time=1.4),
            )
            self.play(FadeIn(net_badge, shift=UP * 0.15), run_time=0.65)

        # Isolate one single neuron cleanly in the center
        spotlight_ring = Circle(
            radius=0.44,
            stroke_color=THEME.primary,
            stroke_width=3.2,
            fill_color=THEME.primary,
            fill_opacity=0.14,
        ).move_to(target_c)

        solo_circle = Circle(
            radius=0.95,
            fill_color=THEME.card,
            fill_opacity=1.0,
            stroke_color=THEME.primary,
            stroke_width=3.6,
        ).move_to(ORIGIN + UP * 0.25)
        solo_sym = heading("∑ → 0 / 1", font_size=28, color=THEME.primary).move_to(solo_circle.get_center())

        in_dots = VGroup(
            Dot(solo_circle.get_center() + LEFT * 2.9 + UP * 0.85, radius=0.11, color=THEME.chart_1),
            Dot(solo_circle.get_center() + LEFT * 2.9 + DOWN * 0.85, radius=0.11, color=THEME.chart_1),
        )
        in_arrows = VGroup(
            Arrow(in_dots[0].get_center(), solo_circle.get_left() + UP * 0.25, buff=0.14, color=THEME.chart_1, stroke_width=3.4, tip_length=0.2),
            Arrow(in_dots[1].get_center(), solo_circle.get_left() + DOWN * 0.25, buff=0.14, color=THEME.chart_3, stroke_width=2.6, tip_length=0.2),
        )
        out_arrow = Arrow(
            solo_circle.get_right(),
            solo_circle.get_right() + RIGHT * 2.1,
            buff=0.12,
            color=THEME.chart_2,
            stroke_width=3.8,
            tip_length=0.22,
        )
        out_chip = word_pill("0 / 1", accent=THEME.chart_2, font_size=24).next_to(out_arrow, RIGHT, buff=0.18)

        solo_badge = word_pill(self.t("one_neuron"), accent=THEME.primary, font_size=22, filled=True)
        solo_badge.move_to(DOWN * 2.05)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                other_nodes.animate.set_opacity(0.14),
                other_edges.animate.set_opacity(0.08),
                target_in_edges.animate.set_color(THEME.primary).set_opacity(0.85),
                target_node.animate.set_stroke(THEME.primary, width=3.5),
                GrowFromCenter(spotlight_ring),
                run_time=1.05,
            )
            self.wait(0.35)
            self.play(
                FadeOut(other_nodes, other_edges, target_in_edges, spotlight_ring, net_badge),
                Transform(target_node, solo_circle),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(
                FadeIn(solo_sym, in_dots),
                GrowArrow(in_arrows[0]),
                GrowArrow(in_arrows[1]),
                GrowArrow(out_arrow),
                FadeIn(out_chip, shift=LEFT * 0.15),
                FadeIn(solo_badge, shift=UP * 0.15),
                run_time=1.15,
            )

        self._act1_objects = VGroup(
            target_node, solo_sym, in_dots, in_arrows, out_arrow, out_chip, solo_badge
        )

    # ------------------------------------------------------------------
    # ACT 2: Clean neuron diagram (x1, x2 -> w1, w2 -> sum + b -> step 0/1)
    # ------------------------------------------------------------------
    def _act2_neuron_computation(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Layout: left diagram x in [-5.9, 1.4], right computation card x in [1.9, 6.0]
        # Positions inside the diagram
        in_x = -5.15
        in1_y = 1.25
        in2_y = -0.85
        sum_pos = np.array([-2.15, 0.20, 0.0])
        step_pos = np.array([0.05, 0.20, 0.0])

        # Input nodes
        def make_input_node(pos: np.ndarray, var_name: str, val_str: str) -> VGroup:
            c = Circle(
                radius=0.44,
                fill_color=THEME.card,
                fill_opacity=1.0,
                stroke_color=THEME.border,
                stroke_width=2.2,
            ).move_to(pos)
            v = mono(val_str, font_size=26, color=THEME.fg, weight="BOLD").move_to(pos)
            lbl = mono(var_name, font_size=20, color=THEME.muted_fg).next_to(c, UP, buff=0.14)
            return VGroup(c, v, lbl)

        in1_pos = np.array([in_x, in1_y, 0.0])
        in2_pos = np.array([in_x, in2_y, 0.0])
        in1_node = make_input_node(in1_pos, "x₁", "1")
        in2_node = make_input_node(in2_pos, "x₂", "1")

        # Summation node (central circle)
        sum_circle = Circle(
            radius=0.78,
            fill_color=THEME.card,
            fill_opacity=1.0,
            stroke_color=THEME.primary,
            stroke_width=2.8,
        ).move_to(sum_pos)
        sum_sym = heading("∑", font_size=34, color=THEME.fg).move_to(sum_pos + UP * 0.22)
        sum_val = mono("z = +0.5", font_size=16, color=THEME.primary, weight="BOLD").move_to(
            sum_pos + DOWN * 0.28
        )
        sum_group = VGroup(sum_circle, sum_sym)

        # Bias input arrow from below into summation circle
        bias_pill = word_pill("b = −0.5", accent=THEME.chart_4, font_size=17, pad_x=0.22, pad_y=0.11)
        bias_pill.move_to(sum_pos + DOWN * 1.76)
        bias_arrow = Arrow(
            bias_pill.get_top(),
            sum_circle.get_bottom(),
            buff=0.08,
            color=THEME.chart_4,
            stroke_width=2.6,
            tip_length=0.16,
        )

        # Thickness-coded weighted edges from inputs to sum_circle
        # w1 = +2.0 (thick blue), w2 = -1.0 (medium amber)
        e1_start = in1_pos + RIGHT * 0.44
        e1_end = sum_pos + LEFT * 0.78 + UP * 0.20
        e2_start = in2_pos + RIGHT * 0.44
        e2_end = sum_pos + LEFT * 0.78 + DOWN * 0.20

        edge1 = Line(e1_start, e1_end, color=THEME.chart_1, stroke_width=6.8)
        edge2 = Line(e2_start, e2_end, color=THEME.chart_3, stroke_width=3.6)

        def make_weight_tag(text_str: str, color: str, pos: np.ndarray) -> VGroup:
            txt = mono(text_str, font_size=17, color=color, weight="BOLD")
            box = RoundedRectangle(
                width=txt.width + 0.34,
                height=txt.height + 0.18,
                corner_radius=0.1,
                fill_color=THEME.bg,
                fill_opacity=1.0,
                stroke_color=color,
                stroke_width=1.8,
            ).move_to(pos)
            txt.move_to(box.get_center())
            return VGroup(box, txt)

        w1_tag = make_weight_tag("w₁ = +2", THEME.chart_1, (e1_start + e1_end) / 2 + UP * 0.52)
        w2_tag = make_weight_tag("w₂ = −1", THEME.chart_3, (e2_start + e2_end) / 2 + DOWN * 0.52)

        # Step-function threshold box (right of sum circle)
        step_box = ui_card(width=1.42, height=1.22, corner_radius=0.18, stroke_color=THEME.border, stroke_width=2.2)
        step_box.move_to(step_pos)
        # Mini axes & step curve inside step_box
        ax_h = Line(
            step_pos + LEFT * 0.52 + DOWN * 0.25,
            step_pos + RIGHT * 0.52 + DOWN * 0.25,
            color=THEME.border,
            stroke_width=1.2,
        )
        ax_v = Line(
            step_pos + DOWN * 0.42,
            step_pos + UP * 0.44,
            color=THEME.border,
            stroke_width=1.2,
        )
        step_low = Line(
            step_pos + LEFT * 0.45 + DOWN * 0.25,
            step_pos + DOWN * 0.25,
            color=THEME.muted_fg,
            stroke_width=3.0,
        )
        step_vert = DashedLine(
            step_pos + DOWN * 0.25,
            step_pos + UP * 0.28,
            color=THEME.chart_2,
            stroke_width=2.2,
            dash_length=0.07,
        )
        step_high = Line(
            step_pos + UP * 0.28,
            step_pos + RIGHT * 0.45 + UP * 0.28,
            color=THEME.chart_2,
            stroke_width=3.2,
        )
        step_dot_hi = Dot(step_pos + RIGHT * 0.25 + UP * 0.28, radius=0.075, color=THEME.chart_2)
        step_dot_lo = Dot(step_pos + LEFT * 0.28 + DOWN * 0.25, radius=0.075, color=THEME.muted_fg)

        step_group = VGroup(step_box, ax_h, ax_v, step_low, step_vert, step_high)
        arrow_sum_step = Arrow(
            sum_circle.get_right(),
            step_box.get_left(),
            buff=0.08,
            color=THEME.muted_fg,
            stroke_width=2.8,
            tip_length=0.16,
        )

        # Output badge below step box (plenty of horizontal room!)
        out_arrow = Arrow(
            step_box.get_bottom(),
            step_box.get_bottom() + DOWN * 0.72,
            buff=0.08,
            color=THEME.chart_2,
            stroke_width=3.2,
            tip_length=0.16,
        )
        out_badge_1 = word_pill(self.t("fires_1"), accent=THEME.chart_2, font_size=21, filled=True)
        out_badge_1.next_to(out_arrow, DOWN, buff=0.14)

        out_badge_0 = word_pill(self.t("quiet_0"), accent=THEME.muted_fg, font_size=21, filled=False)
        out_badge_0.move_to(out_badge_1.get_center())

        # Subtle column header captions above the diagram
        lbl_in = body(self.t("in_lbl"), font_size=15, color=THEME.muted_fg).move_to(np.array([in_x, 2.38, 0.0]))
        lbl_w = body(self.t("w_lbl"), font_size=15, color=THEME.muted_fg).move_to(np.array([-3.78, 2.38, 0.0]))
        lbl_sum = body(self.t("sum_lbl"), font_size=15, color=THEME.muted_fg).move_to(np.array([-2.15, 2.38, 0.0]))
        lbl_step = body(self.t("step_lbl"), font_size=15, color=THEME.muted_fg).move_to(np.array([0.05, 2.38, 0.0]))
        diag_headers = VGroup(lbl_in, lbl_w, lbl_sum, lbl_step)

        # Right-hand live calculation card (x in [1.45, 6.15])
        card = ui_card(width=4.65, height=4.75)
        card.move_to(RIGHT * 3.8 + DOWN * 0.12)
        c_title = heading(self.t("calc_title"), font_size=24, color=THEME.fg)
        c_title.next_to(card.get_top(), DOWN, buff=0.32).align_to(card.get_left(), LEFT).shift(RIGHT * 0.34)
        c_sub = body(self.t("calc_sub"), font_size=16, color=THEME.muted_fg)
        c_sub.next_to(c_title, DOWN, buff=0.09, aligned_edge=LEFT)
        c_div = Line(
            card.get_left() + RIGHT * 0.34,
            card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div.set_y(c_sub.get_bottom()[1] - 0.22)
        c_div.set_x(card.get_x())

        # Formula lines inside card
        formula_gen = mono("z = w₁·x₁ + w₂·x₂ + b", font_size=18, color=THEME.primary, weight="BOLD")
        formula_gen.next_to(c_div, DOWN, buff=0.3).align_to(c_title, LEFT)

        # Case 1 calculation block
        c1_tag = body(self.t("case1_tag"), font_size=17, color=THEME.fg, weight="SEMIBOLD")
        c1_eq = mono("(+2)·1 + (−1)·1 − 0.5", font_size=18, color=THEME.muted_fg)
        c1_res = mono("z = +0.5  >  0", font_size=20, color=THEME.chart_2, weight="BOLD")
        c1_out = heading(f"→  {self.t('fires_1')}", font_size=21, color=THEME.chart_2, weight="BOLD")
        c1_block = VGroup(c1_tag, c1_eq, c1_res, c1_out).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        c1_block.next_to(formula_gen, DOWN, buff=0.4).align_to(c_title, LEFT)

        # Case 2 calculation block (same position, swapped in vo5)
        c2_tag = body(self.t("case2_tag"), font_size=17, color=THEME.fg, weight="SEMIBOLD")
        c2_eq = mono("(+2)·0 + (−1)·1 − 0.5", font_size=18, color=THEME.muted_fg)
        c2_res = mono("z = −1.5  ≤  0", font_size=20, color=THEME.muted_fg, weight="BOLD")
        c2_out = heading(f"→  {self.t('quiet_0')}", font_size=21, color=THEME.muted_fg, weight="BOLD")
        c2_block = VGroup(c2_tag, c2_eq, c2_res, c2_out).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        c2_block.move_to(c1_block.get_center()).align_to(c_title, LEFT)

        card_base = VGroup(card, c_title, c_sub, c_div, formula_gen)

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(diag_headers, in1_node, in2_node, sum_group),
                FadeIn(card_base, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(
                Create(edge1),
                Create(edge2),
                FadeIn(w1_tag, w2_tag),
                run_time=1.1,
            )
            self.play(
                Indicate(w1_tag, color=THEME.chart_1, scale_factor=1.1),
                run_time=0.75,
            )
            self.play(
                Indicate(w2_tag, color=THEME.chart_3, scale_factor=1.1),
                run_time=0.75,
            )

        # Animated signal pulses flowing along edges into sum -> step -> fire!
        pulse1 = Dot(e1_start, radius=0.1, color=THEME.chart_1)
        pulse2 = Dot(e2_start, radius=0.1, color=THEME.chart_3)

        with self.speak(self.t("vo4"), pad_after=0.4):
            self.play(
                FadeIn(bias_pill, shift=UP * 0.12),
                GrowArrow(bias_arrow),
                FadeIn(step_group, arrow_sum_step),
                run_time=0.95,
            )
            self.play(
                MoveAlongPath(pulse1, edge1),
                MoveAlongPath(pulse2, edge2),
                FadeIn(c1_tag, c1_eq),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(
                FadeOut(pulse1, pulse2),
                FadeIn(sum_val, c1_res),
                run_time=0.65,
            )
            self.play(
                step_box.animate.set_stroke(THEME.chart_2, width=2.8),
                FadeIn(step_dot_hi),
                GrowArrow(out_arrow),
                FadeIn(out_badge_1, shift=DOWN * 0.12),
                FadeIn(c1_out),
                run_time=0.95,
            )

        # Case 2: flip x1 from 1 -> 0 so sum drops below threshold -> output 0
        in1_val_0 = mono("0", font_size=26, color=THEME.muted_fg, weight="BOLD").move_to(in1_pos)
        sum_val_neg = mono("z = −1.5", font_size=16, color=THEME.muted_fg, weight="BOLD").move_to(
            sum_val.get_center()
        )
        pulse1_b = Dot(e1_start, radius=0.08, color=THEME.muted_fg)
        pulse2_b = Dot(e2_start, radius=0.1, color=THEME.chart_3)

        with self.speak(self.t("vo5"), pad_after=0.45):
            self.play(
                Transform(in1_node[1], in1_val_0),
                in1_node[0].animate.set_stroke(THEME.muted_fg, width=2.2),
                edge1.animate.set_opacity(0.32),
                FadeOut(c1_block),
                FadeIn(c2_tag, c2_eq),
                run_time=0.85,
            )
            self.play(
                MoveAlongPath(pulse1_b, edge1),
                MoveAlongPath(pulse2_b, edge2),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(
                FadeOut(pulse1_b, pulse2_b, step_dot_hi),
                Transform(sum_val, sum_val_neg),
                step_box.animate.set_stroke(THEME.border, width=2.2),
                out_arrow.animate.set_color(THEME.muted_fg),
                FadeIn(step_dot_lo, c2_res, c2_out),
                Transform(out_badge_1, out_badge_0),
                run_time=0.95,
            )

        self._act2_objects = VGroup(
            diag_headers,
            in1_node,
            in2_node,
            edge1,
            edge2,
            w1_tag,
            w2_tag,
            sum_group,
            sum_val,
            bias_pill,
            bias_arrow,
            arrow_sum_step,
            step_group,
            step_dot_lo,
            out_arrow,
            out_badge_1,
            card_base,
            c2_tag,
            c2_eq,
            c2_res,
            c2_out,
        )

    # ------------------------------------------------------------------
    # ACT 3: Geometric view on 2D NumberPlane — live animated learning!
    # ------------------------------------------------------------------
    def _act3_geometric_learning(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        bounds = (-3.2, 3.2, -2.5, 2.5)
        plane = NumberPlane(
            x_range=[-3.2, 3.2, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=6.9,
            y_length=5.1,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.38,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.4,
                "stroke_opacity": 0.65,
            },
        ).move_to(LEFT * 2.55 + DOWN * 0.18)

        x_lbl = mono("x₁", font_size=18, color=THEME.muted_fg).next_to(
            plane.c2p(3.05, 0), DOWN, buff=0.14
        )
        y_lbl = mono("x₂", font_size=18, color=THEME.muted_fg).next_to(
            plane.c2p(0, 2.35), RIGHT, buff=0.14
        )
        plane_frame = RoundedRectangle(
            width=6.96,
            height=5.16,
            corner_radius=0.16,
            fill_opacity=0.0,
            stroke_color=THEME.border,
            stroke_width=1.4,
        ).move_to(plane.get_center())

        # 10 linearly separable points (5 blue class-1, 5 red class-0)
        pos_pts = [(0.8, 1.8), (1.9, 1.7), (2.3, 0.7), (1.1, 0.5), (2.1, -0.4)]
        neg_pts = [(-2.3, -1.2), (-1.3, -1.8), (-0.4, -1.4), (-1.9, 0.6), (-0.8, 1.2)]

        # Live ValueTrackers for weights & bias (authentic perceptron updates)
        w1_t = ValueTracker(-0.4)
        w2_t = ValueTracker(1.0)
        b_t = ValueTracker(0.2)

        pos_region = always_redraw(
            lambda: _make_halfplane_poly(
                plane, bounds, w1_t.get_value(), w2_t.get_value(), b_t.get_value(), THEME.chart_1, opacity=0.14
            )
        )
        neg_region = always_redraw(
            lambda: _make_halfplane_poly(
                plane, bounds, -w1_t.get_value(), -w2_t.get_value(), -b_t.get_value(), THEME.chart_8, opacity=0.12
            )
        )

        def _make_dec_line() -> Line:
            seg = _boundary_segment(*bounds, w1_t.get_value(), w2_t.get_value(), b_t.get_value())
            if seg is None:
                return Line(plane.c2p(0, 0), plane.c2p(0, 0), stroke_width=0)
            return Line(
                plane.c2p(*seg[0]),
                plane.c2p(*seg[1]),
                color=THEME.primary,
                stroke_width=3.8,
            )

        dec_line = always_redraw(_make_dec_line)

        def make_data_dot(pt: tuple[float, float], color: str) -> VGroup:
            p = plane.c2p(*pt)
            halo = Circle(radius=0.16, fill_color=color, fill_opacity=0.22, stroke_color=color, stroke_width=1.6).move_to(p)
            core = Dot(p, radius=0.085, color=color)
            return VGroup(halo, core)

        pos_dots = VGroup(*[make_data_dot(p, THEME.chart_1) for p in pos_pts])
        neg_dots = VGroup(*[make_data_dot(p, THEME.chart_8) for p in neg_pts])

        # Legend centered above the plane
        legend = VGroup(
            legend_chip(self.t("cls_1"), THEME.chart_1, font_size=17),
            legend_chip(self.t("cls_0"), THEME.chart_8, font_size=17),
        ).arrange(RIGHT, buff=0.5)
        legend.next_to(plane_frame, UP, buff=0.18)

        # Right-side Live Training Status Card
        card = ui_card(width=4.65, height=5.16)
        card.move_to(RIGHT * 3.8 + DOWN * 0.18)
        c_title = heading(self.t("train_title"), font_size=23, color=THEME.fg)
        c_title.next_to(card.get_top(), DOWN, buff=0.32).align_to(card.get_left(), LEFT).shift(RIGHT * 0.34)
        c_sub = body(self.t("train_sub"), font_size=16, color=THEME.muted_fg)
        c_sub.next_to(c_title, DOWN, buff=0.09, aligned_edge=LEFT)
        c_div = Line(
            card.get_left() + RIGHT * 0.34,
            card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div.set_y(c_sub.get_bottom()[1] - 0.22)
        c_div.set_x(card.get_x())

        # Dynamic live readouts inside card
        def _fmt_signed(v: float) -> str:
            sign = "+" if v >= 0 else "−"
            return f"{sign}{abs(v):.1f}"

        weights_readout = always_redraw(
            lambda: VGroup(
                mono(f"w₁ = {_fmt_signed(w1_t.get_value())}", font_size=21, color=THEME.chart_1, weight="BOLD"),
                mono(f"w₂ = {_fmt_signed(w2_t.get_value())}", font_size=21, color=THEME.chart_3, weight="BOLD"),
                mono(f"b  = {_fmt_signed(b_t.get_value())}", font_size=21, color=THEME.chart_4, weight="BOLD"),
            )
            .arrange(DOWN, buff=0.22, aligned_edge=LEFT)
            .next_to(c_div, DOWN, buff=0.32)
            .align_to(c_title, LEFT)
        )

        # Score meter inside card (updates cleanly via always_redraw!)
        def _count_correct() -> int:
            w1, w2, b = w1_t.get_value(), w2_t.get_value(), b_t.get_value()
            c = sum(1 for x, y in pos_pts if w1 * x + w2 * y + b > 0)
            c += sum(1 for x, y in neg_pts if w1 * x + w2 * y + b <= 0)
            return c

        def _make_score_block() -> VGroup:
            n_ok = _count_correct()
            bar_w = 3.92
            col = THEME.chart_2 if n_ok == 10 else THEME.chart_3
            lbl = heading(f"{self.t('correct_prefix')} {n_ok} / 10", font_size=20, color=col, weight="SEMIBOLD")
            track = RoundedRectangle(
                width=bar_w,
                height=0.22,
                corner_radius=0.11,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            fill = RoundedRectangle(
                width=max(0.24, bar_w * (n_ok / 10.0)),
                height=0.22,
                corner_radius=0.11,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).align_to(track, LEFT)
            lbl.next_to(track, UP, buff=0.14, aligned_edge=LEFT)
            grp = VGroup(lbl, track, fill)
            grp.move_to(np.array([card.get_x(), card.get_bottom()[1] + 1.48, 0.0]))
            return grp

        score_block = always_redraw(_make_score_block)

        # Bottom status pill inside card
        def make_status_note(text_str: str, color: str) -> VGroup:
            txt = body(text_str, font_size=15, color=color, weight="SEMIBOLD")
            box = RoundedRectangle(
                width=3.96,
                height=0.58,
                corner_radius=0.14,
                fill_color=color,
                fill_opacity=0.12,
                stroke_color=color,
                stroke_width=1.5,
            )
            txt.move_to(box.get_center())
            return VGroup(box, txt).move_to(np.array([card.get_x(), card.get_bottom()[1] + 0.56, 0.0]))

        status_mistake = make_status_note(self.t("mistake_tag"), THEME.chart_3)
        status_solved = make_status_note(self.t("solved_tag"), THEME.chart_2)

        with self.speak(self.t("vo6"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                Create(plane),
                FadeIn(plane_frame, x_lbl, y_lbl, legend),
                FadeIn(card, c_title, c_sub, c_div, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(
                LaggedStart(*[GrowFromCenter(d) for d in (*pos_dots, *neg_dots)], lag_ratio=0.05),
                run_time=1.1,
            )
            self.play(
                FadeIn(pos_region, neg_region, dec_line, weights_readout, score_block),
                run_time=0.95,
            )

        # Animated mistake-driven training sequence: 6/10 -> 8/10 -> 9/10 -> 10/10!
        def mistake_ring(pt: tuple[float, float]) -> Circle:
            return Circle(
                radius=0.28,
                stroke_color=THEME.chart_3,
                stroke_width=3.2,
                fill_opacity=0.0,
            ).move_to(plane.c2p(*pt))

        ring1 = mistake_ring(pos_pts[4])  # (2.1, -0.4)
        ring2 = mistake_ring(neg_pts[3])  # (-1.9, 0.6)
        ring3 = mistake_ring(neg_pts[4])  # (-0.8, 1.2)

        with self.speak(self.t("vo7"), pad_after=0.55):
            # Mistake 1: blue point (2.1, -0.4) in red zone -> nudge line!
            self.play(Create(ring1), FadeIn(status_mistake), run_time=0.5)
            self.play(
                w1_t.animate.set_value(0.3),
                w2_t.animate.set_value(0.85),
                b_t.animate.set_value(0.4),
                FadeOut(ring1),
                run_time=1.15,
                rate_func=smooth,
            )
            # Mistake 2: red point (-1.9, 0.6) in blue zone -> nudge line!
            self.play(Create(ring2), run_time=0.45)
            self.play(
                w1_t.animate.set_value(0.9),
                w2_t.animate.set_value(0.65),
                b_t.animate.set_value(0.0),
                FadeOut(ring2),
                run_time=1.15,
                rate_func=smooth,
            )
            # Mistake 3: red point (-0.8, 1.2) still in blue zone -> final nudge!
            self.play(Create(ring3), run_time=0.45)
            self.play(
                w1_t.animate.set_value(1.2),
                w2_t.animate.set_value(0.5),
                b_t.animate.set_value(-0.5),
                FadeOut(ring3),
                run_time=1.2,
                rate_func=smooth,
            )
            self.play(Transform(status_mistake, status_solved), run_time=0.55)

        self._act3_objects = VGroup(
            plane,
            plane_frame,
            x_lbl,
            y_lbl,
            legend,
            pos_region,
            neg_region,
            dec_line,
            pos_dots,
            neg_dots,
            card,
            c_title,
            c_sub,
            c_div,
            weights_readout,
            score_block,
            status_mistake,
        )

    # ------------------------------------------------------------------
    # ACT 4: The famous XOR wall — 4 diagonal points, 1 straight line fails!
    # ------------------------------------------------------------------
    def _act4_xor_wall(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        bounds = (-0.55, 1.55, -0.55, 1.55)
        self.xor_plane = NumberPlane(
            x_range=[-0.55, 1.55, 0.5],
            y_range=[-0.55, 1.55, 0.5],
            x_length=5.2,
            y_length=4.55,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.4,
                "stroke_opacity": 0.65,
            },
        ).move_to(LEFT * 2.55 + UP * 0.14)

        self.xor_frame = RoundedRectangle(
            width=5.26,
            height=4.61,
            corner_radius=0.16,
            fill_opacity=0.0,
            stroke_color=THEME.border,
            stroke_width=1.4,
        ).move_to(self.xor_plane.get_center())

        xor_xlbl = mono("x₁", font_size=17, color=THEME.muted_fg).next_to(
            self.xor_plane.c2p(1.45, 0), DOWN, buff=0.12
        )
        xor_ylbl = mono("x₂", font_size=17, color=THEME.muted_fg).next_to(
            self.xor_plane.c2p(0, 1.42), LEFT, buff=0.12
        )
        self.xor_axes_lbls = VGroup(xor_xlbl, xor_ylbl)

        # 4 XOR corners: (0,0)->0, (1,1)->0 (red); (1,0)->1, (0,1)->1 (blue)
        xor_specs = [
            ((0, 0), 0, THEME.chart_8, "(0, 0)", DL),
            ((1, 1), 0, THEME.chart_8, "(1, 1)", UR),
            ((1, 0), 1, THEME.chart_1, "(1, 0)", DR),
            ((0, 1), 1, THEME.chart_1, "(0, 1)", UL),
        ]
        self.xor_nodes = VGroup()
        xor_pos_map: dict[tuple[int, int], np.ndarray] = {}
        for (cx, cy), cls_val, col, coord_str, direction in xor_specs:
            p = self.xor_plane.c2p(cx, cy)
            xor_pos_map[(cx, cy)] = p
            ring = Circle(radius=0.26, fill_color=col, fill_opacity=0.22, stroke_color=col, stroke_width=2.6).move_to(p)
            num = mono(str(cls_val), font_size=22, color=THEME.fg, weight="BOLD").move_to(p)
            tag = mono(coord_str, font_size=16, color=THEME.muted_fg).next_to(ring, direction, buff=0.1)
            self.xor_nodes.add(VGroup(ring, num, tag))

        # Diagonal dashed X highlighting the entanglement
        diag_red = DashedLine(
            xor_pos_map[(0, 0)], xor_pos_map[(1, 1)], color=THEME.chart_8, stroke_width=1.8, stroke_opacity=0.45
        )
        diag_blue = DashedLine(
            xor_pos_map[(1, 0)], xor_pos_map[(0, 1)], color=THEME.chart_1, stroke_width=1.8, stroke_opacity=0.45
        )
        diags = VGroup(diag_red, diag_blue)

        # Animated single straight line attempting to separate XOR
        xw1 = ValueTracker(1.0)
        xw2 = ValueTracker(1.0)
        xb = ValueTracker(-0.5)
        line_color_state = [THEME.primary]

        xor_pos_reg = always_redraw(
            lambda: _make_halfplane_poly(
                self.xor_plane, bounds, xw1.get_value(), xw2.get_value(), xb.get_value(), THEME.chart_1, opacity=0.13
            )
        )
        xor_neg_reg = always_redraw(
            lambda: _make_halfplane_poly(
                self.xor_plane, bounds, -xw1.get_value(), -xw2.get_value(), -xb.get_value(), THEME.chart_8, opacity=0.11
            )
        )

        def _make_xor_line() -> Line:
            seg = _boundary_segment(*bounds, xw1.get_value(), xw2.get_value(), xb.get_value())
            if seg is None:
                return Line(self.xor_plane.c2p(0, 0), self.xor_plane.c2p(0, 0), stroke_width=0)
            return Line(
                self.xor_plane.c2p(*seg[0]),
                self.xor_plane.c2p(*seg[1]),
                color=line_color_state[0],
                stroke_width=4.0,
            )

        xor_line = always_redraw(_make_xor_line)

        # Right-hand XOR card
        card = ui_card(width=4.75, height=4.61)
        card.move_to(RIGHT * 3.65 + UP * 0.14)
        c_title = heading(self.t("xor_title"), font_size=23, color=THEME.fg)
        c_title.next_to(card.get_top(), DOWN, buff=0.26).align_to(card.get_left(), LEFT).shift(RIGHT * 0.34)
        c_sub = body(self.t("xor_sub"), font_size=16, color=THEME.muted_fg)
        c_sub.next_to(c_title, DOWN, buff=0.08, aligned_edge=LEFT)
        c_div = Line(
            card.get_left() + RIGHT * 0.34,
            card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div.set_y(c_sub.get_bottom()[1] - 0.18)
        c_div.set_x(card.get_x())

        rule_txt = body(self.t("xor_rule"), font_size=16, color=THEME.fg, weight="MEDIUM")
        rule_txt.next_to(c_div, DOWN, buff=0.22).align_to(c_title, LEFT)

        # Mini XOR truth table (4 crisp rows)
        def tt_row(a_s: str, b_s: str, out_s: str, col: str) -> VGroup:
            lhs = mono(f"({a_s}, {b_s})  →", font_size=17, color=THEME.muted_fg)
            rhs = mono(out_s, font_size=18, color=col, weight="BOLD")
            dot = Dot(radius=0.06, color=col)
            rhs.next_to(lhs, RIGHT, buff=0.22)
            dot.next_to(rhs, RIGHT, buff=0.18)
            return VGroup(lhs, rhs, dot)

        tt = VGroup(
            tt_row("0", "0", "0", THEME.chart_8),
            tt_row("0", "1", "1", THEME.chart_1),
            tt_row("1", "0", "1", THEME.chart_1),
            tt_row("1", "1", "0", THEME.chart_8),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        tt.next_to(rule_txt, DOWN, buff=0.24).align_to(c_title, LEFT)

        stuck_pill = word_pill(self.t("xor_stuck"), accent=THEME.chart_8, font_size=17, pad_y=0.14)
        stuck_pill.move_to(np.array([card.get_x(), card.get_bottom()[1] + 0.52, 0.0]))

        # Bottom-wide verdict banner cleanly below both boxes (zero overlap!)
        verdict_txt = heading(self.t("xor_verdict"), font_size=19, color=THEME.chart_8, weight="SEMIBOLD")
        verdict_box = ui_card(
            width=verdict_txt.width + 0.85,
            height=0.66,
            corner_radius=0.16,
            fill_color=THEME.card,
            stroke_color=THEME.chart_8,
            stroke_width=2.0,
        ).move_to(DOWN * 2.82)
        verdict_txt.move_to(verdict_box.get_center())
        verdict = VGroup(verdict_box, verdict_txt)

        # Error rings for failed points
        err_11 = Circle(radius=0.38, stroke_color=THEME.chart_8, stroke_width=3.6, fill_opacity=0).move_to(xor_pos_map[(1, 1)])
        err_00 = Circle(radius=0.38, stroke_color=THEME.chart_8, stroke_width=3.6, fill_opacity=0).move_to(xor_pos_map[(0, 0)])
        err_01 = Circle(radius=0.38, stroke_color=THEME.chart_8, stroke_width=3.6, fill_opacity=0).move_to(xor_pos_map[(0, 1)])

        with self.speak(self.t("vo8"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                Create(self.xor_plane),
                FadeIn(self.xor_frame, self.xor_axes_lbls),
                FadeIn(card, c_title, c_sub, c_div, rule_txt, tt, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(
                LaggedStart(*[GrowFromCenter(n) for n in self.xor_nodes], lag_ratio=0.16),
                Create(diags),
                run_time=1.25,
            )

        with self.speak(self.t("vo9"), pad_after=0.5):
            # Try 1: diagonal separating (0,0) -> traps (1,1) on wrong side!
            self.play(FadeIn(xor_pos_reg, xor_neg_reg, xor_line), run_time=0.7)
            self.play(Create(err_11), FadeIn(stuck_pill), run_time=0.5)
            # Try 2: swing to separate (1,1) -> traps (0,0)!
            self.play(
                FadeOut(err_11),
                xw1.animate.set_value(-1.0),
                xw2.animate.set_value(-1.0),
                xb.animate.set_value(1.5),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(Create(err_00), run_time=0.45)
            # Try 3: tilt vertical -> traps (0,1) on red side and (1,1) on blue side!
            self.play(
                FadeOut(err_00),
                xw1.animate.set_value(1.0),
                xw2.animate.set_value(-0.15),
                xb.animate.set_value(-0.42),
                run_time=1.0,
                rate_func=smooth,
            )
            self.play(Create(err_01), run_time=0.4)
            # Final red wall: swing back to x1 + x2 = 0.5 -> (1,1) is clearly trapped!
            line_color_state[0] = THEME.chart_8
            self.play(
                FadeOut(err_01),
                xw1.animate.set_value(1.0),
                xw2.animate.set_value(1.0),
                xb.animate.set_value(-0.5),
                run_time=0.85,
                rate_func=smooth,
            )
            self.play(Create(err_11), FadeIn(verdict, shift=UP * 0.15), run_time=0.65)

        self._act4_cleanup = VGroup(
            diags, xor_pos_reg, xor_neg_reg, xor_line,
            err_11, card, c_title, c_sub, c_div, rule_txt, tt, stuck_pill, verdict,
        )

    # ------------------------------------------------------------------
    # ACT 5: Two neurons = two lines (MLP solves XOR!) + CTA to Lab above
    # ------------------------------------------------------------------
    def _act5_mlp_bridge_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        bounds = (-0.55, 1.55, -0.55, 1.55)
        plane = self.xor_plane

        # Two straight lines carving out the exact diagonal XOR band:
        # Line A: x1 + x2 = 0.45  |  Line B: x1 + x2 = 1.55
        seg_a = _boundary_segment(*bounds, 1.0, 1.0, -0.45)
        seg_b = _boundary_segment(*bounds, 1.0, 1.0, -1.55)
        assert seg_a is not None and seg_b is not None
        line_a = Line(plane.c2p(*seg_a[0]), plane.c2p(*seg_a[1]), color=THEME.chart_2, stroke_width=3.8)
        line_b = Line(plane.c2p(*seg_b[0]), plane.c2p(*seg_b[1]), color=THEME.chart_2, stroke_width=3.8)

        # Shaded diagonal band between Line A and Line B (emerald!)
        xmin, xmax, ymin, ymax = bounds
        rect = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
        band_poly_pts = _clip_polygon_halfplane(
            _clip_polygon_halfplane(rect, 1.0, 1.0, -0.45),
            -1.0,
            -1.0,
            1.55,
        )
        band_poly = Polygon(
            *[plane.c2p(x, y) for x, y in band_poly_pts],
            fill_color=THEME.chart_2,
            fill_opacity=0.2,
            stroke_width=0,
        )

        # Solved badge above the XOR plane
        two_lines_pill = word_pill(self.t("two_lines"), accent=THEME.chart_2, font_size=17, pad_y=0.14, filled=True)
        two_lines_pill.next_to(self.xor_frame, UP, buff=0.16)

        # Right-side Mini MLP Diagram Card (2 -> 2 -> 1), aligned cleanly with xor_frame
        mlp_card = ui_card(width=5.32, height=4.61, stroke_color=THEME.primary, stroke_width=1.8)
        mlp_card.move_to(RIGHT * 3.42 + UP * 0.14)
        m_title = heading(self.t("mlp_title"), font_size=22, color=THEME.fg)
        m_title.next_to(mlp_card.get_top(), DOWN, buff=0.26).align_to(mlp_card.get_left(), LEFT).shift(RIGHT * 0.32)
        m_sub = body(self.t("mlp_sub"), font_size=16, color=THEME.muted_fg)
        m_sub.next_to(m_title, DOWN, buff=0.07, aligned_edge=LEFT)
        m_div = Line(
            mlp_card.get_left() + RIGHT * 0.32,
            mlp_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        m_div.set_y(m_sub.get_bottom()[1] - 0.18)
        m_div.set_x(mlp_card.get_x())

        # Mini 2-2-1 network inside mlp_card (generous vertical clearance)
        net_cx = mlp_card.get_x()
        net_cy = mlp_card.get_y() + 0.08
        p_x1 = np.array([net_cx - 1.75, net_cy + 0.58, 0.0])
        p_x2 = np.array([net_cx - 1.75, net_cy - 0.58, 0.0])
        p_h1 = np.array([net_cx, net_cy + 0.58, 0.0])
        p_h2 = np.array([net_cx, net_cy - 0.58, 0.0])
        p_out = np.array([net_cx + 1.72, net_cy, 0.0])

        def net_node(pos: np.ndarray, label: str, col: str, r: float = 0.3) -> VGroup:
            c = Circle(radius=r, fill_color=THEME.bg, fill_opacity=1.0, stroke_color=col, stroke_width=2.6).move_to(pos)
            t = mono(label, font_size=16, color=THEME.fg, weight="BOLD").move_to(pos)
            return VGroup(c, t)

        mn_x1 = net_node(p_x1, "x₁", THEME.border, 0.26)
        mn_x2 = net_node(p_x2, "x₂", THEME.border, 0.26)
        mn_h1 = net_node(p_h1, "N₁", THEME.chart_2, 0.31)
        mn_h2 = net_node(p_h2, "N₂", THEME.chart_2, 0.31)
        mn_out = net_node(p_out, "ŷ", THEME.primary, 0.33)

        mlp_edges = VGroup(
            Line(p_x1, p_h1, color=THEME.chart_1, stroke_width=2.4),
            Line(p_x1, p_h2, color=THEME.chart_3, stroke_width=2.0),
            Line(p_x2, p_h1, color=THEME.chart_1, stroke_width=2.4),
            Line(p_x2, p_h2, color=THEME.chart_3, stroke_width=2.0),
            Line(p_h1, p_out, color=THEME.chart_2, stroke_width=3.0),
            Line(p_h2, p_out, color=THEME.chart_2, stroke_width=3.0),
        )
        mlp_nodes = VGroup(mn_x1, mn_x2, mn_h1, mn_h2, mn_out)

        mlp_note = body(self.t("mlp_note"), font_size=14, color=THEME.muted_fg, weight="MEDIUM")
        mlp_note.move_to(np.array([mlp_card.get_x(), mlp_card.get_bottom()[1] + 0.98, 0.0]))

        next_pill = word_pill(self.t("next_badge"), accent=THEME.primary, font_size=16, pad_y=0.13)
        next_pill.move_to(np.array([mlp_card.get_x(), mlp_card.get_bottom()[1] + 0.44, 0.0]))

        act5_stage = VGroup(
            self.xor_plane,
            self.xor_frame,
            self.xor_axes_lbls,
            self.xor_nodes,
            band_poly,
            line_a,
            line_b,
            two_lines_pill,
            mlp_card,
            m_title,
            m_sub,
            m_div,
            mlp_edges,
            mlp_nodes,
            mlp_note,
            next_pill,
        )

        with self.speak(self.t("vo10"), pad_after=0.4):
            self.play(
                FadeOut(self._act4_cleanup, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                Create(line_a),
                Create(line_b),
                FadeIn(band_poly),
                FadeIn(two_lines_pill, shift=DOWN * 0.12),
                run_time=1.15,
            )
            self.play(
                FadeIn(mlp_card, m_title, m_sub, m_div, shift=LEFT * 0.15),
                Create(mlp_edges),
                LaggedStart(*[GrowFromCenter(n) for n in mlp_nodes], lag_ratio=0.12),
                run_time=1.25,
            )
            self.play(
                Indicate(mn_h1[0], color=THEME.chart_2, scale_factor=1.18),
                Indicate(mn_h2[0], color=THEME.chart_2, scale_factor=1.18),
                run_time=0.8,
            )

        # Final CTA banner connecting directly back to the interactive Perceptron Lab above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.1),
            height=1.45,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo11"), pad_after=0.75) as vo:
            self.play(
                FadeIn(mlp_note, shift=UP * 0.12),
                FadeIn(next_pill, shift=UP * 0.12),
                run_time=0.85,
            )
            self.wait(max(0.5, vo.remaining - 3.6))
            self.play(
                FadeOut(act5_stage, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )

        self.wait(0.6)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
