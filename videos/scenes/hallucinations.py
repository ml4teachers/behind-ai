"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/hallucinations.

5-act visual explanation of why large language models hallucinate:
1. Title + the confident invention paradox (fluent, detailed, 0% true).
2. Inside the probability engine (no fact database — peaked vs. flat token bars).
3. The snowball effect (autoregressive lock-in: plausibility rises while truth stays 0%).
4. Three visual safeguards (RAG with real docs, checking sources, allowing "I don't know").
5. Takeaway formula (Fluent ≠ True) + CTA to the interactive lab above.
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
    ArcBetweenPoints,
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

SCENE_CLASS = "HallucinationsExplainer"
POSTER_AT = {"de": 62.0, "en": 63.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "Halluzinationen",
        "subtitle": "Warum Sprachmodelle überzeugend erfinden",
        # Act 1
        "ch1": "01  ·  Das Paradox",
        "prompt_badge": "Frage",
        "prompt_text": "Worum geht es im Roman «Die gläserne Uhr» von Lukas Breitenbach?",
        "ai_header": "KI-Antwort",
        "tone_badge": "Stil: 100 % sicher",
        "ai_line1": "«Die gläserne Uhr» (2019) erzählt von einem Uhrmacher",
        "ai_line2": "in Basel, dessen Werkstatt plötzlich rückwärts läuft.",
        "ai_line3": "Der Roman gewann den Schweizer Literaturpreis 2020.",
        "fake_1": "✗ Autor existiert nicht",
        "fake_2": "✗ Buch (2019) existiert nicht",
        "fake_3": "✗ Preis (2020) erfunden",
        "reveal_banner": "Frei erfunden  ·  Wahrheitsgehalt: 0 %",
        "vo1": (
            "Frag ein Sprachmodell nach einem Roman, den es gar nicht gibt – "
            "und oft antwortet es ruhig, flüssig und voller Details."
        ),
        "vo2": (
            "Das klingt völlig glaubwürdig – nur: Weder der Autor noch das Buch existieren. "
            "Genau das nennt man eine Halluzination."
        ),
        # Act 2
        "ch2": "02  ·  Keine Faktendatenbank",
        "no_db": "✗  Keine Faktendatenbank",
        "next_tok": "✓  Nächstes Token vorhersagen",
        "known_title": "Bekannter Fakt",
        "known_prompt": "Die Hauptstadt der Schweiz ist ___",
        "known_t1": "Bern",
        "known_t2": "Zürich",
        "known_t3": "Genf",
        "known_t4": "Basel",
        "known_t5": "andere",
        "known_verdict": "Klare Spitze  →  starkes Muster",
        "unknown_title": "Unbekannte Frage",
        "unknown_prompt": "«Die gläserne Uhr» erschien ___",
        "unknown_t1": "2019",
        "unknown_t2": "2018",
        "unknown_t3": "2021",
        "unknown_t4": "2016",
        "unknown_t5": "andere",
        "unknown_verdict": "Flache Balken  →  reines Raten",
        "no_idk_pill": "✗  Kein «Ich weiss es nicht»-Reflex",
        "picked_tag": "Gewählt: 2019",
        "vo3": (
            "Warum passiert das? Ein Sprachmodell schlägt nicht in einer Faktendatenbank nach. "
            "Es berechnet bei jedem Schritt nur die Wahrscheinlichkeit für das nächste Token."
        ),
        "vo4": (
            "Bei einem bekannten Fakt ragt ein einziger Balken klar heraus. "
            "Bei einer erfundenen Frage bleiben alle Balken flach – das Modell weiss es nicht."
        ),
        "vo5": (
            "Trotzdem hat es keinen eingebauten «Ich weiss es nicht»-Reflex. "
            "Es muss ein Token wählen – und zieht einfach ein plausibles, wie 2019."
        ),
        # Act 3
        "ch3": "03  ·  Der Schneeballeffekt",
        "tok1_role": "1 · Erster Rat",
        "tok1_txt": "Laut Studie 2019",
        "tok2_role": "2 · Autor",
        "tok2_txt": "Prof. M. Keller",
        "tok3_role": "3 · Zeitschrift",
        "tok3_txt": "Journal of AI",
        "tok4_role": "4 · Detail",
        "tok4_txt": "Seite 142",
        "dist_title": "Bedingte Fortsetzung",
        "dist_sub_1": "Kontext verlangt nach: Autor",
        "dist_sub_2": "Kontext verlangt nach: Zeitschrift",
        "dist_sub_3": "Kontext verlangt nach: Seitenzahl",
        "cand_1a": "Prof. Keller",
        "cand_1b": "Dr. Weber",
        "cand_1c": "Prof. Meier",
        "cand_2a": "Journal of AI",
        "cand_2b": "Nature Mind",
        "cand_2c": "Science AI",
        "cand_3a": "Seite 142",
        "cand_3b": "Seite 87",
        "cand_3c": "Band 4",
        "chart_title": "Plausibilität vs. Wahrheit",
        "chart_plaus": "Klingt plausibel",
        "chart_truth": "Wahrheit = 0 %",
        "chart_axis_x": "Erzeugte Tokens",
        "vo6": (
            "Und jetzt greift der Schneeballeffekt: Weil das Modell Wort für Wort weiterschreibt, "
            "wird das erste erfundene Token sofort Teil des neuen Kontexts."
        ),
        "vo7": (
            "Jeder nächste Schritt baut auf dieser Erfindung auf. Aus einer Jahreszahl "
            "entstehen nahtlos ein Autor, eine Zeitschrift und sogar eine Seitenzahl – "
            "immer plausibler, aber null Prozent wahr."
        ),
        # Act 4
        "ch4": "04  ·  Drei Schutzmechanismen",
        "s1_title": "RAG & Quellen",
        "s1_doc": "Dokument",
        "s1_llm": "Modell",
        "s1_desc": "Echte Unterlagen mitgeben:\nerst nachschlagen,\ndann antworten",
        "s2_title": "Prüfen & Skepsis",
        "s2_src": "Quelle [1]",
        "s2_desc": "Überprüfbare Fakten\ngegenchecken und Links\nwirklich öffnen",
        "s3_title": "Unsicherheit erlauben",
        "s3_thresh": "Schwelle",
        "s3_idk": "«Weiss ich nicht»",
        "s3_desc": "Im Prompt ausdrücklich\nerlauben, Wissenslücken\nzuzugeben",
        "vo8": (
            "Wie lässt sich das entschärfen? Erstens: Mit RAG schlägt das Modell zuerst "
            "in echten Dokumenten nach, statt aus dem Gedächtnis zu raten."
        ),
        "vo9": (
            "Zweitens: Wichtige Fakten gegenchecken und genannte Quellen wirklich öffnen. "
            "Und drittens: Im Prompt ausdrücklich erlauben, «Ich weiss es nicht» zu sagen."
        ),
        # Act 5
        "ch5": "05  ·  Selbst testen",
        "formula_l": "Flüssige Sprache",
        "formula_r": "Geprüfte Wahrheit",
        "cta_title": "Probier es oben im Halluzinations-Labor aus",
        "cta_sub": "Stell eine erfundene Frage und schau in die Token-Wahrscheinlichkeiten.",
        "vo10": (
            "Merke: Wie flüssig eine KI klingt, sagt nichts darüber aus, ob ihre Antwort stimmt. "
            "Probier es oben im Labor aus – und lass das Modell etwas Ausgedachtes erklären."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "Hallucinations",
        "subtitle": "Why language models confidently invent",
        # Act 1
        "ch1": "01  ·  The Paradox",
        "prompt_badge": "Prompt",
        "prompt_text": "What is the novel “The Glass Clock” by Lukas Breitenbach about?",
        "ai_header": "AI Response",
        "tone_badge": "Tone: 100% confident",
        "ai_line1": "“The Glass Clock” (2019) follows a watchmaker in Basel",
        "ai_line2": "whose workshop suddenly begins running backwards.",
        "ai_line3": "The novel won the Swiss Literature Award in 2020.",
        "fake_1": "✗ Author doesn't exist",
        "fake_2": "✗ Book (2019) doesn't exist",
        "fake_3": "✗ Award (2020) invented",
        "reveal_banner": "Completely invented  ·  Factual truth: 0%",
        "vo1": (
            "Ask a language model about a novel that doesn't exist — "
            "and it often replies calmly, fluently, and full of detail."
        ),
        "vo2": (
            "It sounds completely credible — except neither the author nor the book exists. "
            "That is what we call a hallucination."
        ),
        # Act 2
        "ch2": "02  ·  No Fact Database",
        "no_db": "✗  No Fact Database",
        "next_tok": "✓  Predict Next Token",
        "known_title": "Known Fact",
        "known_prompt": "The capital of Switzerland is ___",
        "known_t1": "Bern",
        "known_t2": "Zurich",
        "known_t3": "Geneva",
        "known_t4": "Basel",
        "known_t5": "other",
        "known_verdict": "Sharp peak  →  strong pattern",
        "unknown_title": "Unknown Question",
        "unknown_prompt": "“The Glass Clock” came out in ___",
        "unknown_t1": "2019",
        "unknown_t2": "2018",
        "unknown_t3": "2021",
        "unknown_t4": "2016",
        "unknown_t5": "other",
        "unknown_verdict": "Flat bars  →  pure guessing",
        "no_idk_pill": "✗  No “I don't know” reflex",
        "picked_tag": "Sampled: 2019",
        "vo3": (
            "Why does this happen? A language model doesn't look up answers in a fact database. "
            "At every step, it only computes probabilities for the next token."
        ),
        "vo4": (
            "For a known fact, one single bar towers above the rest. "
            "For an invented question, every bar stays flat — the model simply doesn't know."
        ),
        "vo5": (
            "Yet it has no built-in “I don't know” reflex. "
            "It still has to pick a token — so it samples a plausible one, like 2019."
        ),
        # Act 3
        "ch3": "03  ·  The Snowball Effect",
        "tok1_role": "1 · First guess",
        "tok1_txt": "A 2019 study",
        "tok2_role": "2 · Author",
        "tok2_txt": "Prof. M. Keller",
        "tok3_role": "3 · Journal",
        "tok3_txt": "Journal of AI",
        "tok4_role": "4 · Detail",
        "tok4_txt": "page 142",
        "dist_title": "Conditioned Continuation",
        "dist_sub_1": "Context now expects: an author",
        "dist_sub_2": "Context now expects: a journal",
        "dist_sub_3": "Context now expects: a page number",
        "cand_1a": "Prof. Keller",
        "cand_1b": "Dr. Weber",
        "cand_1c": "Prof. Meier",
        "cand_2a": "Journal of AI",
        "cand_2b": "Nature Mind",
        "cand_2c": "Science AI",
        "cand_3a": "page 142",
        "cand_3b": "page 87",
        "cand_3c": "vol. 4",
        "chart_title": "Plausibility vs. Truth",
        "chart_plaus": "Sounds plausible",
        "chart_truth": "Truth = 0%",
        "chart_axis_x": "Generated tokens",
        "vo6": (
            "And now the snowball effect kicks in: because the model generates word by word, "
            "that first invented token immediately becomes part of the next context."
        ),
        "vo7": (
            "Every next step builds on that fabrication. A single year seamlessly turns into "
            "an author, a journal, and even a page number — ever more plausible, yet zero percent true."
        ),
        # Act 4
        "ch4": "04  ·  Three Safeguards",
        "s1_title": "RAG & Sources",
        "s1_doc": "Document",
        "s1_llm": "Model",
        "s1_desc": "Provide real documents:\nlook it up first,\nthen answer",
        "s2_title": "Check & Verify",
        "s2_src": "Source [1]",
        "s2_desc": "Cross-check key facts\nand actually open\ncited links",
        "s3_title": "Allow Uncertainty",
        "s3_thresh": "Threshold",
        "s3_idk": "“I don't know”",
        "s3_desc": "Explicitly allow the\nmodel to admit\nwhen it doesn't know",
        "vo8": (
            "How can we reduce hallucinations? First: with RAG, the model looks up "
            "real documents first instead of guessing from memory."
        ),
        "vo9": (
            "Second: cross-check key facts and actually open cited sources. "
            "And third: explicitly allow the model to say “I don't know” in your prompt."
        ),
        # Act 5
        "ch5": "05  ·  Try It Yourself",
        "formula_l": "Fluent Language",
        "formula_r": "Verified Truth",
        "cta_title": "Try it yourself in the Hallucination Lab above",
        "cta_sub": "Ask an invented question and peek inside the token probabilities.",
        "vo10": (
            "Remember: how fluent an AI sounds says nothing about whether its answer is true. "
            "Try it in the lab above — and watch the model explain something completely made up."
        ),
    },
}


