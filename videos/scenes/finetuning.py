"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/finetuning.

Follows the behind-ai design system (Inter, JetBrains Mono, Sky accent, chart-1..8),
synchronized Gemini TTS narration, and automatic WebVTT subtitles.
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
    Ellipse,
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
    mono,
    top_bar,
    ui_card,
    word_pill,
)
from lib.voiceover import BehindAIScene

SCENE_CLASS = "FinetuningExplainer"
POSTER_AT = {"de": 59.5, "en": 61.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "Finetuning",
        "subtitle": "Wie aus einem Text-Fortsetzer ein Assistent wird",
        # Act 1: Raw Base Model surprise
        "ch1": "01  ·  Das rohe Basismodell",
        "a1_card_title": "Basismodell  (nur Pretraining)",
        "a1_prompt": "Was ist die Hauptstadt der Schweiz?",
        "a1_cont1": "a) Basel   b) Genf   c) Zürich   d) Bern",
        "a1_cont2": "2. Wie hoch ist das Matterhorn?  a) 3820 m …",
        "a1_prob_title": "Nächstes Token",
        "a1_prob_sub": "Wahrscheinlichkeit",
        "a1_p1_lbl": "a) Basel …",
        "a1_p2_lbl": "2. Wie hoch …",
        "a1_p3_lbl": "Antwort:",
        "a1_p4_lbl": "Bern.",
        "a1_banner": "Kein Fehler – das Basismodell setzt bloss den wahrscheinlichsten Text fort",
        "vo1": (
            "Nach dem Pretraining steckt im Sprachmodell ein riesiges Wissen. "
            "Stellt man ihm aber eine einfache Frage wie «Was ist die Hauptstadt der Schweiz?», "
            "passiert etwas Überraschendes."
        ),
        "vo2": (
            "Statt zu antworten, schreibt das Basismodell einfach ein Prüfungsblatt weiter. "
            "Es hat nämlich nur eines gelernt: den wahrscheinlichsten nächsten Text fortzusetzen."
        ),
        # Act 2: Supervised Finetuning (SFT)
        "ch2": "02  ·  Supervised Finetuning (SFT)",
        "a2_ex_hdr": "Beispielgespräche  (Tausende Paare)",
        "a2_u_lbl": "Mensch:",
        "a2_a_lbl": "Assistent:",
        "a2_ex1_u": "Hauptstadt der Schweiz?",
        "a2_ex1_a": "Die Hauptstadt ist Bern.",
        "a2_ex2_u": "Photosynthese in 1 Satz?",
        "a2_ex2_a": "Pflanzen nutzen Licht für Energie.",
        "a2_ex3_u": "3 Tipps gegen Lampenfieber",
        "a2_ex3_a": "1. Ruhig atmen  2. Gut üben …",
        "a2_mod_base": "Basismodell",
        "a2_mod_sft": "Assistent (SFT)",
        "a2_mod_sub_base": "Text-Fortsetzer",
        "a2_mod_sub_sft": "Folgt Anweisungen",
        "a2_fmt_title": "Gelerntes Gesprächsformat",
        "a2_tok_u": "<user>",
        "a2_tok_q": "Frage / Auftrag",
        "a2_tok_a": "<assistant>",
        "a2_tok_ans": "Direkte Antwort",
        "a2_tok_stop": "<stop>",
        "vo3": (
            "Genau hier setzt das Finetuning an – auch Supervised Finetuning genannt. "
            "Man trainiert das Modell mit Tausenden sorgfältig geschriebenen Beispielgesprächen "
            "aus Anfrage und idealer Antwort."
        ),
        "vo4": (
            "Dabei lernt es ein festes Gesprächsformat: wer gerade spricht, "
            "wie man Anweisungen direkt befolgt – und wann die Antwort fertig ist."
        ),
        # Act 3: Weight Space comparison
        "ch3": "03  ·  Wissen vs. Verhalten im Gewichtsraum",
        "a3_space_title": "Gewichtsraum",
        "a3_rand": "Zufällige Gewichte",
        "a3_pre_lbl": "Pretraining",
        "a3_pre_sub": "Billionen Wörter",
        "a3_base_pt": "θ_Basis",
        "a3_chat_pt": "θ_Assistent",
        "a3_know_lbl": "Weltwissen",
        "a3_sft_lbl": "Finetuning (Δθ)",
        "a3_panel_title": "Grössenvergleich",
        "a3_bar1_t": "Pretraining",
        "a3_bar1_v": "Billionen Wörter",
        "a3_bar1_d": "Baut das gesamte Weltwissen auf",
        "a3_bar2_t": "Finetuning (SFT)",
        "a3_bar2_v": "Tausende Dialoge",
        "a3_bar2_d": "Formt Rolle, Stil und Format",
        "a3_note_l1": "Wissen bleibt erhalten –",
        "a3_note_l2": "Verhalten wird gezielt geformt.",
        "vo5": (
            "Schaut man in den Gewichtsraum des Modells, sieht man den riesigen Unterschied. "
            "Das Pretraining verschiebt die Gewichte über Billionen von Wörtern – "
            "dort entsteht fast das gesamte Wissen."
        ),
        "vo6": (
            "Das Finetuning ist dagegen nur ein kleiner, gezielter Schubs im selben Bereich. "
            "Das Wissen bleibt vollständig erhalten – nur die Art, wie das Modell es einsetzt, ändert sich."
        ),
        # Act 4: Side-by-side Before / After
        "ch4": "04  ·  Vorher vs. Nachher im Vergleich",
        "a4_prompt_lbl": "Eingabe:",
        "a4_prompt_txt": "Erkläre Photosynthese in einem Satz.",
        "a4_base_title": "Basismodell",
        "a4_base_tag": "Nur Pretraining",
        "a4_base_l1": "Erkläre Photosynthese in einem Satz.",
        "a4_base_l2": "2. Nenne drei Teile einer Pflanzenzelle.",
        "a4_base_l3": "3. Warum sind Blätter im Frühling grün?",
        "a4_base_l4": "Lösungen findest du auf Seite 42 …",
        "a4_base_verdict": "✗  Setzt Text fort, ignoriert Anweisung",
        "a4_sft_title": "Assistent",
        "a4_sft_tag": "Nach Finetuning",
        "a4_sft_user": "Mensch: Erkläre Photosynthese in einem Satz.",
        "a4_sft_l1": "Bei der Photosynthese wandeln Pflanzen",
        "a4_sft_l2": "mit Sonnenlicht Wasser und CO₂ in",
        "a4_sft_l3": "Zucker und Sauerstoff um.",
        "a4_sft_verdict": "✓  Antwortet direkt, 1 Satz, stoppt sauber",
        "vo7": (
            "Vergleichen wir beide Modelle direkt an derselben Anweisung: "
            "«Erkläre Photosynthese in einem Satz.» "
            "Das Basismodell links spinnt einfach weitere Schulaufgaben dazu."
        ),
        "vo8": (
            "Der Assistent rechts versteht die Aufgabe, antwortet präzise in einem einzigen Satz "
            "und hört genau im richtigen Moment auf. Gleiches Wissen – völlig neues Verhalten."
        ),
        # Act 5: Pipeline + RLHF bridge + CTA
        "ch5": "05  ·  Der nächste Schritt",
        "a5_s1_t": "1. Pretraining",
        "a5_s1_d": "Weltwissen &\nText-Fortsetzung",
        "a5_s2_t": "2. Finetuning",
        "a5_s2_d": "Dialogformat &\nAssistenten-Rolle",
        "a5_s3_t": "3. RLHF",
        "a5_s3_d": "Feinschliff an\nmenschliche Vorlieben",
        "cta_title": "Vergleiche beide Modelle oben direkt live",
        "cta_sub": "Gib eine eigene Frage ein – Basismodell links, Assistent rechts.",
        "vo9": (
            "Finetuning macht das Modell also erst zu einem echten Assistenten. "
            "Wie man es danach noch feiner an menschliche Vorlieben anpasst, "
            "zeigt die nächste Station: RLHF."
        ),
        "vo10": (
            "Probier den Unterschied jetzt direkt oben aus: "
            "Gib deine eigene Frage ein und sieh live, wie Basismodell und Assistent reagieren."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "Fine-tuning",
        "subtitle": "How a text-continuer turns into a helpful assistant",
        # Act 1
        "ch1": "01  ·  The Raw Base Model",
        "a1_card_title": "Base Model  (Pre-training only)",
        "a1_prompt": "What is the capital of Switzerland?",
        "a1_cont1": "a) Basel   b) Geneva   c) Zurich   d) Bern",
        "a1_cont2": "2. How tall is the Matterhorn?  a) 3820 m …",
        "a1_prob_title": "Next Token",
        "a1_prob_sub": "Probability",
        "a1_p1_lbl": "a) Basel …",
        "a1_p2_lbl": "2. How tall …",
        "a1_p3_lbl": "Answer:",
        "a1_p4_lbl": "Bern.",
        "a1_banner": "Not a bug — the base model simply continues the most probable text",
        "vo1": (
            "After pre-training, a language model holds vast knowledge. "
            "Yet if you ask it a simple question like 'What is the capital of Switzerland?', "
            "something surprising happens."
        ),
        "vo2": (
            "Instead of answering, the base model keeps writing an exam sheet. "
            "It has only learned one thing: to continue the most probable text."
        ),
        # Act 2
        "ch2": "02  ·  Supervised Fine-tuning (SFT)",
        "a2_ex_hdr": "Example Dialogues  (Thousands of pairs)",
        "a2_u_lbl": "Human:",
        "a2_a_lbl": "Assistant:",
        "a2_ex1_u": "Capital of Switzerland?",
        "a2_ex1_a": "The capital is Bern.",
        "a2_ex2_u": "Photosynthesis in 1 sentence?",
        "a2_ex2_a": "Plants turn sunlight into energy.",
        "a2_ex3_u": "3 tips for stage fright",
        "a2_ex3_a": "1. Breathe calmly  2. Practice …",
        "a2_mod_base": "Base Model",
        "a2_mod_sft": "Assistant (SFT)",
        "a2_mod_sub_base": "Text continuer",
        "a2_mod_sub_sft": "Follows instructions",
        "a2_fmt_title": "Learned Dialogue Format",
        "a2_tok_u": "<user>",
        "a2_tok_q": "Request / Prompt",
        "a2_tok_a": "<assistant>",
        "a2_tok_ans": "Direct answer",
        "a2_tok_stop": "<stop>",
        "vo3": (
            "This is where fine-tuning comes in — also called supervised fine-tuning, or SFT. "
            "The model is trained on thousands of carefully written example conversations "
            "of request and ideal answer."
        ),
        "vo4": (
            "Through these examples it learns a fixed dialogue format: who is speaking, "
            "how to follow instructions directly — and when to stop once the answer is done."
        ),
        # Act 3
        "ch3": "03  ·  Knowledge vs. Behaviour in Weight Space",
        "a3_space_title": "Weight Space",
        "a3_rand": "Random weights",
        "a3_pre_lbl": "Pre-training",
        "a3_pre_sub": "Trillions of words",
        "a3_base_pt": "θ_base",
        "a3_chat_pt": "θ_assistant",
        "a3_know_lbl": "World knowledge",
        "a3_sft_lbl": "Fine-tuning (Δθ)",
        "a3_panel_title": "Scale Comparison",
        "a3_bar1_t": "Pre-training",
        "a3_bar1_v": "Trillions of words",
        "a3_bar1_d": "Builds almost all world knowledge",
        "a3_bar2_t": "Fine-tuning (SFT)",
        "a3_bar2_v": "Thousands of chats",
        "a3_bar2_d": "Shapes role, style, and format",
        "a3_note_l1": "Knowledge stays intact —",
        "a3_note_l2": "behaviour is shaped precisely.",
        "vo5": (
            "Looking inside the model's weight space reveals the huge difference. "
            "Pre-training moves the weights across trillions of words — "
            "that is where almost all knowledge comes from."
        ),
        "vo6": (
            "Fine-tuning, by contrast, is just a small, targeted nudge in the same region. "
            "The knowledge stays completely intact — only the way the model uses it changes."
        ),
        # Act 4
        "ch4": "04  ·  Before vs. After Comparison",
        "a4_prompt_lbl": "Prompt:",
        "a4_prompt_txt": "Explain photosynthesis in one sentence.",
        "a4_base_title": "Base Model",
        "a4_base_tag": "Pre-training only",
        "a4_base_l1": "Explain photosynthesis in one sentence.",
        "a4_base_l2": "2. Name three parts of a plant cell.",
        "a4_base_l3": "3. Why are leaves green in spring?",
        "a4_base_l4": "See page 42 for the answer key …",
        "a4_base_verdict": "✗  Continues text, ignores instruction",
        "a4_sft_title": "Assistant",
        "a4_sft_tag": "After Fine-tuning",
        "a4_sft_user": "Human: Explain photosynthesis in one sentence.",
        "a4_sft_l1": "In photosynthesis, plants use sunlight",
        "a4_sft_l2": "to convert water and CO₂ into sugar",
        "a4_sft_l3": "and oxygen.",
        "a4_sft_verdict": "✓  Answers directly, 1 sentence, stops cleanly",
        "vo7": (
            "Let's compare both models side by side on the exact same instruction: "
            "'Explain photosynthesis in one sentence.' "
            "The base model on the left simply spins out more homework questions."
        ),
        "vo8": (
            "The assistant on the right understands the task, answers precisely in a single sentence, "
            "and stops at the right moment. Same knowledge — completely new behaviour."
        ),
        # Act 5
        "ch5": "05  ·  The Next Step",
        "a5_s1_t": "1. Pre-training",
        "a5_s1_d": "World knowledge &\ntext continuation",
        "a5_s2_t": "2. Fine-tuning",
        "a5_s2_d": "Dialogue format &\nassistant role",
        "a5_s3_t": "3. RLHF",
        "a5_s3_d": "Aligned to\nhuman preferences",
        "cta_title": "Compare both models live right above",
        "cta_sub": "Enter your own prompt — Base Model on the left, Assistant on the right.",
        "vo9": (
            "Fine-tuning is what turns the model into a real assistant. "
            "How it is then tuned even more finely to human preferences "
            "is the next stop: RLHF."
        ),
        "vo10": (
            "Try the difference yourself right above: "
            "enter your own prompt and watch live how the base model and the assistant respond."
        ),
    },
}


class FinetuningExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /finetuning (~1:30–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_base_surprise()
        self._act2_supervised_finetuning()
        self._act3_weight_space_nudge()
        self._act4_side_by_side_comparison()
        self._act5_pipeline_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + The Surprise of a Raw Base Model
    # ------------------------------------------------------------------
    def _act1_title_and_base_surprise(self) -> None:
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
        self.wait(0.4)

        self.chapter = top_bar(self.t("ch1"))

        # Left terminal card: Base Model raw completion
        term_card = ui_card(width=7.15, height=3.85, stroke_color=THEME.chart_3, stroke_width=1.8)
        term_card.move_to(LEFT * 2.35 + UP * 0.15)

        term_dot = Dot(radius=0.07, color=THEME.chart_3)
        term_title = heading(self.t("a1_card_title"), font_size=21, color=THEME.chart_3, weight="SEMIBOLD")
        term_hdr = VGroup(term_dot, term_title).arrange(RIGHT, buff=0.14)
        term_hdr.next_to(term_card.get_top(), DOWN, buff=0.28).align_to(term_card.get_left(), LEFT).shift(RIGHT * 0.34)

        term_div = Line(
            term_card.get_left() + RIGHT * 0.3,
            term_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.2,
        )
        term_div.set_y(term_hdr.get_bottom()[1] - 0.22)
        term_div.set_x(term_card.get_x())

        prompt_line = mono(self.t("a1_prompt"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        prompt_line.next_to(term_div, DOWN, buff=0.42).align_to(term_hdr, LEFT)

        cursor = RoundedRectangle(
            width=0.12, height=0.28, corner_radius=0.02,
            fill_color=THEME.chart_3, fill_opacity=0.9, stroke_width=0,
        ).next_to(prompt_line, RIGHT, buff=0.08)

        cont1 = mono(self.t("a1_cont1"), font_size=18, color=THEME.chart_3, weight="MEDIUM")
        cont1.next_to(prompt_line, DOWN, buff=0.34, aligned_edge=LEFT)
        cont2 = mono(self.t("a1_cont2"), font_size=17, color=THEME.muted_fg, weight="MEDIUM")
        cont2.next_to(cont1, DOWN, buff=0.28, aligned_edge=LEFT)

        # Right card: Next-token probability distribution
        prob_card = ui_card(width=4.35, height=3.85, stroke_color=THEME.border)
        prob_card.move_to(RIGHT * 3.85 + UP * 0.15)

        prob_title = heading(self.t("a1_prob_title"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        prob_title.next_to(prob_card.get_top(), DOWN, buff=0.22).align_to(prob_card.get_left(), LEFT).shift(RIGHT * 0.32)
        prob_sub = body(self.t("a1_prob_sub"), font_size=14, color=THEME.muted_fg)
        prob_sub.next_to(prob_title, DOWN, buff=0.06, aligned_edge=LEFT)

        prob_div = Line(
            prob_card.get_left() + RIGHT * 0.28,
            prob_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.2,
        )
        prob_div.set_y(prob_sub.get_bottom()[1] - 0.16)
        prob_div.set_x(prob_card.get_x())

        def make_prob_row(label: str, pct_str: str, ratio: float, color: str) -> VGroup:
            lbl = mono(label, font_size=15, color=THEME.fg if color == THEME.chart_3 else THEME.muted_fg)
            pct = mono(pct_str, font_size=15, color=color, weight="BOLD")
            bar_w = 3.65
            track = RoundedRectangle(
                width=bar_w, height=0.15, corner_radius=0.075,
                fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0,
            )
            fill = RoundedRectangle(
                width=max(0.18, bar_w * ratio), height=0.15, corner_radius=0.075,
                fill_color=color, fill_opacity=1.0, stroke_width=0,
            ).align_to(track, LEFT)
            lbl.next_to(track, UP, buff=0.07, aligned_edge=LEFT)
            pct.next_to(track, UP, buff=0.07).align_to(track, RIGHT)
            return VGroup(lbl, pct, track, fill)

        p_rows = VGroup(
            make_prob_row(self.t("a1_p1_lbl"), "44%", 0.88, THEME.chart_3),
            make_prob_row(self.t("a1_p2_lbl"), "29%", 0.58, THEME.muted_fg),
            make_prob_row(self.t("a1_p3_lbl"), "15%", 0.30, THEME.muted_fg),
            make_prob_row(self.t("a1_p4_lbl"), "7%", 0.14, THEME.chart_1),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        p_rows.next_to(prob_div, DOWN, buff=0.22).align_to(prob_title, LEFT)

        # Bottom insight banner (dynamic width!)
        banner_txt = body(self.t("a1_banner"), font_size=19, color=THEME.fg, weight="MEDIUM")
        banner_box = ui_card(
            width=min(12.0, banner_txt.width + 0.9),
            height=0.82,
            stroke_color=THEME.chart_8,
            stroke_width=1.8,
        )
        banner_box.move_to(DOWN * 2.45)
        banner_txt.move_to(banner_box.get_center())
        banner = VGroup(banner_box, banner_txt)

        with self.speak(self.t("vo1"), pad_after=0.3) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(term_card, term_hdr, term_div, shift=UP * 0.15),
                FadeIn(prob_card, prob_title, prob_sub, prob_div, shift=LEFT * 0.15),
                run_time=0.95,
            )
            self.play(FadeIn(prompt_line, shift=RIGHT * 0.15), FadeIn(cursor), run_time=0.8)
            self.wait(max(0.2, vo.remaining - 1.0))
            self.play(
                LaggedStart(*[FadeIn(r, shift=LEFT * 0.12) for r in p_rows], lag_ratio=0.18),
                run_time=1.0,
            )

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(Indicate(p_rows[0], color=THEME.chart_3, scale_factor=1.05), run_time=0.75)
            self.play(
                FadeOut(cursor),
                FadeIn(cont1, shift=RIGHT * 0.15),
                run_time=0.95,
            )
            self.play(FadeIn(cont2, shift=RIGHT * 0.15), run_time=0.9)
            self.wait(0.35)
            self.play(FadeIn(banner, shift=UP * 0.18), run_time=0.8)

        self._act1_objects = VGroup(
            term_card, term_hdr, term_div, prompt_line, cont1, cont2,
            prob_card, prob_title, prob_sub, prob_div, p_rows, banner,
        )

    # ------------------------------------------------------------------
    # ACT 2: Supervised Finetuning (SFT) — Dialogue Cards into Model
    # ------------------------------------------------------------------
    def _act2_supervised_finetuning(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Left column: 3 curated User -> Assistant dialogue cards
        ex_hdr = kicker(self.t("a2_ex_hdr"), color=THEME.muted_fg)

        def make_dialogue_card(u_txt: str, a_txt: str, accent: str) -> VGroup:
            c = ui_card(width=5.15, height=0.92, corner_radius=0.16, stroke_color=THEME.border)
            stripe = RoundedRectangle(
                width=0.07, height=0.58, corner_radius=0.035,
                fill_color=accent, fill_opacity=1.0, stroke_width=0,
            ).next_to(c.get_left(), RIGHT, buff=0.18)

            u_k = body(self.t("a2_u_lbl"), font_size=14, color=THEME.muted_fg, weight="SEMIBOLD")
            u_v = body(u_txt, font_size=15, color=THEME.fg, weight="MEDIUM")
            row_u = VGroup(u_k, u_v).arrange(RIGHT, buff=0.12)

            a_k = body(self.t("a2_a_lbl"), font_size=14, color=accent, weight="SEMIBOLD")
            a_v = body(a_txt, font_size=15, color=THEME.fg, weight="MEDIUM")
            row_a = VGroup(a_k, a_v).arrange(RIGHT, buff=0.12)

            rows = VGroup(row_u, row_a).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            rows.next_to(stripe, RIGHT, buff=0.18)
            return VGroup(c, stripe, rows)

        ex1 = make_dialogue_card(self.t("a2_ex1_u"), self.t("a2_ex1_a"), THEME.primary)
        ex2 = make_dialogue_card(self.t("a2_ex2_u"), self.t("a2_ex2_a"), THEME.chart_2)
        ex3 = make_dialogue_card(self.t("a2_ex3_u"), self.t("a2_ex3_a"), THEME.chart_1)

        ex_stack = VGroup(ex1, ex2, ex3).arrange(DOWN, buff=0.18)
        ex_stack.move_to(LEFT * 3.35 + UP * 0.45)
        ex_hdr.next_to(ex_stack, UP, buff=0.22, aligned_edge=LEFT)

        # Right side: Model Core transforming Base -> SFT Assistant
        mod_card = ui_card(width=4.35, height=3.12, stroke_color=THEME.chart_3, stroke_width=2.0)
        mod_card.move_to(RIGHT * 3.55 + UP * 0.45)

        mod_title = heading(self.t("a2_mod_base"), font_size=24, color=THEME.chart_3, weight="BOLD")
        mod_title.next_to(mod_card.get_top(), DOWN, buff=0.26)
        mod_sub = body(self.t("a2_mod_sub_base"), font_size=16, color=THEME.muted_fg)
        mod_sub.next_to(mod_title, DOWN, buff=0.08)

        # Miniature neural network graph inside model card
        layer_xs = [-1.15, 0.0, 1.15]
        layer_ys = [[-0.55, 0.0, 0.55], [-0.72, -0.24, 0.24, 0.72], [-0.55, 0.0, 0.55]]
        net_center = mod_card.get_center() + DOWN * 0.42
        node_layers: list[list[Dot]] = []
        net_edges = VGroup()
        net_nodes = VGroup()

        for lx, ys in zip(layer_xs, layer_ys):
            col_nodes = []
            for ly in ys:
                d = Dot(net_center + np.array([lx, ly, 0.0]), radius=0.075, color=THEME.chart_3)
                col_nodes.append(d)
                net_nodes.add(d)
            node_layers.append(col_nodes)

        for l_idx in range(len(node_layers) - 1):
            for n1 in node_layers[l_idx]:
                for n2 in node_layers[l_idx + 1]:
                    edge = Line(
                        n1.get_center(), n2.get_center(),
                        color=THEME.border, stroke_width=1.2, stroke_opacity=0.65,
                    )
                    net_edges.add(edge)

        # Flow arrows from dialogue cards into model card
        flow_arrows = VGroup()
        for card in (ex1, ex2, ex3):
            start = card.get_right() + RIGHT * 0.12
            end = mod_card.get_left() + LEFT * 0.12 + UP * ((card.get_y() - mod_card.get_y()) * 0.45)
            arr = Arrow(start, end, buff=0.05, color=THEME.primary, stroke_width=2.6, tip_length=0.18)
            flow_arrows.add(arr)

        # Target state labels for model transform
        mod_title_sft = heading(self.t("a2_mod_sft"), font_size=24, color=THEME.primary, weight="BOLD")
        mod_title_sft.move_to(mod_title.get_center())
        mod_sub_sft = body(self.t("a2_mod_sub_sft"), font_size=16, color=THEME.primary, weight="MEDIUM")
        mod_sub_sft.move_to(mod_sub.get_center())

        # Bottom card: Learned Dialogue Format token strip
        fmt_card = ui_card(width=11.6, height=1.48, stroke_color=THEME.primary, stroke_width=1.6)
        fmt_card.move_to(DOWN * 2.15)
        fmt_lbl = kicker(self.t("a2_fmt_title"), color=THEME.primary)
        fmt_lbl.next_to(fmt_card.get_top(), DOWN, buff=0.18).align_to(fmt_card.get_left(), LEFT).shift(RIGHT * 0.34)

        def tok_chip(text: str, accent: str, is_mono: bool = True, filled: bool = False) -> VGroup:
            if is_mono:
                txt = mono(text, font_size=16, color=THEME.primary_fg if filled else accent, weight="BOLD")
            else:
                txt = body(text, font_size=16, color=THEME.fg, weight="MEDIUM")
            box = RoundedRectangle(
                width=txt.width + 0.38,
                height=0.5,
                corner_radius=0.12,
                fill_color=accent if filled else THEME.bg,
                fill_opacity=1.0 if filled else 0.95,
                stroke_color=accent,
                stroke_width=1.6,
            )
            txt.move_to(box.get_center())
            return VGroup(box, txt)

        t_u = tok_chip(self.t("a2_tok_u"), THEME.chart_1, is_mono=True)
        t_q = tok_chip(self.t("a2_tok_q"), THEME.border, is_mono=False)
        t_a = tok_chip(self.t("a2_tok_a"), THEME.primary, is_mono=True, filled=True)
        t_ans = tok_chip(self.t("a2_tok_ans"), THEME.primary, is_mono=False)
        t_stop = tok_chip(self.t("a2_tok_stop"), THEME.chart_2, is_mono=True)

        strip_items = [t_u, t_q, t_a, t_ans, t_stop]
        strip_with_arrows = VGroup()
        for idx, item in enumerate(strip_items):
            strip_with_arrows.add(item)
            if idx < len(strip_items) - 1:
                mini_arr = mono("→", font_size=18, color=THEME.muted_fg)
                strip_with_arrows.add(mini_arr)
        strip_with_arrows.arrange(RIGHT, buff=0.18)
        if strip_with_arrows.width > fmt_card.width - 0.7:
            strip_with_arrows.scale_to_fit_width(fmt_card.width - 0.7)
        strip_with_arrows.move_to(fmt_card.get_center() + DOWN * 0.16)

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(mod_card, mod_title, mod_sub, net_edges, net_nodes, shift=LEFT * 0.15),
                FadeIn(ex_hdr),
                run_time=0.95,
            )
            self.play(
                LaggedStart(
                    FadeIn(ex1, shift=RIGHT * 0.2),
                    FadeIn(ex2, shift=RIGHT * 0.2),
                    FadeIn(ex3, shift=RIGHT * 0.2),
                    lag_ratio=0.25,
                ),
                run_time=1.35,
            )
            self.play(
                LaggedStart(*[GrowArrow(a) for a in flow_arrows], lag_ratio=0.18),
                run_time=0.9,
            )
            # Animate copies of the dialogue cards flowing into the model
            pulses = VGroup(ex1.copy(), ex2.copy(), ex3.copy())
            self.add(pulses)
            self.play(
                LaggedStart(
                    *[
                        p.animate.scale(0.18).move_to(net_center).set_opacity(0.0)
                        for p in pulses
                    ],
                    lag_ratio=0.2,
                ),
                mod_card.animate.set_stroke(THEME.primary, width=2.2),
                net_nodes.animate.set_color(THEME.primary),
                net_edges.animate.set_stroke(THEME.primary, opacity=0.45),
                Transform(mod_title, mod_title_sft),
                Transform(mod_sub, mod_sub_sft),
                run_time=1.6,
                rate_func=smooth,
            )
            self.remove(pulses)

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(FadeIn(fmt_card, fmt_lbl, shift=UP * 0.2), run_time=0.7)
            self.play(
                LaggedStart(*[FadeIn(el, shift=UP * 0.12) for el in strip_with_arrows], lag_ratio=0.14),
                run_time=1.6,
            )
            self.wait(0.35)
            self.play(
                Indicate(t_a, color=THEME.primary, scale_factor=1.08),
                Indicate(t_stop, color=THEME.chart_2, scale_factor=1.08),
                run_time=0.9,
            )

        self._act2_objects = VGroup(
            ex_hdr, ex_stack, flow_arrows,
            mod_card, mod_title, mod_sub, net_edges, net_nodes,
            fmt_card, fmt_lbl, strip_with_arrows,
        )

    # ------------------------------------------------------------------
    # ACT 3: Weight Space Comparison (Pretraining Ocean vs. SFT Nudge)
    # ------------------------------------------------------------------
    def _act3_weight_space_nudge(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left/main weight space coordinate plane
        space_card = ui_card(width=7.55, height=5.35, corner_radius=0.24)
        space_card.move_to(LEFT * 2.15 + DOWN * 0.15)

        plane = NumberPlane(
            x_range=[-4, 4, 1],
            y_range=[-3, 3, 1],
            x_length=7.0,
            y_length=4.75,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.34,
            },
            axis_config={
                "stroke_color": THEME.border,
                "stroke_width": 1.1,
                "stroke_opacity": 0.5,
            },
        ).move_to(space_card.get_center())

        space_lbl = kicker(self.t("a3_space_title"), color=THEME.muted_fg)
        space_lbl.next_to(space_card.get_top(), DOWN, buff=0.22).align_to(space_card.get_left(), LEFT).shift(RIGHT * 0.3)
        ax_x = mono("θ₁", font_size=15, color=THEME.muted_fg).move_to(plane.c2p(3.7, -0.3))
        ax_y = mono("θ₂", font_size=15, color=THEME.muted_fg).move_to(plane.c2p(0.35, 2.65))
        space_axes_lbl = VGroup(space_lbl, ax_x, ax_y)

        # Key coordinates in weight space
        pt_rand = plane.c2p(-3.1, -2.0)
        pt_base = plane.c2p(1.45, 0.95)
        pt_chat = plane.c2p(2.25, 1.50)

        # Knowledge region contour ellipses around pt_base / pt_chat
        know_center = plane.c2p(1.75, 1.15)
        halo_outer = Ellipse(
            width=3.25, height=2.25,
            fill_color=THEME.chart_1, fill_opacity=0.08,
            stroke_color=THEME.chart_1, stroke_opacity=0.35, stroke_width=1.5,
        ).move_to(know_center)
        halo_inner = Ellipse(
            width=2.15, height=1.45,
            fill_color=THEME.chart_1, fill_opacity=0.10,
            stroke_color=THEME.chart_1, stroke_opacity=0.5, stroke_width=1.3,
        ).move_to(know_center)
        know_lbl = body(self.t("a3_know_lbl"), font_size=16, color=THEME.chart_1, weight="SEMIBOLD")
        know_lbl.next_to(halo_outer, DOWN, buff=0.1)

        # Start node (random weights)
        dot_rand = Dot(pt_rand, radius=0.09, color=THEME.muted_fg)
        lbl_rand = body(self.t("a3_rand"), font_size=16, color=THEME.muted_fg, weight="MEDIUM")
        lbl_rand.next_to(dot_rand, DOWN, buff=0.14).shift(RIGHT * 0.45)

        # Dramatic curved Pretraining trajectory
        pre_curve = CubicBezier(
            pt_rand,
            plane.c2p(-1.9, 0.4),
            plane.c2p(-0.2, -0.9),
            pt_base,
            color=THEME.chart_1,
            stroke_width=4.2,
        )
        # Arrowhead arriving cleanly at base model ring
        pre_tip_arr = Arrow(
            plane.c2p(0.85, 0.42), pt_base,
            buff=0.2, color=THEME.chart_1, stroke_width=4.2, tip_length=0.22,
        )

        pre_tag_t = heading(self.t("a3_pre_lbl"), font_size=19, color=THEME.chart_1, weight="BOLD")
        pre_tag_s = body(self.t("a3_pre_sub"), font_size=15, color=THEME.muted_fg)
        pre_tag = VGroup(pre_tag_t, pre_tag_s).arrange(DOWN, buff=0.04, aligned_edge=LEFT)
        pre_tag.move_to(plane.c2p(-1.95, 0.85))

        # Base model point
        dot_base = Dot(pt_base, radius=0.10, color=THEME.chart_3)
        ring_base = Circle(radius=0.18, stroke_color=THEME.chart_3, stroke_width=2.0, fill_opacity=0).move_to(pt_base)
        lbl_base = mono(self.t("a3_base_pt"), font_size=16, color=THEME.chart_3, weight="BOLD")
        lbl_base.next_to(ring_base, UL, buff=0.12)

        # Delicate glowing Sky Finetuning nudge vector
        sft_vec = Arrow(
            pt_base, pt_chat, buff=0.12,
            color=THEME.primary, stroke_width=4.8, tip_length=0.2,
        )
        dot_chat = Dot(pt_chat, radius=0.10, color=THEME.primary)
        ring_chat = Circle(
            radius=0.22, stroke_color=THEME.primary, stroke_width=2.6,
            fill_color=THEME.primary, fill_opacity=0.22,
        ).move_to(pt_chat)
        lbl_chat = mono(self.t("a3_chat_pt"), font_size=16, color=THEME.primary, weight="BOLD")
        lbl_chat.next_to(ring_chat, UP, buff=0.14)

        sft_pill = word_pill(self.t("a3_sft_lbl"), accent=THEME.primary, font_size=16, pad_x=0.2, pad_y=0.1, filled=True)
        sft_pill.move_to(plane.c2p(-1.15, 2.2))
        sft_leader = DashedLine(
            sft_pill.get_right() + RIGHT * 0.06,
            (pt_base + pt_chat) / 2 + UP * 0.14 + LEFT * 0.06,
            color=THEME.primary, stroke_width=1.8, dash_length=0.08,
        )

        # Right panel: Scale comparison card
        panel = ui_card(width=4.05, height=5.35, corner_radius=0.24)
        panel.move_to(RIGHT * 3.95 + DOWN * 0.15)

        p_title = heading(self.t("a3_panel_title"), font_size=22, color=THEME.fg)
        p_title.next_to(panel.get_top(), DOWN, buff=0.3).align_to(panel.get_left(), LEFT).shift(RIGHT * 0.3)

        p_div1 = Line(
            panel.get_left() + RIGHT * 0.28,
            panel.get_right() + LEFT * 0.28,
            color=THEME.border, stroke_width=1.2,
        )
        p_div1.set_y(p_title.get_bottom()[1] - 0.22)
        p_div1.set_x(panel.get_x())

        def scale_block(title_s: str, val_s: str, desc_s: str, ratio: float, color: str) -> VGroup:
            t_m = heading(title_s, font_size=18, color=color, weight="BOLD")
            v_m = mono(val_s, font_size=14, color=THEME.fg)
            bar_w = 3.45
            track = RoundedRectangle(
                width=bar_w, height=0.22, corner_radius=0.11,
                fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0,
            )
            fill = RoundedRectangle(
                width=max(0.22, bar_w * ratio), height=0.22, corner_radius=0.11,
                fill_color=color, fill_opacity=1.0, stroke_width=0,
            ).align_to(track, LEFT)
            d_m = body(desc_s, font_size=15, color=THEME.muted_fg)
            t_m.next_to(track, UP, buff=0.34, aligned_edge=LEFT)
            v_m.next_to(t_m, DOWN, buff=0.06, aligned_edge=LEFT)
            d_m.next_to(track, DOWN, buff=0.12, aligned_edge=LEFT)
            return VGroup(t_m, v_m, track, fill, d_m)

        blk_pre = scale_block(
            self.t("a3_bar1_t"), self.t("a3_bar1_v"), self.t("a3_bar1_d"), 1.0, THEME.chart_1,
        )
        blk_sft = scale_block(
            self.t("a3_bar2_t"), self.t("a3_bar2_v"), self.t("a3_bar2_d"), 0.06, THEME.primary,
        )
        blk_pre.next_to(p_div1, DOWN, buff=0.3).align_to(p_title, LEFT)

        p_div2 = Line(
            panel.get_left() + RIGHT * 0.28,
            panel.get_right() + LEFT * 0.28,
            color=THEME.border, stroke_width=1.2,
        )
        p_div2.set_y(blk_pre.get_bottom()[1] - 0.28)
        p_div2.set_x(panel.get_x())

        blk_sft.next_to(p_div2, DOWN, buff=0.28).align_to(p_title, LEFT)

        note_box = ui_card(
            width=3.55, height=0.9, corner_radius=0.14,
            fill_color=THEME.bg, stroke_color=THEME.primary, stroke_width=1.4,
        )
        note_box.next_to(panel.get_bottom(), UP, buff=0.24).set_x(panel.get_x())
        note_l1 = body(self.t("a3_note_l1"), font_size=14.5, color=THEME.primary, weight="MEDIUM")
        note_l2 = body(self.t("a3_note_l2"), font_size=14.5, color=THEME.primary, weight="MEDIUM")
        note_txt = VGroup(note_l1, note_l2).arrange(DOWN, buff=0.08)
        note_txt.move_to(note_box.get_center())
        note_grp = VGroup(note_box, note_txt)

        with self.speak(self.t("vo5"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(space_card, plane, space_axes_lbl),
                FadeIn(panel, p_title, p_div1, shift=LEFT * 0.15),
                run_time=0.9,
            )
            self.play(FadeIn(dot_rand, lbl_rand, scale=0.85), run_time=0.6)
            self.play(
                Create(pre_curve, run_time=1.8, rate_func=smooth),
                FadeIn(pre_tag, shift=UP * 0.15),
                FadeIn(blk_pre, shift=LEFT * 0.15),
                run_time=1.8,
            )
            self.play(
                FadeIn(pre_tip_arr),
                GrowFromCenter(halo_outer),
                GrowFromCenter(halo_inner),
                FadeIn(know_lbl, dot_base, ring_base, lbl_base),
                run_time=1.0,
            )

        with self.speak(self.t("vo6"), pad_after=0.55):
            self.play(
                GrowArrow(sft_vec),
                FadeIn(dot_chat, ring_chat, lbl_chat),
                run_time=1.0,
            )
            self.play(
                FadeIn(sft_pill, shift=DOWN * 0.15),
                Create(sft_leader),
                FadeIn(p_div2, blk_sft, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(Indicate(ring_chat, color=THEME.primary, scale_factor=1.35), run_time=0.8)
            self.play(FadeIn(note_grp, shift=UP * 0.15), run_time=0.75)

        self._act3_objects = VGroup(
            space_card, plane, space_axes_lbl,
            halo_outer, halo_inner, know_lbl,
            dot_rand, lbl_rand, pre_curve, pre_tip_arr, pre_tag,
            dot_base, ring_base, lbl_base,
            sft_vec, dot_chat, ring_chat, lbl_chat, sft_pill, sft_leader,
            panel, p_title, p_div1, blk_pre, p_div2, blk_sft, note_grp,
        )

    # ------------------------------------------------------------------
    # ACT 4: Side-by-Side Before / After Response Comparison
    # ------------------------------------------------------------------
    def _act4_side_by_side_comparison(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Top prompt bar (dynamically sized!)
        p_lbl = body(self.t("a4_prompt_lbl"), font_size=18, color=THEME.primary, weight="SEMIBOLD")
        p_txt = heading(f"«{self.t('a4_prompt_txt')}»" if self.lang == "de" else f'"{self.t("a4_prompt_txt")}"',
                        font_size=21, color=THEME.fg, weight="SEMIBOLD")
        p_inner = VGroup(p_lbl, p_txt).arrange(RIGHT, buff=0.2)
        p_box = ui_card(
            width=min(11.6, p_inner.width + 0.9),
            height=0.76,
            corner_radius=0.18,
            stroke_color=THEME.border,
        )
        p_box.move_to(UP * 1.98)
        p_inner.move_to(p_box.get_center())
        prompt_bar = VGroup(p_box, p_inner)

        # Left Card: Base Model
        l_card = ui_card(width=5.65, height=4.15, stroke_color=THEME.border, stroke_width=1.7)
        l_card.move_to(LEFT * 3.05 + DOWN * 0.72)

        l_title = heading(self.t("a4_base_title"), font_size=22, color=THEME.fg, weight="BOLD")
        l_title.next_to(l_card.get_top(), DOWN, buff=0.26).align_to(l_card.get_left(), LEFT).shift(RIGHT * 0.32)

        l_tag_txt = body(self.t("a4_base_tag"), font_size=14, color=THEME.chart_3, weight="SEMIBOLD")
        l_tag_bg = RoundedRectangle(
            width=l_tag_txt.width + 0.34, height=0.38, corner_radius=0.19,
            fill_color=THEME.muted, fill_opacity=1.0, stroke_color=THEME.chart_3, stroke_width=1.2,
        )
        l_tag_txt.move_to(l_tag_bg.get_center())
        l_tag = VGroup(l_tag_bg, l_tag_txt)
        l_tag.align_to(l_card.get_right() + LEFT * 0.3, RIGHT).set_y(l_title.get_y())

        l_div = Line(
            l_card.get_left() + RIGHT * 0.28,
            l_card.get_right() + LEFT * 0.28,
            color=THEME.border, stroke_width=1.2,
        )
        l_div.set_y(l_title.get_bottom()[1] - 0.22)
        l_div.set_x(l_card.get_x())

        bl1 = body(self.t("a4_base_l1"), font_size=17, color=THEME.fg, weight="MEDIUM")
        bl2 = body(self.t("a4_base_l2"), font_size=17, color=THEME.chart_3)
        bl3 = body(self.t("a4_base_l3"), font_size=17, color=THEME.muted_fg)
        bl4 = body(self.t("a4_base_l4"), font_size=16, color=THEME.muted_fg)
        base_lines = VGroup(bl1, bl2, bl3, bl4).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        base_lines.next_to(l_div, DOWN, buff=0.34).align_to(l_title, LEFT)

        l_div2 = Line(
            l_card.get_left() + RIGHT * 0.28,
            l_card.get_right() + LEFT * 0.28,
            color=THEME.border, stroke_width=1.2,
        )
        l_div2.set_y(l_card.get_bottom()[1] + 0.72)
        l_div2.set_x(l_card.get_x())

        l_verdict = body(self.t("a4_base_verdict"), font_size=16, color=THEME.chart_8, weight="SEMIBOLD")
        l_verdict.move_to([l_card.get_x(), l_card.get_bottom()[1] + 0.36, 0.0])

        # Right Card: Assistant (after Finetuning)
        r_card = ui_card(width=5.65, height=4.15, stroke_color=THEME.primary, stroke_width=2.0)
        r_card.move_to(RIGHT * 3.05 + DOWN * 0.72)

        r_title = heading(self.t("a4_sft_title"), font_size=22, color=THEME.primary, weight="BOLD")
        r_title.next_to(r_card.get_top(), DOWN, buff=0.26).align_to(r_card.get_left(), LEFT).shift(RIGHT * 0.32)

        r_tag_txt = body(self.t("a4_sft_tag"), font_size=14, color=THEME.primary_fg, weight="SEMIBOLD")
        r_tag_bg = RoundedRectangle(
            width=r_tag_txt.width + 0.34, height=0.38, corner_radius=0.19,
            fill_color=THEME.primary, fill_opacity=1.0, stroke_width=0,
        )
        r_tag_txt.move_to(r_tag_bg.get_center())
        r_tag = VGroup(r_tag_bg, r_tag_txt)
        r_tag.align_to(r_card.get_right() + LEFT * 0.3, RIGHT).set_y(r_title.get_y())

        r_div = Line(
            r_card.get_left() + RIGHT * 0.28,
            r_card.get_right() + LEFT * 0.28,
            color=THEME.border, stroke_width=1.2,
        )
        r_div.set_y(r_title.get_bottom()[1] - 0.22)
        r_div.set_x(r_card.get_x())

        ru = body(self.t("a4_sft_user"), font_size=14, color=THEME.muted_fg)
        rl1 = body(self.t("a4_sft_l1"), font_size=18, color=THEME.fg, weight="MEDIUM")
        rl2 = body(self.t("a4_sft_l2"), font_size=18, color=THEME.fg, weight="MEDIUM")
        rl3 = body(self.t("a4_sft_l3"), font_size=18, color=THEME.fg, weight="MEDIUM")

        stop_txt = mono("<stop>", font_size=14, color=THEME.chart_2, weight="BOLD")
        stop_bg = RoundedRectangle(
            width=stop_txt.width + 0.28, height=0.34, corner_radius=0.1,
            fill_color=THEME.bg, fill_opacity=1.0, stroke_color=THEME.chart_2, stroke_width=1.4,
        )
        stop_txt.move_to(stop_bg.get_center())
        stop_pill = VGroup(stop_bg, stop_txt)

        sft_body = VGroup(rl1, rl2, rl3).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        ru.next_to(r_div, DOWN, buff=0.28).align_to(r_title, LEFT)
        sft_body.next_to(ru, DOWN, buff=0.24, aligned_edge=LEFT)
        stop_pill.next_to(sft_body, DOWN, buff=0.24, aligned_edge=LEFT)

        r_div2 = Line(
            r_card.get_left() + RIGHT * 0.28,
            r_card.get_right() + LEFT * 0.28,
            color=THEME.border, stroke_width=1.2,
        )
        r_div2.set_y(r_card.get_bottom()[1] + 0.72)
        r_div2.set_x(r_card.get_x())

        r_verdict = body(self.t("a4_sft_verdict"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        r_verdict.move_to([r_card.get_x(), r_card.get_bottom()[1] + 0.36, 0.0])

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(prompt_bar, shift=DOWN * 0.15), run_time=0.75)
            self.play(
                FadeIn(l_card, l_title, l_tag, l_div, l_div2, shift=UP * 0.15),
                FadeIn(r_card, r_title, r_tag, r_div, r_div2, shift=UP * 0.15),
                run_time=0.9,
            )
            self.play(
                LaggedStart(
                    FadeIn(bl1, shift=RIGHT * 0.1),
                    FadeIn(bl2, shift=RIGHT * 0.1),
                    FadeIn(bl3, shift=RIGHT * 0.1),
                    FadeIn(bl4, shift=RIGHT * 0.1),
                    lag_ratio=0.25,
                ),
                run_time=1.8,
            )
            self.play(FadeIn(l_verdict, shift=UP * 0.1), run_time=0.6)

        with self.speak(self.t("vo8"), pad_after=0.5):
            self.play(FadeIn(ru, shift=RIGHT * 0.1), run_time=0.5)
            self.play(
                LaggedStart(
                    FadeIn(rl1, shift=RIGHT * 0.12),
                    FadeIn(rl2, shift=RIGHT * 0.12),
                    FadeIn(rl3, shift=RIGHT * 0.12),
                    lag_ratio=0.28,
                ),
                run_time=1.5,
            )
            self.play(FadeIn(stop_pill, scale=0.85), run_time=0.55)
            self.play(
                Indicate(stop_pill, color=THEME.chart_2, scale_factor=1.12),
                FadeIn(r_verdict, shift=UP * 0.1),
                run_time=0.85,
            )

        self._act4_objects = VGroup(
            prompt_bar,
            l_card, l_title, l_tag, l_div, l_div2, base_lines, l_verdict,
            r_card, r_title, r_tag, r_div, r_div2, ru, sft_body, stop_pill, r_verdict,
        )

    # ------------------------------------------------------------------
    # ACT 5: 3-Stage Training Pipeline + Bridge to RLHF + Interactive CTA
    # ------------------------------------------------------------------
    def _act5_pipeline_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def stage_card(title_s: str, desc_s: str, col: str, highlight: bool = False) -> VGroup:
            c = ui_card(
                width=3.45,
                height=1.78,
                corner_radius=0.2,
                stroke_color=col if highlight else THEME.border,
                stroke_width=2.4 if highlight else 1.5,
            )
            top_bar_acc = RoundedRectangle(
                width=1.4, height=0.07, corner_radius=0.035,
                fill_color=col, fill_opacity=1.0, stroke_width=0,
            ).next_to(c.get_top(), DOWN, buff=0.22)
            t = heading(title_s, font_size=22, color=col if highlight else THEME.fg, weight="BOLD")
            d_lines = VGroup(
                *[body(line, font_size=16, color=THEME.muted_fg) for line in desc_s.split("\n")]
            ).arrange(DOWN, buff=0.06)
            txt = VGroup(t, d_lines).arrange(DOWN, buff=0.16)
            txt.move_to(c.get_center() + DOWN * 0.1)
            return VGroup(c, top_bar_acc, txt)

        s1 = stage_card(self.t("a5_s1_t"), self.t("a5_s1_d"), THEME.chart_1)
        s2 = stage_card(self.t("a5_s2_t"), self.t("a5_s2_d"), THEME.primary, highlight=True)
        s3 = stage_card(self.t("a5_s3_t"), self.t("a5_s3_d"), THEME.chart_4)

        stages = VGroup(s1, s2, s3).arrange(RIGHT, buff=0.72)
        stages.move_to(UP * 0.92)

        arr12 = Arrow(s1.get_right(), s2.get_left(), buff=0.14, color=THEME.muted_fg, stroke_width=2.8, tip_length=0.2)
        arr23 = Arrow(s2.get_right(), s3.get_left(), buff=0.14, color=THEME.primary, stroke_width=2.8, tip_length=0.2)
        pipeline = VGroup(s1, arr12, s2, arr23, s3)

        cta_title = heading(self.t("cta_title"), font_size=27, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.14)
        cta_box = ui_card(
            width=min(11.6, max(9.6, cta_txt.width + 1.1)),
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(DOWN * 1.48)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo9"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(s1, shift=UP * 0.2),
                    GrowArrow(arr12),
                    FadeIn(s2, shift=UP * 0.2),
                    lag_ratio=0.25,
                ),
                run_time=1.5,
            )
            self.play(Indicate(s2[0], color=THEME.primary, scale_factor=1.04), run_time=0.7)
            self.play(GrowArrow(arr23), FadeIn(s3, shift=UP * 0.2), run_time=0.95)

        with self.speak(self.t("vo10"), pad_after=0.8) as vo:
            self.play(FadeIn(cta_group, shift=UP * 0.22), run_time=0.9)
            self.wait(max(0.4, vo.remaining - 1.2))
            self.play(Indicate(cta_box, color=THEME.primary, scale_factor=1.02), run_time=0.8)

        self.wait(0.6)
        self.play(FadeOut(pipeline, cta_group, self.chapter), run_time=0.75)
