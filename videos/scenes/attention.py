"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/attention.

Follows the behind-ai visual design system (`lib/theme.py`) and synchronized
Gemini TTS narration + WebVTT subtitles (`lib/voiceover.py`).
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
    CubicBezier,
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

SCENE_CLASS = "AttentionExplainer"
POSTER_AT = {"de": 45.5, "en": 44.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "Attention",
        "subtitle": "Wie Wörter ihren Kontext im Satz verstehen",
        # Act 1
        "ch1": "01  ·  Das Kontext-Rätsel",
        "s1_tag": "Satz A",
        "s2_tag": "Satz B",
        "s1_meaning": "Geldinstitut",
        "s2_meaning": "Sitzbank im Park",
        "static_lbl": "Fester Embedding-Vektor für «Bank»",
        "mismatch": "Gleiches Wort, gleicher Vektor – aber völlig andere Bedeutung!",
        "vo1": (
            "Bisher hat jedes Wort im Sprachmodell einen festen Zahlenvektor. "
            "Aber was passiert, wenn ein Wort zwei völlig verschiedene Bedeutungen hat?"
        ),
        "vo2": (
            "Einmal meint Bank das Geldinstitut, einmal eine Sitzbank im Park. "
            "Um das zu unterscheiden, muss das Wort auf seinen Satz schauen – genau das macht Attention."
        ),
        # Act 2
        "ch2": "02  ·  Attention-Bögen & Kontext",
        "a2_space_title": "Bedeutungsraum (live)",
        "a2_weights_title": "Attention-Gewichte für «Bank»",
        "a2_reg_fin": "Finanzen",
        "a2_reg_park": "Park & Natur",
        "a2_start_lbl": "Start",
        "a2_fin_vec_lbl": "Bank (Finanzen)",
        "a2_park_vec_lbl": "Bank (Park)",
        "a2_other": "übrige",
        "a2_vec_prefix": "Vektor:",
        "vo3": (
            "Attention verbindet jedes Wort mit den anderen Wörtern im Satz. "
            "Je wichtiger ein Wort für den Kontext ist, desto stärker leuchtet sein Bogen."
        ),
        "vo4": (
            "Im ersten Satz zieht Bank besonders viel Gewicht von Geld und abzuheben. "
            "Dadurch wandert sein Bedeutungsvektor live in Richtung Finanzen."
        ),
        "vo5": (
            "Im zweiten Satz leuchten stattdessen Park und sass auf. "
            "Derselbe Startvektor verschiebt sich jetzt in Richtung Parkbank – neuer Kontext, neuer Vektor."
        ),
        # Act 3
        "ch3": "03  ·  Query · Key · Value",
        "q_title": "Query (Q)",
        "q_sub": "Was suche ich?",
        "q_desc": "«Bank» fragt nach\npassendem Kontext",
        "k_title": "Keys (K)",
        "k_sub": "Was biete ich?",
        "s_title": "Softmax",
        "s_sub": "Gewichte (∑ = 100%)",
        "v_title": "Values (V)",
        "v_sub": "Inhalt mischen",
        "v_out_lbl": "Bank (im Park)",
        "v_out_sub": "Kontext-Vektor",
        "f_score": "Score = Q · K",
        "f_soft": "Gewichte = Softmax(Score)",
        "f_out": "Output = ∑ Gewicht × V",
        "vo6": (
            "Wie berechnet das Modell diese Gewichte? "
            "Jedes Wort erzeugt drei kleine Vektoren: eine Query, einen Key und einen Value."
        ),
        "vo7": (
            "Die Query von Bank fragt: Welcher Kontext passt zu mir? "
            "Sie vergleicht sich mit den Keys aller Wörter – passen sie gut zusammen, entsteht ein hoher Trefferwert."
        ),
        "vo8": (
            "Softmax verwandelt diese Werte in Prozentgewichte, die zusammen hundert Prozent ergeben. "
            "Damit mischt das Modell die Values zum neuen, kontextreichen Vektor."
        ),
        # Act 4
        "ch4": "04  ·  Multi-Head Attention",
        "h1_t": "Kopf 1  ·  Bezug",
        "h1_d": "Verbindet «es» zurück\nmit «Kind» (78%)",
        "h2_t": "Kopf 2  ·  Grammatik",
        "h2_d": "Prüft Wortfolge und\nSatzstruktur",
        "h3_t": "Kopf 3  ·  Bedeutung",
        "h3_d": "Verknüpft Ursache und\nGefühl (65%)",
        "mh_footer": "Viele Köpfe parallel  ×  viele Schichten  →  tiefes Satzverständnis",
        "vo9": (
            "Ein Transformer nutzt nicht nur eine Attention, sondern viele gleichzeitig – sogenannte Köpfe. "
            "Jeder Kopf achtet auf eine andere Beziehung im Satz."
        ),
        "vo10": (
            "Ein Kopf verknüpft das Pronomen es mit Kind, ein zweiter verfolgt Grammatik und Reihenfolge, "
            "ein dritter erkennt den Sinn zwischen lachen und gewinnen. "
            "Gestapelt über viele Schichten entsteht echtes Satzverständnis."
        ),
        # Act 5
        "ch5": "05  ·  Selbst entdecken",
        "cta_title": "Probier es oben im Attention-Explorer selbst aus",
        "cta_sub": "Tippe ein Wort an, wechsle die Aufgabe und sieh echte Gewichte eines Sprachmodells.",
        "vo11": (
            "All diese Gewichte lernt das Modell selbst im Training. "
            "Tippe oben im Attention-Explorer ein beliebiges Wort an – "
            "und sieh live, worauf ein echtes Sprachmodell zurückschaut."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "Attention",
        "subtitle": "How words understand their context in a sentence",
        # Act 1
        "ch1": "01  ·  The Context Puzzle",
        "s1_tag": "Sentence A",
        "s2_tag": "Sentence B",
        "s1_meaning": "Financial institution",
        "s2_meaning": "Edge of a river",
        "static_lbl": "Fixed embedding vector for “bank”",
        "mismatch": "Same word, same vector — yet two completely different meanings!",
        "vo1": (
            "So far, every word in a language model has a single fixed vector. "
            "But what happens when one word has two completely different meanings?"
        ),
        "vo2": (
            "In one sentence, bank means a financial institution; in the other, a river bank. "
            "To tell them apart, the word has to look at its sentence — and that is what attention does."
        ),
        # Act 2
        "ch2": "02  ·  Attention Arcs & Context",
        "a2_space_title": "Meaning Space (live)",
        "a2_weights_title": "Attention Weights for “bank”",
        "a2_reg_fin": "Finance",
        "a2_reg_park": "River & Nature",
        "a2_start_lbl": "Start",
        "a2_fin_vec_lbl": "bank (finance)",
        "a2_park_vec_lbl": "bank (river)",
        "a2_other": "other",
        "a2_vec_prefix": "Vector:",
        "vo3": (
            "Attention connects each word to the other words in the sentence. "
            "The more relevant a word is for context, the brighter and thicker its arc glows."
        ),
        "vo4": (
            "In the first sentence, bank pulls strong weight from loan and approved. "
            "That shifts its meaning vector live into the finance region."
        ),
        "vo5": (
            "In the second sentence, river and sat light up instead. "
            "The exact same starting vector now shifts toward nature — new context, new vector."
        ),
        # Act 3
        "ch3": "03  ·  Query · Key · Value",
        "q_title": "Query (Q)",
        "q_sub": "What do I need?",
        "q_desc": "“bank” asks for\nmatching context",
        "k_title": "Keys (K)",
        "k_sub": "What do I offer?",
        "s_title": "Softmax",
        "s_sub": "Weights (∑ = 100%)",
        "v_title": "Values (V)",
        "v_sub": "Blend meaning",
        "v_out_lbl": "bank (river)",
        "v_out_sub": "Context Vector",
        "f_score": "Score = Q · K",
        "f_soft": "Weights = Softmax(Score)",
        "f_out": "Output = ∑ Weight × V",
        "vo6": (
            "How does the model compute those weights? "
            "Every word creates three small vectors: a Query, a Key, and a Value."
        ),
        "vo7": (
            "Bank's Query asks: what context fits me? "
            "It compares itself against every word's Key — when they align, they produce a high match score."
        ),
        "vo8": (
            "Softmax turns those scores into percentage weights that sum to one hundred percent. "
            "The model then blends the Values using those weights into a new contextual vector."
        ),
        # Act 4
        "ch4": "04  ·  Multi-Head Attention",
        "h1_t": "Head 1  ·  Reference",
        "h1_d": "Links “it” back\nto “child” (78%)",
        "h2_t": "Head 2  ·  Grammar",
        "h2_d": "Tracks word order\nand structure",
        "h3_t": "Head 3  ·  Meaning",
        "h3_d": "Connects cause and\nemotion (65%)",
        "mh_footer": "Many heads in parallel  ×  many layers  →  deep sentence understanding",
        "vo9": (
            "A transformer doesn't use just one attention pass, but many in parallel — called heads. "
            "Each head specializes in a different relationship."
        ),
        "vo10": (
            "One head links the pronoun it back to child, a second tracks grammar and order, "
            "and a third connects cause and meaning between laughed and won. "
            "Stacked across many layers, rich understanding emerges."
        ),
        # Act 5
        "ch5": "05  ·  Explore It Yourself",
        "cta_title": "Try it yourself in the Attention Explorer above",
        "cta_sub": "Tap any word, switch heads, and inspect real weights from a language model.",
        "vo11": (
            "The model learns all of these weights automatically during training. "
            "Tap any word in the Attention Explorer above — "
            "and see live what a real language model looks back at."
        ),
    },
}

