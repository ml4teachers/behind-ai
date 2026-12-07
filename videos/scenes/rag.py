"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/rag.

Explains Retrieval-Augmented Generation (RAG) in 5 crisp acts:
  1. Closed-book vs. open-book exam (frozen weights vs. live sources)
  2. Retrieval: query embedding vector + cosine similarity over Document Store
  3. Augmentation: Top-3 retrieved chunks slide directly into Prompt Context
  4. Grounded Generation with [1][2] source badges + honest retrieval-gap warning
  5. R-A-G 3-step summary + CTA back to the interactive Lindenhof School RAG lab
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
    CurvedArrow,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    Indicate,
    LaggedStart,
    Line,
    NumberPlane,
    Polygon,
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
    mono,
    top_bar,
    ui_card,
    word_pill,
)
from lib.voiceover import BehindAIScene

SCENE_CLASS = "RagExplainer"
POSTER_AT = {"de": 38.0, "en": 35.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "RAG",
        "subtitle": "Erst nachschlagen, dann antworten",
        # Act 1
        "ch1": "01  ·  Prüfung ohne vs. mit Buch",
        "q_short": "Wann hat die Bibliothek offen?",
        "closed_title": "Ohne RAG · Prüfung ohne Buch",
        "closed_weights": "Eingefrorene Gewichte",
        "closed_cutoff": "Stichtag · kein privates Wissen",
        "closed_ans": "«Meist von 9 bis 17 Uhr …?»",
        "closed_tag": "geraten / veraltet",
        "open_title": "Mit RAG · Offenes Buch",
        "open_r": "Suchen",
        "open_a": "Anreichern",
        "open_g": "Antworten",
        "open_ans": "«Mo–Fr, 8:00 bis 16:00 Uhr»",
        "open_tag": "aus echten Quellen",
        "vo1": (
            "Ein Sprachmodell antwortet wie in einer Prüfung ohne Buch: "
            "Es kennt nur, was beim Training in seinen Gewichten eingefroren wurde – "
            "kein internes Wiki und keine Unterlagen unserer Schule."
        ),
        "vo2": (
            "RAG macht daraus eine Prüfung mit offenem Buch. "
            "Statt das Modell neu zu trainieren, legen wir ihm zur Frage zuerst die passenden Seiten auf den Tisch."
        ),
        # Act 2
        "ch2": "02  ·  Retrieval: Semantisch suchen",
        "emb_lbl": "Embedding",
        "vec_title": "Bedeutungsraum (Cosinus-Ähnlichkeit)",
        "store_title": "Wissensbasis · Lindenhof-Schule",
        "top3_chip": "Top-3 Treffer",
        "doc1_t": "Bibliothek",
        "doc1_s": "Mo–Fr 8–16 Uhr · über 9000 Bücher",
        "doc2_t": "Sekretariat",
        "doc2_s": "Mo–Fr 7:30–12 Uhr · Leseausweis",
        "doc3_t": "Über die Schule",
        "doc3_s": "Lindenhof-Schule · gegr. 1987",
        "doc4_t": "Mensa",
        "doc4_s": "Mittagessen 11:45–13:15 Uhr",
        "doc5_t": "Musikzimmer",
        "doc5_s": "Raum 14 · Klavier & 12 Gitarren",
        "doc6_t": "Sporttag",
        "doc6_s": "September · Leichtathletik & Fussball",
        "q_vec_lbl": "Frage-Vektor",
        "vo3": (
            "Der erste Schritt heisst Retrieval – das gezielte Suchen. "
            "Wie bei Embeddings übersetzt ein Modell die Frage in einen Zahlenvektor "
            "und schickt ihn in unsere Wissensbasis."
        ),
        "vo4": (
            "Über die Cosinus-Ähnlichkeit vergleicht die Suche den Winkel zu jedem Textabschnitt. "
            "Die drei ähnlichsten Stellen leuchten auf: Bibliothek, Sekretariat und Über die Schule."
        ),
        # Act 3
        "ch3": "03  ·  Augmentation: Prompt anreichern",
        "retrieved_hdr": "Top-3 Treffer",
        "prompt_hdr": "PROMPT-KONTEXT  →  SPRACHMODELL",
        "sys_tag": "SYSTEM",
        "sys_txt": "Antworte nur anhand der folgenden Quellen.",
        "ctx_tag": "KONTEXT (ANGEREICHERT)",
        "q_tag": "FRAGE",
        "vo5": (
            "Jetzt kommt das A in RAG: Augmentation – das Anreichern. "
            "Die drei gefundenen Textstellen wandern als Kontext direkt vor unsere Frage in den Prompt."
        ),
        "vo6": (
            "Dazu kommt eine klare Anweisung: Antworte nur anhand dieser Unterlagen. "
            "Das Sprachmodell bekommt also genau die Fakten vorgelegt, die es braucht."
        ),
        # Act 4
        "ch4": "04  ·  Generation & Grenzen",
        "ctx_mini_hdr": "Prompt-Kontext",
        "llm_lbl": "LLM",
        "ans_hdr": "Geerdete Antwort",
        "ans_l1a": "Die Schulbibliothek ist Mo–Fr",
        "ans_l1b": "von 8 bis 16 Uhr offen.",
        "ans_l2a": "Den Leseausweis erhält man",
        "ans_l2b": "morgens im Sekretariat.",
        "ans_foot": "✓ Jeder Fakt direkt belegt",
        "vo7": (
            "Im dritten Schritt – Generation – liest das Sprachmodell den Kontext und schreibt die Antwort. "
            "Jeder Fakt lässt sich direkt auf seine Quelle zurückführen: eins und zwei."
        ),
        "gap_hdr": "Wissensbasis (Dokument fehlt)",
        "removed_tag": "entfernt",
        "wrong_match_tag": "ähnlich, aber falsch",
        "bad_badge": "✗ Falsche Grundlage",
        "bad_quote": "«Geöffnet von 11:45 bis 13:15 Uhr.»",
        "bad_sub": "Falsches Dokument → Antwort kippt",
        "honest_badge": "✓ Ehrliches RAG",
        "honest_quote": "«Die Unterlagen enthalten dazu nichts.»",
        "honest_sub": "Lieber ehrlich passen statt raten",
        "vo8": (
            "Doch RAG ist nur so gut wie seine Suche. "
            "Fehlt das richtige Dokument oder landet ein falsches zuoberst, kippt auch die Antwort."
        ),
        "vo9": (
            "Ein gutes System rät dann nicht einfach drauf los, sondern sagt ehrlich: "
            "In den Unterlagen steht dazu nichts."
        ),
        # Act 5
        "ch5": "05  ·  Selbst ausprobieren",
        "sum1_t": "R · Suchen",
        "sum1_d": "Frage als Vektor mit\nQuellen vergleichen",
        "sum2_t": "A · Anreichern",
        "sum2_d": "Top-Treffer als Kontext\nvor die Frage legen",
        "sum3_t": "G · Antworten",
        "sum3_d": "Antwort direkt auf\nQuellen stützen",
        "cta_title": "Probier es oben im RAG-Labor selbst aus",
        "cta_sub": "Stell der Lindenhof-Schule eine Frage – und blende ein Dokument aus.",
        "vo10": (
            "Drei Schritte: suchen, anreichern, antworten. "
            "Probier es oben direkt mit der Lindenhof-Schule aus – "
            "und nimm einmal die Bibliothek aus der Wissensbasis, um zu sehen, wie die Antwort kippt."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "RAG",
        "subtitle": "Look it up, then answer",
        # Act 1
        "ch1": "01  ·  Closed-Book vs. Open-Book",
        "q_short": "When is the library open?",
        "closed_title": "Without RAG · Closed-Book Exam",
        "closed_weights": "Frozen Training Weights",
        "closed_cutoff": "Cut-off date · no private docs",
        "closed_ans": "“Usually open 9 am to 5 pm …?”",
        "closed_tag": "guessed / outdated",
        "open_title": "With RAG · Open-Book Exam",
        "open_r": "Retrieve",
        "open_a": "Augment",
        "open_g": "Generate",
        "open_ans": "“Mon–Fri, 8 am to 4 pm”",
        "open_tag": "grounded in sources",
        "vo1": (
            "A language model answers like a student in a closed-book exam: "
            "it only knows what was frozen into its weights during training — "
            "no private wiki and no records from our school."
        ),
        "vo2": (
            "RAG turns that into an open-book exam. "
            "Instead of retraining the model, we hand it the right pages alongside the question first."
        ),
        # Act 2
        "ch2": "02  ·  Retrieval: Semantic Search",
        "emb_lbl": "Embedding",
        "vec_title": "Embedding Space (Cosine Similarity)",
        "store_title": "Document Store · Lindenhof",
        "top3_chip": "Top-3 Matches",
        "doc1_t": "Library",
        "doc1_s": "Mon–Fri 8 am–4 pm · 9,000 books",
        "doc2_t": "School office",
        "doc2_s": "Mon–Fri 7:30–12 · reader's card",
        "doc3_t": "About the school",
        "doc3_s": "Lindenhof School · est. 1987",
        "doc4_t": "Cafeteria",
        "doc4_s": "Warm lunch 11:45 am–1:15 pm",
        "doc5_t": "Music room",
        "doc5_s": "Room 14 · piano & 12 guitars",
        "doc6_t": "Sports day",
        "doc6_s": "September · athletics & football",
        "q_vec_lbl": "Query vector",
        "vo3": (
            "The first step is retrieval — targeted search. "
            "Just like with embeddings, a model turns the question into a number vector "
            "and sends it into our document store."
        ),
        "vo4": (
            "Using cosine similarity, search compares the angle to every text chunk. "
            "The three closest passages light up: Library, School office, and About the school."
        ),
        # Act 3
        "ch3": "03  ·  Augmentation: Build the Prompt",
        "retrieved_hdr": "Top-3 Retrieved",
        "prompt_hdr": "PROMPT CONTEXT  →  LANGUAGE MODEL",
        "sys_tag": "SYSTEM",
        "sys_txt": "Answer only using the sources below.",
        "ctx_tag": "CONTEXT (AUGMENTED)",
        "q_tag": "QUESTION",
        "vo5": (
            "Next comes the A in RAG: augmentation. "
            "Those three retrieved passages slide straight into the prompt as context, "
            "right above our question."
        ),
        "vo6": (
            "We add one clear instruction: answer only from these documents. "
            "The language model now has the exact facts it needs right in front of it."
        ),
        # Act 4
        "ch4": "04  ·  Generation & Limits",
        "ctx_mini_hdr": "Prompt Context",
        "llm_lbl": "LLM",
        "ans_hdr": "Grounded Answer",
        "ans_l1a": "The school library is open",
        "ans_l1b": "Mon–Fri from 8 am to 4 pm.",
        "ans_l2a": "You can get a reader's card",
        "ans_l2b": "at the school office.",
        "ans_foot": "✓ Every claim backed by a source",
        "vo7": (
            "In the third step — generation — the model reads the context and writes the answer. "
            "Every fact traces straight back to its source: one and two."
        ),
        "gap_hdr": "Document Store (Missing Chunk)",
        "removed_tag": "removed",
        "wrong_match_tag": "similar, but wrong",
        "bad_badge": "✗ Wrong Context",
        "bad_quote": "“Open from 11:45 am to 1:15 pm.”",
        "bad_sub": "Wrong chunk retrieved → wrong answer",
        "honest_badge": "✓ Honest RAG",
        "honest_quote": "“The documents don't cover that.”",
        "honest_sub": "Admit the gap instead of guessing",
        "vo8": (
            "Yet RAG is only as good as its search. "
            "If the right document is missing, or the wrong one ranks first, "
            "the answer goes off track too."
        ),
        "vo9": (
            "Instead of guessing, a well-built system says honestly: "
            "the documents do not contain that answer."
        ),
        # Act 5
        "ch5": "05  ·  Try It Yourself",
        "sum1_t": "R · Retrieve",
        "sum1_d": "Compare query vector\nagainst source chunks",
        "sum2_t": "A · Augment",
        "sum2_d": "Place top chunks as\ncontext above question",
        "sum3_t": "G · Generate",
        "sum3_d": "Ground every answer\nin those exact sources",
        "cta_title": "Try it yourself in the RAG lab above",
        "cta_sub": "Ask Lindenhof School a question — and toggle a document off.",
        "vo10": (
            "Three steps: retrieve, augment, generate. "
            "Try it yourself above with Lindenhof School — "
            "and toggle the library document off to watch the answer change."
        ),
    },
}


