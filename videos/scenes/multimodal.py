"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/multimodal.

Explains how a single multimodal AI model processes text, images, audio (and video)
by slicing each modality into pieces, translating them via lightweight encoders into
uniform token vectors in the same meaning space, and processing mixed sequences with
one shared Transformer.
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
    Polygon,
    Rectangle,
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
    mono,
    top_bar,
    ui_card,
    word_pill,
)
from lib.voiceover import BehindAIScene

SCENE_CLASS = "MultimodalExplainer"
POSTER_AT = {"de": 60.5, "en": 61.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Daten",
        "title": "Multimodal",
        "subtitle": "Wie ein einziges KI-Modell Text, Bild und Ton versteht",
        # Act 1
        "ch1": "01  ·  Ein Modell, viele Sinne",
        "mod_text": "Text",
        "mod_text_sub": "Wörter",
        "mod_img": "Bild",
        "mod_img_sub": "2D-Fläche",
        "mod_aud": "Ton",
        "mod_aud_sub": "Schallwelle",
        "ex_text_mini": "«Was ist das?»",
        "model_title": "Ein KI-Modell",
        "model_sub": "Text · Bild · Ton · Video",
        "model_out": "«Ein Sonnenuntergang»",
        "seq_title": "Innen: nur eine 1D-Reihe",
        "seq_sub": "Ein Zahlenstück nach dem anderen",
        "seq_stream": "1D-Zahlenstrom",
        "seq_question": "2D-Fläche + Schallwelle  →  ?",
        "vo1": (
            "Moderne KI-Modelle lesen nicht nur Text – sie sehen Bilder, "
            "hören Ton und verstehen sogar Videos. "
            "Und all das passiert in einem einzigen Modell."
        ),
        "vo2": (
            "Doch innen drin verarbeitet ein Sprachmodell immer nur eine "
            "eindimensionale Reihe aus Zahlen. Wie passen also eine Bildfläche "
            "und eine Schallwelle in genau dieselbe Reihe?"
        ),
        # Act 2
        "ch2": "02  ·  Alles wird in Stücke zerlegt",
        "lane_text_sub": "Wort-Tokens",
        "lane_img_sub": "3×3 Kacheln",
        "lane_aud_sub": "Zeitfenster",
        "src_sentence": "«Was ist das?»",
        "tok_1": "Was",
        "tok_2": "ist",
        "tok_3": "das",
        "tok_4": "?",
        "vo3": (
            "Der Trick beginnt beim Zerlegen. Text wird wie gewohnt in "
            "kleine Wort- und Teilwort-Tokens aufgeteilt."
        ),
        "vo4": (
            "Ein Bild ist aber eine Fläche. Deshalb schneidet das Modell es "
            "in ein Raster aus Kacheln und rollt sie Zeile für Zeile "
            "zu einer Reihe aus."
        ),
        "vo5": (
            "Und Ton? Eine Schallwelle wird in kurze Zeitfenster zerlegt – "
            "wie ein kleines Klangbild, das man genauso in Stücke schneidet."
        ),
        # Act 3
        "ch3": "03  ·  Eine gemeinsame Zahlensprache",
        "enc_text": "Text-Encoder",
        "enc_img": "Bild-Encoder",
        "enc_aud": "Audio-Encoder",
        "vec_box_title": "Einheitliche Token-Vektoren",
        "unify_banner": "Gleiche Form  ·  Gleiche Dimension  ·  Derselbe Bedeutungsraum",
        "vo6": (
            "Jetzt kommt der entscheidende Schritt: Jede Eingabe durchläuft "
            "einen eigenen Encoder – einen für Text, einen für Bilder "
            "und einen für Ton."
        ),
        "vo7": (
            "Alle drei Encoder übersetzen ihre Stücke in exakt dieselbe Form: "
            "Zahlenvektoren im selben Bedeutungsraum. Für das Modell sieht "
            "eine Bildkachel am Ende genauso aus wie ein Wort."
        ),
        # Act 4
        "ch4": "04  ·  Ein Transformer für alles",
        "mix_caption": "Eine gemischte Token-Reihe",
        "m_img1": "Bild 1",
        "m_img2": "Bild 2",
        "m_t1": "Was",
        "m_t2": "passiert",
        "m_t3": "hier?",
        "m_a1": "Ton 1",
        "m_a2": "Ton 2",
        "attn_badge": "Cross-Modal Attention",
        "tf_title": "Ein einziger Transformer",
        "tf_sub": "Gleiche Architektur  ·  Alle Sinne",
        "ans_prefix": "Antwort:",
        "ans_text": "«Wellen rauschen bei Sonnenuntergang.»",
        "vo8": (
            "Danach landen Bildkacheln, Wörter und Tonfenster einfach "
            "hintereinander in einer gemischten Reihe – und fliessen gemeinsam "
            "in denselben Transformer."
        ),
        "vo9": (
            "Über Attention verknüpft das Modell jedes Stück mit jedem anderen: "
            "Ein Wort fragt direkt nach einer Bildkachel oder einem Klang. "
            "Eine Architektur, viele Sinne."
        ),
        # Act 5
        "ch5": "05  ·  Dasselbe Prinzip für alles",
        "rec_img_t": "Bild",
        "rec_img_d": "Fläche → Kacheln",
        "rec_aud_t": "Ton",
        "rec_aud_d": "Klang → Spektrogramm",
        "rec_vid_t": "Video",
        "rec_vid_d": "Folge von Bildern",
        "rec_bottom": "Am Ende immer derselbe Mechanismus: eine Reihe von Vektoren",
        "cta_title": "Probier es oben im Labor direkt selbst aus",
        "cta_sub": "Zerlege ein Bild in Kacheln und rolle die Fläche zur Reihe aus.",
        "vo10": (
            "Sogar Video folgt demselben Prinzip: Es ist bloss eine Folge "
            "einzelner Bilder. Sehen und Hören sind für ein Sprachmodell also "
            "kein zweiter Sinn – sondern derselbe Mechanismus mit anderem Futter."
        ),
        "vo11": (
            "Probier es oben direkt selbst aus: Zerlege ein Bild in Kacheln, "
            "rolle die Fläche zu einer Reihe aus und schau in die Zahlen dahinter."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Data",
        "title": "Multimodal",
        "subtitle": "How one single AI model understands text, images, and sound",
        # Act 1
        "ch1": "01  ·  One Model, Many Senses",
        "mod_text": "Text",
        "mod_text_sub": "Words",
        "mod_img": "Image",
        "mod_img_sub": "2D Surface",
        "mod_aud": "Audio",
        "mod_aud_sub": "Sound Wave",
        "ex_text_mini": "“What is this?”",
        "model_title": "One AI Model",
        "model_sub": "Text · Image · Audio · Video",
        "model_out": "“A sunset”",
        "seq_title": "Inside: only a 1D row",
        "seq_sub": "One piece of numbers after another",
        "seq_stream": "1D Number Stream",
        "seq_question": "2D Surface + Sound Wave  →  ?",
        "vo1": (
            "Modern AI models don't just read text — they see images, "
            "hear sound, and even understand video. "
            "And all of it happens inside a single model."
        ),
        "vo2": (
            "Yet under the hood, a language model only ever processes a "
            "one-dimensional row of numbers. So how do a 2D picture "
            "and a sound wave fit into that exact same row?"
        ),
        # Act 2
        "ch2": "02  ·  Splitting Into Pieces",
        "lane_text_sub": "Word Tokens",
        "lane_img_sub": "3×3 Patches",
        "lane_aud_sub": "Time Frames",
        "src_sentence": "“What is this?”",
        "tok_1": "What",
        "tok_2": "is",
        "tok_3": "this",
        "tok_4": "?",
        "vo3": (
            "The trick starts by slicing everything into pieces. "
            "Text is split into small word and subword tokens, just as usual."
        ),
        "vo4": (
            "An image, however, is a flat surface. So the model cuts it "
            "into a grid of patches and unrolls them row by row "
            "into a sequence."
        ),
        "vo5": (
            "And sound? A waveform is sliced into short time frames — "
            "turned into a picture of the sound and cut into pieces the same way."
        ),
        # Act 3
        "ch3": "03  ·  One Shared Number Language",
        "enc_text": "Text Encoder",
        "enc_img": "Vision Encoder",
        "enc_aud": "Audio Encoder",
        "vec_box_title": "Uniform Token Vectors",
        "unify_banner": "Same Shape  ·  Same Dimension  ·  Same Meaning Space",
        "vo6": (
            "Now comes the key step: each stream passes through its own "
            "lightweight encoder — one for text, one for vision, "
            "and one for audio."
        ),
        "vo7": (
            "All three encoders translate their pieces into the exact same shape: "
            "number vectors in the same meaning space. To the model, "
            "an image patch ends up looking just like a word."
        ),
        # Act 4
        "ch4": "04  ·  One Transformer for Everything",
        "mix_caption": "One Mixed Token Sequence",
        "m_img1": "Img 1",
        "m_img2": "Img 2",
        "m_t1": "What",
        "m_t2": "happens",
        "m_t3": "here?",
        "m_a1": "Aud 1",
        "m_a2": "Aud 2",
        "attn_badge": "Cross-Modal Attention",
        "tf_title": "One Single Transformer",
        "tf_sub": "One Architecture  ·  Many Senses",
        "ans_prefix": "Answer:",
        "ans_text": "“Ocean waves crashing at sunset.”",
        "vo8": (
            "Next, image patches, words, and audio frames simply line up "
            "in one mixed sequence — and flow together into the exact same Transformer."
        ),
        "vo9": (
            "Through attention, the model connects every piece to every other: "
            "a word can attend directly to an image patch or a sound frame. "
            "One architecture, many senses."
        ),
        # Act 5
        "ch5": "05  ·  The Same Principle for Everything",
        "rec_img_t": "Image",
        "rec_img_d": "Surface → Tiles",
        "rec_aud_t": "Audio",
        "rec_aud_d": "Sound → Spectrogram",
        "rec_vid_t": "Video",
        "rec_vid_d": "Sequence of Images",
        "rec_bottom": "In the end, always the same mechanism: a row of vectors",
        "cta_title": "Try it yourself in the lab above",
        "cta_sub": "Slice an image into tiles and unroll the surface into a row.",
        "vo10": (
            "Even video follows the exact same principle: it is simply a "
            "sequence of images. So for a language model, seeing and hearing "
            "aren't a second sense — just the same mechanism with different input."
        ),
        "vo11": (
            "Try it yourself right above: slice an image into tiles, "
            "unroll the surface into a row, and inspect the numbers inside."
        ),
    },
}