# Language-specific token lists & attention data
SENTENCES: dict[str, dict] = {
    "de": {
        "s1_tokens": ["Sie", "ging", "zur", "Bank,", "um", "Geld", "abzuheben"],
        "s1_focus": 3,
        "s1_arcs": [
            # (target_idx, weight, arch_height, show_label)
            (5, 0.54, 1.05, True),   # Geld
            (6, 0.31, 1.55, True),   # abzuheben
            (1, 0.09, 0.95, False),  # ging
            (2, 0.06, 0.55, False),  # zur
        ],
        "s1_bars": [("Geld", 0.54), ("abzuheben", 0.31), ("ging", 0.09), ("übrige", 0.06)],
        "s2_tokens": ["Sie", "sass", "auf", "der", "Bank", "im", "Park"],
        "s2_focus": 4,
        "s2_arcs": [
            (6, 0.56, 1.10, True),   # Park
            (1, 0.30, 1.52, True),   # sass
            (2, 0.08, 0.98, False),  # auf
            (5, 0.06, 0.55, False),  # im
        ],
        "s2_bars": [("Park", 0.56), ("sass", 0.30), ("auf", 0.08), ("übrige", 0.06)],
        "qkv_focus_word": "Bank",
        "qkv_keys": [
            ("Park", "4.2", 0.56, THEME.chart_2),
            ("sass", "3.1", 0.30, THEME.chart_2),
            ("der", "0.4", 0.06, THEME.muted_fg),
        ],
        "mh_tokens": ["Das", "Kind", "lachte,", "weil", "es", "gewann"],
        "mh_h1": (4, 1, 0.78),  # es -> Kind
        "mh_h2": [(1, 0, 0.62), (5, 4, 0.58)],  # Kind -> Das, gewann -> es
        "mh_h3": (2, 5, 0.65),  # lachte, -> gewann
    },
    "en": {
        "s1_tokens": ["The", "bank", "approved", "the", "loan"],
        "s1_focus": 1,
        "s1_arcs": [
            (4, 0.56, 1.48, True),   # loan
            (2, 0.30, 0.92, True),   # approved
            (0, 0.08, 0.68, False),  # The
            (3, 0.06, 1.12, False),  # the
        ],
        "s1_bars": [("loan", 0.56), ("approved", 0.30), ("The", 0.08), ("other", 0.06)],
        "s2_tokens": ["She", "sat", "on", "the", "river", "bank"],
        "s2_focus": 5,
        "s2_arcs": [
            (4, 0.58, 0.92, True),   # river
            (1, 0.28, 1.52, True),   # sat
            (2, 0.08, 1.15, False),  # on
            (0, 0.06, 1.78, False),  # She
        ],
        "s2_bars": [("river", 0.58), ("sat", 0.28), ("on", 0.08), ("other", 0.06)],
        "qkv_focus_word": "bank",
        "qkv_keys": [
            ("river", "4.3", 0.58, THEME.chart_2),
            ("sat", "2.9", 0.28, THEME.chart_2),
            ("the", "0.4", 0.06, THEME.muted_fg),
        ],
        "mh_tokens": ["The", "child", "laughed", "because", "it", "won"],
        "mh_h1": (4, 1, 0.78),  # it -> child
        "mh_h2": [(1, 0, 0.62), (5, 4, 0.58)],  # child -> The, won -> it
        "mh_h3": (2, 5, 0.65),  # laughed -> won
    },
}


