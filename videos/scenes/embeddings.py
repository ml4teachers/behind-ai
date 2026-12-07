"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/embeddings.

Golden reference template for all behind-ai explainer scenes:
- Clean `COPY = {"de": {...}, "en": {...}}` dictionary driving all labels & voiceover.
- Exact behind-ai design system (Inter, JetBrains Mono, Sky accent, chart-1..8).
- Synchronized Gemini 3.8 TTS narration + automatic WebVTT subtitles.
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
    Angle,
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
    NumberPlane,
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

SCENE_CLASS = "EmbeddingsExplainer"
POSTER_AT = {"de": 55.0, "en": 56.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Daten",
        "title": "Embeddings",
        "subtitle": "Wie KI-Modelle Bedeutung in Zahlen übersetzen",
        "ch1": "01  ·  Das Problem",
        "w_dog": "Hund",
        "w_cat": "Katze",
        "w_car": "Auto",
        "similar": "ähnlich",
        "mismatch": "4812 und 4813 liegen direkt nebeneinander  –  Bedeutung: völlig verschieden",
        "vo1": (
            "Ein Sprachmodell kennt keine Wörter – es rechnet nur mit Zahlen. "
            "Aber wie weiss es dann, dass Hund und Katze viel näher beieinander liegen "
            "als Hund und Auto?"
        ),
        "vo2": (
            "Eine einfache Nummer pro Wort reicht nicht. "
            "Wenn Hund die Nummer 4812 bekommt und Auto die 4813, "
            "dann liegen die Zahlen nebeneinander – die Bedeutungen aber nicht."
        ),
        "ch2": "02  ·  Wörter als Vektoren",
        "feat1": "Merkmal 1",
        "feat2": "Merkmal 2",
        "panel_title": "Zahlenvektoren",
        "panel_sub": "Jedes Wort = Koordinaten",
        "panel_note": "Ähnliche Wörter → ähnliche Zahlen",
        "vo3": (
            "Die Lösung heisst Embedding. Statt einer einzigen Nummer bekommt jedes Wort "
            "eine ganze Liste von Zahlen – einen Vektor."
        ),
        "vo4": (
            "Man kann sich diesen Vektor als Pfeil in einem Raum vorstellen. "
            "Hund und Katze zeigen fast in dieselbe Richtung. Auto zeigt ganz woanders hin."
        ),
        "ch3": "03  ·  Bedeutungs-Inseln",
        "cat_animals": "Tiere",
        "cat_food": "Essen",
        "cat_vehicles": "Fahrzeuge",
        "cat_music": "Musik",
        "w_horse": "Pferd",
        "w_sheep": "Schaf",
        "w_bread": "Brot",
        "w_cheese": "Käse",
        "w_apple": "Apfel",
        "w_banana": "Banane",
        "w_train": "Zug",
        "w_bike": "Fahrrad",
        "w_ship": "Schiff",
        "w_guitar": "Gitarre",
        "w_piano": "Klavier",
        "w_violin": "Geige",
        "w_puppy": "Welpe",
        "vo5": (
            "Ein Modell lernt diese Positionen aus Milliarden von Texten. "
            "Wörter, die oft in ähnlichen Sätzen vorkommen, rücken automatisch zusammen."
        ),
        "vo6": (
            "So entstehen ganze Bedeutungs-Inseln: Tiere bei Tieren, Essen bei Essen, "
            "Fahrzeuge bei Fahrzeugen. Ein neues Wort wie Welpe landet von selbst direkt "
            "neben Hund und Katze."
        ),
        "ch4": "04  ·  Cosinus-Ähnlichkeit",
        "cos_title": "Cosinus-Ähnlichkeit",
        "cos_sub": "Winkel θ zwischen zwei Pfeilen",
        "cos_close_lbl": "Hund ↔ Katze  (14°)",
        "cos_close_verdict": "sehr ähnliche Bedeutung",
        "cos_far_lbl": "Hund ↔ Auto  (82°)",
        "cos_far_verdict": "kaum verwandt",
        "vo7": (
            "Wie misst das Modell genau, wie ähnlich zwei Wörter sind? "
            "Über den Winkel zwischen ihren Pfeilen – das ist die Cosinus-Ähnlichkeit."
        ),
        "vo8": (
            "Zwischen Hund und Katze ist der Winkel winzig, der Wert liegt nahe bei eins. "
            "Zwischen Hund und Auto öffnet sich der Winkel weit – der Wert fällt gegen null."
        ),
        "ch5": "05  ·  Richtungen tragen Bedeutung",
        "w_man": "Mann",
        "w_woman": "Frau",
        "w_king": "König",
        "w_queen": "Königin",
        "same_dir": "gleiche Richtung",
        "vo9": "Und es kommt noch besser: Nicht nur Orte, auch Richtungen im Raum tragen Bedeutung.",
        "vo10": (
            "Der Schritt von Mann zu Frau zeigt in dieselbe Richtung wie der Schritt "
            "von König zu Königin. Bedeutung wird damit buchstäblich berechenbar."
        ),
        "ch6": "06  ·  In der Realität: 768 Dimensionen",
        "dim_badge": "768 Dimensionen",
        "nums_strip": "[  0.82,  0.68, -0.31,  0.47, -0.12,  0.91,   …  (768 Zahlen)  …  , -0.19  ]",
        "app1_t": "Semantische Suche",
        "app1_d": "Findet Sinn statt\nnur Stichwörter",
        "app2_t": "Übersetzung",
        "app2_d": "Gleiche Bedeutung\nüber Sprachen hinweg",
        "app3_t": "RAG",
        "app3_d": "Holt passende Fakten\nins Sprachmodell",
        "vo11": (
            "In der Realität hat ein Embedding nicht zwei Zahlen, sondern hunderte – "
            "auf dieser Seite sind es genau 768 Dimensionen. "
            "Die Karte oben drückt diesen riesigen Raum auf zwei Dimensionen zusammen."
        ),
        "cta_title": "Probier es oben auf der Karte direkt selbst aus",
        "cta_sub": "Tipp ein eigenes Wort ein und entdecke seine Nachbarschaft.",
        "vo12": (
            "Genau diese Zahlenvektoren stecken hinter semantischer Suche, Übersetzung und RAG. "
            "Tipp oben einfach ein eigenes Wort ein – und schau, in welcher Nachbarschaft es landet."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Data",
        "title": "Embeddings",
        "subtitle": "How AI models turn meaning into numbers",
        "ch1": "01  ·  The Problem",
        "w_dog": "Dog",
        "w_cat": "Cat",
        "w_car": "Car",
        "similar": "similar",
        "mismatch": "4812 and 4813 sit right next to each other  –  meaning: completely different",
        "vo1": (
            "A language model doesn't know words — it only calculates with numbers. "
            "So how does it know that dog and cat belong close together, "
            "while dog and car do not?"
        ),
        "vo2": (
            "A single ID number per word isn't enough. "
            "If dog gets number 4812 and car gets 4813, "
            "the numbers sit side by side — even though their meanings don't."
        ),
        "ch2": "02  ·  Words as Vectors",
        "feat1": "Feature 1",
        "feat2": "Feature 2",
        "panel_title": "Number Vectors",
        "panel_sub": "Every word = coordinates",
        "panel_note": "Similar words → similar numbers",
        "vo3": (
            "The solution is called an embedding. Instead of a single ID, "
            "each word gets a whole list of numbers — a vector."
        ),
        "vo4": (
            "You can picture this vector as an arrow in space. "
            "Dog and cat point in almost the same direction. Car points somewhere else entirely."
        ),
        "ch3": "03  ·  Islands of Meaning",
        "cat_animals": "Animals",
        "cat_food": "Food",
        "cat_vehicles": "Vehicles",
        "cat_music": "Music",
        "w_horse": "Horse",
        "w_sheep": "Sheep",
        "w_bread": "Bread",
        "w_cheese": "Cheese",
        "w_apple": "Apple",
        "w_banana": "Banana",
        "w_train": "Train",
        "w_bike": "Bicycle",
        "w_ship": "Ship",
        "w_guitar": "Guitar",
        "w_piano": "Piano",
        "w_violin": "Violin",
        "w_puppy": "Puppy",
        "vo5": (
            "A model learns these positions from billions of texts. "
            "Words that appear in similar contexts naturally pull closer together."
        ),
        "vo6": (
            "Whole islands of meaning emerge: animals with animals, food with food, "
            "vehicles with vehicles. A new word like puppy automatically lands right next to dog and cat."
        ),
        "ch4": "04  ·  Cosine Similarity",
        "cos_title": "Cosine Similarity",
        "cos_sub": "Angle θ between two arrows",
        "cos_close_lbl": "Dog ↔ Cat  (14°)",
        "cos_close_verdict": "very similar meaning",
        "cos_far_lbl": "Dog ↔ Car  (82°)",
        "cos_far_verdict": "barely related",
        "vo7": (
            "How does the model measure exactly how similar two words are? "
            "Through the angle between their arrows — that is cosine similarity."
        ),
        "vo8": (
            "Between dog and cat the angle is tiny, so the score is close to one. "
            "Between dog and car the angle opens wide — and the score drops toward zero."
        ),
        "ch5": "05  ·  Directions Carry Meaning",
        "w_man": "Man",
        "w_woman": "Woman",
        "w_king": "King",
        "w_queen": "Queen",
        "same_dir": "same direction",
        "vo9": "And it gets even better: not just locations, but directions in space carry meaning.",
        "vo10": (
            "The step from man to woman points in the exact same direction as the step "
            "from king to queen. Meaning literally becomes computable."
        ),
        "ch6": "06  ·  In Reality: 768 Dimensions",
        "dim_badge": "768 Dimensions",
        "nums_strip": "[  0.82,  0.68, -0.31,  0.47, -0.12,  0.91,   …  (768 numbers)  …  , -0.19  ]",
        "app1_t": "Semantic Search",
        "app1_d": "Matches meaning,\nnot just keywords",
        "app2_t": "Translation",
        "app2_d": "Shared meaning\nacross languages",
        "app3_t": "RAG",
        "app3_d": "Brings relevant facts\ninto the model",
        "vo11": (
            "In reality, an embedding isn't just two numbers, it's hundreds — "
            "on this page, exactly 768 dimensions. "
            "The map above compresses that vast space down into two dimensions."
        ),
        "cta_title": "Try it yourself on the map above",
        "cta_sub": "Type any word and watch which neighborhood it lands in.",
        "vo12": (
            "These exact number vectors power semantic search, translation, and RAG. "
            "Just type a word of your own above — and see which neighborhood it lands in."
        ),
    },
}