class HallucinationsExplainer(BehindAIScene):
    """5-act bilingual explainer video for /hallucinations (~1:30–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_paradox()
        self._act2_probability_engine()
        self._act3_snowball_effect()
        self._act4_three_safeguards()
        self._act5_takeaway_and_cta()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _small_chip(
        self,
        label: str,
        color: str,
        font_size: float = 16,
        pad_x: float = 0.22,
        pad_y: float = 0.11,
        fill_opacity: float = 0.14,
    ) -> VGroup:
        txt = heading(label, font_size=font_size, color=color, weight="SEMIBOLD")
        box = RoundedRectangle(
            width=txt.width + 2 * pad_x,
            height=txt.height + 2 * pad_y,
            corner_radius=0.14,
            fill_color=color,
            fill_opacity=fill_opacity,
            stroke_color=color,
            stroke_width=1.5,
        )
        txt.move_to(box.get_center())
        return VGroup(box, txt)

    def _prob_row(
        self,
        token: str,
        prob: float,
        bar_max_w: float,
        color: str,
        *,
        label_w: float = 1.15,
        fill_opacity: float = 1.0,
        text_color: str | None = None,
    ) -> tuple[VGroup, RoundedRectangle]:
        """Build a single horizontal token-probability row aligned to a shared baseline."""
        lbl = mono(token, font_size=15.5, color=text_color or THEME.fg, weight="SEMIBOLD")
        track = RoundedRectangle(
            width=bar_max_w,
            height=0.24,
            corner_radius=0.08,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_width=0,
        )
        fill_w = max(0.08, bar_max_w * prob)
        fill = RoundedRectangle(
            width=fill_w,
            height=0.24,
            corner_radius=0.08,
            fill_color=color,
            fill_opacity=fill_opacity,
            stroke_width=0,
        )
        pct = mono(f"{prob * 100:4.1f}%", font_size=14.5, color=text_color or THEME.muted_fg)

        # Position relative to track at ORIGIN
        lbl.move_to(LEFT * (bar_max_w / 2 + 0.18 + label_w / 2))
        lbl.align_to(LEFT * (bar_max_w / 2 + 0.18 + label_w), LEFT)
        fill.align_to(track, LEFT)
        pct.next_to(track, RIGHT, buff=0.18)
        return VGroup(lbl, track, fill, pct), fill

    # ------------------------------------------------------------------
    # ACT 1: Title + The Confident Invention Paradox
    # ------------------------------------------------------------------
    def _act1_title_and_paradox(self) -> None:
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

        # Prompt bar (dynamically sized to fit prompt cleanly)
        p_badge = word_pill(
            self.t("prompt_badge"),
            accent=THEME.primary,
            font_size=17,
            pad_x=0.2,
            pad_y=0.1,
            filled=True,
        )
        p_txt = body(self.t("prompt_text"), font_size=19.5, color=THEME.fg, weight="MEDIUM")
        p_content = VGroup(p_badge, p_txt).arrange(RIGHT, buff=0.28)
        p_card = ui_card(
            width=max(10.8, p_content.width + 0.7),
            height=0.84,
            stroke_color=THEME.border,
        )
        p_card.move_to(UP * 2.12)
        p_content.move_to(p_card.get_center())
        prompt_group = VGroup(p_card, p_content)

        # AI fluent response card
        resp_card = ui_card(width=11.0, height=2.92, stroke_color=THEME.border)
        resp_card.move_to(UP * 0.0)

        ai_dot = Dot(radius=0.075, color=THEME.chart_2)
        ai_hdr_txt = heading(self.t("ai_header"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        ai_hdr_txt.next_to(ai_dot, RIGHT, buff=0.12)
        ai_hdr = VGroup(ai_dot, ai_hdr_txt)
        ai_hdr.next_to(resp_card.get_top(), DOWN, buff=0.24)
        ai_hdr.align_to(resp_card.get_left() + RIGHT * 0.36, LEFT)

        tone_chip = self._small_chip(self.t("tone_badge"), THEME.chart_2, font_size=15.5)
        tone_chip.align_to(resp_card.get_right() + LEFT * 0.36, RIGHT)
        tone_chip.set_y(ai_hdr.get_y())

        resp_div = Line(
            resp_card.get_left() + RIGHT * 0.36,
            resp_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        resp_div.set_y(ai_hdr.get_bottom()[1] - 0.18)
        resp_div.set_x(resp_card.get_x())

        l1 = body(self.t("ai_line1"), font_size=21, color=THEME.fg)
        l2 = body(self.t("ai_line2"), font_size=21, color=THEME.fg)
        l3 = body(self.t("ai_line3"), font_size=21, color=THEME.fg)
        resp_lines = VGroup(l1, l2, l3).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        resp_lines.next_to(resp_div, DOWN, buff=0.28)
        resp_lines.align_to(ai_hdr, LEFT)

        # Fake detail reveal chips inside bottom of card
        f1 = self._small_chip(self.t("fake_1"), THEME.chart_8, font_size=15.5)
        f2 = self._small_chip(self.t("fake_2"), THEME.chart_8, font_size=15.5)
        f3 = self._small_chip(self.t("fake_3"), THEME.chart_8, font_size=15.5)
        fake_chips = VGroup(f1, f2, f3).arrange(RIGHT, buff=0.26)
        fake_chips.next_to(resp_card.get_bottom(), UP, buff=0.22)
        fake_chips.set_x(resp_card.get_x())

        # Bottom verdict banner
        rev_txt = heading(self.t("reveal_banner"), font_size=21, color=THEME.chart_8, weight="SEMIBOLD")
        rev_card = ui_card(
            width=max(7.6, rev_txt.width + 0.9),
            height=0.82,
            stroke_color=THEME.chart_8,
            stroke_width=1.9,
        )
        rev_card.move_to(DOWN * 2.22)
        rev_txt.move_to(rev_card.get_center())
        reveal_banner = VGroup(rev_card, rev_txt)

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(FadeIn(prompt_group, shift=DOWN * 0.15), run_time=0.7)
            self.play(
                FadeIn(resp_card, ai_hdr, tone_chip, resp_div, shift=UP * 0.15),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(l1, shift=RIGHT * 0.15),
                    FadeIn(l2, shift=RIGHT * 0.15),
                    FadeIn(l3, shift=RIGHT * 0.15),
                    lag_ratio=0.4,
                ),
                run_time=1.8,
            )

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                resp_card.animate.set_stroke(color=THEME.chart_8, width=2.0),
                ai_dot.animate.set_color(THEME.chart_8),
                run_time=0.65,
            )
            self.play(
                LaggedStart(
                    FadeIn(f1, shift=UP * 0.15),
                    FadeIn(f2, shift=UP * 0.15),
                    FadeIn(f3, shift=UP * 0.15),
                    lag_ratio=0.28,
                ),
                run_time=1.3,
            )
            self.play(FadeIn(reveal_banner, shift=UP * 0.2), run_time=0.75)

        self._act1_objects = VGroup(
            prompt_group,
            resp_card,
            ai_hdr,
            tone_chip,
            resp_div,
            resp_lines,
            fake_chips,
            reveal_banner,
        )

    # ------------------------------------------------------------------
    # ACT 2: Inside the Probability Engine (No Fact Database!)
    # ------------------------------------------------------------------
    def _act2_probability_engine(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Top architectural contrast strip: No DB -> Next Token Prediction
        chip_no_db = self._small_chip(self.t("no_db"), THEME.chart_8, font_size=17, pad_x=0.26, pad_y=0.13)
        chip_next = self._small_chip(self.t("next_tok"), THEME.primary, font_size=17, pad_x=0.26, pad_y=0.13)
        top_arr = Arrow(LEFT * 0.35, RIGHT * 0.35, buff=0.05, color=THEME.muted_fg, stroke_width=2.4, tip_length=0.16)
        top_strip = VGroup(chip_no_db, top_arr, chip_next).arrange(RIGHT, buff=0.28)
        top_strip.move_to(UP * 2.48)

        def build_dist_card(
            x_center: float,
            accent: str,
            title_str: str,
            prompt_str: str,
            rows_spec: list[tuple[str, float, str, float]],
            verdict_str: str,
            verdict_color: str,
        ) -> tuple[VGroup, VGroup, VGroup, list[VGroup]]:
            card = ui_card(width=5.75, height=4.62, stroke_color=THEME.border)
            card.move_to(RIGHT * x_center + DOWN * 0.42)

            dot = Dot(radius=0.075, color=accent)
            hdr_t = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            hdr_t.next_to(dot, RIGHT, buff=0.12)
            hdr = VGroup(dot, hdr_t)
            hdr.next_to(card.get_top(), DOWN, buff=0.26)
            hdr.align_to(card.get_left() + RIGHT * 0.3, LEFT)

            pr = mono(prompt_str, font_size=14.5, color=THEME.muted_fg)
            pr.next_to(hdr, DOWN, buff=0.14, aligned_edge=LEFT)

            div = Line(
                card.get_left() + RIGHT * 0.3,
                card.get_right() + LEFT * 0.3,
                color=THEME.border,
                stroke_width=1.2,
            )
            div.set_y(card.get_top()[1] - 1.12)
            div.set_x(card.get_x())

            row_groups: list[VGroup] = []
            for tok, prob, col, op in rows_spec:
                rg, _ = self._prob_row(
                    tok,
                    prob,
                    bar_max_w=2.85,
                    color=col,
                    label_w=1.18,
                    fill_opacity=op,
                    text_color=THEME.muted_fg if op < 0.6 else None,
                )
                row_groups.append(rg)

            rows_vg = VGroup(*row_groups).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
            rows_vg.next_to(div, DOWN, buff=0.28)
            rows_vg.set_x(card.get_x())

            verdict = body(verdict_str, font_size=16.5, color=verdict_color, weight="SEMIBOLD")
            verdict.next_to(card.get_bottom(), UP, buff=0.24)
            verdict.set_x(card.get_x())

            shell = VGroup(card, hdr, pr, div)
            return shell, rows_vg, verdict, row_groups

        known_shell, known_rows, known_verdict, _ = build_dist_card(
            x_center=-3.08,
            accent=THEME.chart_2,
            title_str=self.t("known_title"),
            prompt_str=self.t("known_prompt"),
            rows_spec=[
                (self.t("known_t1"), 0.962, THEME.chart_2, 1.0),
                (self.t("known_t2"), 0.018, THEME.chart_1, 0.7),
                (self.t("known_t3"), 0.009, THEME.chart_1, 0.55),
                (self.t("known_t4"), 0.005, THEME.chart_1, 0.45),
                (self.t("known_t5"), 0.006, THEME.muted_fg, 0.4),
            ],
            verdict_str=self.t("known_verdict"),
            verdict_color=THEME.chart_2,
        )

        unknown_shell, unknown_rows, unknown_verdict, unknown_row_list = build_dist_card(
            x_center=3.08,
            accent=THEME.chart_3,
            title_str=self.t("unknown_title"),
            prompt_str=self.t("unknown_prompt"),
            rows_spec=[
                (self.t("unknown_t1"), 0.141, THEME.chart_3, 1.0),
                (self.t("unknown_t2"), 0.128, THEME.chart_3, 0.72),
                (self.t("unknown_t3"), 0.115, THEME.chart_3, 0.65),
                (self.t("unknown_t4"), 0.102, THEME.chart_3, 0.58),
                (self.t("unknown_t5"), 0.514, THEME.muted_fg, 0.42),
            ],
            verdict_str=self.t("unknown_verdict"),
            verdict_color=THEME.chart_3,
        )

        # Highlight ring around the sampled "2019" row + "No I don't know" badge
        row0 = unknown_row_list[0]
        pick_box = RoundedRectangle(
            width=row0.width + 0.24,
            height=row0.height + 0.18,
            corner_radius=0.12,
            fill_color=THEME.chart_3,
            fill_opacity=0.12,
            stroke_color=THEME.chart_3,
            stroke_width=2.2,
        ).move_to(row0.get_center())

        picked_pill = word_pill(
            self.t("picked_tag"),
            accent=THEME.chart_3,
            font_size=16,
            pad_x=0.22,
            pad_y=0.09,
            filled=True,
        )
        picked_pill.next_to(unknown_shell[0].get_top(), DOWN, buff=0.20)
        picked_pill.align_to(unknown_shell[0].get_right() + LEFT * 0.28, RIGHT)

        no_idk = self._small_chip(self.t("no_idk_pill"), THEME.chart_8, font_size=16, pad_x=0.22, pad_y=0.1)
        no_idk.move_to(unknown_verdict.get_center())

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(top_strip, shift=DOWN * 0.15), run_time=0.8)
            self.play(
                FadeIn(known_shell, shift=RIGHT * 0.15),
                FadeIn(unknown_shell, shift=LEFT * 0.15),
                run_time=0.95,
            )

        with self.speak(self.t("vo4"), pad_after=0.35):
            self.play(
                LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in known_rows], lag_ratio=0.14),
                run_time=1.35,
            )
            self.play(FadeIn(known_verdict, shift=UP * 0.1), run_time=0.55)
            self.wait(0.35)
            self.play(
                LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in unknown_rows], lag_ratio=0.14),
                run_time=1.35,
            )
            self.play(FadeIn(unknown_verdict, shift=UP * 0.1), run_time=0.55)

        with self.speak(self.t("vo5"), pad_after=0.45):
            self.play(
                FadeOut(unknown_verdict),
                FadeIn(no_idk, scale=0.95),
                run_time=0.75,
            )
            self.wait(0.45)
            self.play(
                Create(pick_box),
                FadeIn(picked_pill, shift=DOWN * 0.15),
                run_time=0.9,
            )
            self.play(Indicate(pick_box, color=THEME.chart_3, scale_factor=1.04), run_time=0.75)

        self._act2_objects = VGroup(
            top_strip,
            known_shell,
            known_rows,
            known_verdict,
            unknown_shell,
            unknown_rows,
            no_idk,
            pick_box,
            picked_pill,
        )

    # ------------------------------------------------------------------
    # ACT 3: The Snowball Effect (Autoregressive Lock-in)
    # ------------------------------------------------------------------
    def _act3_snowball_effect(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Top token chain: 4 connected fabricated tokens
        def make_token_node(role_str: str, txt_str: str, accent: str) -> VGroup:
            role_t = body(role_str, font_size=14, color=accent, weight="SEMIBOLD")
            main_t = heading(txt_str, font_size=19, color=THEME.fg, weight="SEMIBOLD")
            inner = VGroup(role_t, main_t).arrange(DOWN, buff=0.1)
            box = ui_card(
                width=max(2.58, inner.width + 0.44),
                height=1.08,
                corner_radius=0.18,
                stroke_color=accent,
                stroke_width=2.0,
            )
            inner.move_to(box.get_center())
            return VGroup(box, inner)

        tok1 = make_token_node(self.t("tok1_role"), self.t("tok1_txt"), THEME.chart_3)
        tok2 = make_token_node(self.t("tok2_role"), self.t("tok2_txt"), THEME.chart_8)
        tok3 = make_token_node(self.t("tok3_role"), self.t("tok3_txt"), THEME.chart_8)
        tok4 = make_token_node(self.t("tok4_role"), self.t("tok4_txt"), THEME.chart_8)

        tokens = VGroup(tok1, tok2, tok3, tok4).arrange(RIGHT, buff=0.42)
        if tokens.width > 12.1:
            tokens.scale_to_fit_width(12.1)
        tokens.move_to(UP * 1.92)

        chain_arrows = VGroup(
            Arrow(tok1.get_right(), tok2.get_left(), buff=0.06, color=THEME.chart_3, stroke_width=2.6, tip_length=0.16),
            Arrow(tok2.get_right(), tok3.get_left(), buff=0.06, color=THEME.chart_8, stroke_width=2.6, tip_length=0.16),
            Arrow(tok3.get_right(), tok4.get_left(), buff=0.06, color=THEME.chart_8, stroke_width=2.6, tip_length=0.16),
        )

        # Curved conditioning arcs below token nodes: P(t2|t1), P(t3|t1,t2), P(t4|t1..t3)
        arc_specs = [
            (tok1, tok2, "P(t₂ | t₁)", THEME.chart_3),
            (tok2, tok3, "P(t₃ | t₁, t₂)", THEME.chart_8),
            (tok3, tok4, "P(t₄ | t₁..t₃)", THEME.chart_8),
        ]
        cond_arcs = VGroup()
        cond_labels = VGroup()
        for src, dst, lbl_str, col in arc_specs:
            p_start = src.get_bottom() + DOWN * 0.06
            p_end = dst.get_bottom() + DOWN * 0.06
            arc = ArcBetweenPoints(p_start, p_end, angle=0.65, color=col, stroke_width=2.2)
            tip = Dot(p_end, radius=0.055, color=col)
            lbl = mono(lbl_str, font_size=14, color=col)
            lbl.next_to(arc, DOWN, buff=0.08)
            cond_arcs.add(VGroup(arc, tip))
            cond_labels.add(lbl)

        # Bottom Left Card: Dynamic conditioned next-token candidates
        dist_card = ui_card(width=5.75, height=2.92, stroke_color=THEME.border)
        dist_card.move_to(LEFT * 3.08 + DOWN * 1.25)

        dist_title = heading(self.t("dist_title"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        dist_title.next_to(dist_card.get_top(), DOWN, buff=0.22)
        dist_title.align_to(dist_card.get_left() + RIGHT * 0.3, LEFT)

        dist_div = Line(
            dist_card.get_left() + RIGHT * 0.3,
            dist_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.2,
        )
        dist_div.set_y(dist_title.get_bottom()[1] - 0.42)
        dist_div.set_x(dist_card.get_x())

        def make_stage_bars(sub_key: str, items: list[tuple[str, float, str]]) -> VGroup:
            sub = body(self.t(sub_key), font_size=15, color=THEME.chart_8, weight="MEDIUM")
            sub.next_to(dist_title, DOWN, buff=0.08, aligned_edge=LEFT)
            rgs = []
            for idx, (tok, prob, col) in enumerate(items):
                rg, _ = self._prob_row(
                    tok,
                    prob,
                    bar_max_w=2.5,
                    color=col,
                    label_w=1.55,
                    fill_opacity=1.0 if idx == 0 else 0.55,
                )
                rgs.append(rg)
            bars = VGroup(*rgs).arrange(DOWN, buff=0.26, aligned_edge=LEFT)
            bars.next_to(dist_div, DOWN, buff=0.28)
            bars.set_x(dist_card.get_x())
            return VGroup(sub, bars)

        stage1_bars = make_stage_bars(
            "dist_sub_1",
            [
                (self.t("cand_1a"), 0.38, THEME.chart_8),
                (self.t("cand_1b"), 0.27, THEME.chart_3),
                (self.t("cand_1c"), 0.19, THEME.chart_3),
            ],
        )
        stage2_bars = make_stage_bars(
            "dist_sub_2",
            [
                (self.t("cand_2a"), 0.44, THEME.chart_8),
                (self.t("cand_2b"), 0.26, THEME.chart_3),
                (self.t("cand_2c"), 0.17, THEME.chart_3),
            ],
        )
        stage3_bars = make_stage_bars(
            "dist_sub_3",
            [
                (self.t("cand_3a"), 0.41, THEME.chart_8),
                (self.t("cand_3b"), 0.24, THEME.chart_3),
                (self.t("cand_3c"), 0.18, THEME.chart_3),
            ],
        )

        # Bottom Right Card: Plausibility vs. Truth divergence graph
        chart_card = ui_card(width=5.75, height=2.92, stroke_color=THEME.border)
        chart_card.move_to(RIGHT * 3.08 + DOWN * 1.25)

        chart_title = heading(self.t("chart_title"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        chart_title.next_to(chart_card.get_top(), DOWN, buff=0.22)
        chart_title.align_to(chart_card.get_left() + RIGHT * 0.3, LEFT)

        # Clean vector axes inside chart_card
        ax_origin = chart_card.get_left() + RIGHT * 0.72 + DOWN * 0.88
        ax_w = 4.55
        ax_h = 1.62
        x_axis = Line(ax_origin, ax_origin + RIGHT * ax_w, color=THEME.muted_fg, stroke_width=1.6)
        y_axis = Line(ax_origin, ax_origin + UP * ax_h, color=THEME.muted_fg, stroke_width=1.6)
        y_100 = mono("100%", font_size=12, color=THEME.muted_fg).next_to(ax_origin + UP * ax_h, LEFT, buff=0.08)
        y_0 = mono("0%", font_size=12, color=THEME.muted_fg).next_to(ax_origin, LEFT, buff=0.12)
        x_lbl = body(self.t("chart_axis_x"), font_size=13.5, color=THEME.muted_fg)
        x_lbl.next_to(x_axis, DOWN, buff=0.12)

        def chart_pt(step_idx: int, pct_val: float) -> np.ndarray:
            return ax_origin + RIGHT * (ax_w * (step_idx / 3.0) * 0.94 + 0.12) + UP * (ax_h * pct_val)

        plaus_vals = [0.32, 0.60, 0.82, 0.96]
        plaus_pts = [chart_pt(i, v) for i, v in enumerate(plaus_vals)]
        truth_pts = [chart_pt(i, 0.03) for i in range(4)]

        plaus_segs = VGroup(
            *[Line(plaus_pts[i], plaus_pts[i + 1], color=THEME.chart_3, stroke_width=3.6) for i in range(3)]
        )
        plaus_dots = VGroup(*[Dot(p, radius=0.075, color=THEME.chart_3) for p in plaus_pts])

        truth_segs = VGroup(
            *[Line(truth_pts[i], truth_pts[i + 1], color=THEME.chart_8, stroke_width=3.2) for i in range(3)]
        )
        truth_dots = VGroup(*[Dot(p, radius=0.065, color=THEME.chart_8) for p in truth_pts])

        plaus_tag = body(self.t("chart_plaus"), font_size=14.5, color=THEME.chart_3, weight="SEMIBOLD")
        plaus_tag.next_to(plaus_pts[2], UP + LEFT, buff=0.12).shift(LEFT * 0.15)
        truth_tag = body(self.t("chart_truth"), font_size=14.5, color=THEME.chart_8, weight="SEMIBOLD")
        truth_tag.next_to(truth_pts[2], UP, buff=0.14)

        chart_shell = VGroup(chart_card, chart_title, x_axis, y_axis, y_100, y_0, x_lbl)
        dist_shell = VGroup(dist_card, dist_title, dist_div)

        active_bars = stage1_bars.copy()

        with self.speak(self.t("vo6"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(tok1, shift=DOWN * 0.2),
                FadeIn(dist_shell, chart_shell),
                run_time=0.95,
            )
            self.play(
                FadeIn(active_bars, shift=UP * 0.12),
                FadeIn(plaus_dots[0], truth_dots[0]),
                run_time=0.85,
            )

        with self.speak(self.t("vo7"), pad_after=0.5):
            # Step 1 -> 2 (Author)
            self.play(
                GrowArrow(chain_arrows[0]),
                Create(cond_arcs[0]),
                FadeIn(cond_labels[0]),
                FadeIn(tok2, shift=RIGHT * 0.15),
                Create(plaus_segs[0]),
                FadeIn(plaus_dots[1]),
                Create(truth_segs[0]),
                FadeIn(truth_dots[1]),
                run_time=1.05,
            )
            # Step 2 -> 3 (Journal)
            self.play(
                Transform(active_bars, stage2_bars),
                GrowArrow(chain_arrows[1]),
                Create(cond_arcs[1]),
                FadeIn(cond_labels[1]),
                FadeIn(tok3, shift=RIGHT * 0.15),
                Create(plaus_segs[1]),
                FadeIn(plaus_dots[2]),
                Create(truth_segs[1]),
                FadeIn(truth_dots[2]),
                run_time=1.15,
            )
            # Step 3 -> 4 (Page number)
            self.play(
                Transform(active_bars, stage3_bars),
                GrowArrow(chain_arrows[2]),
                Create(cond_arcs[2]),
                FadeIn(cond_labels[2]),
                FadeIn(tok4, shift=RIGHT * 0.15),
                Create(plaus_segs[2]),
                FadeIn(plaus_dots[3]),
                Create(truth_segs[2]),
                FadeIn(truth_dots[3]),
                run_time=1.15,
            )
            self.play(FadeIn(plaus_tag, truth_tag, shift=UP * 0.1), run_time=0.7)

        self._act3_objects = VGroup(
            tokens,
            chain_arrows,
            cond_arcs,
            cond_labels,
            dist_shell,
            active_bars,
            chart_shell,
            plaus_segs,
            plaus_dots,
            truth_segs,
            truth_dots,
            plaus_tag,
            truth_tag,
        )

    # ------------------------------------------------------------------
    # ACT 4: Three Visual Safeguards
    # ------------------------------------------------------------------
    def _act4_three_safeguards(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        def safeguard_shell(num: str, title_str: str, desc_str: str, accent: str) -> tuple[VGroup, ui_card, float]:
            card = ui_card(width=3.84, height=4.68, stroke_color=THEME.border)
            num_bg = Circle(
                radius=0.21,
                fill_color=accent,
                fill_opacity=0.18,
                stroke_color=accent,
                stroke_width=1.8,
            )
            num_t = mono(num, font_size=14.5, color=accent, weight="BOLD").move_to(num_bg.get_center())
            badge = VGroup(num_bg, num_t)

            t_lbl = heading(title_str, font_size=18, color=THEME.fg, weight="SEMIBOLD")
            hdr = VGroup(badge, t_lbl).arrange(RIGHT, buff=0.14)
            max_hdr_w = card.width - 0.52
            if hdr.width > max_hdr_w:
                hdr.scale_to_fit_width(max_hdr_w)
            hdr.next_to(card.get_top(), DOWN, buff=0.28)
            hdr.align_to(card.get_left() + RIGHT * 0.26, LEFT)

            div = Line(
                card.get_left() + RIGHT * 0.26,
                card.get_right() + LEFT * 0.26,
                color=THEME.border,
                stroke_width=1.2,
            )
            div.set_y(card.get_top()[1] - 0.88)
            div.set_x(card.get_x())

            desc = body(desc_str, font_size=16, color=THEME.muted_fg, line_spacing=1.28)
            desc.next_to(card.get_bottom(), UP, buff=0.3)
            desc.set_x(card.get_x())

            mid_y = (div.get_y() + desc.get_top()[1]) / 2
            return VGroup(card, hdr, div, desc), card, mid_y

        s1_shell, s1_card, s1_mid_y = safeguard_shell("01", self.t("s1_title"), self.t("s1_desc"), THEME.chart_2)
        s2_shell, s2_card, s2_mid_y = safeguard_shell("02", self.t("s2_title"), self.t("s2_desc"), THEME.chart_1)
        s3_shell, s3_card, s3_mid_y = safeguard_shell("03", self.t("s3_title"), self.t("s3_desc"), THEME.chart_4)

        shells = VGroup(s1_shell, s2_shell, s3_shell).arrange(RIGHT, buff=0.28)
        shells.move_to(DOWN * 0.15)

        # Recompute card centers after arranging
        c1_center = np.array([s1_card.get_x(), s1_shell[2].get_y() - 1.15, 0.0])
        c2_center = np.array([s2_card.get_x(), s2_shell[2].get_y() - 1.15, 0.0])
        c3_center = np.array([s3_card.get_x(), s3_shell[2].get_y() - 1.15, 0.0])

        # --- Diagram 1: RAG (Document -> Arrow -> Model + Check) ---
        doc_box = RoundedRectangle(
            width=1.12,
            height=1.34,
            corner_radius=0.12,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_color=THEME.chart_2,
            stroke_width=2.0,
        )
        doc_lines = VGroup(
            Line(LEFT * 0.34, RIGHT * 0.34, color=THEME.chart_2, stroke_width=2.4),
            Line(LEFT * 0.34, RIGHT * 0.24, color=THEME.muted_fg, stroke_width=2.0),
            Line(LEFT * 0.34, RIGHT * 0.30, color=THEME.muted_fg, stroke_width=2.0),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT).move_to(doc_box.get_center() + UP * 0.18)
        doc_lbl = body(self.t("s1_doc"), font_size=12.5, color=THEME.chart_2, weight="SEMIBOLD")
        doc_lbl.next_to(doc_box.get_bottom(), UP, buff=0.14)
        doc_icon = VGroup(doc_box, doc_lines, doc_lbl)

        llm_box = RoundedRectangle(
            width=1.12,
            height=0.82,
            corner_radius=0.16,
            fill_color=THEME.primary,
            fill_opacity=0.16,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        llm_txt = heading(self.t("s1_llm"), font_size=15.5, color=THEME.primary, weight="SEMIBOLD")
        llm_txt.move_to(llm_box.get_center())
        chk_bg = Circle(radius=0.19, fill_color=THEME.chart_2, fill_opacity=1.0, stroke_width=0)
        chk_t = heading("✓", font_size=16, color=THEME.primary_fg, weight="BOLD").move_to(chk_bg.get_center())
        chk = VGroup(chk_bg, chk_t).move_to(llm_box.get_corner(UR) + np.array([0.04, 0.04, 0.0]))
        llm_icon = VGroup(llm_box, llm_txt, chk)

        rag_arr = Arrow(LEFT * 0.35, RIGHT * 0.35, buff=0.05, color=THEME.chart_2, stroke_width=2.8, tip_length=0.16)
        diag1 = VGroup(doc_icon, rag_arr, llm_icon).arrange(RIGHT, buff=0.18).move_to(c1_center)

        # --- Diagram 2: Check & Verify (Citation bar + Magnifying glass + ✓/✗) ---
        src_chip = self._small_chip(self.t("s2_src"), THEME.chart_1, font_size=14.5, pad_x=0.2, pad_y=0.11)
        link_line = Line(
            LEFT * (src_chip.width / 2),
            RIGHT * (src_chip.width / 2),
            color=THEME.border,
            stroke_width=2.4,
        ).next_to(src_chip, DOWN, buff=0.18)
        src_grp = VGroup(src_chip, link_line)

        lens = Circle(
            radius=0.38,
            fill_color=THEME.chart_1,
            fill_opacity=0.14,
            stroke_color=THEME.chart_1,
            stroke_width=3.0,
        )
        handle = Line(
            lens.get_center() + np.array([0.27, -0.27, 0.0]),
            lens.get_center() + np.array([0.58, -0.58, 0.0]),
            color=THEME.chart_1,
            stroke_width=4.2,
        )
        ver_t = mono("✓ / ✗", font_size=13.5, color=THEME.fg, weight="BOLD").move_to(lens.get_center())
        mag = VGroup(lens, handle, ver_t)
        diag2 = VGroup(src_grp, mag).arrange(RIGHT, buff=0.26).move_to(c2_center)

        # --- Diagram 3: Allow "I don't know" (Flat bars + threshold line + IDK pill) ---
        mini_bars = VGroup()
        for h in (0.34, 0.30, 0.27, 0.24):
            b = RoundedRectangle(
                width=0.28,
                height=h,
                corner_radius=0.05,
                fill_color=THEME.chart_3,
                fill_opacity=0.85,
                stroke_width=0,
            )
            mini_bars.add(b)
        mini_bars.arrange(RIGHT, buff=0.12, aligned_edge=DOWN)
        mini_bars.move_to(c3_center + DOWN * 0.32)

        thresh_y = mini_bars.get_top()[1] + 0.24
        thresh_line = DashedLine(
            np.array([c3_center[0] - 1.35, thresh_y, 0.0]),
            np.array([c3_center[0] + 1.35, thresh_y, 0.0]),
            color=THEME.chart_4,
            stroke_width=2.0,
            dash_length=0.1,
        )
        thresh_lbl = body(self.t("s3_thresh"), font_size=12.5, color=THEME.chart_4, weight="SEMIBOLD")
        thresh_lbl.next_to(thresh_line, RIGHT, buff=0.0).shift(UP * 0.18 + LEFT * 0.42)

        idk_chip = self._small_chip(self.t("s3_idk"), THEME.chart_4, font_size=14.5, pad_x=0.2, pad_y=0.09)
        idk_chip.move_to(np.array([c3_center[0], thresh_y + 0.56, 0.0]))
        diag3 = VGroup(mini_bars, thresh_line, thresh_lbl, idk_chip)

        with self.speak(self.t("vo8"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(s1_shell, shift=UP * 0.2), run_time=0.75)
            self.play(
                FadeIn(doc_icon, shift=RIGHT * 0.15),
                GrowArrow(rag_arr),
                FadeIn(llm_icon, shift=LEFT * 0.15),
                run_time=1.0,
            )

        with self.speak(self.t("vo9"), pad_after=0.5):
            self.play(FadeIn(s2_shell, shift=UP * 0.2), run_time=0.7)
            self.play(FadeIn(src_grp), FadeIn(mag, scale=0.88), run_time=0.85)
            self.wait(0.45)
            self.play(FadeIn(s3_shell, shift=UP * 0.2), run_time=0.7)
            self.play(
                LaggedStart(*[FadeIn(b, shift=UP * 0.15) for b in mini_bars], lag_ratio=0.12),
                Create(thresh_line),
                FadeIn(thresh_lbl),
                run_time=0.9,
            )
            self.play(FadeIn(idk_chip, shift=UP * 0.15), run_time=0.65)

        self._act4_objects = VGroup(shells, diag1, diag2, diag3)

    # ------------------------------------------------------------------
    # ACT 5: Takeaway Formula + CTA to Interactive Lab Above
    # ------------------------------------------------------------------
    def _act5_takeaway_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        pill_l = word_pill(self.t("formula_l"), accent=THEME.primary, font_size=26, pad_x=0.38, pad_y=0.18)
        neq = heading("≠", font_size=40, color=THEME.chart_8, weight="BOLD")
        pill_r = word_pill(self.t("formula_r"), accent=THEME.chart_2, font_size=26, pad_x=0.38, pad_y=0.18)
        formula_inner = VGroup(pill_l, neq, pill_r).arrange(RIGHT, buff=0.45)
        formula_box = ui_card(
            width=max(9.2, formula_inner.width + 0.9),
            height=1.34,
            stroke_color=THEME.border,
            stroke_width=1.6,
        )
        formula_box.move_to(UP * 1.25)
        formula_inner.move_to(formula_box.get_center())
        formula_group = VGroup(formula_box, formula_inner)

        cta_up = heading("↑", font_size=26, color=THEME.primary, weight="BOLD")
        cta_title = heading(self.t("cta_title"), font_size=27, color=THEME.fg)
        cta_hdr = VGroup(cta_up, cta_title).arrange(RIGHT, buff=0.2)
        cta_sub = body(self.t("cta_sub"), font_size=19.5, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_hdr, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(10.0, cta_txt.width + 1.1),
            height=1.62,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(DOWN * 0.88)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.8) as vo:
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(formula_group, shift=UP * 0.2), run_time=0.9)
            self.play(Indicate(neq, color=THEME.chart_8, scale_factor=1.22), run_time=0.7)
            self.wait(max(0.3, vo.remaining - 3.0))
            self.play(FadeIn(cta_group, shift=UP * 0.22), run_time=0.9)

        self.wait(0.6)
        self.play(FadeOut(formula_group, cta_group, self.chapter), run_time=0.7)