# Sunset 3x3 mosaic colors matching the behind-ai interactive lab's sunset scene
SUNSET_TILE_COLORS: list[str] = [
    "#3B2F6B",  # (0,0) deep dusk violet
    "#573D7D",  # (0,1) upper sky purple
    "#44336E",  # (0,2) dusk indigo
    "#C85B43",  # (1,0) warm sunset coral
    "#F6C463",  # (1,1) glowing golden sun center
    "#D96C42",  # (1,2) sunset orange
    "#281E38",  # (2,0) dark hill left
    "#4D3248",  # (2,1) horizon ridge center
    "#221930",  # (2,2) dark hill right
]


def _make_sunset_mini(width: float = 1.15, height: float = 0.88) -> VGroup:
    """Crisp miniature sunset illustration echoing the /multimodal interactive lab."""
    frame = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.1,
        fill_color="#3B2F6B",
        fill_opacity=1.0,
        stroke_color=THEME.chart_2,
        stroke_width=1.6,
    )
    mid_sky = Rectangle(
        width=width - 0.04,
        height=height * 0.42,
        fill_color="#D96A3B",
        fill_opacity=0.95,
        stroke_width=0,
    ).move_to(frame.get_center() + DOWN * (height * 0.04))
    low_sky = Rectangle(
        width=width - 0.04,
        height=height * 0.24,
        fill_color="#F4B15A",
        fill_opacity=0.95,
        stroke_width=0,
    ).move_to(frame.get_center() + DOWN * (height * 0.22))
    sun = Circle(
        radius=height * 0.16,
        fill_color="#FFF2BD",
        fill_opacity=1.0,
        stroke_width=0,
    ).move_to(frame.get_center() + DOWN * (height * 0.05) + RIGHT * (width * 0.03))
    hill = Polygon(
        frame.get_corner(DOWN + LEFT) + RIGHT * 0.02 + UP * 0.02,
        frame.get_left() + RIGHT * 0.02 + DOWN * (height * 0.22),
        frame.get_center() + DOWN * (height * 0.14),
        frame.get_right() + LEFT * 0.02 + DOWN * (height * 0.25),
        frame.get_corner(DOWN + RIGHT) + LEFT * 0.02 + UP * 0.02,
        fill_color="#241A33",
        fill_opacity=1.0,
        stroke_width=0,
    )
    border = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.1,
        fill_opacity=0.0,
        stroke_color=THEME.chart_2,
        stroke_width=1.6,
    ).move_to(frame.get_center())
    return VGroup(frame, mid_sky, low_sky, sun, hill, border)


def _make_waveform(
    width: float = 2.2,
    amp: float = 0.36,
    color: str = THEME.chart_3,
    stroke_width: float = 2.8,
    phase: float = 0.0,
    samples: int = 80,
) -> VMobject:
    """Smooth multi-harmonic audio waveform curve."""
    xs = np.linspace(-width / 2, width / 2, samples)
    pts = []
    for x in xs:
        u = (x + width / 2) / width  # 0..1
        env = math.sin(math.pi * u) ** 0.7
        y = amp * env * (
            0.62 * math.sin(2 * math.pi * 3.5 * u + phase)
            + 0.38 * math.sin(2 * math.pi * 8.2 * u + 1.1)
        )
        pts.append(np.array([x, y, 0.0]))
    wave = VMobject(color=color, stroke_width=stroke_width)
    wave.set_points_smoothly(pts)
    return wave