def make_sentence_row(
    tokens: list[str],
    focus_idx: int,
    focus_color: str,
    font_size: float = 22,
    pad_x: float = 0.24,
    pad_y: float = 0.14,
    buff: float = 0.18,
    max_width: float | None = None,
) -> VGroup:
    """Build a horizontal row of uniform-height token pills with one highlighted focus token."""
    pills = VGroup()
    # Compute uniform height so baseline aligns cleanly across pills
    sample_h = heading("Ag", font_size=font_size, weight="SEMIBOLD").height + 2 * pad_y
    for i, tok in enumerate(tokens):
        is_focus = i == focus_idx
        accent = focus_color if is_focus else THEME.border
        txt = heading(
            tok,
            font_size=font_size,
            color=THEME.primary_fg if is_focus else THEME.fg,
            weight="BOLD" if is_focus else "MEDIUM",
        )
        box = RoundedRectangle(
            width=txt.width + 2 * pad_x,
            height=sample_h,
            corner_radius=0.14,
            fill_color=focus_color if is_focus else THEME.card,
            fill_opacity=1.0 if is_focus else 0.96,
            stroke_color=accent,
            stroke_width=2.2 if is_focus else 1.4,
        )
        txt.move_to(box.get_center())
        pills.add(VGroup(box, txt))
    pills.arrange(RIGHT, buff=buff)
    if max_width is not None and pills.width > max_width:
        pills.scale(max_width / pills.width)
    return pills


def make_attention_arc(
    start_pt: np.ndarray,
    end_pt: np.ndarray,
    weight: float,
    color: str,
    arch_height: float = 1.1,
    upward: bool = True,
    show_label: bool = False,
    label_text: str | None = None,
    label_t: float = 0.5,
) -> tuple[VGroup, VGroup | None]:
    """Create a luminous 3Blue1Brown-style attention arc (soft glow + core + endpoint dots).

    Returns (arc_group, optional_badge_group).
    """
    direction = UP if upward else DOWN
    dx = end_pt[0] - start_pt[0]
    c1 = start_pt + np.array([dx * 0.22, 0.0, 0.0]) + direction * arch_height
    c2 = end_pt - np.array([dx * 0.22, 0.0, 0.0]) + direction * arch_height

    glow = CubicBezier(
        start_pt,
        c1,
        c2,
        end_pt,
        color=color,
        stroke_width=4.0 + 14.0 * weight,
        stroke_opacity=0.08 + 0.24 * weight,
    )
    core = CubicBezier(
        start_pt,
        c1,
        c2,
        end_pt,
        color=color,
        stroke_width=1.4 + 5.6 * weight,
        stroke_opacity=0.28 + 0.72 * weight,
    )
    d1 = Dot(start_pt, radius=0.045 + 0.03 * weight, color=color).set_opacity(0.4 + 0.6 * weight)
    d2 = Dot(end_pt, radius=0.045 + 0.03 * weight, color=color).set_opacity(0.4 + 0.6 * weight)
    arc_grp = VGroup(glow, core, d1, d2)

    badge = None
    if show_label:
        apex = core.point_from_proportion(label_t)
        lbl_str = label_text or f"{int(round(weight * 100))}%"
        txt = mono(lbl_str, font_size=15, color=color, weight="BOLD")
        pill = RoundedRectangle(
            width=txt.width + 0.22,
            height=txt.height + 0.12,
            corner_radius=0.09,
            fill_color=THEME.bg,
            fill_opacity=0.95,
            stroke_color=color,
            stroke_width=1.4,
        )
        pill.move_to(apex)
        txt.move_to(pill.get_center())
        badge = VGroup(pill, txt)
        badge.set_z_index(10)

    return arc_grp, badge


def mini_vec_bars(values: list[float], color: str, width: float = 0.96, height: float = 0.22) -> VGroup:
    """Compact horizontal bar strip representing a small numerical vector."""
    n = len(values)
    cell_w = (width - 0.04 * (n - 1)) / n
    bars = VGroup()
    for v in values:
        b = RoundedRectangle(
            width=cell_w,
            height=height,
            corner_radius=0.04,
            fill_color=color,
            fill_opacity=0.22 + 0.78 * max(0.0, min(1.0, v)),
            stroke_color=color,
            stroke_width=0.8,
            stroke_opacity=0.45,
        )
        bars.add(b)
    bars.arrange(RIGHT, buff=0.04)
    return bars


class AttentionExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for behind-ai.ch/attention (~1:35–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def sdata(self) -> dict:
        return SENTENCES[self.lang]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_context_puzzle()
        self._act2_attention_arcs_and_vector_shift()
        self._act3_query_key_value_intuition()
        self._act4_multi_head_attention()
        self._act5_cta_outro()

    # ------------------------------------------------------------------
    # ACT 1: Title + The Context Puzzle ("Bank" / "bank")
    # ------------------------------------------------------------------
    def _act1_title_and_context_puzzle(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=64, color=THEME.fg)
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
            run_time=0.85,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.55)
        self.wait(0.4)

        self.chapter = top_bar(self.t("ch1"))
        sd = self.sdata()

        # Two sentence cards on the left/center + meaning badges on the right
        row1 = make_sentence_row(
            sd["s1_tokens"],
            sd["s1_focus"],
            THEME.primary,
            font_size=22,
            pad_x=0.20,
            pad_y=0.13,
            buff=0.15,
            max_width=7.55,
        )
        row2 = make_sentence_row(
            sd["s2_tokens"],
            sd["s2_focus"],
            THEME.primary,
            font_size=22,
            pad_x=0.20,
            pad_y=0.13,
            buff=0.15,
            max_width=7.55,
        )

        card_w = max(row1.width, row2.width) + 0.64
        card_w = min(card_w, 8.2)
        card1 = ui_card(width=card_w, height=1.12, stroke_color=THEME.border)
        card2 = ui_card(width=card_w, height=1.12, stroke_color=THEME.border)

        card1.move_to(LEFT * 1.95 + UP * 1.72)
        card2.move_to(LEFT * 1.95 + UP * 0.08)
        row1.move_to(card1.get_center())
        row2.move_to(card2.get_center())

        tag1 = kicker(self.t("s1_tag"), color=THEME.chart_1).next_to(card1, UP, buff=0.11).align_to(card1, LEFT)
        tag2 = kicker(self.t("s2_tag"), color=THEME.chart_2).next_to(card2, UP, buff=0.11).align_to(card2, LEFT)

        # Static vector box below both sentences
        vec_lbl = body(self.t("static_lbl"), font_size=17, color=THEME.muted_fg, weight="MEDIUM")
        vec_vals = mono("[ 0.41, -0.28,  0.73, -0.15, … ]", font_size=19, color=THEME.primary, weight="BOLD")
        vec_content = VGroup(vec_lbl, vec_vals).arrange(DOWN, buff=0.1)
        vec_card = ui_card(
            width=max(5.8, vec_content.width + 0.8),
            height=1.06,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        vec_card.move_to(DOWN * 1.52)
        vec_content.move_to(vec_card.get_center())
        static_vec_grp = VGroup(vec_card, vec_content)

        # Dashed connector from focus token into the single static vector
        f1 = row1[sd["s1_focus"]]
        f2 = row2[sd["s2_focus"]]
        conn2 = DashedLine(
            f2.get_bottom() + DOWN * 0.05,
            vec_card.get_top() + UP * 0.04,
            color=THEME.primary,
            stroke_width=2.2,
            dash_length=0.1,
        )

        # Meaning badges on the right side (left-aligned for uniform arrow length)
        m1_pill = word_pill(self.t("s1_meaning"), accent=THEME.chart_1, font_size=19, pad_x=0.26, pad_y=0.15)
        m2_pill = word_pill(self.t("s2_meaning"), accent=THEME.chart_2, font_size=19, pad_x=0.26, pad_y=0.15)
        m_max_w = 2.85
        if m1_pill.width > m_max_w:
            m1_pill.scale(m_max_w / m1_pill.width)
        if m2_pill.width > m_max_w:
            m2_pill.scale(m_max_w / m2_pill.width)
        badge_left_x = card1.get_right()[0] + 0.82
        m1_pill.move_to(UP * 1.72).align_to(RIGHT * badge_left_x, LEFT)
        m2_pill.move_to(UP * 0.08).align_to(RIGHT * badge_left_x, LEFT)

        arr_m1 = Arrow(
            card1.get_right() + RIGHT * 0.08,
            m1_pill.get_left() + LEFT * 0.08,
            buff=0.04,
            color=THEME.chart_1,
            stroke_width=2.6,
            tip_length=0.16,
        )
        arr_m2 = Arrow(
            card2.get_right() + RIGHT * 0.08,
            m2_pill.get_left() + LEFT * 0.08,
            buff=0.04,
            color=THEME.chart_2,
            stroke_width=2.6,
            tip_length=0.16,
        )

        # Mismatch callout banner at the bottom
        mis_txt = body(self.t("mismatch"), font_size=19, color=THEME.fg, weight="MEDIUM")
        mis_box = ui_card(
            width=min(11.6, mis_txt.width + 0.8),
            height=0.72,
            stroke_color=THEME.chart_3,
            stroke_width=1.8,
        )
        mis_box.move_to(DOWN * 2.68)
        mis_txt.move_to(mis_box.get_center())
        mismatch = VGroup(mis_box, mis_txt)

        with self.speak(self.t("vo1"), pad_after=0.3):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(tag1, card1, row1, shift=UP * 0.18),
                run_time=0.9,
            )
            self.play(
                FadeIn(tag2, card2, row2, shift=UP * 0.18),
                run_time=0.9,
            )
            self.play(
                Create(conn2),
                FadeIn(static_vec_grp, shift=UP * 0.18),
                run_time=0.9,
            )

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                card1.animate.set_stroke(THEME.chart_1, width=2.0),
                f1[0].animate.set_fill(THEME.chart_1).set_stroke(THEME.chart_1),
                GrowArrow(arr_m1),
                FadeIn(m1_pill, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(
                card2.animate.set_stroke(THEME.chart_2, width=2.0),
                f2[0].animate.set_fill(THEME.chart_2).set_stroke(THEME.chart_2),
                GrowArrow(arr_m2),
                FadeIn(m2_pill, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(
                FadeIn(mismatch, shift=UP * 0.15),
                vec_card.animate.set_stroke(THEME.chart_3, width=2.0),
                run_time=0.8,
            )

        self._act1_objects = VGroup(
            tag1, card1, row1, tag2, card2, row2,
            conn2, static_vec_grp, arr_m1, m1_pill, arr_m2, m2_pill, mismatch,
        )

    # ------------------------------------------------------------------
    # ACT 2: Luminous Attention Arcs + Live Vector Shift
    # ------------------------------------------------------------------
    def _act2_attention_arcs_and_vector_shift(self) -> None:
        new_chapter = top_bar(self.t("ch2"))
        sd = self.sdata()

        # Top area: Sentence pill strip at y = 0.72, arcs arching up to y = 2.65
        s1_row = make_sentence_row(
            sd["s1_tokens"],
            sd["s1_focus"],
            THEME.chart_1,
            font_size=24,
            pad_x=0.24,
            pad_y=0.14,
            buff=0.22,
            max_width=11.4,
        )
        s1_row.move_to(UP * 0.78)

        s2_row = make_sentence_row(
            sd["s2_tokens"],
            sd["s2_focus"],
            THEME.chart_2,
            font_size=24,
            pad_x=0.24,
            pad_y=0.14,
            buff=0.22,
            max_width=11.4,
        )
        s2_row.move_to(UP * 0.78)

        def build_arcs_for(row: VGroup, focus_idx: int, arc_specs: list, col: str) -> tuple[VGroup, VGroup]:
            arcs = VGroup()
            badges = VGroup()
            src_top = row[focus_idx].get_top() + UP * 0.04
            for target_idx, weight, arch_h, show_lbl in arc_specs:
                dst_top = row[target_idx].get_top() + UP * 0.04
                arc_grp, badge = make_attention_arc(
                    src_top,
                    dst_top,
                    weight=weight,
                    color=col,
                    arch_height=arch_h,
                    upward=True,
                    show_label=show_lbl,
                )
                arcs.add(arc_grp)
                if badge is not None:
                    badges.add(badge)
            return arcs, badges

        s1_arcs, s1_badges = build_arcs_for(s1_row, sd["s1_focus"], sd["s1_arcs"], THEME.chart_1)
        s2_arcs, s2_badges = build_arcs_for(s2_row, sd["s2_focus"], sd["s2_arcs"], THEME.chart_2)

        # Bottom-Left Card: 2D Meaning Space (live vector bending!)
        space_card = ui_card(width=5.85, height=3.15, corner_radius=0.2)
        space_card.move_to(LEFT * 3.05 + DOWN * 1.48)
        space_title = heading(self.t("a2_space_title"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        space_title.next_to(space_card.get_top(), DOWN, buff=0.18).align_to(space_card.get_left(), LEFT).shift(RIGHT * 0.28)

        plane = NumberPlane(
            x_range=[-1.0, 4.2, 1],
            y_range=[-2.0, 2.0, 1],
            x_length=5.15,
            y_length=2.30,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.8,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.2,
                "stroke_opacity": 0.55,
            },
        )
        plane.move_to(space_card.get_center() + DOWN * 0.22)

        # Two semantic region halos inside the meaning space
        fin_pos = plane.c2p(3.1, 1.25)
        park_pos = plane.c2p(3.1, -1.25)
        origin_pt = plane.c2p(0.0, 0.0)
        start_tip = plane.c2p(2.2, 0.0)

        fin_halo = Circle(
            radius=0.65,
            fill_color=THEME.chart_1,
            fill_opacity=0.14,
            stroke_color=THEME.chart_1,
            stroke_opacity=0.45,
            stroke_width=1.4,
        ).stretch_to_fit_width(1.75).stretch_to_fit_height(0.88).move_to(fin_pos)
        fin_lbl = body(self.t("a2_reg_fin"), font_size=14, color=THEME.chart_1, weight="SEMIBOLD")
        fin_lbl.move_to(fin_pos + UP * 0.20)

        park_halo = Circle(
            radius=0.65,
            fill_color=THEME.chart_2,
            fill_opacity=0.14,
            stroke_color=THEME.chart_2,
            stroke_opacity=0.45,
            stroke_width=1.4,
        ).stretch_to_fit_width(1.75).stretch_to_fit_height(0.88).move_to(park_pos)
        park_lbl = body(self.t("a2_reg_park"), font_size=14, color=THEME.chart_2, weight="SEMIBOLD")
        park_lbl.move_to(park_pos + DOWN * 0.18)

        o_dot = Dot(origin_pt, radius=0.055, color=THEME.fg)
        vec_start = Arrow(origin_pt, start_tip, buff=0, color=THEME.muted_fg, stroke_width=3.2, tip_length=0.18)
        vec_start_ghost = DashedLine(origin_pt, start_tip, color=THEME.muted_fg, stroke_width=1.8, dash_length=0.08).set_opacity(0.6)
        start_tag = mono(self.t("a2_start_lbl"), font_size=13, color=THEME.muted_fg).next_to(start_tip, RIGHT, buff=0.08)

        vec_fin_tip = plane.c2p(2.85, 1.05)
        vec_fin = Arrow(origin_pt, vec_fin_tip, buff=0, color=THEME.chart_1, stroke_width=4.0, tip_length=0.2)
        vec_fin_ghost = Arrow(origin_pt, vec_fin_tip, buff=0, color=THEME.chart_1, stroke_width=2.6, tip_length=0.16).set_opacity(0.32)

        vec_park_tip = plane.c2p(2.85, -1.05)
        vec_park = Arrow(origin_pt, vec_park_tip, buff=0, color=THEME.chart_2, stroke_width=4.0, tip_length=0.2)

        # Bottom-Right Card: Live Attention Weights Bars + Vector Readout
        w_card = ui_card(width=5.85, height=3.15, corner_radius=0.2)
        w_card.move_to(RIGHT * 3.05 + DOWN * 1.48)
        w_title = heading(self.t("a2_weights_title"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        w_title.next_to(w_card.get_top(), DOWN, buff=0.18).align_to(w_card.get_left(), LEFT).shift(RIGHT * 0.28)
        w_div = Line(
            w_card.get_left() + RIGHT * 0.28,
            w_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.1,
        )
        w_div.set_y(w_title.get_bottom()[1] - 0.14)
        w_div.set_x(w_card.get_x())

        def make_weight_bars(bar_specs: list[tuple[str, float]], col: str, vec_str: str) -> VGroup:
            rows = VGroup()
            bar_max_w = 2.75
            for idx, (word_lbl, ratio) in enumerate(bar_specs):
                lbl = body(word_lbl, font_size=16, color=THEME.fg if idx < 2 else THEME.muted_fg, weight="MEDIUM")
                track = RoundedRectangle(
                    width=bar_max_w,
                    height=0.20,
                    corner_radius=0.10,
                    fill_color=THEME.muted,
                    fill_opacity=1.0,
                    stroke_width=0,
                )
                fill = RoundedRectangle(
                    width=max(0.18, bar_max_w * ratio),
                    height=0.20,
                    corner_radius=0.10,
                    fill_color=col if idx < 2 else THEME.muted_fg,
                    fill_opacity=1.0 if idx == 0 else (0.78 if idx == 1 else 0.45),
                    stroke_width=0,
                )
                fill.align_to(track, LEFT)
                pct = mono(f"{int(round(ratio * 100)):>2d}%", font_size=15, color=col if idx < 2 else THEME.muted_fg, weight="BOLD")
                lbl.next_to(track, LEFT, buff=0.2)
                pct.next_to(track, RIGHT, buff=0.2)
                rows.add(VGroup(lbl, track, fill, pct))
            rows.arrange(DOWN, buff=0.20)
            # Align all tracks vertically
            ref_x = w_card.get_x() + 0.22
            for r in rows:
                dx = ref_x - r[1].get_x()
                r[1].shift(RIGHT * dx)
                r[2].align_to(r[1], LEFT)
                r[0].next_to(r[1], LEFT, buff=0.18)
                r[3].next_to(r[1], RIGHT, buff=0.18)
            rows.next_to(w_div, DOWN, buff=0.22)

            v_pre = body(self.t("a2_vec_prefix"), font_size=15, color=THEME.muted_fg, weight="MEDIUM")
            v_num = mono(vec_str, font_size=15, color=col, weight="BOLD")
            v_line = VGroup(v_pre, v_num).arrange(RIGHT, buff=0.14)
            v_line.next_to(w_card.get_bottom(), UP, buff=0.20)
            return VGroup(rows, v_line)

        bars_s1 = make_weight_bars(sd["s1_bars"], THEME.chart_1, "[ 0.84, +0.62,  0.71 ]")
        bars_s2 = make_weight_bars(sd["s2_bars"], THEME.chart_2, "[ 0.78, -0.66,  0.19 ]")

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(s1_row, shift=DOWN * 0.15),
                FadeIn(space_card, space_title, plane, fin_halo, fin_lbl, park_halo, park_lbl, o_dot),
                FadeIn(w_card, w_title, w_div),
                run_time=1.0,
            )
            self.play(
                GrowArrow(vec_start),
                FadeIn(start_tag),
                LaggedStart(*[Create(a) for a in s1_arcs], lag_ratio=0.18),
                run_time=1.5,
            )
            self.play(FadeIn(s1_badges, scale=0.85), run_time=0.55)

        active_vec = vec_start.copy()
        with self.speak(self.t("vo4"), pad_after=0.35):
            # Highlight top two attended words in sentence A + shift vector toward Finance
            top1_idx = sd["s1_arcs"][0][0]
            top2_idx = sd["s1_arcs"][1][0]
            self.add(vec_start_ghost, active_vec)
            self.remove(vec_start)
            self.play(
                s1_row[top1_idx][0].animate.set_stroke(THEME.chart_1, width=2.4),
                s1_row[top2_idx][0].animate.set_stroke(THEME.chart_1, width=2.2),
                FadeIn(bars_s1, shift=LEFT * 0.12),
                Transform(active_vec, vec_fin, rate_func=smooth),
                run_time=1.5,
            )
            self.play(
                Indicate(s1_badges[0], color=THEME.chart_1, scale_factor=1.12),
                run_time=0.7,
            )

        with self.speak(self.t("vo5"), pad_after=0.45):
            # Transition cleanly to Sentence B; leave Finance ghost arrow so both shifts are visible!
            self.add(vec_fin_ghost)
            top1_b = sd["s2_arcs"][0][0]
            top2_b = sd["s2_arcs"][1][0]
            s2_row[top1_b][0].set_stroke(THEME.chart_2, width=2.4)
            s2_row[top2_b][0].set_stroke(THEME.chart_2, width=2.2)

            self.play(
                FadeOut(s1_arcs, s1_badges, s1_row, shift=UP * 0.12),
                FadeOut(bars_s1, shift=DOWN * 0.08),
                run_time=0.65,
            )
            self.play(
                FadeIn(s2_row, shift=DOWN * 0.12),
                LaggedStart(*[Create(a) for a in s2_arcs], lag_ratio=0.16),
                run_time=1.25,
            )
            self.play(
                FadeIn(s2_badges, scale=0.85),
                FadeIn(bars_s2, shift=LEFT * 0.12),
                Transform(active_vec, vec_park, rate_func=smooth),
                run_time=1.35,
            )
            self.play(
                Indicate(s2_badges[0], color=THEME.chart_2, scale_factor=1.12),
                run_time=0.65,
            )

        self._act2_objects = VGroup(
            s2_row, s2_arcs, s2_badges,
            space_card, space_title, plane, fin_halo, fin_lbl, park_halo, park_lbl,
            o_dot, vec_start_ghost, start_tag, vec_fin_ghost, active_vec,
            w_card, w_title, w_div, bars_s2,
        )

    # ------------------------------------------------------------------
    # ACT 3: Query · Key · Value Intuition Diagram
    # ------------------------------------------------------------------
    def _act3_query_key_value_intuition(self) -> None:
        new_chapter = top_bar(self.t("ch3"))
        sd = self.sdata()

        # Mini context strip at top
        ctx_row = make_sentence_row(
            sd["s2_tokens"],
            sd["s2_focus"],
            THEME.chart_1,
            font_size=18,
            pad_x=0.18,
            pad_y=0.09,
            buff=0.14,
            max_width=9.2,
        )
        ctx_row.move_to(UP * 2.40)

        # 4 clean pipeline cards flowing left -> right
        # Total width: 4 * 2.62 + 3 * 0.46 = 10.48 + 1.38 = 11.86 -> x in [-5.93, 5.93]
        col_w = 2.62
        col_h = 3.45
        col_y = -0.05
        xs = [-4.62, -1.54, 1.54, 4.62]

        def make_stage_card(x_pos: float, title_key: str, sub_key: str, col: str) -> tuple[RoundedRectangle, VGroup]:
            c = ui_card(width=col_w, height=col_h, corner_radius=0.18, stroke_color=col, stroke_width=1.8)
            c.move_to(np.array([x_pos, col_y, 0.0]))
            t_lbl = heading(self.t(title_key), font_size=20, color=col, weight="BOLD")
            s_lbl = body(self.t(sub_key), font_size=14, color=THEME.muted_fg, weight="MEDIUM")
            t_lbl.next_to(c.get_top(), DOWN, buff=0.20)
            s_lbl.next_to(t_lbl, DOWN, buff=0.07)
            div = Line(c.get_left() + RIGHT * 0.22, c.get_right() + LEFT * 0.22, color=THEME.border, stroke_width=1.1)
            div.set_y(s_lbl.get_bottom()[1] - 0.14)
            div.set_x(c.get_x())
            return c, VGroup(c, t_lbl, s_lbl, div)

        c_q, grp_q_hdr = make_stage_card(xs[0], "q_title", "q_sub", THEME.chart_1)
        c_k, grp_k_hdr = make_stage_card(xs[1], "k_title", "k_sub", THEME.chart_3)
        c_s, grp_s_hdr = make_stage_card(xs[2], "s_title", "s_sub", THEME.primary)
        c_v, grp_v_hdr = make_stage_card(xs[3], "v_title", "v_sub", THEME.chart_2)

        # Stage 1 (Query) content
        q_pill = word_pill(sd["qkv_focus_word"], accent=THEME.chart_1, font_size=22, pad_x=0.28, pad_y=0.13, filled=True)
        q_vec = mini_vec_bars([0.85, 0.25, 0.92, 0.40], THEME.chart_1, width=1.85, height=0.24)
        q_desc = body(self.t("q_desc"), font_size=15, color=THEME.fg)
        q_body = VGroup(q_pill, q_vec, q_desc).arrange(DOWN, buff=0.26)
        q_body.move_to(np.array([xs[0], col_y - 0.42, 0.0]))

        # Stage 2 (Keys + match scores) content
        k_rows = VGroup()
        key_vecs = [
            [0.88, 0.30, 0.90, 0.44],
            [0.65, 0.45, 0.72, 0.35],
            [0.15, 0.80, 0.12, 0.65],
        ]
        for (word_lbl, score_str, _w, _col), vvals in zip(sd["qkv_keys"], key_vecs):
            w_txt = heading(word_lbl, font_size=16, color=THEME.fg, weight="SEMIBOLD")
            sc_txt = mono(score_str, font_size=15, color=THEME.chart_3, weight="BOLD")
            top_row = VGroup(w_txt, sc_txt)
            w_txt.align_to(LEFT * 0.95, LEFT)
            sc_txt.align_to(RIGHT * 0.95, RIGHT)
            sc_txt.set_y(w_txt.get_y())
            vbar = mini_vec_bars(vvals, THEME.chart_3, width=1.90, height=0.16)
            vbar.next_to(top_row, DOWN, buff=0.09)
            k_rows.add(VGroup(top_row, vbar))
        k_rows.arrange(DOWN, buff=0.24)
        k_rows.move_to(np.array([xs[1], col_y - 0.42, 0.0]))

        # Stage 3 (Softmax probability weights) content
        s_rows = VGroup()
        for word_lbl, _sc, ratio, bar_col in sd["qkv_keys"]:
            w_txt = body(word_lbl, font_size=15, color=THEME.fg if ratio > 0.1 else THEME.muted_fg, weight="MEDIUM")
            pct_txt = mono(f"{int(round(ratio * 100)):>2d}%", font_size=15, color=bar_col, weight="BOLD")
            top_row = VGroup(w_txt, pct_txt)
            w_txt.align_to(LEFT * 0.95, LEFT)
            pct_txt.align_to(RIGHT * 0.95, RIGHT)
            pct_txt.set_y(w_txt.get_y())
            track = RoundedRectangle(width=1.90, height=0.18, corner_radius=0.09, fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0)
            fill = RoundedRectangle(width=max(0.16, 1.90 * ratio), height=0.18, corner_radius=0.09, fill_color=bar_col, fill_opacity=0.95, stroke_width=0)
            fill.align_to(track, LEFT)
            bar_grp = VGroup(track, fill).next_to(top_row, DOWN, buff=0.08)
            s_rows.add(VGroup(top_row, bar_grp))
        s_rows.arrange(DOWN, buff=0.24)
        s_rows.move_to(np.array([xs[2], col_y - 0.42, 0.0]))

        # Stage 4 (Values blended into Contextualized Vector)
        blend_rows = VGroup()
        for word_lbl, _sc, ratio, bar_col in sd["qkv_keys"][:2]:
            b_lbl = mono(f"{ratio:.2f} × V({word_lbl})", font_size=13, color=bar_col, weight="MEDIUM")
            blend_rows.add(b_lbl)
        blend_rows.arrange(DOWN, buff=0.10)

        out_arrow = Arrow(UP * 0.25, DOWN * 0.15, buff=0, color=THEME.chart_2, stroke_width=2.4, tip_length=0.14)
        out_pill = word_pill(self.t("v_out_lbl"), accent=THEME.chart_2, font_size=17, pad_x=0.20, pad_y=0.11, filled=True)
        if out_pill.width > 2.25:
            out_pill.scale(2.25 / out_pill.width)
        out_vec = mini_vec_bars([0.92, 0.35, 0.88, 0.42], THEME.chart_2, width=1.90, height=0.22)
        out_sub = body(self.t("v_out_sub"), font_size=13, color=THEME.chart_2, weight="SEMIBOLD")
        v_body = VGroup(blend_rows, out_arrow, out_pill, out_vec, out_sub).arrange(DOWN, buff=0.15)
        v_body.move_to(np.array([xs[3], col_y - 0.42, 0.0]))

        # Connecting arrows between stage cards
        arr_qk = Arrow(c_q.get_right() + RIGHT * 0.04, c_k.get_left() + LEFT * 0.04, buff=0.02, color=THEME.chart_3, stroke_width=2.8, tip_length=0.16)
        arr_ks = Arrow(c_k.get_right() + RIGHT * 0.04, c_s.get_left() + LEFT * 0.04, buff=0.02, color=THEME.primary, stroke_width=2.8, tip_length=0.16)
        arr_sv = Arrow(c_s.get_right() + RIGHT * 0.04, c_v.get_left() + LEFT * 0.04, buff=0.02, color=THEME.chart_2, stroke_width=2.8, tip_length=0.16)

        # Bottom formula ribbon (Unicode math, no LaTeX)
        f1 = mono(self.t("f_score"), font_size=17, color=THEME.chart_3, weight="BOLD")
        fa1 = mono("→", font_size=18, color=THEME.muted_fg)
        f2 = mono(self.t("f_soft"), font_size=17, color=THEME.primary, weight="BOLD")
        fa2 = mono("→", font_size=18, color=THEME.muted_fg)
        f3 = mono(self.t("f_out"), font_size=17, color=THEME.chart_2, weight="BOLD")
        formula_inner = VGroup(f1, fa1, f2, fa2, f3).arrange(RIGHT, buff=0.28)
        formula_box = ui_card(
            width=min(11.8, formula_inner.width + 0.8),
            height=0.72,
            stroke_color=THEME.border,
            stroke_width=1.5,
        )
        formula_box.move_to(DOWN * 2.58)
        if formula_inner.width > formula_box.width - 0.5:
            formula_inner.scale((formula_box.width - 0.5) / formula_inner.width)
        formula_inner.move_to(formula_box.get_center())

        with self.speak(self.t("vo6"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(ctx_row, shift=DOWN * 0.12), run_time=0.65)
            self.play(
                LaggedStart(
                    FadeIn(grp_q_hdr, shift=UP * 0.18),
                    FadeIn(grp_k_hdr, shift=UP * 0.18),
                    FadeIn(grp_s_hdr, shift=UP * 0.18),
                    FadeIn(grp_v_hdr, shift=UP * 0.18),
                    lag_ratio=0.16,
                ),
                run_time=1.35,
            )

        with self.speak(self.t("vo7"), pad_after=0.35):
            self.play(FadeIn(q_body, shift=UP * 0.12), run_time=0.85)
            self.play(
                GrowArrow(arr_qk),
                LaggedStart(*[FadeIn(kr, shift=LEFT * 0.12) for kr in k_rows], lag_ratio=0.22),
                run_time=1.3,
            )
            self.play(FadeIn(formula_box, f1), run_time=0.65)
            self.play(Indicate(k_rows[0], color=THEME.chart_3, scale_factor=1.06), run_time=0.65)

        with self.speak(self.t("vo8"), pad_after=0.45):
            self.play(
                GrowArrow(arr_ks),
                LaggedStart(*[FadeIn(sr, shift=LEFT * 0.12) for sr in s_rows], lag_ratio=0.2),
                FadeIn(fa1, f2),
                run_time=1.25,
            )
            self.play(
                GrowArrow(arr_sv),
                FadeIn(v_body, shift=LEFT * 0.12),
                FadeIn(fa2, f3),
                run_time=1.25,
            )
            self.play(Indicate(out_pill, color=THEME.chart_2, scale_factor=1.08), run_time=0.7)

        self._act3_objects = VGroup(
            ctx_row,
            grp_q_hdr, grp_k_hdr, grp_s_hdr, grp_v_hdr,
            q_body, k_rows, s_rows, v_body,
            arr_qk, arr_ks, arr_sv,
            formula_box, formula_inner,
        )

    # ------------------------------------------------------------------
    # ACT 4: Multi-Head Attention (3 Parallel Colored Heads)
    # ------------------------------------------------------------------
    def _act4_multi_head_attention(self) -> None:
        new_chapter = top_bar(self.t("ch4"))
        sd = self.sdata()

        # Sentence strip positioned in upper-middle so arcs fit both above and below cleanly!
        # Tokens at y = 0.85; upper arcs up to y = 2.65; lower arcs down to y = 0.05; head cards at y = -1.42
        mh_row = make_sentence_row(
            sd["mh_tokens"],
            -1,  # no single filled focus — all neutral until heads light them up
            THEME.primary,
            font_size=26,
            pad_x=0.28,
            pad_y=0.16,
            buff=0.28,
            max_width=10.8,
        )
        mh_row.move_to(UP * 0.96)

        # Head 1 (Blue - chart_1): Pronoun reference ("es" -> "Kind" / "it" -> "child"), medium upper arc
        # Place badge at t=0.72 (over the clear gap between "Kind" and "lachte,") so Head 3's arc never crosses it!
        h1_src, h1_dst, h1_w = sd["mh_h1"]
        h1_arc, h1_badge = make_attention_arc(
            mh_row[h1_src].get_top() + UP * 0.04,
            mh_row[h1_dst].get_top() + UP * 0.04,
            weight=h1_w,
            color=THEME.chart_1,
            arch_height=0.92,
            upward=True,
            show_label=True,
            label_t=0.72,
        )

        # Head 2 (Emerald - chart_2): Grammar / local order, clean lower arcs underneath sentence!
        h2_arcs = VGroup()
        for src_i, dst_i, w_val in sd["mh_h2"]:
            a_grp, _ = make_attention_arc(
                mh_row[src_i].get_bottom() + DOWN * 0.04,
                mh_row[dst_i].get_bottom() + DOWN * 0.04,
                weight=w_val,
                color=THEME.chart_2,
                arch_height=0.72,
                upward=False,
                show_label=False,
            )
            h2_arcs.add(a_grp)

        # Head 3 (Purple - chart_4): Semantic cause-effect ("lachte," -> "gewann" / "laughed" -> "won"), tall upper arc
        h3_src, h3_dst, h3_w = sd["mh_h3"]
        h3_arc, h3_badge = make_attention_arc(
            mh_row[h3_src].get_top() + UP * 0.04,
            mh_row[h3_dst].get_top() + UP * 0.04,
            weight=h3_w,
            color=THEME.chart_4,
            arch_height=1.72,
            upward=True,
            show_label=True,
        )

        # 3 Head Cards side-by-side below
        def head_card(title_str: str, desc_str: str, col: str) -> VGroup:
            c = ui_card(width=3.68, height=1.52, corner_radius=0.18, stroke_color=col, stroke_width=1.8)
            bar = RoundedRectangle(
                width=0.09,
                height=0.92,
                corner_radius=0.045,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(c.get_left(), RIGHT, buff=0.22)
            t_lbl = heading(title_str, font_size=19, color=col, weight="BOLD")
            d_lbl = body(desc_str, font_size=16, color=THEME.fg)
            txt = VGroup(t_lbl, d_lbl).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            txt.next_to(bar, RIGHT, buff=0.20)
            return VGroup(c, bar, txt)

        hc1 = head_card(self.t("h1_t"), self.t("h1_d"), THEME.chart_1)
        hc2 = head_card(self.t("h2_t"), self.t("h2_d"), THEME.chart_2)
        hc3 = head_card(self.t("h3_t"), self.t("h3_d"), THEME.chart_4)
        head_cards = VGroup(hc1, hc2, hc3).arrange(RIGHT, buff=0.34)
        head_cards.move_to(DOWN * 1.28)

        # Bottom summary ribbon
        foot_txt = body(self.t("mh_footer"), font_size=18, color=THEME.primary, weight="SEMIBOLD")
        foot_box = ui_card(
            width=min(11.6, foot_txt.width + 0.8),
            height=0.66,
            stroke_color=THEME.primary,
            stroke_width=1.5,
        )
        foot_box.move_to(DOWN * 2.70)
        foot_txt.move_to(foot_box.get_center())
        footer = VGroup(foot_box, foot_txt)

        with self.speak(self.t("vo9"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(mh_row, shift=DOWN * 0.15), run_time=0.85)
            self.play(
                LaggedStart(
                    FadeIn(hc1, shift=UP * 0.2),
                    FadeIn(hc2, shift=UP * 0.2),
                    FadeIn(hc3, shift=UP * 0.2),
                    lag_ratio=0.22,
                ),
                run_time=1.3,
            )

        with self.speak(self.t("vo10"), pad_after=0.5):
            # Head 1 fires
            self.play(
                Create(h1_arc),
                FadeIn(h1_badge, scale=0.85),
                mh_row[h1_src][0].animate.set_stroke(THEME.chart_1, width=2.4),
                mh_row[h1_dst][0].animate.set_stroke(THEME.chart_1, width=2.4),
                run_time=1.2,
            )
            # Head 2 fires
            self.play(
                LaggedStart(*[Create(a) for a in h2_arcs], lag_ratio=0.25),
                mh_row[0][0].animate.set_stroke(THEME.chart_2, width=2.2),
                run_time=1.15,
            )
            # Head 3 fires
            self.play(
                Create(h3_arc),
                FadeIn(h3_badge, scale=0.85),
                mh_row[h3_src][0].animate.set_stroke(THEME.chart_4, width=2.4),
                mh_row[h3_dst][0].animate.set_stroke(THEME.chart_4, width=2.4),
                run_time=1.2,
            )
            self.play(FadeIn(footer, shift=UP * 0.15), run_time=0.8)

        self._act4_objects = VGroup(
            mh_row, h1_arc, h1_badge, h2_arcs, h3_arc, h3_badge, head_cards, footer,
        )

    # ------------------------------------------------------------------
    # ACT 5: Outro + CTA back to behind-ai.ch/attention interactive lab
    # ------------------------------------------------------------------
    def _act5_cta_outro(self) -> None:
        new_chapter = top_bar(self.t("ch5"))
        sd = self.sdata()

        # Subtle glowing mini-preview motif above the CTA card
        mini_row = make_sentence_row(
            sd["mh_tokens"],
            sd["mh_h1"][0],
            THEME.primary,
            font_size=20,
            pad_x=0.22,
            pad_y=0.11,
            buff=0.20,
            max_width=8.6,
        )
        mini_row.move_to(UP * 1.15)
        h1_src, h1_dst, _ = sd["mh_h1"]
        mini_arc_1, _ = make_attention_arc(
            mini_row[h1_src].get_top() + UP * 0.04,
            mini_row[h1_dst].get_top() + UP * 0.04,
            weight=0.78,
            color=THEME.primary,
            arch_height=0.92,
            upward=True,
            show_label=False,
        )
        mini_arc_2, _ = make_attention_arc(
            mini_row[h1_src].get_top() + UP * 0.04,
            mini_row[2].get_top() + UP * 0.04,
            weight=0.28,
            color=THEME.chart_1,
            arch_height=0.58,
            upward=True,
            show_label=False,
        )
        mini_arc_3, _ = make_attention_arc(
            mini_row[h1_src].get_top() + UP * 0.04,
            mini_row[0].get_top() + UP * 0.04,
            weight=0.16,
            color=THEME.chart_4,
            arch_height=1.22,
            upward=True,
            show_label=False,
        )
        motif = VGroup(mini_row, mini_arc_1, mini_arc_2, mini_arc_3)

        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_w = min(11.6, max(9.6, cta_txt.width + 1.1))
        if cta_txt.width > cta_w - 0.7:
            cta_txt.scale((cta_w - 0.7) / cta_txt.width)
        cta_box = ui_card(
            width=cta_w,
            height=1.48,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(DOWN * 1.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo11"), pad_after=0.75):
            self.play(
                FadeOut(self._act4_objects, shift=UP * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(mini_row, shift=DOWN * 0.12),
                LaggedStart(Create(mini_arc_1), Create(mini_arc_2), Create(mini_arc_3), lag_ratio=0.2),
                run_time=1.35,
            )
            self.play(FadeIn(cta_group, scale=0.95), run_time=0.9)
            self.play(Indicate(mini_row[h1_src][0], color=THEME.primary, scale_factor=1.08), run_time=0.75)

        self.wait(0.6)
        self.play(FadeOut(motif, cta_group, self.chapter), run_time=0.7)