# ---------------------------------------------------------------------------
# Small crisp vector icons & reusable badges
# ---------------------------------------------------------------------------

def _tag_pill(
    label: str,
    color: str,
    *,
    font_size: float = 14,
    filled: bool = False,
    pad_x: float = 0.16,
    pad_y: float = 0.08,
    use_mono: bool = False,
) -> VGroup:
    txt = (
        mono(label, font_size=font_size, color=THEME.primary_fg if filled else color, weight="BOLD")
        if use_mono
        else heading(label, font_size=font_size, color=THEME.primary_fg if filled else color, weight="SEMIBOLD")
    )
    box = RoundedRectangle(
        width=txt.width + 2 * pad_x,
        height=txt.height + 2 * pad_y,
        corner_radius=0.11,
        fill_color=color if filled else THEME.muted,
        fill_opacity=1.0 if filled else 0.72,
        stroke_color=color,
        stroke_width=1.4,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def _closed_book_icon(color: str) -> VGroup:
    cover = RoundedRectangle(
        width=0.34,
        height=0.42,
        corner_radius=0.05,
        fill_color=color,
        fill_opacity=0.2,
        stroke_color=color,
        stroke_width=1.8,
    )
    spine = Line(
        cover.get_left() + RIGHT * 0.08 + UP * 0.19,
        cover.get_left() + RIGHT * 0.08 + DOWN * 0.19,
        color=color,
        stroke_width=1.6,
    )
    lock_dot = Dot(cover.get_center() + RIGHT * 0.04, radius=0.045, color=color)
    return VGroup(cover, spine, lock_dot)


def _open_book_icon(color: str) -> VGroup:
    left_pg = Polygon(
        [-0.24, -0.16, 0],
        [-0.02, -0.11, 0],
        [-0.02, 0.2, 0],
        [-0.24, 0.14, 0],
        fill_color=color,
        fill_opacity=0.18,
        stroke_color=color,
        stroke_width=1.7,
    )
    right_pg = Polygon(
        [0.02, -0.11, 0],
        [0.24, -0.16, 0],
        [0.24, 0.14, 0],
        [0.02, 0.2, 0],
        fill_color=color,
        fill_opacity=0.18,
        stroke_color=color,
        stroke_width=1.7,
    )
    return VGroup(left_pg, right_pg)


def _neural_chip_icon(accent: str) -> VGroup:
    """Minimal 3-layer connected neural graph representing an LLM."""
    layers = [(-0.42, [-0.28, 0.0, 0.28]), (0.0, [-0.36, -0.12, 0.12, 0.36]), (0.42, [-0.24, 0.24])]
    node_groups: list[list[Dot]] = []
    edges = VGroup()
    dots = VGroup()
    for lx, ys in layers:
        col_nodes = []
        for ly in ys:
            d = Dot([lx, ly, 0], radius=0.055, color=accent)
            col_nodes.append(d)
            dots.add(d)
        node_groups.append(col_nodes)
    for a_layer, b_layer in zip(node_groups, node_groups[1:]):
        for a in a_layer:
            for b in b_layer:
                edges.add(
                    Line(
                        a.get_center(),
                        b.get_center(),
                        color=THEME.border,
                        stroke_width=1.1,
                        stroke_opacity=0.8,
                    )
                )
    return VGroup(edges, dots)


class RagExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /rag (~1:30–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_exam_metaphor()
        self._act2_retrieval_vector_search()
        self._act3_augmentation_prompt_context()
        self._act4_generation_and_limits()
        self._act5_summary_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Closed-Book vs. Open-Book Exam
    # ------------------------------------------------------------------
    def _act1_title_and_exam_metaphor(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=64, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=28, color=THEME.muted_fg)
        accent_bar = RoundedRectangle(
            width=1.4,
            height=0.07,
            corner_radius=0.035,
            fill_color=THEME.primary,
            fill_opacity=1.0,
            stroke_width=0,
        )
        hero = VGroup(eyebrow, title, accent_bar, subtitle).arrange(DOWN, buff=0.26)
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

        # Shared question pill at top center
        q_pill = word_pill(
            self.t("q_short"),
            accent=THEME.primary,
            font_size=22,
            pad_x=0.34,
            pad_y=0.14,
        )
        q_pill.move_to(UP * 2.52)

        # ---- Left card: Without RAG (Closed-Book) ----
        left_card = ui_card(width=5.65, height=4.75, stroke_color=THEME.border, stroke_width=1.6)
        left_card.move_to(LEFT * 3.1 + DOWN * 0.42)

        l_icon = _closed_book_icon(THEME.chart_8)
        l_hdr = heading(self.t("closed_title"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        l_hdr_row = VGroup(l_icon, l_hdr).arrange(RIGHT, buff=0.18)
        l_hdr_row.next_to(left_card.get_top(), DOWN, buff=0.28).align_to(left_card.get_left(), LEFT).shift(RIGHT * 0.3)

        l_div = Line(
            left_card.get_left() + RIGHT * 0.3,
            left_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_hdr_row.get_bottom()[1] - 0.2)
        l_div.set_x(left_card.get_x())

        # Frozen weights matrix box
        w_box = ui_card(
            width=4.9,
            height=1.6,
            corner_radius=0.16,
            fill_color=THEME.muted,
            stroke_color=THEME.border,
            stroke_width=1.2,
            fill_opacity=0.65,
        )
        w_box.move_to(left_card.get_center() + UP * 0.42)

        w_lbl = heading(self.t("closed_weights"), font_size=17, color=THEME.fg, weight="SEMIBOLD")
        w_lbl.next_to(w_box.get_top(), DOWN, buff=0.16)

        dots_grid = VGroup()
        rng = np.random.default_rng(7)
        for r in range(3):
            for c in range(9):
                val = rng.uniform(0.25, 0.9)
                d = Dot(radius=0.055, color=THEME.muted_fg)
                d.set_opacity(val)
                d.move_to([c * 0.36, -r * 0.26, 0])
                dots_grid.add(d)
        dots_grid.move_to(w_box.get_center() + DOWN * 0.04)

        w_sub = mono(self.t("closed_cutoff"), font_size=13.5, color=THEME.muted_fg)
        w_sub.next_to(w_box.get_bottom(), UP, buff=0.14)
        frozen_group = VGroup(w_box, w_lbl, dots_grid, w_sub)

        l_arrow = Arrow(
            w_box.get_bottom(),
            w_box.get_bottom() + DOWN * 0.56,
            buff=0.08,
            color=THEME.chart_8,
            stroke_width=2.6,
            tip_length=0.16,
        )

        l_ans_box = ui_card(
            width=4.9,
            height=1.18,
            corner_radius=0.16,
            stroke_color=THEME.chart_8,
            stroke_width=1.8,
        )
        l_ans_box.next_to(l_arrow, DOWN, buff=0.08)
        l_ans_txt = body(self.t("closed_ans"), font_size=18, color=THEME.fg, weight="MEDIUM")
        l_ans_tag = _tag_pill(self.t("closed_tag"), THEME.chart_8, font_size=13)
        l_ans_inner = VGroup(l_ans_txt, l_ans_tag).arrange(DOWN, buff=0.14)
        l_ans_inner.move_to(l_ans_box.get_center())
        l_ans_grp = VGroup(l_ans_box, l_ans_inner)

        # ---- Right card: With RAG (Open-Book) ----
        right_card = ui_card(width=5.65, height=4.75, stroke_color=THEME.primary, stroke_width=1.8)
        right_card.move_to(RIGHT * 3.1 + DOWN * 0.42)

        r_icon = _open_book_icon(THEME.chart_2)
        r_hdr = heading(self.t("open_title"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        r_hdr_row = VGroup(r_icon, r_hdr).arrange(RIGHT, buff=0.18)
        r_hdr_row.next_to(right_card.get_top(), DOWN, buff=0.28).align_to(right_card.get_left(), LEFT).shift(RIGHT * 0.3)

        r_div = Line(
            right_card.get_left() + RIGHT * 0.3,
            right_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_hdr_row.get_bottom()[1] - 0.2)
        r_div.set_x(right_card.get_x())

        def rag_step_chip(letter: str, sub: str, col: str) -> VGroup:
            box = ui_card(
                width=1.38,
                height=1.22,
                corner_radius=0.15,
                fill_color=THEME.muted,
                stroke_color=col,
                stroke_width=1.8,
                fill_opacity=0.65,
            )
            ltr = heading(letter, font_size=30, color=col, weight="BOLD")
            lbl = body(sub, font_size=14, color=THEME.fg, weight="MEDIUM")
            inner = VGroup(ltr, lbl).arrange(DOWN, buff=0.12).move_to(box.get_center())
            return VGroup(box, inner)

        step_r = rag_step_chip("R", self.t("open_r"), THEME.chart_1)
        step_a = rag_step_chip("A", self.t("open_a"), THEME.primary)
        step_g = rag_step_chip("G", self.t("open_g"), THEME.chart_2)
        a1 = Arrow(ORIGIN, RIGHT * 0.32, buff=0, color=THEME.muted_fg, stroke_width=2.2, tip_length=0.12)
        a2 = Arrow(ORIGIN, RIGHT * 0.32, buff=0, color=THEME.muted_fg, stroke_width=2.2, tip_length=0.12)
        rag_strip = VGroup(step_r, a1, step_a, a2, step_g).arrange(RIGHT, buff=0.1)
        rag_strip.move_to(right_card.get_center() + UP * 0.42)

        r_arrow = Arrow(
            rag_strip.get_bottom() + DOWN * 0.18,
            rag_strip.get_bottom() + DOWN * 0.74,
            buff=0.06,
            color=THEME.chart_2,
            stroke_width=2.6,
            tip_length=0.16,
        )

        r_ans_box = ui_card(
            width=4.9,
            height=1.18,
            corner_radius=0.16,
            stroke_color=THEME.chart_2,
            stroke_width=1.9,
        )
        r_ans_box.next_to(r_arrow, DOWN, buff=0.08)
        r_ans_txt = heading(self.t("open_ans"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        r_ans_tag = _tag_pill(self.t("open_tag"), THEME.chart_2, font_size=13)
        r_ans_inner = VGroup(r_ans_txt, r_ans_tag).arrange(DOWN, buff=0.14)
        r_ans_inner.move_to(r_ans_box.get_center())
        r_ans_grp = VGroup(r_ans_box, r_ans_inner)

        with self.speak(self.t("vo1"), pad_after=0.35) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.25),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(FadeIn(q_pill, shift=DOWN * 0.15), run_time=0.6)
            self.play(
                FadeIn(left_card, l_hdr_row, l_div, shift=UP * 0.18),
                run_time=0.75,
            )
            self.play(FadeIn(frozen_group, scale=0.96), run_time=0.8)
            self.wait(max(0.2, vo.remaining - 1.5))
            self.play(GrowArrow(l_arrow), FadeIn(l_ans_grp, shift=UP * 0.15), run_time=0.85)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                FadeIn(right_card, r_hdr_row, r_div, shift=UP * 0.18),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(step_r, shift=UP * 0.15),
                    GrowArrow(a1),
                    FadeIn(step_a, shift=UP * 0.15),
                    GrowArrow(a2),
                    FadeIn(step_g, shift=UP * 0.15),
                    lag_ratio=0.18,
                ),
                run_time=1.35,
            )
            self.play(GrowArrow(r_arrow), FadeIn(r_ans_grp, shift=UP * 0.15), run_time=0.85)

        self._act1_objects = VGroup(
            q_pill,
            left_card, l_hdr_row, l_div, frozen_group, l_arrow, l_ans_grp,
            right_card, r_hdr_row, r_div, rag_strip, r_arrow, r_ans_grp,
        )

    # ------------------------------------------------------------------
    # ACT 2: Indexing & Retrieval — Query Vector + Cosine Similarity Store
    # ------------------------------------------------------------------
    def _act2_retrieval_vector_search(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Left side: Query Pill -> Embedding arrow -> 2D Vector Space
        q_chip = word_pill(
            self.t("q_short"),
            accent=THEME.primary,
            font_size=18,
            pad_x=0.26,
            pad_y=0.12,
        )
        q_chip.move_to(LEFT * 3.25 + UP * 2.52)

        emb_arrow = Arrow(
            q_chip.get_bottom(),
            q_chip.get_bottom() + DOWN * 0.54,
            buff=0.06,
            color=THEME.primary,
            stroke_width=2.6,
            tip_length=0.15,
        )
        emb_lbl = mono(self.t("emb_lbl"), font_size=14, color=THEME.primary)
        emb_lbl.next_to(emb_arrow, RIGHT, buff=0.14)

        vec_card = ui_card(width=5.75, height=4.42, stroke_color=THEME.border)
        vec_card.move_to(LEFT * 3.25 + DOWN * 0.56)

        vec_hdr = body(self.t("vec_title"), font_size=15, color=THEME.muted_fg, weight="MEDIUM")
        vec_hdr.next_to(vec_card.get_top(), DOWN, buff=0.18)

        plane = NumberPlane(
            x_range=[-0.6, 4.4, 1],
            y_range=[-1.2, 3.4, 1],
            x_length=5.15,
            y_length=3.65,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.3,
                "stroke_opacity": 0.6,
            },
        )
        plane.move_to(vec_card.get_center() + DOWN * 0.16)
        o_pt = plane.c2p(0, 0)
        o_dot = Dot(o_pt, radius=0.06, color=THEME.fg)

        # Query vector (Sky primary) — topmost vector so its label sits cleanly in open space
        q_ang = math.radians(66)
        q_tip = plane.c2p(2.95 * math.cos(q_ang), 2.95 * math.sin(q_ang))
        q_vec = Arrow(o_pt, q_tip, buff=0, color=THEME.primary, stroke_width=4.2, tip_length=0.2)
        q_vec_lbl = heading(self.t("q_vec_lbl"), font_size=15, color=THEME.primary, weight="BOLD")
        q_nums = mono("[0.74, 0.62, …]", font_size=13, color=THEME.primary)
        q_tag_grp = VGroup(q_vec_lbl, q_nums).arrange(DOWN, buff=0.06, aligned_edge=LEFT)
        q_tag_grp.next_to(q_tip, RIGHT, buff=0.18).shift(UP * 0.08)

        # Document vectors in the 2D plane (angle, radius, is_top3, label_dir)
        doc_specs = [
            (1, self.t("doc1_t"), self.t("doc1_s"), 0.89, 46, 2.85, True, RIGHT),
            (2, self.t("doc2_t"), self.t("doc2_s"), 0.76, 34, 2.95, True, RIGHT),
            (3, self.t("doc3_t"), self.t("doc3_s"), 0.64, 22, 3.05, True, RIGHT),
            (4, self.t("doc4_t"), self.t("doc4_s"), 0.42, 4, 2.85, False, RIGHT),
            (5, self.t("doc5_t"), self.t("doc5_s"), 0.31, -7, 2.95, False, RIGHT),
            (6, self.t("doc6_t"), self.t("doc6_s"), 0.24, -18, 2.75, False, RIGHT),
        ]

        plane_doc_arrows = VGroup()
        plane_doc_dots = VGroup()
        plane_doc_tags = VGroup()
        top_doc_items: list[VGroup] = []
        low_doc_items: list[VGroup] = []
        d1_arrow: Arrow | None = None

        for rank, title_s, _snip, _sim, deg, rad, is_top, ldir in doc_specs:
            a_rad = math.radians(deg)
            tip = plane.c2p(rad * math.cos(a_rad), rad * math.sin(a_rad))
            arr = Arrow(
                o_pt, tip, buff=0,
                color=THEME.muted_fg,
                stroke_width=2.2,
                tip_length=0.14,
                stroke_opacity=0.55,
            )
            dot = Dot(tip, radius=0.075, color=THEME.muted_fg)
            tag = mono(f"#{rank}", font_size=14, color=THEME.muted_fg, weight="BOLD")
            tag.next_to(dot, ldir, buff=0.1)
            plane_doc_arrows.add(arr)
            plane_doc_dots.add(dot)
            plane_doc_tags.add(tag)
            item = VGroup(arr, dot, tag)
            if is_top:
                top_doc_items.append(item)
            else:
                low_doc_items.append(item)
            if rank == 1:
                d1_arrow = arr

        assert d1_arrow is not None
        cos_arc = Angle(d1_arrow, q_vec, radius=1.18, color=THEME.chart_2, stroke_width=3.2)
        cos_lbl = mono("θ", font_size=16, color=THEME.chart_2, weight="BOLD")
        mid_ang = math.radians(56.0)
        cos_lbl.move_to(o_pt + np.array([1.48 * math.cos(mid_ang), 1.48 * math.sin(mid_ang), 0]))

        # Right side: Document Store (6 chunk cards with live similarity bars)
        store_hdr = heading(self.t("store_title"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        top3_chip = _tag_pill(self.t("top3_chip"), THEME.chart_2, font_size=13.5, filled=True)
        store_hdr.move_to(RIGHT * 2.15 + UP * 2.52)
        store_hdr.align_to(RIGHT * 0.05, LEFT)
        top3_chip.align_to(RIGHT * 6.12, RIGHT).set_y(store_hdr.get_y())

        store_cards = VGroup()
        bar_fills: list[tuple[RoundedRectangle, float, bool]] = []
        score_labels: list[tuple[VGroup, bool]] = []
        card_boxes: list[tuple[RoundedRectangle, bool]] = []
        rank_badges: list[tuple[VGroup, bool]] = []
        chunk_rows: list[VGroup] = []

        for idx, (rank, title_s, snip_s, sim, _deg, _rad, is_top, _dir) in enumerate(doc_specs):
            c_box = ui_card(width=6.05, height=0.73, corner_radius=0.14, stroke_color=THEME.border, stroke_width=1.4)
            y_pos = 1.72 - idx * 0.85
            c_box.move_to(RIGHT * 3.08 + UP * y_pos)

            r_badge = _tag_pill(f"#{rank}", THEME.muted_fg, font_size=13, pad_x=0.11, pad_y=0.06, use_mono=True)
            r_badge.next_to(c_box.get_left(), RIGHT, buff=0.16)

            t_txt = heading(title_s, font_size=15.5, color=THEME.fg, weight="SEMIBOLD")
            s_txt = body(snip_s, font_size=12.5, color=THEME.muted_fg)
            txt_col = VGroup(t_txt, s_txt).arrange(DOWN, buff=0.05, aligned_edge=LEFT)
            txt_col.next_to(r_badge, RIGHT, buff=0.16).set_y(c_box.get_y())

            # Similarity bar + score (hidden/zero initially, animated in vo4)
            bar_max_w = 1.32
            track = RoundedRectangle(
                width=bar_max_w,
                height=0.13,
                corner_radius=0.065,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            sc_txt = mono(f"{sim:.2f}", font_size=14.5, color=THEME.chart_2 if is_top else THEME.muted_fg, weight="BOLD")
            sc_txt.next_to(c_box.get_right(), LEFT, buff=0.18).set_y(c_box.get_y())
            track.next_to(sc_txt, LEFT, buff=0.14).set_y(c_box.get_y())

            fill_w = max(0.14, bar_max_w * sim)
            fill = RoundedRectangle(
                width=fill_w,
                height=0.13,
                corner_radius=0.065,
                fill_color=THEME.chart_2 if is_top else THEME.muted_fg,
                fill_opacity=1.0 if is_top else 0.55,
                stroke_width=0,
            )
            fill.align_to(track, LEFT).set_y(track.get_y())

            row = VGroup(c_box, r_badge, txt_col, track, fill, sc_txt)
            store_cards.add(row)
            chunk_rows.append(row)
            bar_fills.append((fill, sim, is_top))
            score_labels.append((VGroup(track, fill, sc_txt), is_top))
            card_boxes.append((c_box, is_top))
            rank_badges.append((r_badge, is_top))

        # Initially hide similarity meters so they animate cleanly when cosine runs
        for meter_grp, _ in score_labels:
            meter_grp.set_opacity(0.0)

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(q_chip, shift=DOWN * 0.15),
                FadeIn(store_hdr),
                LaggedStart(
                    *[FadeIn(VGroup(r[0], r[1], r[2]), shift=LEFT * 0.15) for r in chunk_rows],
                    lag_ratio=0.09,
                ),
                run_time=1.35,
            )
            self.play(
                GrowArrow(emb_arrow),
                FadeIn(emb_lbl),
                FadeIn(vec_card, vec_hdr),
                Create(plane),
                FadeIn(o_dot, plane_doc_arrows, plane_doc_dots, plane_doc_tags),
                run_time=1.25,
            )
            self.play(
                GrowArrow(q_vec),
                FadeIn(q_tag_grp, shift=UP * 0.1),
                run_time=0.95,
            )

        # Beat 2: Cosine Similarity lights up Top-3 in emerald!
        highlight_anims = [
            Create(cos_arc),
            FadeIn(cos_lbl),
            FadeIn(top3_chip, scale=0.9),
        ]
        for item in top_doc_items:
            highlight_anims.extend([
                item[0].animate.set_color(THEME.chart_2).set_stroke(width=3.4, opacity=1.0),
                item[1].animate.set_color(THEME.chart_2).scale(1.2),
                item[2].animate.set_color(THEME.chart_2),
            ])
        for item in low_doc_items:
            highlight_anims.append(item.animate.set_opacity(0.32))

        for (c_box, is_top), (r_badge, _), (meter_grp, _), row in zip(
            card_boxes, rank_badges, score_labels, chunk_rows
        ):
            if is_top:
                highlight_anims.extend([
                    c_box.animate.set_stroke(color=THEME.chart_2, width=2.0),
                    r_badge[0].animate.set_fill(THEME.chart_2, opacity=1.0).set_stroke(THEME.chart_2),
                    r_badge[1].animate.set_color(THEME.primary_fg),
                    meter_grp.animate.set_opacity(1.0),
                ])
            else:
                highlight_anims.extend([
                    meter_grp.animate.set_opacity(0.6),
                    row.animate.set_opacity(0.42),
                ])

        with self.speak(self.t("vo4"), pad_after=0.5) as vo:
            self.play(*highlight_anims, run_time=1.45, rate_func=smooth)
            self.wait(max(0.4, vo.remaining - 1.2))
            self.play(
                Indicate(chunk_rows[0][0], color=THEME.chart_2, scale_factor=1.03),
                Indicate(chunk_rows[1][0], color=THEME.chart_2, scale_factor=1.03),
                Indicate(chunk_rows[2][0], color=THEME.chart_2, scale_factor=1.03),
                run_time=0.95,
            )

        self._act2_objects = VGroup(
            q_chip, emb_arrow, emb_lbl,
            vec_card, vec_hdr, plane, o_dot, q_vec, q_tag_grp,
            plane_doc_arrows, plane_doc_dots, plane_doc_tags, cos_arc, cos_lbl,
            store_hdr, top3_chip, store_cards,
        )

    # ------------------------------------------------------------------
    # ACT 3: Augmentation — Top-3 Chunks Slide into Prompt Context
    # ------------------------------------------------------------------
    def _act3_augmentation_prompt_context(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left column: Top-3 retrieved chunks waiting to slide in
        ret_hdr = heading(self.t("retrieved_hdr"), font_size=19, color=THEME.chart_2, weight="SEMIBOLD")
        ret_hdr.move_to(LEFT * 4.05 + UP * 2.42)

        top3_data = [
            ("[1]", self.t("doc1_t"), self.t("doc1_s"), "0.89", THEME.chart_2),
            ("[2]", self.t("doc2_t"), self.t("doc2_s"), "0.76", THEME.chart_2),
            ("[3]", self.t("doc3_t"), self.t("doc3_s"), "0.64", THEME.chart_2),
        ]

        def make_chunk_card(badge_txt: str, title_s: str, snip_s: str, score_s: str, col: str, width: float = 4.15, height: float = 0.98) -> VGroup:
            box = ui_card(width=width, height=height, corner_radius=0.15, stroke_color=col, stroke_width=1.8)
            badge = _tag_pill(badge_txt, col, font_size=13, filled=True, pad_x=0.1, pad_y=0.05, use_mono=True)
            badge.next_to(box.get_left(), RIGHT, buff=0.16).align_to(box.get_top() + DOWN * 0.16, UP)
            t_lbl = heading(title_s, font_size=15.5, color=THEME.fg, weight="SEMIBOLD")
            t_lbl.next_to(badge, RIGHT, buff=0.14).set_y(badge.get_y())
            sc = mono(score_s, font_size=13.5, color=col, weight="BOLD")
            sc.next_to(box.get_right(), LEFT, buff=0.16).set_y(badge.get_y())
            s_lbl = body(snip_s, font_size=13, color=THEME.muted_fg)
            s_lbl.next_to(badge, DOWN, buff=0.14, aligned_edge=LEFT)
            return VGroup(box, badge, t_lbl, sc, s_lbl)

        left_chunks = VGroup()
        for i, (b, tt, ss, sc, col) in enumerate(top3_data):
            card = make_chunk_card(b, tt, ss, sc, col, width=4.2, height=1.02)
            card.move_to(LEFT * 4.05 + UP * (1.28 - i * 1.32))
            left_chunks.add(card)

        # Right side: Structured Prompt Context Window
        prompt_frame = ui_card(width=7.15, height=5.45, corner_radius=0.22, stroke_color=THEME.border, stroke_width=1.8)
        prompt_frame.move_to(RIGHT * 2.5 + DOWN * 0.2)

        p_hdr = kicker(self.t("prompt_hdr"), color=THEME.muted_fg)
        p_hdr.scale(0.84)
        p_hdr.next_to(prompt_frame.get_top(), DOWN, buff=0.2).align_to(prompt_frame.get_left(), LEFT).shift(RIGHT * 0.28)
        p_div = Line(
            prompt_frame.get_left() + RIGHT * 0.28,
            prompt_frame.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.1,
        )
        p_div.set_y(p_hdr.get_bottom()[1] - 0.16)
        p_div.set_x(prompt_frame.get_x())

        # Zone 1: System prompt
        sys_box = ui_card(
            width=6.6,
            height=0.68,
            corner_radius=0.13,
            fill_color=THEME.muted,
            stroke_color=THEME.chart_4,
            stroke_width=1.5,
            fill_opacity=0.6,
        )
        sys_box.move_to(RIGHT * 2.5 + UP * 1.56)
        sys_tag = _tag_pill(self.t("sys_tag"), THEME.chart_4, font_size=12, pad_x=0.12, pad_y=0.05, use_mono=True)
        sys_tag.next_to(sys_box.get_left(), RIGHT, buff=0.16)
        sys_txt = body(self.t("sys_txt"), font_size=15, color=THEME.fg, weight="MEDIUM")
        sys_txt.next_to(sys_tag, RIGHT, buff=0.18).set_y(sys_box.get_y())
        sys_zone = VGroup(sys_box, sys_tag, sys_txt)

        # Zone 2: Augmented Context box (emerald dashed outline)
        ctx_outer_solid = RoundedRectangle(
            width=6.6,
            height=2.72,
            corner_radius=0.15,
            fill_color=THEME.chart_2,
            fill_opacity=0.06,
            stroke_color=THEME.chart_2,
            stroke_width=1.8,
        )
        ctx_outer_solid.move_to(RIGHT * 2.5 + DOWN * 0.28)
        ctx_dashed = DashedVMobject(
            RoundedRectangle(
                width=6.6,
                height=2.72,
                corner_radius=0.15,
                stroke_color=THEME.chart_2,
                stroke_width=1.8,
            ),
            num_dashes=48,
        ).move_to(ctx_outer_solid.get_center())
        ctx_bg = RoundedRectangle(
            width=6.6,
            height=2.72,
            corner_radius=0.15,
            fill_color=THEME.chart_2,
            fill_opacity=0.06,
            stroke_width=0,
        ).move_to(ctx_outer_solid.get_center())
        ctx_tag = mono(self.t("ctx_tag"), font_size=12.5, color=THEME.chart_2, weight="BOLD")
        ctx_tag.next_to(ctx_bg.get_top(), DOWN, buff=0.14).align_to(ctx_bg.get_left(), LEFT).shift(RIGHT * 0.22)
        ctx_zone = VGroup(ctx_bg, ctx_dashed, ctx_tag)

        # Target slots inside Context zone for the 3 sliding chunks
        in_prompt_chunks = VGroup()
        for i, (b, tt, ss, sc, col) in enumerate(top3_data):
            slot = ui_card(
                width=6.18,
                height=0.63,
                corner_radius=0.11,
                fill_color=THEME.card,
                stroke_color=col,
                stroke_width=1.5,
            )
            slot.move_to(RIGHT * 2.5 + UP * (0.34 - i * 0.72))
            b_pill = _tag_pill(b, col, font_size=12, filled=True, pad_x=0.09, pad_y=0.04, use_mono=True)
            b_pill.next_to(slot.get_left(), RIGHT, buff=0.14)
            t_lbl = heading(f"{tt}:", font_size=14.5, color=THEME.fg, weight="SEMIBOLD")
            t_lbl.next_to(b_pill, RIGHT, buff=0.14).set_y(slot.get_y())
            s_lbl = body(ss, font_size=13.5, color=THEME.muted_fg)
            s_lbl.next_to(t_lbl, RIGHT, buff=0.14).set_y(slot.get_y())
            in_prompt_chunks.add(VGroup(slot, b_pill, t_lbl, s_lbl))

        # Zone 3: User Question right below Context
        q_box = ui_card(
            width=6.6,
            height=0.78,
            corner_radius=0.13,
            fill_color=THEME.card,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        q_box.move_to(RIGHT * 2.5 + DOWN * 2.22)
        q_tag = _tag_pill(self.t("q_tag"), THEME.primary, font_size=12, filled=True, pad_x=0.12, pad_y=0.05, use_mono=True)
        q_tag.next_to(q_box.get_left(), RIGHT, buff=0.16)
        q_txt = heading(self.t("q_short"), font_size=16.5, color=THEME.fg, weight="SEMIBOLD")
        q_txt.next_to(q_tag, RIGHT, buff=0.18).set_y(q_box.get_y())
        q_zone = VGroup(q_box, q_tag, q_txt)

        slide_arrow = Arrow(
            LEFT * 1.85 + DOWN * 0.12,
            LEFT * 1.12 + DOWN * 0.12,
            buff=0.05,
            color=THEME.chart_2,
            stroke_width=3.6,
            tip_length=0.2,
        )

        # Sliding clones that fly from left_chunks into in_prompt_chunks
        flying_clones = [c.copy() for c in left_chunks]

        with self.speak(self.t("vo5"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(ret_hdr, left_chunks, shift=RIGHT * 0.15),
                FadeIn(prompt_frame, p_hdr, p_div, ctx_zone, q_zone, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(GrowArrow(slide_arrow), run_time=0.45)
            for fc, target in zip(flying_clones, in_prompt_chunks):
                self.add(fc)
                self.play(
                    Transform(fc, target),
                    run_time=0.72,
                    rate_func=smooth,
                )

        with self.speak(self.t("vo6"), pad_after=0.45):
            self.play(FadeIn(sys_zone, shift=DOWN * 0.15), run_time=0.8)
            self.play(
                Indicate(sys_box, color=THEME.chart_4, scale_factor=1.03),
                run_time=0.85,
            )
            self.play(
                Indicate(q_box, color=THEME.primary, scale_factor=1.03),
                run_time=0.85,
            )

        self._act3_objects = VGroup(
            ret_hdr, left_chunks, slide_arrow,
            prompt_frame, p_hdr, p_div, sys_zone, ctx_zone, q_zone,
            *flying_clones,
        )

    # ------------------------------------------------------------------
    # ACT 4: Grounded Generation ([1][2] Badges) + Retrieval-Gap Warning
    # ------------------------------------------------------------------
    def _act4_generation_and_limits(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # ---- Beat 4A: Grounded Generation with [1] and [2] badges ----
        # Left: compact Prompt Context card
        ctx_card = ui_card(width=3.85, height=4.45, stroke_color=THEME.border)
        ctx_card.move_to(LEFT * 4.18 + DOWN * 0.25)
        ctx_hdr = heading(self.t("ctx_mini_hdr"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        ctx_hdr.next_to(ctx_card.get_top(), DOWN, buff=0.25)
        ctx_div = Line(
            ctx_card.get_left() + RIGHT * 0.25,
            ctx_card.get_right() + LEFT * 0.25,
            color=THEME.border,
            stroke_width=1.1,
        )
        ctx_div.set_y(ctx_hdr.get_bottom()[1] - 0.16)
        ctx_div.set_x(ctx_card.get_x())

        def mini_src(badge_s: str, title_s: str, fact_s: str, col: str, y: float, filled_badge: bool = True) -> VGroup:
            b = ui_card(width=3.35, height=0.82, corner_radius=0.12, stroke_color=col, stroke_width=1.6)
            b.move_to(LEFT * 4.18 + UP * y)
            pill = _tag_pill(badge_s, col, font_size=12, filled=filled_badge, pad_x=0.08, pad_y=0.04, use_mono=True)
            pill.next_to(b.get_left(), RIGHT, buff=0.12).align_to(b.get_top() + DOWN * 0.12, UP)
            tl = heading(title_s, font_size=14, color=THEME.fg, weight="SEMIBOLD")
            tl.next_to(pill, RIGHT, buff=0.12).set_y(pill.get_y())
            fl = body(fact_s, font_size=12, color=THEME.muted_fg)
            fl.next_to(pill, DOWN, buff=0.1, aligned_edge=LEFT)
            return VGroup(b, pill, tl, fl)

        s1 = mini_src("[1]", self.t("doc1_t"), "Mo–Fr 8–16 Uhr" if self.lang == "de" else "Mon–Fri 8 am–4 pm", THEME.chart_2, 0.72)
        s2 = mini_src("[2]", self.t("doc2_t"), "Leseausweis · Sekretariat" if self.lang == "de" else "Reader's card · office", THEME.chart_1, -0.3)
        s3 = mini_src("[3]", self.t("doc3_t"), "Lindenhof-Schule" if self.lang == "de" else "Lindenhof School", THEME.muted_fg, -1.32, filled_badge=False)
        s3.set_opacity(0.55)

        q_mini = _tag_pill(self.t("q_short"), THEME.primary, font_size=12.5, pad_x=0.14, pad_y=0.07)
        q_mini.move_to(LEFT * 4.18 + DOWN * 2.08)

        left_ctx_grp = VGroup(ctx_card, ctx_hdr, ctx_div, s1, s2, s3, q_mini)

        # Center: LLM neural chip
        llm_box = ui_card(width=1.75, height=2.05, corner_radius=0.2, stroke_color=THEME.primary, stroke_width=2.0)
        llm_box.move_to(LEFT * 0.72 + DOWN * 0.25)
        llm_icon = _neural_chip_icon(THEME.primary)
        llm_icon.move_to(llm_box.get_center() + UP * 0.2)
        llm_lbl = heading(self.t("llm_lbl"), font_size=21, color=THEME.primary, weight="BOLD")
        llm_lbl.next_to(llm_icon, DOWN, buff=0.2)
        llm_grp = VGroup(llm_box, llm_icon, llm_lbl)

        arr_in = Arrow(
            ctx_card.get_right(),
            llm_box.get_left(),
            buff=0.12,
            color=THEME.primary,
            stroke_width=3.2,
            tip_length=0.18,
        )
        arr_out = Arrow(
            llm_box.get_right(),
            RIGHT * 0.75 + DOWN * 0.25,
            buff=0.12,
            color=THEME.chart_2,
            stroke_width=3.2,
            tip_length=0.18,
        )

        # Right: Grounded Answer Card with crisp [1] and [2] badges
        ans_card = ui_card(width=5.35, height=4.45, stroke_color=THEME.chart_2, stroke_width=2.0)
        ans_card.move_to(RIGHT * 3.45 + DOWN * 0.25)
        ans_hdr = heading(self.t("ans_hdr"), font_size=19, color=THEME.chart_2, weight="SEMIBOLD")
        ans_hdr.next_to(ans_card.get_top(), DOWN, buff=0.25).align_to(ans_card.get_left(), LEFT).shift(RIGHT * 0.3)
        ans_div = Line(
            ans_card.get_left() + RIGHT * 0.3,
            ans_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.1,
        )
        ans_div.set_y(ans_hdr.get_bottom()[1] - 0.16)
        ans_div.set_x(ans_card.get_x())

        # Sentence 1 + [1]
        l1a = body(self.t("ans_l1a"), font_size=19, color=THEME.fg, weight="MEDIUM")
        l1b = body(self.t("ans_l1b"), font_size=19, color=THEME.fg, weight="MEDIUM")
        b1 = _tag_pill("[1]", THEME.chart_2, font_size=13.5, filled=True, pad_x=0.1, pad_y=0.05, use_mono=True)
        b1.next_to(l1b, RIGHT, buff=0.14).set_y(l1b.get_y())
        sent1 = VGroup(l1a, VGroup(l1b, b1)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        sent1.next_to(ans_div, DOWN, buff=0.38).align_to(ans_hdr, LEFT)

        # Sentence 2 + [2]
        l2a = body(self.t("ans_l2a"), font_size=19, color=THEME.fg, weight="MEDIUM")
        l2b = body(self.t("ans_l2b"), font_size=19, color=THEME.fg, weight="MEDIUM")
        b2 = _tag_pill("[2]", THEME.chart_1, font_size=13.5, filled=True, pad_x=0.1, pad_y=0.05, use_mono=True)
        b2.next_to(l2b, RIGHT, buff=0.14).set_y(l2b.get_y())
        sent2 = VGroup(l2a, VGroup(l2b, b2)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        sent2.next_to(sent1, DOWN, buff=0.42, aligned_edge=LEFT)

        ans_foot = body(self.t("ans_foot"), font_size=15, color=THEME.chart_2, weight="MEDIUM")
        ans_foot.next_to(ans_card.get_bottom(), UP, buff=0.28).align_to(ans_hdr, LEFT)

        ans_frame_grp = VGroup(ans_card, ans_hdr, ans_div)

        # Subtle source trace pulse dots
        pulse1 = Dot(s1.get_right(), radius=0.09, color=THEME.chart_2)
        pulse2 = Dot(s2.get_right(), radius=0.09, color=THEME.chart_1)

        with self.speak(self.t("vo7"), pad_after=0.45):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(left_ctx_grp, shift=RIGHT * 0.15),
                FadeIn(llm_grp, scale=0.92),
                FadeIn(ans_frame_grp, shift=LEFT * 0.15),
                GrowArrow(arr_in),
                GrowArrow(arr_out),
                run_time=1.0,
            )
            self.play(FadeIn(pulse1), run_time=0.18)
            self.play(pulse1.animate.move_to(llm_box.get_center()), run_time=0.42, rate_func=smooth)
            self.play(pulse1.animate.move_to(b1.get_center()), run_time=0.42, rate_func=smooth)
            self.play(FadeOut(pulse1), FadeIn(sent1, shift=RIGHT * 0.12), run_time=0.55)
            self.play(Indicate(s1[0], color=THEME.chart_2, scale_factor=1.04), run_time=0.45)

            self.play(FadeIn(pulse2), run_time=0.18)
            self.play(pulse2.animate.move_to(llm_box.get_center()), run_time=0.42, rate_func=smooth)
            self.play(pulse2.animate.move_to(b2.get_center()), run_time=0.42, rate_func=smooth)
            self.play(FadeOut(pulse2), FadeIn(sent2, shift=RIGHT * 0.12), FadeIn(ans_foot), run_time=0.6)
            self.play(Indicate(s2[0], color=THEME.chart_1, scale_factor=1.04), run_time=0.45)

        beat4a_objects = VGroup(
            left_ctx_grp, llm_grp, arr_in, arr_out,
            ans_frame_grp, sent1, sent2, ans_foot,
        )

        # ---- Beat 4B: Honest Warning — Missing/Wrong Chunk ----
        gap_card = ui_card(width=5.0, height=4.6, stroke_color=THEME.border)
        gap_card.move_to(LEFT * 3.55 + DOWN * 0.28)
        gap_hdr = heading(self.t("gap_hdr"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        gap_hdr.next_to(gap_card.get_top(), DOWN, buff=0.28).align_to(gap_card.get_left(), LEFT).shift(RIGHT * 0.28)
        gap_div = Line(
            gap_card.get_left() + RIGHT * 0.28,
            gap_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.1,
        )
        gap_div.set_y(gap_hdr.get_bottom()[1] - 0.18)
        gap_div.set_x(gap_card.get_x())

        # Chunk 1: Bibliothek removed (crossed out, dashed)
        rm_bg = DashedVMobject(
            RoundedRectangle(
                width=4.42, height=0.98, corner_radius=0.13,
                stroke_color=THEME.chart_8, stroke_width=1.5,
            ),
            num_dashes=34,
        ).move_to(LEFT * 3.55 + UP * 0.65)
        rm_title = heading(self.t("doc1_t"), font_size=16, color=THEME.muted_fg, weight="SEMIBOLD")
        rm_title.next_to(rm_bg.get_left(), RIGHT, buff=0.22).shift(UP * 0.16)
        rm_strike = Line(rm_title.get_left() + LEFT * 0.04, rm_title.get_right() + RIGHT * 0.04, color=THEME.chart_8, stroke_width=2.2)
        rm_snip = body(self.t("doc1_s"), font_size=12.5, color=THEME.muted_fg)
        rm_snip.next_to(rm_title, DOWN, buff=0.08, aligned_edge=LEFT).set_opacity(0.6)
        rm_tag = _tag_pill(self.t("removed_tag"), THEME.chart_8, font_size=12, pad_x=0.12, pad_y=0.05)
        rm_tag.next_to(rm_bg.get_right(), LEFT, buff=0.16).set_y(rm_title.get_y())
        removed_chunk = VGroup(rm_bg, rm_title, rm_strike, rm_snip, rm_tag)

        # Chunk 2: Mensa accidentally grabbed (amber warning!)
        wr_box = ui_card(width=4.42, height=1.08, corner_radius=0.13, stroke_color=THEME.chart_3, stroke_width=2.0)
        wr_box.move_to(LEFT * 3.55 + DOWN * 0.6)
        wr_title = heading(self.t("doc4_t"), font_size=16, color=THEME.fg, weight="SEMIBOLD")
        wr_title.next_to(wr_box.get_left(), RIGHT, buff=0.22).shift(UP * 0.18)
        wr_snip = body(self.t("doc4_s"), font_size=13, color=THEME.chart_3, weight="MEDIUM")
        wr_snip.next_to(wr_title, DOWN, buff=0.08, aligned_edge=LEFT)
        wr_tag = _tag_pill(self.t("wrong_match_tag"), THEME.chart_3, font_size=11.5, pad_x=0.11, pad_y=0.04)
        wr_tag.next_to(wr_box.get_right(), LEFT, buff=0.16).set_y(wr_title.get_y())
        wrong_chunk = VGroup(wr_box, wr_title, wr_snip, wr_tag)

        # Chunk 3: Musikzimmer dimmed
        dim_box = ui_card(width=4.42, height=0.82, corner_radius=0.13, stroke_color=THEME.border, stroke_width=1.2)
        dim_box.move_to(LEFT * 3.55 + DOWN * 1.78)
        dim_t = heading(self.t("doc5_t"), font_size=15, color=THEME.muted_fg, weight="MEDIUM")
        dim_t.next_to(dim_box.get_left(), RIGHT, buff=0.22).shift(UP * 0.12)
        dim_s = body(self.t("doc5_s"), font_size=12, color=THEME.muted_fg)
        dim_s.next_to(dim_t, DOWN, buff=0.06, aligned_edge=LEFT)
        dim_chunk = VGroup(dim_box, dim_t, dim_s).set_opacity(0.45)

        gap_panel = VGroup(gap_card, gap_hdr, gap_div, removed_chunk, wrong_chunk, dim_chunk)

        # Right side: Bad outcome vs Honest RAG outcome
        bad_card = ui_card(width=6.05, height=1.98, corner_radius=0.18, stroke_color=THEME.chart_8, stroke_width=2.0)
        bad_card.move_to(RIGHT * 3.02 + UP * 0.92)
        bad_badge = _tag_pill(self.t("bad_badge"), THEME.chart_8, font_size=13.5, filled=True)
        bad_q = heading(self.t("bad_quote"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        bad_sub = body(self.t("bad_sub"), font_size=15, color=THEME.chart_8)
        bad_inner = VGroup(bad_badge, bad_q, bad_sub).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        bad_inner.move_to(bad_card.get_center()).align_to(bad_card.get_left() + RIGHT * 0.3, LEFT)
        bad_grp = VGroup(bad_card, bad_inner)

        hon_card = ui_card(width=6.05, height=1.98, corner_radius=0.18, stroke_color=THEME.primary, stroke_width=2.0)
        hon_card.move_to(RIGHT * 3.02 + DOWN * 1.48)
        hon_badge = _tag_pill(self.t("honest_badge"), THEME.primary, font_size=13.5, filled=True)
        hon_q = heading(self.t("honest_quote"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        hon_sub = body(self.t("honest_sub"), font_size=15, color=THEME.primary)
        hon_inner = VGroup(hon_badge, hon_q, hon_sub).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        hon_inner.move_to(hon_card.get_center()).align_to(hon_card.get_left() + RIGHT * 0.3, LEFT)
        hon_grp = VGroup(hon_card, hon_inner)

        err_arr = CurvedArrow(
            wr_box.get_right() + RIGHT * 0.12,
            bad_card.get_left() + LEFT * 0.08,
            angle=-0.22,
            color=THEME.chart_8,
            stroke_width=2.8,
            tip_length=0.18,
        )
        ok_arr = CurvedArrow(
            wr_box.get_right() + RIGHT * 0.12 + DOWN * 0.15,
            hon_card.get_left() + LEFT * 0.08,
            angle=0.22,
            color=THEME.primary,
            stroke_width=2.8,
            tip_length=0.18,
        )

        with self.speak(self.t("vo8"), pad_after=0.35):
            self.play(FadeOut(beat4a_objects, shift=UP * 0.15), run_time=0.6)
            self.play(FadeIn(gap_panel, shift=RIGHT * 0.15), run_time=0.9)
            self.play(
                Indicate(wr_box, color=THEME.chart_3, scale_factor=1.04),
                run_time=0.75,
            )
            self.play(Create(err_arr), FadeIn(bad_grp, shift=LEFT * 0.15), run_time=0.9)

        with self.speak(self.t("vo9"), pad_after=0.5):
            self.play(Create(ok_arr), FadeIn(hon_grp, shift=LEFT * 0.15), run_time=0.95)
            self.play(Indicate(hon_card, color=THEME.primary, scale_factor=1.025), run_time=0.8)

        self._act4_objects = VGroup(gap_panel, err_arr, bad_grp, ok_arr, hon_grp)

    # ------------------------------------------------------------------
    # ACT 5: 3-Step Summary Strip + Interactive Lab CTA
    # ------------------------------------------------------------------
    def _act5_summary_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def sum_card(title_s: str, desc_s: str, col: str) -> VGroup:
            c = ui_card(width=3.55, height=1.75, corner_radius=0.18, stroke_color=col, stroke_width=1.8)
            bar = RoundedRectangle(
                width=0.09,
                height=1.1,
                corner_radius=0.045,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(c.get_left(), RIGHT, buff=0.24)
            tt = heading(title_s, font_size=21, color=col, weight="BOLD")
            dd = body(desc_s, font_size=16, color=THEME.fg)
            txt = VGroup(tt, dd).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
            txt.next_to(bar, RIGHT, buff=0.22)
            return VGroup(c, bar, txt)

        s1 = sum_card(self.t("sum1_t"), self.t("sum1_d"), THEME.chart_1)
        s2 = sum_card(self.t("sum2_t"), self.t("sum2_d"), THEME.primary)
        s3 = sum_card(self.t("sum3_t"), self.t("sum3_d"), THEME.chart_2)

        ar1 = Arrow(ORIGIN, RIGHT * 0.42, buff=0, color=THEME.muted_fg, stroke_width=2.6, tip_length=0.15)
        ar2 = Arrow(ORIGIN, RIGHT * 0.42, buff=0, color=THEME.muted_fg, stroke_width=2.6, tip_length=0.15)
        summary_row = VGroup(s1, ar1, s2, ar2, s3).arrange(RIGHT, buff=0.16)
        summary_row.move_to(UP * 1.15)

        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(10.6, cta_txt.width + 1.1),
            height=1.65,
            corner_radius=0.22,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        cta_box.move_to(DOWN * 1.35)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.75) as vo:
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                LaggedStart(
                    FadeIn(s1, shift=UP * 0.2),
                    GrowArrow(ar1),
                    FadeIn(s2, shift=UP * 0.2),
                    GrowArrow(ar2),
                    FadeIn(s3, shift=UP * 0.2),
                    lag_ratio=0.22,
                ),
                run_time=1.55,
            )
            self.wait(max(0.4, vo.remaining - 3.0))
            self.play(FadeIn(cta_group, shift=UP * 0.22, scale=0.96), run_time=0.9)

        self.wait(0.6)
        self.play(FadeOut(summary_row, cta_group, self.chapter), run_time=0.7)