def _make_sunset_grid(tile_size: float = 0.38, buff: float = 0.025) -> VGroup:
    """3x3 sunset mosaic returning 9 individual tile VGroups in reading order."""
    tiles = VGroup()
    for idx, col_hex in enumerate(SUNSET_TILE_COLORS):
        r, c = divmod(idx, 3)
        sq = RoundedRectangle(
            width=tile_size,
            height=tile_size,
            corner_radius=0.04,
            fill_color=col_hex,
            fill_opacity=1.0,
            stroke_color=THEME.bg,
            stroke_width=1.1,
        )
        sq.move_to(
            np.array([
                (c - 1) * (tile_size + buff),
                (1 - r) * (tile_size + buff),
                0.0,
            ])
        )
        # Add subtle sun highlight inside center tile (1, 1)
        if idx == 4:
            sun_dot = Circle(
                radius=tile_size * 0.28,
                fill_color="#FFF6CC",
                fill_opacity=0.95,
                stroke_width=0,
            ).move_to(sq.get_center())
            tiles.add(VGroup(sq, sun_dot))
        else:
            tiles.add(VGroup(sq))
    return tiles


def _make_spec_frame(
    heights: tuple[float, ...],
    width: float = 0.66,
    height: float = 0.78,
    accent: str = THEME.chart_3,
) -> VGroup:
    """Miniature audio spectrogram time-frame tile with vertical frequency bars."""
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.09,
        fill_color=THEME.muted,
        fill_opacity=0.95,
        stroke_color=accent,
        stroke_width=1.5,
    )
    bars = VGroup()
    n = len(heights)
    bar_w = (width - 0.16 - (n - 1) * 0.045) / n
    max_h = height - 0.22
    for i, h_frac in enumerate(heights):
        bh = max(0.08, max_h * h_frac)
        bar = RoundedRectangle(
            width=bar_w,
            height=bh,
            corner_radius=0.02,
            fill_color=accent if i % 2 == 0 else THEME.primary,
            fill_opacity=0.55 + 0.45 * h_frac,
            stroke_width=0,
        )
        bars.add(bar)
    bars.arrange(RIGHT, buff=0.045, aligned_edge=DOWN)
    bars.move_to(box.get_center() + DOWN * 0.03)
    return VGroup(box, bars)


def _make_vector_bars(
    values: list[float],
    width: float = 1.35,
    max_h: float = 0.44,
    bar_color: str = THEME.primary,
) -> VGroup:
    """Mini normalized vector fingerprint bars."""
    n = len(values)
    buff = 0.04
    bw = (width - (n - 1) * buff) / n
    bars = VGroup()
    for v in values:
        bh = max(0.08, abs(v) * max_h)
        col = bar_color if v >= 0 else THEME.chart_4
        b = RoundedRectangle(
            width=bw,
            height=bh,
            corner_radius=0.02,
            fill_color=col,
            fill_opacity=0.5 + 0.5 * abs(v),
            stroke_width=0,
        )
        bars.add(b)
    bars.arrange(RIGHT, buff=buff, aligned_edge=DOWN)
    return bars