class EmbeddingsExplainer(BehindAIScene):
    """Complete 6-act bilingual explainer video for /embeddings (~1:45–1:55)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_problem()
        self._act2_words_to_vectors()
        self._act3_semantic_clusters()
        self._act4_cosine_similarity()
        self._act5_vector_directions()
        self._act6_high_dimensions_and_outro()

    # ------------------------------------------------------------------
    # ACT 1: Title + Why simple numbers / IDs aren't enough
    # ------------------------------------------------------------------
    def _act1_title_and_problem(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=62, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=28, color=THEME.muted_fg)
        accent_bar = RoundedRectangle(
            width=1.4,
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
        p_hund = word_pill(self.t("w_dog"), accent=THEME.chart_1, font_size=32)
        p_katze = word_pill(self.t("w_cat"), accent=THEME.chart_1, font_size=32)
        p_auto = word_pill(self.t("w_car"), accent=THEME.chart_8, font_size=32)
        pills = VGroup(p_hund, p_katze, p_auto).arrange(RIGHT, buff=0.9)
        pills.move_to(UP * 0.55)

        with self.speak(self.t("vo1"), pad_after=0.35) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(p_hund, shift=UP * 0.25),
                    FadeIn(p_katze, shift=UP * 0.25),
                    FadeIn(p_auto, shift=UP * 0.25),
                    lag_ratio=0.25,
                ),
                run_time=1.3,
            )
            near_arc = DashedLine(
                p_hund.get_top() + UP * 0.18,
                p_katze.get_top() + UP * 0.18,
                color=THEME.chart_1,
                stroke_width=2.5,
                dash_length=0.1,
            )
            near_lbl = body(self.t("similar"), font_size=20, color=THEME.chart_1, weight="MEDIUM")
            near_lbl.next_to(near_arc, UP, buff=0.12)
            self.wait(max(0.2, vo.remaining - 2.4))
            self.play(Create(near_arc), FadeIn(near_lbl), run_time=0.8)

        id_hund = mono("#4812", font_size=26, color=THEME.muted_fg).next_to(p_hund, DOWN, buff=0.55)
        id_katze = mono("#9104", font_size=26, color=THEME.muted_fg).next_to(p_katze, DOWN, buff=0.55)
        id_auto = mono("#4813", font_size=26, color=THEME.muted_fg).next_to(p_auto, DOWN, buff=0.55)

        arr1 = Arrow(p_hund.get_bottom(), id_hund.get_top(), buff=0.1, color=THEME.border, stroke_width=2.2, tip_length=0.16)
        arr2 = Arrow(p_katze.get_bottom(), id_katze.get_top(), buff=0.1, color=THEME.border, stroke_width=2.2, tip_length=0.16)
        arr3 = Arrow(p_auto.get_bottom(), id_auto.get_top(), buff=0.1, color=THEME.border, stroke_width=2.2, tip_length=0.16)

        mismatch_txt = body(self.t("mismatch"), font_size=20, color=THEME.fg, weight="MEDIUM")
        mismatch_box = ui_card(
            width=mismatch_txt.width + 0.85,
            height=0.88,
            stroke_color=THEME.chart_8,
            stroke_width=1.8,
        )
        mismatch_box.move_to(DOWN * 1.95)
        mismatch_txt.move_to(mismatch_box.get_center())
        mismatch = VGroup(mismatch_box, mismatch_txt)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                FadeOut(near_arc),
                FadeOut(near_lbl),
                LaggedStart(
                    FadeIn(arr1, id_hund),
                    FadeIn(arr2, id_katze),
                    FadeIn(arr3, id_auto),
                    lag_ratio=0.22,
                ),
                run_time=1.3,
            )
            self.wait(0.6)
            self.play(
                id_hund.animate.set_color(THEME.chart_3),
                id_auto.animate.set_color(THEME.chart_3),
                Indicate(id_hund, color=THEME.chart_3, scale_factor=1.12),
                Indicate(id_auto, color=THEME.chart_3, scale_factor=1.12),
                run_time=1.1,
            )
            self.play(FadeIn(mismatch, shift=UP * 0.2), run_time=0.8)

        self._act1_objects = VGroup(
            pills, arr1, arr2, arr3, id_hund, id_katze, id_auto, mismatch
        )

    # ------------------------------------------------------------------
    # ACT 2: Words become vectors (arrows in coordinate space)
    # ------------------------------------------------------------------
    def _act2_words_to_vectors(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        self.plane = NumberPlane(
            x_range=[-4.5, 4.5, 1],
            y_range=[-3.5, 3.5, 1],
            x_length=6.8,
            y_length=5.3,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 1.0,
                "stroke_opacity": 0.45,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.6,
                "stroke_opacity": 0.7,
            },
        )
        self.plane.move_to(LEFT * 2.55 + DOWN * 0.15)
        origin_pt = self.plane.c2p(0, 0)
        origin_dot = Dot(origin_pt, radius=0.06, color=THEME.fg)

        x_lbl = body(self.t("feat1"), font_size=16, color=THEME.muted_fg).next_to(
            self.plane.c2p(4.4, 0), DOWN, buff=0.16
        ).shift(LEFT * 0.5)
        y_lbl = body(self.t("feat2"), font_size=16, color=THEME.muted_fg).next_to(
            self.plane.c2p(0, 3.35), RIGHT, buff=0.14
        )
        self.plane_labels = VGroup(x_lbl, y_lbl)

        panel = ui_card(width=4.75, height=4.65)
        panel.move_to(RIGHT * 3.85 + DOWN * 0.15)
        panel_title = heading(self.t("panel_title"), font_size=24, color=THEME.fg)
        panel_title.next_to(panel.get_top(), DOWN, buff=0.35).align_to(panel.get_left(), LEFT).shift(RIGHT * 0.35)
        panel_sub = body(self.t("panel_sub"), font_size=17, color=THEME.muted_fg)
        panel_sub.next_to(panel_title, DOWN, buff=0.1, aligned_edge=LEFT)
        panel_div = Line(
            panel.get_left() + RIGHT * 0.35,
            panel.get_right() + LEFT * 0.35,
            color=THEME.border,
            stroke_width=1.2,
        )
        panel_div.set_y(panel_sub.get_bottom()[1] - 0.24)
        panel_div.set_x(panel.get_x())

        def make_vec_row(word: str, vec_str: str, color: str) -> VGroup:
            d = Dot(radius=0.075, color=color)
            w = heading(word, font_size=22, color=THEME.fg, weight="SEMIBOLD")
            v = mono(vec_str, font_size=18, color=color)
            w.next_to(d, RIGHT, buff=0.14)
            v.next_to(VGroup(d, w), RIGHT, buff=0.25)
            return VGroup(d, w, v)

        row_hund = make_vec_row(self.t("w_dog"), "[ 0.82,  0.68]", THEME.chart_1)
        row_katze = make_vec_row(self.t("w_cat"), "[ 0.76,  0.54]", THEME.chart_1)
        row_auto = make_vec_row(self.t("w_car"), "[-0.68,  0.61]", THEME.chart_8)

        rows = VGroup(row_hund, row_katze, row_auto).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        rows.next_to(panel_div, DOWN, buff=0.42).align_to(panel_title, LEFT)
        for r in (row_hund, row_katze, row_auto):
            r[2].align_to(panel.get_right() + LEFT * 0.32, RIGHT)

        panel_note = body(
            self.t("panel_note"),
            font_size=17,
            color=THEME.primary,
            weight="MEDIUM",
        ).next_to(panel.get_bottom(), UP, buff=0.35)

        self.panel_group = VGroup(panel, panel_title, panel_sub, panel_div, panel_note)

        coords = {
            "dog": (self.t("w_dog"), 3.2, 2.55, THEME.chart_1, UR),
            "cat": (self.t("w_cat"), 2.95, 1.75, THEME.chart_1, RIGHT),
            "car": (self.t("w_car"), -2.75, 2.2, THEME.chart_8, UL),
        }
        vec_arrows: dict[str, Arrow] = {}
        vec_dots: dict[str, Dot] = {}
        vec_tags: dict[str, VGroup] = {}

        for key, (label, cx, cy, col, direction) in coords.items():
            tip = self.plane.c2p(cx, cy)
            vec_arrows[key] = Arrow(origin_pt, tip, buff=0, color=col, stroke_width=3.6, tip_length=0.2)
            vec_dots[key] = Dot(tip, radius=0.09, color=col)
            lbl = heading(label, font_size=21, color=col, weight="SEMIBOLD")
            lbl.next_to(vec_dots[key], direction, buff=0.14)
            vec_tags[key] = lbl

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.2),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                Create(self.plane, run_time=1.3),
                FadeIn(origin_dot, self.plane_labels),
                FadeIn(panel, panel_title, panel_sub, panel_div, shift=LEFT * 0.2),
                run_time=1.3,
            )
            self.play(
                LaggedStart(
                    FadeIn(row_hund, shift=UP * 0.15),
                    FadeIn(row_katze, shift=UP * 0.15),
                    FadeIn(row_auto, shift=UP * 0.15),
                    lag_ratio=0.3,
                ),
                run_time=1.4,
            )

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(GrowArrow(vec_arrows["dog"]), FadeIn(vec_dots["dog"], vec_tags["dog"]), run_time=1.0)
            self.play(GrowArrow(vec_arrows["cat"]), FadeIn(vec_dots["cat"], vec_tags["cat"]), run_time=1.0)
            self.play(FadeIn(panel_note, shift=UP * 0.1), run_time=0.6)
            self.wait(0.4)
            self.play(GrowArrow(vec_arrows["car"]), FadeIn(vec_dots["car"], vec_tags["car"]), run_time=1.0)

        self._act2_vectors = VGroup(
            *vec_arrows.values(), *vec_dots.values(), *vec_tags.values(), origin_dot
        )
        self._act2_rows = rows

    # ------------------------------------------------------------------
    # ACT 3: Semantic clusters matching behind-ai's EmbeddingsMap
    # ------------------------------------------------------------------
    def _act3_semantic_clusters(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        map_frame = ui_card(width=11.8, height=5.55, corner_radius=0.25)
        map_frame.move_to(DOWN * 0.25)

        map_plane = NumberPlane(
            x_range=[-5.5, 5.5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=11.2,
            y_length=4.95,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.32,
            },
            axis_config={
                "stroke_color": THEME.border,
                "stroke_width": 1.0,
                "stroke_opacity": 0.45,
            },
        ).move_to(map_frame.get_center())

        legend = VGroup(
            legend_chip(self.t("cat_animals"), THEME.chart_1),
            legend_chip(self.t("cat_food"), THEME.chart_2),
            legend_chip(self.t("cat_vehicles"), THEME.chart_8),
            legend_chip(self.t("cat_music"), THEME.chart_7),
        ).arrange(RIGHT, buff=0.45)
        legend.to_corner(UP + RIGHT, buff=0.38)

        clusters_spec = [
            (
                (-3.0, 1.05), 1.65, 1.1, THEME.chart_1,
                [
                    (self.t("w_dog"), -0.55, 0.35, UP),
                    (self.t("w_cat"), 0.35, 0.45, UP),
                    (self.t("w_horse"), -0.75, -0.4, DOWN),
                    (self.t("w_sheep"), 0.55, -0.35, DOWN),
                ],
            ),
            (
                (2.95, 1.0), 1.7, 1.1, THEME.chart_2,
                [
                    (self.t("w_bread"), -0.65, 0.35, UP),
                    (self.t("w_cheese"), 0.45, 0.42, UP),
                    (self.t("w_apple"), -0.45, -0.42, DOWN),
                    (self.t("w_banana"), 0.65, -0.35, DOWN),
                ],
            ),
            (
                (-2.85, -1.25), 1.75, 0.98, THEME.chart_8,
                [
                    (self.t("w_car"), -0.75, 0.28, UP),
                    (self.t("w_train"), 0.35, 0.32, UP),
                    (self.t("w_bike"), -0.25, -0.42, DOWN),
                    (self.t("w_ship"), 0.85, -0.32, DOWN),
                ],
            ),
            (
                (2.9, -1.25), 1.65, 0.98, THEME.chart_7,
                [
                    (self.t("w_guitar"), -0.6, 0.3, UP),
                    (self.t("w_piano"), 0.55, 0.28, UP),
                    (self.t("w_violin"), 0.05, -0.4, DOWN),
                ],
            ),
        ]

        halos = VGroup()
        all_word_nodes = VGroup()
        for (cx, cy), rx, ry, col, words in clusters_spec:
            halo = Circle(
                radius=1.0,
                fill_color=col,
                fill_opacity=0.09,
                stroke_color=col,
                stroke_opacity=0.38,
                stroke_width=1.6,
            )
            halo.stretch_to_fit_width(rx * 2)
            halo.stretch_to_fit_height(ry * 2)
            halo.move_to(map_plane.c2p(cx, cy))
            halos.add(halo)

            for term, dx, dy, direction in words:
                pt = map_plane.c2p(cx + dx, cy + dy)
                dot = Dot(pt, radius=0.08, color=col)
                lbl = body(term, font_size=18, color=THEME.fg, weight="MEDIUM")
                lbl.next_to(dot, direction, buff=0.1)
                all_word_nodes.add(VGroup(dot, lbl))

        welpe_pos = map_plane.c2p(-3.05, 1.15)
        welpe_ring = Circle(
            radius=0.22,
            stroke_color=THEME.primary,
            stroke_width=2.6,
            fill_color=THEME.primary,
            fill_opacity=0.2,
        ).move_to(welpe_pos)
        welpe_dot = Dot(welpe_pos, radius=0.1, color=THEME.primary)
        welpe_lbl = heading(self.t("w_puppy"), font_size=21, color=THEME.primary, weight="BOLD")
        welpe_lbl.next_to(welpe_ring, RIGHT, buff=0.12)
        welpe_pill = word_pill(self.t("w_puppy"), accent=THEME.primary, font_size=24, filled=True)
        welpe_pill.move_to(map_plane.c2p(0.0, 2.6))

        with self.speak(self.t("vo5"), pad_after=0.3):
            self.play(
                FadeOut(self.plane, self.plane_labels, self.panel_group, self._act2_vectors, self._act2_rows),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(map_frame, map_plane, legend), run_time=0.9)
            self.play(
                LaggedStart(*[FadeIn(n, scale=0.8) for n in all_word_nodes], lag_ratio=0.07),
                run_time=2.2,
            )

        with self.speak(self.t("vo6"), pad_after=0.45):
            self.play(LaggedStart(*[GrowFromCenter(h) for h in halos], lag_ratio=0.22), run_time=1.8)
            self.wait(0.7)
            self.play(FadeIn(welpe_pill, shift=DOWN * 0.25), run_time=0.6)
            self.play(welpe_pill.animate.scale(0.35).move_to(welpe_pos), run_time=1.1, rate_func=smooth)
            self.play(FadeOut(welpe_pill), FadeIn(welpe_ring, welpe_dot, welpe_lbl), run_time=0.45)
            self.play(Indicate(welpe_ring, color=THEME.primary, scale_factor=1.35), run_time=0.85)

        self._act3_objects = VGroup(
            map_frame, map_plane, legend, halos, all_word_nodes, welpe_ring, welpe_dot, welpe_lbl
        )

    # ------------------------------------------------------------------
    # ACT 4: Measuring similarity via Cosine Similarity (angle!)
    # ------------------------------------------------------------------
    def _act4_cosine_similarity(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        plane = NumberPlane(
            x_range=[-4.2, 4.2, 1],
            y_range=[-1.0, 4.2, 1],
            x_length=6.8,
            y_length=4.7,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.38,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.6,
                "stroke_opacity": 0.7,
            },
        ).move_to(LEFT * 2.55 + DOWN * 0.2)

        o = plane.c2p(0, 0)
        o_dot = Dot(o, radius=0.07, color=THEME.fg)

        r_len = 3.3
        ang_hund = math.radians(32)
        ang_katze = math.radians(46)
        ang_auto = math.radians(114)

        pt_hund = plane.c2p(r_len * math.cos(ang_hund), r_len * math.sin(ang_hund))
        pt_katze = plane.c2p(r_len * math.cos(ang_katze), r_len * math.sin(ang_katze))
        pt_auto = plane.c2p(r_len * math.cos(ang_auto), r_len * math.sin(ang_auto))

        v_hund = Arrow(o, pt_hund, buff=0, color=THEME.chart_1, stroke_width=4.0, tip_length=0.22)
        v_katze = Arrow(o, pt_katze, buff=0, color=THEME.primary, stroke_width=4.0, tip_length=0.22)
        v_auto = Arrow(o, pt_auto, buff=0, color=THEME.chart_8, stroke_width=4.0, tip_length=0.22)

        t_hund = heading(self.t("w_dog"), font_size=22, color=THEME.chart_1).next_to(pt_hund, RIGHT, buff=0.14)
        t_katze = heading(self.t("w_cat"), font_size=22, color=THEME.primary).next_to(pt_katze, UR, buff=0.12)
        t_auto = heading(self.t("w_car"), font_size=22, color=THEME.chart_8).next_to(pt_auto, UL, buff=0.12)

        card = ui_card(width=4.75, height=4.7)
        card.move_to(RIGHT * 3.85 + DOWN * 0.2)
        c_title = heading(self.t("cos_title"), font_size=23, color=THEME.fg)
        c_title.next_to(card.get_top(), DOWN, buff=0.35).align_to(card.get_left(), LEFT).shift(RIGHT * 0.35)
        c_sub = body(self.t("cos_sub"), font_size=17, color=THEME.muted_fg)
        c_sub.next_to(c_title, DOWN, buff=0.1, aligned_edge=LEFT)
        c_div = Line(
            card.get_left() + RIGHT * 0.35,
            card.get_right() + LEFT * 0.35,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div.set_y(c_sub.get_bottom()[1] - 0.24)
        c_div.set_x(card.get_x())

        def meter_block(pair_label: str, score_str: str, ratio: float, color: str, verdict: str) -> VGroup:
            lbl = heading(pair_label, font_size=19, color=THEME.fg, weight="SEMIBOLD")
            sc = mono(score_str, font_size=19, color=color, weight="BOLD")
            bar_w = 3.95
            track = RoundedRectangle(
                width=bar_w, height=0.22, corner_radius=0.11,
                fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0
            )
            fill = RoundedRectangle(
                width=max(0.24, bar_w * ratio), height=0.22, corner_radius=0.11,
                fill_color=color, fill_opacity=1.0, stroke_width=0
            )
            fill.align_to(track, LEFT)
            v_txt = body(verdict, font_size=16, color=THEME.muted_fg)
            lbl.align_to(track, LEFT).next_to(track, UP, buff=0.14, aligned_edge=LEFT)
            sc.align_to(track, RIGHT).align_to(lbl, DOWN)
            v_txt.next_to(track, DOWN, buff=0.1, aligned_edge=LEFT)
            return VGroup(lbl, sc, track, fill, v_txt)

        m_close = meter_block(self.t("cos_close_lbl"), "0.97", 0.97, THEME.chart_2, self.t("cos_close_verdict"))
        m_far = meter_block(self.t("cos_far_lbl"), "0.14", 0.14, THEME.chart_3, self.t("cos_far_verdict"))
        m_close.next_to(c_div, DOWN, buff=0.38).align_to(c_title, LEFT)
        m_far.next_to(m_close, DOWN, buff=0.48, aligned_edge=LEFT)

        arc_small = Angle(v_hund, v_katze, radius=1.25, color=THEME.chart_2, stroke_width=3.2)
        lbl_small = mono("14°", font_size=18, color=THEME.chart_2).move_to(
            o + np.array([1.95 * math.cos(math.radians(40)), 1.95 * math.sin(math.radians(40)), 0])
        )
        arc_wide = Angle(v_hund, v_auto, radius=0.82, color=THEME.chart_3, stroke_width=3.2)
        lbl_wide = mono("82°", font_size=18, color=THEME.chart_3).move_to(
            o + np.array([1.22 * math.cos(math.radians(78)), 1.22 * math.sin(math.radians(78)), 0])
        )

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(Create(plane), FadeIn(o_dot, card, c_title, c_sub, c_div), run_time=1.0)
            self.play(
                GrowArrow(v_hund), GrowArrow(v_katze), GrowArrow(v_auto),
                FadeIn(t_hund, t_katze, t_auto),
                run_time=1.2,
            )

        with self.speak(self.t("vo8"), pad_after=0.45):
            self.play(
                Create(arc_small), FadeIn(lbl_small),
                v_auto.animate.set_opacity(0.3), t_auto.animate.set_opacity(0.3),
                run_time=0.9,
            )
            self.play(FadeIn(m_close, shift=LEFT * 0.15), run_time=0.85)
            self.wait(0.85)
            self.play(
                v_auto.animate.set_opacity(1.0), t_auto.animate.set_opacity(1.0),
                v_katze.animate.set_opacity(0.3), t_katze.animate.set_opacity(0.3),
                Create(arc_wide), FadeIn(lbl_wide),
                run_time=0.95,
            )
            self.play(FadeIn(m_far, shift=LEFT * 0.15), run_time=0.85)

        self._act4_objects = VGroup(
            plane, o_dot, v_hund, v_katze, v_auto, t_hund, t_katze, t_auto,
            arc_small, lbl_small, arc_wide, lbl_wide,
            card, c_title, c_sub, c_div, m_close, m_far,
        )

    # ------------------------------------------------------------------
    # ACT 5: Directions carry meaning (King - Man + Woman ≈ Queen)
    # ------------------------------------------------------------------
    def _act5_vector_directions(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        plane = NumberPlane(
            x_range=[-5, 5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=10.6,
            y_length=4.5,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.border,
                "stroke_width": 1.1,
                "stroke_opacity": 0.5,
            },
        ).move_to(UP * 0.25)

        p_mann = plane.c2p(-3.0, -1.1)
        p_frau = plane.c2p(0.6, -1.1)
        p_koenig = plane.c2p(-1.2, 1.25)
        p_koenigin = plane.c2p(2.4, 1.25)

        def pt_node(pos, label: str, col: str, direction) -> VGroup:
            ring = Circle(radius=0.16, stroke_color=col, stroke_width=2.2, fill_color=col, fill_opacity=0.2).move_to(pos)
            dot = Dot(pos, radius=0.08, color=col)
            txt = heading(label, font_size=24, color=THEME.fg, weight="SEMIBOLD").next_to(ring, direction, buff=0.16)
            return VGroup(ring, dot, txt)

        n_mann = pt_node(p_mann, self.t("w_man"), THEME.chart_1, DOWN)
        n_frau = pt_node(p_frau, self.t("w_woman"), THEME.chart_5, DOWN)
        n_koenig = pt_node(p_koenig, self.t("w_king"), THEME.chart_3, UP)
        n_koenigin = pt_node(p_koenigin, self.t("w_queen"), THEME.chart_4, UP)

        shift_arrow_1 = Arrow(p_mann, p_frau, buff=0.22, color=THEME.primary, stroke_width=4.2, tip_length=0.24)
        shift_lbl_1 = body(self.t("same_dir"), font_size=18, color=THEME.primary, weight="SEMIBOLD")
        shift_lbl_1.next_to(shift_arrow_1, DOWN, buff=0.16)
        shift_arrow_2 = Arrow(p_koenig, p_koenigin, buff=0.22, color=THEME.primary, stroke_width=4.2, tip_length=0.24)

        eq_card = ui_card(width=8.6, height=0.92, stroke_color=THEME.primary, stroke_width=1.8)
        eq_card.move_to(DOWN * 2.65)
        eq_parts = VGroup(
            heading(self.t("w_king"), font_size=26, color=THEME.chart_3),
            heading("−", font_size=26, color=THEME.muted_fg),
            heading(self.t("w_man"), font_size=26, color=THEME.chart_1),
            heading("+", font_size=26, color=THEME.muted_fg),
            heading(self.t("w_woman"), font_size=26, color=THEME.chart_5),
            heading("≈", font_size=28, color=THEME.primary),
            heading(self.t("w_queen"), font_size=26, color=THEME.chart_4),
        ).arrange(RIGHT, buff=0.28).move_to(eq_card.get_center())
        eq_group = VGroup(eq_card, eq_parts)

        with self.speak(self.t("vo9"), pad_after=0.25):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(Create(plane), run_time=0.9)
            self.play(
                LaggedStart(
                    FadeIn(n_mann, scale=0.85),
                    FadeIn(n_frau, scale=0.85),
                    FadeIn(n_koenig, scale=0.85),
                    lag_ratio=0.25,
                ),
                run_time=1.3,
            )

        with self.speak(self.t("vo10"), pad_after=0.5):
            self.play(GrowArrow(shift_arrow_1), FadeIn(shift_lbl_1), run_time=1.0)
            sliding = shift_arrow_1.copy()
            self.add(sliding)
            self.play(sliding.animate.move_to(shift_arrow_2.get_center()), run_time=1.35, rate_func=smooth)
            self.play(FadeIn(n_koenigin, scale=0.85), run_time=0.65)
            self.play(Indicate(n_koenigin[0], color=THEME.primary, scale_factor=1.35), run_time=0.65)
            self.play(FadeIn(eq_group, shift=UP * 0.2), run_time=0.85)

        self._act5_objects = VGroup(
            plane, n_mann, n_frau, n_koenig, n_koenigin,
            shift_arrow_1, shift_lbl_1, sliding, eq_group,
        )

    # ------------------------------------------------------------------
    # ACT 6: Scaling from 2D to 768D + Real-world apps + CTA to page
    # ------------------------------------------------------------------
    def _act6_high_dimensions_and_outro(self) -> None:
        new_chapter = top_bar(self.t("ch6"))

        word_badge = word_pill(self.t("w_dog"), accent=THEME.chart_1, font_size=30)
        dim_tag = word_pill(self.t("dim_badge"), accent=THEME.primary, font_size=20, filled=True)
        top_badges = VGroup(word_badge, dim_tag).arrange(RIGHT, buff=0.45)
        top_badges.move_to(UP * 1.95)

        dim_card = ui_card(width=11.6, height=1.92, stroke_color=THEME.border)
        dim_card.move_to(UP * 0.18)

        rng = np.random.default_rng(42)
        vals = rng.uniform(-1.0, 1.0, size=36)
        bars = VGroup()
        for v in vals:
            bar_h = 0.2 + abs(v) * 0.72
            col = THEME.primary if v >= 0 else THEME.chart_4
            bar = RoundedRectangle(
                width=0.18, height=bar_h, corner_radius=0.05,
                fill_color=col, fill_opacity=0.45 + 0.55 * abs(v), stroke_width=0,
            )
            bars.add(bar)
        bars.arrange(RIGHT, buff=0.095, aligned_edge=DOWN)
        bars.move_to(dim_card.get_center() + UP * 0.22)

        nums_strip = mono(self.t("nums_strip"), font_size=17, color=THEME.muted_fg).next_to(
            dim_card.get_bottom(), UP, buff=0.22
        )

        def app_card(title_str: str, desc_str: str, col: str) -> VGroup:
            c = ui_card(width=3.65, height=1.42, stroke_color=THEME.border)
            bar = RoundedRectangle(
                width=0.08, height=0.86, corner_radius=0.04,
                fill_color=col, fill_opacity=1.0, stroke_width=0
            ).next_to(c.get_left(), RIGHT, buff=0.24)
            t = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            d = body(desc_str, font_size=16, color=THEME.muted_fg)
            txt = VGroup(t, d).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            txt.next_to(bar, RIGHT, buff=0.22)
            return VGroup(c, bar, txt)

        c_search = app_card(self.t("app1_t"), self.t("app1_d"), THEME.chart_1)
        c_trans = app_card(self.t("app2_t"), self.t("app2_d"), THEME.chart_2)
        c_rag = app_card(self.t("app3_t"), self.t("app3_d"), THEME.chart_3)
        apps = VGroup(c_search, c_trans, c_rag).arrange(RIGHT, buff=0.32)
        apps.move_to(DOWN * 1.95)

        with self.speak(self.t("vo11"), pad_after=0.35):
            self.play(
                FadeOut(self._act5_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(word_badge, shift=DOWN * 0.15), FadeIn(dim_card), run_time=0.8)
            self.play(
                LaggedStart(*[FadeIn(b, shift=UP * 0.18) for b in bars], lag_ratio=0.03),
                FadeIn(nums_strip),
                run_time=1.8,
            )
            self.play(FadeIn(dim_tag, shift=LEFT * 0.2), run_time=0.7)

        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.14)
        cta_box = ui_card(
            width=max(9.6, cta_txt.width + 1.2),
            height=1.35,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo12"), pad_after=0.8) as vo:
            self.play(
                LaggedStart(
                    FadeIn(c_search, shift=UP * 0.2),
                    FadeIn(c_trans, shift=UP * 0.2),
                    FadeIn(c_rag, shift=UP * 0.2),
                    lag_ratio=0.25,
                ),
                run_time=1.5,
            )
            self.wait(max(0.5, vo.remaining - 3.6))
            self.play(
                FadeOut(word_badge, dim_tag, dim_card, bars, nums_strip, apps, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )

        self.wait(0.6)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