class MultimodalExplainer(BehindAIScene):
    """5-act studio-grade bilingual explainer video for /multimodal (~1:35–1:50)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_problem()
        self._act2_three_lanes()
        self._act3_unification()
        self._act4_shared_transformer()
        self._act5_generalization_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + One Model, Many Senses vs 1D Sequence Tension
    # ------------------------------------------------------------------
    def _act1_title_and_problem(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=62, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=26, color=THEME.muted_fg)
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
            run_time=0.85,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.55)
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Left column: 3 modality cards (Text, Image, Audio)
        def modality_card(
            title_txt: str, sub_txt: str, accent: str, visual: VMobject
        ) -> VGroup:
            card = ui_card(width=3.85, height=1.36, stroke_color=accent, stroke_width=1.7)
            stripe = RoundedRectangle(
                width=0.075,
                height=0.86,
                corner_radius=0.035,
                fill_color=accent,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(card.get_left(), RIGHT, buff=0.2)
            t_lbl = heading(title_txt, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            s_lbl = body(sub_txt, font_size=15, color=THEME.muted_fg)
            txt_grp = VGroup(t_lbl, s_lbl).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            txt_grp.next_to(stripe, RIGHT, buff=0.2)
            visual.next_to(card.get_right(), LEFT, buff=0.24)
            return VGroup(card, stripe, txt_grp, visual)

        vis_text_txt = mono(self.t("ex_text_mini"), font_size=15, color=THEME.chart_1)
        vis_text_box = RoundedRectangle(
            width=vis_text_txt.width + 0.28,
            height=0.54,
            corner_radius=0.1,
            fill_color=THEME.muted,
            fill_opacity=0.95,
            stroke_color=THEME.chart_1,
            stroke_width=1.3,
        )
        vis_text_txt.move_to(vis_text_box.get_center())
        vis_text = VGroup(vis_text_box, vis_text_txt)

        vis_img = _make_sunset_mini(width=1.22, height=0.88)

        vis_aud_box = RoundedRectangle(
            width=1.35,
            height=0.78,
            corner_radius=0.1,
            fill_color=THEME.muted,
            fill_opacity=0.95,
            stroke_color=THEME.chart_3,
            stroke_width=1.3,
        )
        vis_aud_wave = _make_waveform(width=1.12, amp=0.25, color=THEME.chart_3, stroke_width=2.3)
        vis_aud_wave.move_to(vis_aud_box.get_center())
        vis_aud = VGroup(vis_aud_box, vis_aud_wave)

        c_text = modality_card(self.t("mod_text"), self.t("mod_text_sub"), THEME.chart_1, vis_text)
        c_img = modality_card(self.t("mod_img"), self.t("mod_img_sub"), THEME.chart_2, vis_img)
        c_aud = modality_card(self.t("mod_aud"), self.t("mod_aud_sub"), THEME.chart_3, vis_aud)

        left_cards = VGroup(c_text, c_img, c_aud).arrange(DOWN, buff=0.34)
        left_cards.move_to(LEFT * 3.75 + DOWN * 0.05)

        # Right side: Single AI Model card
        model_card = ui_card(
            width=4.65,
            height=3.65,
            corner_radius=0.26,
            stroke_color=THEME.primary,
            stroke_width=2.1,
        )
        model_card.move_to(RIGHT * 2.85 + DOWN * 0.05)

        m_title = heading(self.t("model_title"), font_size=26, color=THEME.fg)
        m_title.next_to(model_card.get_top(), DOWN, buff=0.35)
        m_sub = body(self.t("model_sub"), font_size=16, color=THEME.primary, weight="MEDIUM")
        m_sub.next_to(m_title, DOWN, buff=0.1)
        m_div = Line(
            model_card.get_left() + RIGHT * 0.35,
            model_card.get_right() + LEFT * 0.35,
            color=THEME.border,
            stroke_width=1.2,
        )
        m_div.set_y(m_sub.get_bottom()[1] - 0.24)
        m_div.set_x(model_card.get_x())

        # Subtle stacked neural layer bars inside model card
        layers = VGroup()
        for i in range(3):
            bar = RoundedRectangle(
                width=3.55 - i * 0.22,
                height=0.32,
                corner_radius=0.1,
                fill_color=THEME.primary if i == 1 else THEME.muted,
                fill_opacity=0.22 if i == 1 else 0.9,
                stroke_color=THEME.primary if i == 1 else THEME.border,
                stroke_width=1.3,
            )
            layers.add(bar)
        layers.arrange(DOWN, buff=0.14)
        layers.next_to(m_div, DOWN, buff=0.3)

        out_pill = word_pill(
            self.t("model_out"),
            accent=THEME.primary,
            font_size=19,
            pad_x=0.28,
            pad_y=0.14,
        )
        out_pill.next_to(model_card.get_bottom(), UP, buff=0.3)

        model_group = VGroup(model_card, m_title, m_sub, m_div, layers, out_pill)

        # Converging arrows from the 3 cards into the single model
        arr_t = Arrow(
            c_text.get_right() + RIGHT * 0.08,
            model_card.get_left() + UP * 0.95 + LEFT * 0.08,
            buff=0.05,
            color=THEME.chart_1,
            stroke_width=2.8,
            tip_length=0.2,
        )
        arr_i = Arrow(
            c_img.get_right() + RIGHT * 0.08,
            model_card.get_left() + LEFT * 0.08,
            buff=0.05,
            color=THEME.chart_2,
            stroke_width=2.8,
            tip_length=0.2,
        )
        arr_a = Arrow(
            c_aud.get_right() + RIGHT * 0.08,
            model_card.get_left() + DOWN * 0.95 + LEFT * 0.08,
            buff=0.05,
            color=THEME.chart_3,
            stroke_width=2.8,
            tip_length=0.2,
        )
        arrows_act1 = VGroup(arr_t, arr_i, arr_a)

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                LaggedStart(
                    FadeIn(c_text, shift=RIGHT * 0.25),
                    FadeIn(c_img, shift=RIGHT * 0.25),
                    FadeIn(c_aud, shift=RIGHT * 0.25),
                    lag_ratio=0.28,
                ),
                run_time=1.4,
            )
            self.play(
                FadeIn(model_card, m_title, m_sub, m_div, layers, shift=LEFT * 0.2),
                LaggedStart(
                    GrowArrow(arr_t),
                    GrowArrow(arr_i),
                    GrowArrow(arr_a),
                    lag_ratio=0.18,
                ),
                run_time=1.2,
            )
            self.play(FadeIn(out_pill, shift=UP * 0.12), run_time=0.6)

        # VO2: Reveal the tension — inside the model, everything MUST be a 1D row of numbers!
        seq_card = ui_card(
            width=5.25,
            height=3.65,
            corner_radius=0.26,
            stroke_color=THEME.chart_3,
            stroke_width=1.9,
        )
        seq_card.move_to(RIGHT * 2.85 + DOWN * 0.05)

        s_title = heading(self.t("seq_title"), font_size=23, color=THEME.fg)
        s_title.next_to(seq_card.get_top(), DOWN, buff=0.35)
        s_sub = body(self.t("seq_sub"), font_size=16, color=THEME.muted_fg)
        s_sub.next_to(s_title, DOWN, buff=0.1)
        s_div = Line(
            seq_card.get_left() + RIGHT * 0.35,
            seq_card.get_right() + LEFT * 0.35,
            color=THEME.border,
            stroke_width=1.2,
        )
        s_div.set_y(s_sub.get_bottom()[1] - 0.24)
        s_div.set_x(seq_card.get_x())

        nums = ["0.42", "-0.18", "0.79", "0.11", "…"]
        num_cells = VGroup()
        for val in nums:
            cell_box = RoundedRectangle(
                width=0.78,
                height=0.66,
                corner_radius=0.1,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_color=THEME.primary,
                stroke_width=1.4,
            )
            cell_t = mono(val, font_size=15, color=THEME.primary).move_to(cell_box.get_center())
            num_cells.add(VGroup(cell_box, cell_t))
        num_cells.arrange(RIGHT, buff=0.12)
        num_cells.next_to(s_div, DOWN, buff=0.36)

        stream_arr = Arrow(
            num_cells.get_left() + DOWN * 0.52,
            num_cells.get_right() + DOWN * 0.52,
            buff=0.05,
            color=THEME.muted_fg,
            stroke_width=2.0,
            tip_length=0.16,
        )
        stream_lbl = mono(self.t("seq_stream"), font_size=14, color=THEME.muted_fg)
        stream_lbl.next_to(stream_arr, DOWN, buff=0.08)

        q_txt = heading(self.t("seq_question"), font_size=18, color=THEME.chart_3, weight="SEMIBOLD")
        q_box = RoundedRectangle(
            width=q_txt.width + 0.5,
            height=0.56,
            corner_radius=0.14,
            fill_color=THEME.bg,
            fill_opacity=0.95,
            stroke_color=THEME.chart_3,
            stroke_width=1.5,
        )
        q_box.next_to(seq_card.get_bottom(), UP, buff=0.24)
        q_txt.move_to(q_box.get_center())
        q_grp = VGroup(q_box, q_txt)

        seq_group = VGroup(seq_card, s_title, s_sub, s_div, num_cells, stream_arr, stream_lbl, q_grp)

        with self.speak(self.t("vo2"), pad_after=0.4):
            self.play(
                FadeOut(model_group, arrows_act1, shift=UP * 0.15),
                FadeIn(seq_card, s_title, s_sub, s_div, shift=UP * 0.15),
                run_time=0.85,
            )
            self.play(
                LaggedStart(*[FadeIn(nc, shift=RIGHT * 0.15) for nc in num_cells], lag_ratio=0.12),
                GrowArrow(stream_arr),
                FadeIn(stream_lbl),
                run_time=1.2,
            )
            self.play(
                Indicate(c_img[0], color=THEME.chart_2, scale_factor=1.04),
                Indicate(c_aud[0], color=THEME.chart_3, scale_factor=1.04),
                FadeIn(q_grp, shift=UP * 0.12),
                run_time=1.0,
            )

        self._act1_objects = VGroup(left_cards, seq_group)

    # ------------------------------------------------------------------
    # ACT 2: Three Parallel Lanes — Text Tokens, 3x3 Image Unroll, Audio Frames
    # ------------------------------------------------------------------
    def _act2_three_lanes(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        lane_ys = [1.82, 0.0, -1.82]

        def make_lane_bg(y_pos: float, title_str: str, sub_str: str, accent: str) -> VGroup:
            bg = ui_card(width=12.0, height=1.56, corner_radius=0.2, stroke_color=THEME.border, stroke_width=1.3)
            bg.move_to(UP * y_pos)
            stripe = RoundedRectangle(
                width=0.075,
                height=1.02,
                corner_radius=0.035,
                fill_color=accent,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(bg.get_left(), RIGHT, buff=0.22)
            t_lbl = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            s_lbl = body(sub_str, font_size=14, color=accent, weight="MEDIUM")
            txt = VGroup(t_lbl, s_lbl).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            txt.next_to(stripe, RIGHT, buff=0.18)
            return VGroup(bg, stripe, txt)

        lane1_bg = make_lane_bg(lane_ys[0], self.t("mod_text"), self.t("lane_text_sub"), THEME.chart_1)
        lane2_bg = make_lane_bg(lane_ys[1], self.t("mod_img"), self.t("lane_img_sub"), THEME.chart_2)
        lane3_bg = make_lane_bg(lane_ys[2], self.t("mod_aud"), self.t("lane_aud_sub"), THEME.chart_3)

        # ---- LANE 1: TEXT -> WORD TOKENS ----
        src_t_txt = body(self.t("src_sentence"), font_size=20, color=THEME.fg, weight="MEDIUM")
        src_t_box = RoundedRectangle(
            width=max(2.2, src_t_txt.width + 0.45),
            height=0.72,
            corner_radius=0.14,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_color=THEME.chart_1,
            stroke_width=1.5,
        )
        src_t_box.move_to(np.array([-2.8, lane_ys[0], 0.0]))
        src_t_txt.move_to(src_t_box.get_center())
        src_text = VGroup(src_t_box, src_t_txt)

        arr1 = Arrow(
            np.array([-1.42, lane_ys[0], 0.0]),
            np.array([-0.55, lane_ys[0], 0.0]),
            buff=0.05,
            color=THEME.chart_1,
            stroke_width=2.8,
            tip_length=0.18,
        )

        tok_labels = [self.t("tok_1"), self.t("tok_2"), self.t("tok_3"), self.t("tok_4")]
        text_tokens = VGroup()
        for idx, tok in enumerate(tok_labels):
            pill = word_pill(tok, accent=THEME.chart_1, font_size=21, pad_x=0.26, pad_y=0.14)
            sub_idx = mono(f"t{idx + 1}", font_size=13, color=THEME.muted_fg)
            sub_idx.next_to(pill, DOWN, buff=0.08)
            text_tokens.add(VGroup(pill, sub_idx))
        text_tokens.arrange(RIGHT, buff=0.26, aligned_edge=UP)
        text_tokens.move_to(np.array([2.55, lane_ys[0] - 0.04, 0.0]))
        text_tokens.align_to(np.array([-0.32, 0.0, 0.0]), LEFT)

        # ---- LANE 2: IMAGE 3x3 GRID -> UNROLLED 1D PATCHES ----
        grid_tiles = _make_sunset_grid(tile_size=0.37, buff=0.025)
        grid_tiles.move_to(np.array([-2.8, lane_ys[1], 0.0]))
        grid_border = RoundedRectangle(
            width=grid_tiles.width + 0.14,
            height=grid_tiles.height + 0.14,
            corner_radius=0.09,
            fill_opacity=0.0,
            stroke_color=THEME.chart_2,
            stroke_width=1.7,
        ).move_to(grid_tiles.get_center())

        arr2 = Arrow(
            np.array([-1.42, lane_ys[1], 0.0]),
            np.array([-0.55, lane_ys[1], 0.0]),
            buff=0.05,
            color=THEME.chart_2,
            stroke_width=2.8,
            tip_length=0.18,
        )

        # Target positions for the 9 unrolled patches in reading order
        unrolled_targets = VGroup()
        patch_nums = VGroup()
        patch_size = 0.48
        patch_buff = 0.14
        start_x = -0.32 + patch_size / 2
        for i in range(9):
            cx = start_x + i * (patch_size + patch_buff)
            cy = lane_ys[1] + 0.12
            target_tile = grid_tiles[i].copy()
            target_tile.scale_to_fit_width(patch_size)
            target_tile[0].set_stroke(THEME.chart_2, width=1.6)
            target_tile.move_to(np.array([cx, cy, 0.0]))
            unrolled_targets.add(target_tile)
            n_lbl = mono(str(i + 1), font_size=13, color=THEME.muted_fg)
            n_lbl.next_to(target_tile, DOWN, buff=0.1)
            patch_nums.add(n_lbl)

        # Copies that start on the 3x3 grid and fly/unroll to the 1D sequence
        flying_patches = VGroup(*[grid_tiles[i].copy() for i in range(9)])

        # ---- LANE 3: AUDIO WAVEFORM -> SLICED SPECTROGRAM FRAMES ----
        aud_box = RoundedRectangle(
            width=2.25,
            height=0.98,
            corner_radius=0.12,
            fill_color=THEME.muted,
            fill_opacity=0.9,
            stroke_color=THEME.chart_3,
            stroke_width=1.5,
        ).move_to(np.array([-2.8, lane_ys[2], 0.0]))
        aud_base = Line(
            aud_box.get_left() + RIGHT * 0.12,
            aud_box.get_right() + LEFT * 0.12,
            color=THEME.border,
            stroke_width=1.0,
        ).set_y(aud_box.get_y())
        aud_wave = _make_waveform(width=1.98, amp=0.34, color=THEME.chart_3, stroke_width=2.6)
        aud_wave.move_to(aud_box.get_center())

        slice_lines = VGroup()
        for k in range(1, 6):
            sx = aud_box.get_left()[0] + 0.14 + k * ((aud_box.width - 0.28) / 6.0)
            dl = DashedLine(
                np.array([sx, aud_box.get_top()[1] - 0.06, 0.0]),
                np.array([sx, aud_box.get_bottom()[1] + 0.06, 0.0]),
                color=THEME.fg,
                stroke_width=1.2,
                stroke_opacity=0.65,
                dash_length=0.08,
            )
            slice_lines.add(dl)

        arr3 = Arrow(
            np.array([-1.42, lane_ys[2], 0.0]),
            np.array([-0.55, lane_ys[2], 0.0]),
            buff=0.05,
            color=THEME.chart_3,
            stroke_width=2.8,
            tip_length=0.18,
        )

        spec_profiles = [
            (0.32, 0.68, 0.45, 0.24),
            (0.55, 0.92, 0.72, 0.40),
            (0.84, 0.62, 0.95, 0.58),
            (0.42, 0.78, 0.55, 0.85),
            (0.68, 0.45, 0.80, 0.36),
            (0.28, 0.52, 0.38, 0.22),
        ]
        spec_frames = VGroup()
        for idx, prof in enumerate(spec_profiles):
            fr = _make_spec_frame(prof, width=0.72, height=0.78, accent=THEME.chart_3)
            fl = mono(f"f{idx + 1}", font_size=13, color=THEME.muted_fg)
            fl.next_to(fr, DOWN, buff=0.08)
            spec_frames.add(VGroup(fr, fl))
        spec_frames.arrange(RIGHT, buff=0.22, aligned_edge=UP)
        spec_frames.move_to(np.array([2.55, lane_ys[2] - 0.04, 0.0]))
        spec_frames.align_to(np.array([-0.32, 0.0, 0.0]), LEFT)

        # Play Act 2 synchronized with VO3, VO4, VO5
        with self.speak(self.t("vo3"), pad_after=0.25):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(lane1_bg, src_text, shift=RIGHT * 0.15), run_time=0.8)
            self.play(GrowArrow(arr1), run_time=0.45)
            self.play(
                LaggedStart(*[FadeIn(tok, shift=RIGHT * 0.15) for tok in text_tokens], lag_ratio=0.16),
                run_time=1.1,
            )

        with self.speak(self.t("vo4"), pad_after=0.3):
            self.play(FadeIn(lane2_bg, grid_tiles, grid_border, shift=RIGHT * 0.15), run_time=0.85)
            self.play(GrowArrow(arr2), run_time=0.45)
            self.add(flying_patches)
            self.play(
                LaggedStart(
                    *[
                        Transform(flying_patches[i], unrolled_targets[i])
                        for i in range(9)
                    ],
                    lag_ratio=0.09,
                ),
                run_time=2.2,
                rate_func=smooth,
            )
            self.play(FadeIn(patch_nums), run_time=0.45)

        with self.speak(self.t("vo5"), pad_after=0.4):
            self.play(FadeIn(lane3_bg, aud_box, aud_base, shift=RIGHT * 0.15), run_time=0.7)
            self.play(Create(aud_wave), run_time=0.8)
            self.play(LaggedStart(*[Create(sl) for sl in slice_lines], lag_ratio=0.08), run_time=0.65)
            self.play(GrowArrow(arr3), run_time=0.4)
            self.play(
                LaggedStart(*[FadeIn(sf, shift=RIGHT * 0.15) for sf in spec_frames], lag_ratio=0.12),
                run_time=1.2,
            )

        self._act2_objects = VGroup(
            lane1_bg, src_text, arr1, text_tokens,
            lane2_bg, grid_tiles, grid_border, arr2, flying_patches, patch_nums,
            lane3_bg, aud_box, aud_base, aud_wave, slice_lines, arr3, spec_frames,
        )

    # ------------------------------------------------------------------
    # ACT 3: Unification Moment — Encoders -> Identical Uniform Token Vectors
    # ------------------------------------------------------------------
    def _act3_unification(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        row_ys = [1.55, 0.15, -1.25]

        # Left column (x ≈ -4.7): compact modality streams
        # Row 0: Text tokens
        in_text = VGroup(
            word_pill(self.t("tok_1"), accent=THEME.chart_1, font_size=17, pad_x=0.2, pad_y=0.1),
            word_pill(self.t("tok_2"), accent=THEME.chart_1, font_size=17, pad_x=0.2, pad_y=0.1),
        ).arrange(RIGHT, buff=0.14)
        in_text.move_to(np.array([-4.7, row_ys[0], 0.0]))

        # Row 1: 3 mini sunset patch tiles
        in_img = VGroup()
        for idx in (0, 4, 7):
            sq = RoundedRectangle(
                width=0.5,
                height=0.5,
                corner_radius=0.07,
                fill_color=SUNSET_TILE_COLORS[idx],
                fill_opacity=1.0,
                stroke_color=THEME.chart_2,
                stroke_width=1.6,
            )
            if idx == 4:
                s_dot = Circle(radius=0.13, fill_color="#FFF6CC", fill_opacity=0.95, stroke_width=0).move_to(sq)
                in_img.add(VGroup(sq, s_dot))
            else:
                in_img.add(VGroup(sq))
        in_img.arrange(RIGHT, buff=0.14)
        in_img.move_to(np.array([-4.7, row_ys[1], 0.0]))

        # Row 2: 3 mini spectrogram frames
        in_aud = VGroup(
            _make_spec_frame((0.4, 0.8, 0.5, 0.3), width=0.52, height=0.56, accent=THEME.chart_3),
            _make_spec_frame((0.8, 0.6, 0.9, 0.5), width=0.52, height=0.56, accent=THEME.chart_3),
            _make_spec_frame((0.5, 0.7, 0.4, 0.8), width=0.52, height=0.56, accent=THEME.chart_3),
        ).arrange(RIGHT, buff=0.14)
        in_aud.move_to(np.array([-4.7, row_ys[2], 0.0]))

        # Center-left column (x = -1.48): 3 uniform-width lightweight Encoders
        enc_texts = [
            heading(self.t("enc_text"), font_size=18, color=THEME.fg, weight="SEMIBOLD"),
            heading(self.t("enc_img"), font_size=18, color=THEME.fg, weight="SEMIBOLD"),
            heading(self.t("enc_aud"), font_size=18, color=THEME.fg, weight="SEMIBOLD"),
        ]
        enc_width = max(2.42, max(t.width for t in enc_texts) + 0.6)
        enc_colors = [THEME.chart_1, THEME.chart_2, THEME.chart_3]
        encoders = VGroup()
        for i in range(3):
            box = ui_card(
                width=enc_width,
                height=0.86,
                corner_radius=0.18,
                stroke_color=enc_colors[i],
                stroke_width=1.9,
            )
            box.move_to(np.array([-1.48, row_ys[i], 0.0]))
            bar = RoundedRectangle(
                width=0.07,
                height=0.48,
                corner_radius=0.035,
                fill_color=enc_colors[i],
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(box.get_left(), RIGHT, buff=0.18)
            lbl = enc_texts[i].next_to(bar, RIGHT, buff=0.16)
            encoders.add(VGroup(box, bar, lbl))

        # Arrows into encoders
        arrs_in = VGroup()
        inputs_list = [in_text, in_img, in_aud]
        for i in range(3):
            a = Arrow(
                inputs_list[i].get_right() + RIGHT * 0.08,
                encoders[i].get_left() + LEFT * 0.08,
                buff=0.04,
                color=enc_colors[i],
                stroke_width=2.6,
                tip_length=0.17,
            )
            arrs_in.add(a)

        # Right side: Shared Uniform Vector Space container
        vec_card = ui_card(
            width=5.15,
            height=4.2,
            corner_radius=0.25,
            stroke_color=THEME.primary,
            stroke_width=2.1,
        )
        vec_card.move_to(np.array([3.45, row_ys[1], 0.0]))

        vec_hdr_txt = heading(self.t("vec_box_title"), font_size=18, color=THEME.primary_fg, weight="BOLD")
        vec_hdr_pill = RoundedRectangle(
            width=vec_hdr_txt.width + 0.5,
            height=0.48,
            corner_radius=0.24,
            fill_color=THEME.primary,
            fill_opacity=1.0,
            stroke_width=0,
        )
        vec_hdr_pill.move_to(np.array([vec_card.get_x(), vec_card.get_top()[1] + 0.34, 0.0]))
        vec_hdr_txt.move_to(vec_hdr_pill.get_center())
        vec_header = VGroup(vec_hdr_pill, vec_hdr_txt)

        # Arrows out of encoders into the unified vector space
        arrs_out = VGroup()
        for i in range(3):
            a = Arrow(
                encoders[i].get_right() + RIGHT * 0.08,
                np.array([vec_card.get_left()[0] - 0.06, row_ys[i], 0.0]),
                buff=0.04,
                color=THEME.primary,
                stroke_width=2.8,
                tip_length=0.18,
            )
            arrs_out.add(a)

        # Three IDENTICAL-SHAPE glowing vector capsules inside vec_card
        vec_specs = [
            (THEME.chart_1, [0.82, -0.35, 0.54, 0.91, -0.22, 0.67, -0.48, 0.39], "[ 0.82, -0.35, … ]"),
            (THEME.chart_2, [0.34, 0.78, -0.61, 0.45, 0.88, -0.19, 0.52, -0.71], "[ 0.34,  0.78, … ]"),
            (THEME.chart_3, [-0.52, 0.41, 0.86, -0.28, 0.63, 0.74, -0.45, 0.29], "[-0.52,  0.41, … ]"),
        ]
        vec_capsules = VGroup()
        for i, (dot_col, vals, num_str) in enumerate(vec_specs):
            cap = RoundedRectangle(
                width=4.65,
                height=0.86,
                corner_radius=0.16,
                fill_color=THEME.muted,
                fill_opacity=0.98,
                stroke_color=THEME.primary,
                stroke_width=1.8,
            )
            cap.move_to(np.array([vec_card.get_x(), row_ys[i], 0.0]))
            origin_dot = Dot(radius=0.08, color=dot_col).next_to(cap.get_left(), RIGHT, buff=0.2)
            vbars = _make_vector_bars(vals, width=1.22, max_h=0.44, bar_color=THEME.primary)
            vbars.next_to(origin_dot, RIGHT, buff=0.18)
            vnums = mono(num_str, font_size=14, color=THEME.fg)
            vnums.next_to(cap.get_right(), LEFT, buff=0.2)
            vec_capsules.add(VGroup(cap, origin_dot, vbars, vnums))

        # Bottom unification banner
        unify_txt = heading(self.t("unify_banner"), font_size=19, color=THEME.primary, weight="SEMIBOLD")
        unify_box = ui_card(
            width=max(9.2, unify_txt.width + 0.9),
            height=0.72,
            corner_radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        unify_box.move_to(DOWN * 2.66)
        unify_txt.move_to(unify_box.get_center())
        unify_banner = VGroup(unify_box, unify_txt)

        # Play Act 3 synchronized with VO6 and VO7
        with self.speak(self.t("vo6"), pad_after=0.25):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                LaggedStart(
                    FadeIn(in_text, shift=RIGHT * 0.2),
                    FadeIn(in_img, shift=RIGHT * 0.2),
                    FadeIn(in_aud, shift=RIGHT * 0.2),
                    lag_ratio=0.18,
                ),
                run_time=1.0,
            )
            self.play(
                LaggedStart(
                    *[FadeIn(encoders[i], shift=RIGHT * 0.15) for i in range(3)],
                    lag_ratio=0.2,
                ),
                LaggedStart(*[GrowArrow(a) for a in arrs_in], lag_ratio=0.2),
                run_time=1.3,
            )

        with self.speak(self.t("vo7"), pad_after=0.5):
            self.play(
                FadeIn(vec_card, vec_header, shift=LEFT * 0.2),
                LaggedStart(*[GrowArrow(a) for a in arrs_out], lag_ratio=0.18),
                run_time=1.1,
            )
            self.play(
                LaggedStart(
                    *[FadeIn(vc, shift=RIGHT * 0.2) for vc in vec_capsules],
                    lag_ratio=0.22,
                ),
                run_time=1.4,
            )
            self.wait(0.4)
            self.play(
                *[Indicate(vc[0], color=THEME.primary, scale_factor=1.04) for vc in vec_capsules],
                run_time=0.95,
            )
            self.play(FadeIn(unify_banner, shift=UP * 0.15), run_time=0.7)

        self._act3_objects = VGroup(
            in_text, in_img, in_aud,
            arrs_in, encoders, arrs_out,
            vec_card, vec_header, vec_capsules,
            unify_banner,
        )

    # ------------------------------------------------------------------
    # ACT 4: Shared Transformer + Cross-Modal Attention
    # ------------------------------------------------------------------
    def _act4_shared_transformer(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        mix_cap = kicker(self.t("mix_caption"), color=THEME.muted_fg)
        mix_cap.move_to(UP * 2.62)

        # 7 uniform mixed sequence tokens: [Img1][Img2][Text][Text][Text][Aud1][Aud2]
        seq_specs = [
            (self.t("m_img1"), THEME.chart_2, [0.4, 0.85, 0.55, 0.3]),
            (self.t("m_img2"), THEME.chart_2, [0.9, 0.65, 0.35, 0.7]),
            (self.t("m_t1"), THEME.chart_1, [0.75, 0.3, 0.85, 0.5]),
            (self.t("m_t2"), THEME.chart_1, [0.5, 0.9, 0.45, 0.65]),
            (self.t("m_t3"), THEME.chart_1, [0.6, 0.4, 0.75, 0.85]),
            (self.t("m_a1"), THEME.chart_3, [0.35, 0.7, 0.9, 0.45]),
            (self.t("m_a2"), THEME.chart_3, [0.8, 0.55, 0.4, 0.75]),
        ]

        mixed_tokens = VGroup()
        tok_w = 1.48
        tok_h = 0.96
        for lbl_str, accent, vals in seq_specs:
            box = RoundedRectangle(
                width=tok_w,
                height=tok_h,
                corner_radius=0.14,
                fill_color=THEME.card,
                fill_opacity=1.0,
                stroke_color=THEME.primary,
                stroke_width=1.5,
            )
            top_stripe = RoundedRectangle(
                width=tok_w - 0.24,
                height=0.075,
                corner_radius=0.035,
                fill_color=accent,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(box.get_top(), DOWN, buff=0.1)
            lbl = heading(lbl_str, font_size=17, color=THEME.fg, weight="SEMIBOLD")
            lbl.move_to(box.get_center() + UP * 0.08)
            bars = _make_vector_bars(vals, width=0.92, max_h=0.22, bar_color=accent)
            bars.next_to(box.get_bottom(), UP, buff=0.11)
            mixed_tokens.add(VGroup(box, top_stripe, lbl, bars))

        mixed_tokens.arrange(RIGHT, buff=0.18)
        mixed_tokens.move_to(UP * 1.85)

        # Shared Transformer card
        tf_card = ui_card(
            width=10.6,
            height=1.22,
            corner_radius=0.22,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        tf_card.move_to(DOWN * 0.78)
        tf_title = heading(self.t("tf_title"), font_size=26, color=THEME.fg)
        tf_sub = body(self.t("tf_sub"), font_size=17, color=THEME.primary, weight="MEDIUM")
        tf_txt = VGroup(tf_title, tf_sub).arrange(DOWN, buff=0.1)
        tf_txt.move_to(tf_card.get_center())
        tf_group = VGroup(tf_card, tf_txt)

        # Flow lines from each token down into the Transformer
        flow_lines = VGroup()
        for tok in mixed_tokens:
            p0 = tok.get_bottom() + DOWN * 0.05
            p1 = np.array([tok.get_x(), tf_card.get_top()[1] + 0.05, 0.0])
            ln = Arrow(
                p0,
                p1,
                buff=0.04,
                color=THEME.border,
                stroke_width=1.8,
                tip_length=0.14,
            )
            flow_lines.add(ln)

        # Cross-modal Attention arcs cleanly arching between tokens in y ∈ [0.15, 1.32]
        attn_pairs = [
            (2, 0, THEME.chart_2, 2.8, 0.85),  # "Was/What" <-> Img 1
            (3, 1, THEME.chart_2, 3.2, 0.95),  # "passiert/happens" <-> Img 2
            (3, 5, THEME.chart_3, 3.2, 0.95),  # "passiert/happens" <-> Aud 1
            (4, 6, THEME.chart_3, 2.6, 0.85),  # "hier?/here?" <-> Aud 2
            (1, 5, THEME.primary, 2.4, 0.75),  # Img 2 <-> Aud 1 (image-audio link!)
        ]
        attn_arcs = VGroup()
        for idx_a, idx_b, col, sw, depth in attn_pairs:
            pa = mixed_tokens[idx_a].get_bottom() + DOWN * 0.05
            pb = mixed_tokens[idx_b].get_bottom() + DOWN * 0.05
            ctrl_a = pa + DOWN * depth
            ctrl_b = pb + DOWN * depth
            arc = CubicBezier(pa, ctrl_a, ctrl_b, pb, color=col, stroke_width=sw)
            attn_arcs.add(arc)

        attn_lbl = mono(self.t("attn_badge"), font_size=14, color=THEME.primary)
        attn_pill = RoundedRectangle(
            width=attn_lbl.width + 0.36,
            height=0.38,
            corner_radius=0.19,
            fill_color=THEME.bg,
            fill_opacity=0.96,
            stroke_color=THEME.primary,
            stroke_width=1.4,
        )
        attn_pill.move_to(UP * 0.24)
        attn_lbl.move_to(attn_pill.get_center())
        attn_badge = VGroup(attn_pill, attn_lbl)

        # Output arrow + generated answer card
        out_arrow = Arrow(
            tf_card.get_bottom() + DOWN * 0.04,
            DOWN * 1.94,
            buff=0.04,
            color=THEME.primary,
            stroke_width=3.0,
            tip_length=0.18,
        )

        ans_prefix = body(self.t("ans_prefix"), font_size=19, color=THEME.muted_fg, weight="MEDIUM")
        ans_text = heading(self.t("ans_text"), font_size=21, color=THEME.primary, weight="SEMIBOLD")
        ans_row = VGroup(ans_prefix, ans_text).arrange(RIGHT, buff=0.2)
        ans_card = ui_card(
            width=max(7.2, ans_row.width + 0.9),
            height=0.84,
            corner_radius=0.2,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        ans_card.move_to(DOWN * 2.42)
        ans_row.move_to(ans_card.get_center())
        ans_group = VGroup(ans_card, ans_row)

        with self.speak(self.t("vo8"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(mix_cap, shift=DOWN * 0.1), run_time=0.4)
            self.play(
                LaggedStart(
                    *[FadeIn(tok, shift=DOWN * 0.18) for tok in mixed_tokens],
                    lag_ratio=0.1,
                ),
                run_time=1.4,
            )
            self.play(
                FadeIn(tf_group, shift=UP * 0.18),
                LaggedStart(*[GrowArrow(fl) for fl in flow_lines], lag_ratio=0.06),
                run_time=1.2,
            )

        with self.speak(self.t("vo9"), pad_after=0.45):
            self.play(
                flow_lines.animate.set_opacity(0.25),
                LaggedStart(*[Create(arc) for arc in attn_arcs], lag_ratio=0.18),
                run_time=1.7,
            )
            self.play(FadeIn(attn_badge, scale=0.9), run_time=0.5)
            self.play(
                Indicate(mixed_tokens[1][0], color=THEME.chart_2, scale_factor=1.06),
                Indicate(mixed_tokens[3][0], color=THEME.chart_1, scale_factor=1.06),
                Indicate(mixed_tokens[5][0], color=THEME.chart_3, scale_factor=1.06),
                run_time=0.95,
            )
            self.play(GrowArrow(out_arrow), FadeIn(ans_group, shift=UP * 0.15), run_time=0.9)

        self._act4_objects = VGroup(
            mix_cap, mixed_tokens, flow_lines, attn_arcs, attn_badge,
            tf_group, out_arrow, ans_group,
        )

    # ------------------------------------------------------------------
    # ACT 5: Video Generalization + Interactive Lab CTA
    # ------------------------------------------------------------------
    def _act5_generalization_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def recap_card(title_str: str, desc_str: str, accent: str, icon: VMobject) -> VGroup:
            card = ui_card(width=3.65, height=2.25, corner_radius=0.22, stroke_color=accent, stroke_width=1.7)
            icon.move_to(card.get_top() + DOWN * 0.72)
            t_lbl = heading(title_str, font_size=22, color=THEME.fg, weight="SEMIBOLD")
            d_lbl = body(desc_str, font_size=16, color=accent, weight="MEDIUM")
            txt = VGroup(t_lbl, d_lbl).arrange(DOWN, buff=0.1)
            txt.next_to(card.get_bottom(), UP, buff=0.3)
            return VGroup(card, icon, txt)

        # Icon 1: 3x3 mini grid
        ic_img = _make_sunset_grid(tile_size=0.24, buff=0.02)
        # Icon 2: 3 spectrogram mini bars
        ic_aud = VGroup(
            _make_spec_frame((0.4, 0.85, 0.55, 0.3), width=0.46, height=0.68, accent=THEME.chart_3),
            _make_spec_frame((0.85, 0.6, 0.92, 0.5), width=0.46, height=0.68, accent=THEME.chart_3),
            _make_spec_frame((0.5, 0.75, 0.45, 0.8), width=0.46, height=0.68, accent=THEME.chart_3),
        ).arrange(RIGHT, buff=0.08)
        # Icon 3: 3 stacked/staggered video frames
        ic_vid = VGroup()
        for k in range(3):
            fr = _make_sunset_mini(width=0.92, height=0.64)
            fr[-1].set_stroke(THEME.chart_4, width=1.6)
            fr.shift(RIGHT * (k - 1) * 0.24 + DOWN * (k - 1) * 0.08)
            ic_vid.add(fr)

        rc1 = recap_card(self.t("rec_img_t"), self.t("rec_img_d"), THEME.chart_2, ic_img)
        rc2 = recap_card(self.t("rec_aud_t"), self.t("rec_aud_d"), THEME.chart_3, ic_aud)
        rc3 = recap_card(self.t("rec_vid_t"), self.t("rec_vid_d"), THEME.chart_4, ic_vid)
        recap_cards = VGroup(rc1, rc2, rc3).arrange(RIGHT, buff=0.34)
        recap_cards.move_to(UP * 0.72)

        # Converging arrows down to the universal mechanism bar
        rec_txt = heading(self.t("rec_bottom"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        rec_bar = ui_card(
            width=max(10.0, rec_txt.width + 0.9),
            height=0.88,
            corner_radius=0.2,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        rec_bar.move_to(DOWN * 1.65)
        rec_txt.move_to(rec_bar.get_center())
        rec_bottom = VGroup(rec_bar, rec_txt)

        rec_arrows = VGroup(
            Arrow(rc1.get_bottom() + DOWN * 0.05, rec_bar.get_top() + LEFT * 2.6 + UP * 0.05, buff=0.05, color=THEME.chart_2, stroke_width=2.4, tip_length=0.16),
            Arrow(rc2.get_bottom() + DOWN * 0.05, rec_bar.get_top() + UP * 0.05, buff=0.05, color=THEME.chart_3, stroke_width=2.4, tip_length=0.16),
            Arrow(rc3.get_bottom() + DOWN * 0.05, rec_bar.get_top() + RIGHT * 2.6 + UP * 0.05, buff=0.05, color=THEME.chart_4, stroke_width=2.4, tip_length=0.16),
        )

        with self.speak(self.t("vo10"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                LaggedStart(
                    FadeIn(rc1, shift=UP * 0.2),
                    FadeIn(rc2, shift=UP * 0.2),
                    FadeIn(rc3, shift=UP * 0.2),
                    lag_ratio=0.22,
                ),
                run_time=1.35,
            )
            self.play(
                LaggedStart(*[GrowArrow(a) for a in rec_arrows], lag_ratio=0.16),
                FadeIn(rec_bottom, shift=UP * 0.18),
                run_time=1.1,
            )

        # CTA banner connecting directly back to the interactive lab above on behind-ai.ch/multimodal
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.6, cta_txt.width + 1.2),
            height=1.45,
            corner_radius=0.24,
            stroke_color=THEME.primary,
            stroke_width=2.1,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo11"), pad_after=0.75):
            self.play(
                FadeOut(recap_cards, rec_arrows, rec_bottom, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )

        self.wait(0.6)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
