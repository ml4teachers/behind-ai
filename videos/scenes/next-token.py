"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/next-token.

Structure (5 acts, ~95s):
- Act 1: Title + "One token at a time" — live growing sentence with pulsing cursor.
- Act 2: Horizontal Top-5 probability distribution + 50,000+ long tail, Sky highlight.
- Act 3: Animated Temperature slider (T = 0.1 sharp spike vs. T = 1.2 flat & creative).
- Act 4: Autoregressive feedback loop — append, recompute, pick, repeat until stop.
- Act 5: Why this single loop explains both fluency and slips + CTA to lab above.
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
    UP,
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
    ManimColor,
    MoveAlongPath,
    Polygon,
    RoundedRectangle,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    interpolate_color,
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

SCENE_CLASS = "NextTokenExplainer"
POSTER_AT = {"de": 61.5, "en": 61.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "Next-Token-Prediction",
        "subtitle": "Wie ein Sprachmodell Wort für Wort Text erzeugt",
        # Act 1
        "ch1": "01  ·  Ein Token nach dem anderen",
        "plan_badge": "Kein fertiger Entwurf im Voraus",
        "prompt_hdr": "Sprachmodell schreibt live",
        "tok_counter": "Token",
        "s1_t1": "Gelb",
        "s1_t2": "ist",
        "s1_t3": "eine",
        "s1_t4": "warme",
        "s1_t5": "Farbe",
        "s1_t6": "wie",
        "s1_t7": "die",
        "s1_t8": "Sonne.",
        "ctx_caption": "Bisheriger Kontext  →  genau 1 nächstes Token",
        "vo1": (
            "Wenn eine KI einen ganzen Absatz schreibt, wirkt es, als hätte sie den Text "
            "vorher komplett geplant. In Wahrheit tut sie nur eines: "
            "Sie sagt immer genau das nächste Token voraus."
        ),
        "vo2": (
            "Kein geheimer Entwurf im Hintergrund, kein Blick nach vorn. "
            "Nur der bisherige Text – und die eine Frage: Welches Token passt jetzt am besten?"
        ),
        # Act 2
        "ch2": "02  ·  Wahrscheinlichkeiten",
        "seed_text": "Gelb ist eine",
        "chart_title": "Top-5-Kandidaten",
        "chart_sum": "∑ = 100.0%",
        "cand_1": "Farbe",
        "cand_2": "warme",
        "cand_3": "helle",
        "cand_4": "sonnige",
        "cand_5": "leuchtende",
        "cand_rest": "… 50 000+ weitere",
        "vocab_num": "50 000+",
        "vocab_sub": "mögliche Tokens\nim Vokabular",
        "split_top": "Top 5:  95.0%",
        "split_rest": "Rest:   5.0%",
        "chosen_badge": "Gewählt",
        "vo3": (
            "Für diesen nächsten Platz bewertet das Modell sein gesamtes Vokabular: "
            "über fünfzigtausend mögliche Tokens. Jedes bekommt eine genaue Wahrscheinlichkeit."
        ),
        "vo4": (
            "Nur eine Handvoll ist wirklich wahrscheinlich – der riesige Rest liegt nahe bei null. "
            "Meist liegt ein klarer Favorit vorn, wie hier das Token Farbe."
        ),
        # Act 3
        "ch3": "03  ·  Temperatur",
        "temp_label": "Temperatur",
        "temp_low_tag": "Verlässlich & vorhersehbar",
        "temp_mid_tag": "Ausgewogen",
        "temp_high_tag": "Kreativ & vielfältig",
        "temp_chart_hdr": "Verteilung der Top-5-Tokens",
        "sampled_badge": "Zufällig gezogen (#4)",
        "vo5": (
            "Aber muss das Modell immer das wahrscheinlichste Token nehmen? "
            "Nein – genau das steuert die Temperatur. "
            "Bei tiefer Temperatur von null Komma eins schiesst fast die ganze Masse auf Platz eins."
        ),
        "vo6": (
            "Drehen wir die Temperatur auf eins Komma zwei, wird die Verteilung flacher. "
            "Auch Platz drei oder vier bekommen echte Chancen – und der Zufall zieht etwa sonnige. "
            "Der Text wird kreativer."
        ),
        # Act 4
        "ch4": "04  ·  Die Endlosschleife",
        "loop_hdr": "Aktueller Text",
        "model_title": "Sprachmodell",
        "model_sub": "rechnet alles neu",
        "pred_title": "Nächstes Token",
        "arrow_in": "Kontext",
        "arrow_mid": "P(Token)",
        "arrow_up": "+1 Token",
        "loop_footer": "Token anhängen  →  neu rechnen  →  nächstes wählen  →  wiederholen",
        "stop_tok": "STOP",
        "step1_a": "Farbe",
        "step1_b": "warme",
        "step1_c": "sonnige",
        "step2_a": "Farbe,",
        "step2_b": "Art",
        "step2_c": "Wahl",
        "step3_a": "die",
        "step3_b": "und",
        "step3_c": "für",
        "step4_a": "leuchtet.",
        "step4_b": "strahlt.",
        "step4_c": "wärmt.",
        "vo7": (
            "Doch ein einzelnes Token macht noch keinen Satz. "
            "Deshalb startet sofort eine Schleife: Das gewählte Token rutscht hinten in den Text "
            "und fliesst komplett zurück ins Modell."
        ),
        "vo8": (
            "Schritt für Schritt entsteht so ein ganzer Satz: erst sonnige, dann Farbe, "
            "dann die, dann leuchtet. Bei jedem Token rechnet das Modell neu – "
            "bis es das Stopp-Token wählt."
        ),
        # Act 5
        "ch5": "05  ·  Stärke & Grenze",
        "good_title": "Stärke: Flüssige Sprache",
        "good_note": "Jedes Token passt nahtlos zum Kontext",
        "good_band": "plausibler Pfad",
        "bad_title": "Grenze: Kein Zurück",
        "bad_note": "Ein Ausreisser lenkt alle nächsten Schritte ab",
        "bad_lock": "festgelegt",
        "bad_slip": "Ausreisser",
        "vo9": (
            "Diese eine Schleife erklärt beides: warum Sprachmodelle so flüssig und kreativ "
            "formulieren – und warum sie sich manchmal verrennen. "
            "Denn ein einmal gesetztes Token kann das Modell nicht mehr zurücknehmen."
        ),
        "cta_title": "Probier es oben selbst aus",
        "cta_sub": "Wähle eigene Tokens oder dreh am Temperatur-Regler.",
        "cta_chip1": "Gelb ist eine …",
        "cta_chip2": "T = 0.1 ↔ 1.2",
        "cta_chip3": "Zufall wählen",
        "vo10": (
            "Probier es oben direkt selbst aus: Klick dich Token für Token durch einen Satz, "
            "dreh am Temperatur-Regler – und sieh live, wie aus Wahrscheinlichkeiten Sprache wird."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "Next-Token Prediction",
        "subtitle": "How a language model writes text word by word",
        # Act 1
        "ch1": "01  ·  One Token at a Time",
        "plan_badge": "No hidden outline planned ahead",
        "prompt_hdr": "Language model writing live",
        "tok_counter": "Token",
        "s1_t1": "Yellow",
        "s1_t2": "is",
        "s1_t3": "a",
        "s1_t4": "warm",
        "s1_t5": "color",
        "s1_t6": "like",
        "s1_t7": "the",
        "s1_t8": "sun.",
        "ctx_caption": "Context so far  →  just 1 next token",
        "vo1": (
            "When an AI writes a whole paragraph, it feels like it planned the text in advance. "
            "In reality, it does only one thing: it predicts just one next token at a time."
        ),
        "vo2": (
            "No hidden outline in the background, no looking ahead. "
            "Only the text so far — and one question: which token fits best right now?"
        ),
        # Act 2
        "ch2": "02  ·  Probabilities",
        "seed_text": "Yellow is a",
        "chart_title": "Top 5 Candidates",
        "chart_sum": "∑ = 100.0%",
        "cand_1": "color",
        "cand_2": "warm",
        "cand_3": "bright",
        "cand_4": "sunny",
        "cand_5": "vibrant",
        "cand_rest": "… 50,000+ others",
        "vocab_num": "50,000+",
        "vocab_sub": "possible tokens\nin vocabulary",
        "split_top": "Top 5:  95.0%",
        "split_rest": "Rest:    5.0%",
        "chosen_badge": "Chosen",
        "vo3": (
            "For that single next slot, the model scores its entire vocabulary: "
            "over fifty thousand possible tokens. Every single one gets an exact probability."
        ),
        "vo4": (
            "Only a small handful is truly likely — the vast rest sits near zero. "
            "Usually one frontrunner leads the pack, like the token color right here."
        ),
        # Act 3
        "ch3": "03  ·  Temperature",
        "temp_label": "Temperature",
        "temp_low_tag": "Reliable & predictable",
        "temp_mid_tag": "Balanced",
        "temp_high_tag": "Creative & diverse",
        "temp_chart_hdr": "Top 5 Token Distribution",
        "sampled_badge": "Sampled (#4)",
        "vo5": (
            "Does the model always have to pick the most likely token? "
            "No — that's what temperature controls. "
            "At a low temperature of zero point one, almost all probability spikes onto rank one."
        ),
        "vo6": (
            "Raise temperature to one point two, and the distribution flattens out. "
            "Now rank three and four have real chances too — and sampling can pick sunny. "
            "The text becomes more creative."
        ),
        # Act 4
        "ch4": "04  ·  The Feedback Loop",
        "loop_hdr": "Current Text",
        "model_title": "Language Model",
        "model_sub": "recomputes fresh",
        "pred_title": "Next Token",
        "arrow_in": "Context",
        "arrow_mid": "P(Token)",
        "arrow_up": "+1 Token",
        "loop_footer": "append token  →  recompute  →  pick next  →  repeat",
        "stop_tok": "STOP",
        "step1_a": "color",
        "step1_b": "warm",
        "step1_c": "sunny",
        "step2_a": "color",
        "step2_b": "shade",
        "step2_c": "hue",
        "step3_a": "that",
        "step3_b": "with",
        "step3_c": "and",
        "step4_a": "shines.",
        "step4_b": "glows.",
        "step4_c": "warms.",
        "vo7": (
            "Of course, one token doesn't make a sentence. "
            "So a feedback loop kicks in right away: the chosen token slides onto the end "
            "and the full text feeds right back into the model."
        ),
        "vo8": (
            "Step by step, a full sentence emerges: first sunny, then color, "
            "then that, then shines. At every token the model recomputes from scratch — "
            "until it picks a stop token."
        ),
        # Act 5
        "ch5": "05  ·  Power & Limits",
        "good_title": "Strength: Fluent Writing",
        "good_note": "Every token fits seamlessly with the context",
        "good_band": "plausible path",
        "bad_title": "Limit: No Undo",
        "bad_note": "One off-track token steers every next step",
        "bad_lock": "locked in",
        "bad_slip": "slip",
        "vo9": (
            "This single loop explains both sides: why language models write so fluently "
            "and creatively — and why they sometimes go off track. "
            "Once a token is written, the model cannot take it back."
        ),
        "cta_title": "Try it yourself right above",
        "cta_sub": "Pick tokens by hand or slide the temperature live.",
        "cta_chip1": "Yellow is a …",
        "cta_chip2": "T = 0.1 ↔ 1.2",
        "cta_chip3": "Pick randomly",
        "vo10": (
            "Try it yourself right above: step through a sentence token by token, "
            "move the temperature slider — and watch probabilities turn into language live."
        ),
    },
}


def _softmax_temp(logits: np.ndarray, temperature: float) -> np.ndarray:
    """Compute exact softmax(logits / T) safely."""
    t_safe = max(temperature, 0.04)
    scaled = logits / t_safe
    scaled = scaled - np.max(scaled)
    exps = np.exp(scaled)
    return exps / np.sum(exps)


class NextTokenExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /next-token (~95s)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_live_cursor()
        self._act2_probability_bars()
        self._act3_temperature_slider()
        self._act4_autoregressive_loop()
        self._act5_brilliance_slips_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + "One token at a time" live growing sentence
    # ------------------------------------------------------------------
    def _act1_title_and_live_cursor(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=56, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=27, color=THEME.muted_fg)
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

        # Top badge: "No hidden outline"
        plan_txt = body(self.t("plan_badge"), font_size=18, color=THEME.chart_8, weight="MEDIUM")
        plan_dot = Dot(radius=0.06, color=THEME.chart_8)
        plan_inner = VGroup(plan_dot, plan_txt).arrange(RIGHT, buff=0.14)
        plan_pill = RoundedRectangle(
            width=plan_inner.width + 0.52,
            height=0.48,
            corner_radius=0.24,
            fill_color=THEME.card,
            fill_opacity=0.98,
            stroke_color=THEME.chart_8,
            stroke_width=1.4,
        )
        plan_pill.move_to(UP * 2.15)
        plan_inner.move_to(plan_pill.get_center())
        plan_badge = VGroup(plan_pill, plan_inner)

        # Main live-writing editor card
        editor = ui_card(width=11.4, height=2.55, corner_radius=0.24, stroke_color=THEME.border)
        editor.move_to(UP * 0.1)

        ed_hdr = body(self.t("prompt_hdr"), font_size=17, color=THEME.muted_fg, weight="MEDIUM")
        ed_hdr.next_to(editor.get_top(), DOWN, buff=0.24).align_to(editor.get_left(), LEFT).shift(RIGHT * 0.42)

        ed_div = Line(
            editor.get_left() + RIGHT * 0.42,
            editor.get_right() + LEFT * 0.42,
            color=THEME.border,
            stroke_width=1.1,
        )
        ed_div.set_y(ed_hdr.get_bottom()[1] - 0.18)
        ed_div.set_x(editor.get_x())

        # Token counter badge at top-right of editor
        counter_lbl = mono(f"{self.t('tok_counter')} 0 / 8", font_size=16, color=THEME.primary)
        counter_lbl.align_to(editor.get_right() + LEFT * 0.42, RIGHT).align_to(ed_hdr, DOWN)

        # Build the 8 tokens in a clean horizontal row
        tok_keys = [f"s1_t{i}" for i in range(1, 9)]
        tok_colors = [
            THEME.chart_1, THEME.chart_1, THEME.chart_1,
            THEME.primary, THEME.primary, THEME.chart_2, THEME.chart_2, THEME.chart_2,
        ]
        tok_pills = VGroup()
        for k, col in zip(tok_keys, tok_colors):
            p = word_pill(self.t(k), accent=col, font_size=24, pad_x=0.20, pad_y=0.12)
            tok_pills.add(p)
        tok_pills.arrange(RIGHT, buff=0.14)
        # Ensure it fits comfortably inside the 11.4 card with room for cursor
        max_row_w = 9.4
        if tok_pills.width > max_row_w:
            tok_pills.scale(max_row_w / tok_pills.width)
        row_y = ed_div.get_y() - 0.85
        tok_pills.align_to(editor.get_left() + RIGHT * 0.46, LEFT).set_y(row_y)

        # Glowing next-token slot [ ? ] + pulsing Sky cursor
        q_txt = heading("?", font_size=26, color=THEME.primary, weight="BOLD")
        q_box = RoundedRectangle(
            width=0.72,
            height=tok_pills[0].height,
            corner_radius=0.16,
            fill_color=THEME.primary,
            fill_opacity=0.14,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        q_txt.move_to(q_box.get_center())
        cursor_bar = RoundedRectangle(
            width=0.06,
            height=tok_pills[0].height * 0.72,
            corner_radius=0.03,
            fill_color=THEME.primary,
            fill_opacity=1.0,
            stroke_width=0,
        )
        q_slot = VGroup(q_box, q_txt)
        q_slot.move_to([tok_pills[0].get_x(), row_y, 0])
        cursor_bar.next_to(q_slot, LEFT, buff=0.10)

        with self.speak(self.t("vo1"), pad_after=0.3) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(plan_badge, shift=DOWN * 0.15),
                FadeIn(editor, ed_hdr, ed_div, counter_lbl, q_slot, cursor_bar),
                run_time=0.8,
            )
            # Grow sentence token by token, sliding the pulsing cursor slot
            step_time = max(0.32, min(0.55, (vo.remaining - 0.6) / len(tok_pills)))
            for idx, pill in enumerate(tok_pills):
                new_counter = mono(
                    f"{self.t('tok_counter')} {idx + 1} / 8", font_size=16, color=THEME.primary
                ).move_to(counter_lbl.get_center())
                new_counter.align_to(editor.get_right() + LEFT * 0.42, RIGHT)
                next_x = (
                    tok_pills[idx + 1].get_x()
                    if idx + 1 < len(tok_pills)
                    else pill.get_right()[0] + 0.68
                )
                self.play(
                    FadeIn(pill, shift=UP * 0.12),
                    q_slot.animate.set_x(next_x),
                    cursor_bar.animate.set_x(next_x - q_slot.width / 2 - 0.12),
                    Transform(counter_lbl, new_counter),
                    run_time=step_time,
                    rate_func=smooth,
                )

        # VO 2: Focus down onto the 3-token context ("Gelb ist eine" / "Yellow is a") -> [ ? ]
        ctx_txt = body(self.t("ctx_caption"), font_size=21, color=THEME.fg, weight="MEDIUM")
        ctx_card = ui_card(
            width=ctx_txt.width + 0.9,
            height=0.82,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        ctx_card.move_to(DOWN * 2.05)
        ctx_txt.move_to(ctx_card.get_center())
        ctx_callout = VGroup(ctx_card, ctx_txt)

        # Target centered group for first 3 tokens + arrow + glowing [ ? ]
        seed_pills = VGroup(tok_pills[0], tok_pills[1], tok_pills[2])
        tail_pills = VGroup(*tok_pills[3:])

        target_q_x = tok_pills[2].get_right()[0] + 1.35
        ctx_arrow = Arrow(
            [tok_pills[2].get_right()[0] + 0.16, row_y, 0],
            [target_q_x - 0.46, row_y, 0],
            buff=0,
            color=THEME.primary,
            stroke_width=3.2,
            tip_length=0.20,
        )

        ctx_counter = mono(f"{self.t('tok_counter')} 3 → ?", font_size=16, color=THEME.primary)
        ctx_counter.move_to(counter_lbl.get_center())
        ctx_counter.align_to(editor.get_right() + LEFT * 0.42, RIGHT)

        with self.speak(self.t("vo2"), pad_after=0.4):
            self.play(
                FadeOut(tail_pills, shift=RIGHT * 0.2),
                FadeOut(cursor_bar),
                Transform(counter_lbl, ctx_counter),
                q_slot.animate.move_to([target_q_x, row_y, 0]).scale(1.18),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(GrowArrow(ctx_arrow), run_time=0.55)
            # Pulse the question slot cleanly (separate play call, never with FadeIn)
            self.play(Indicate(q_slot, color=THEME.primary, scale_factor=1.12), run_time=0.8)
            self.play(FadeIn(ctx_callout, shift=UP * 0.2), run_time=0.75)

        self._act1_objects = VGroup(
            plan_badge, editor, ed_hdr, ed_div, counter_lbl,
            seed_pills, ctx_arrow, q_slot, ctx_callout,
        )

    # ------------------------------------------------------------------
    # ACT 2: Top-5 Horizontal Probability Bar Chart + 50,000+ Long Tail
    # ------------------------------------------------------------------
    def _act2_probability_bars(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Top context strip matching behind-ai.ch/next-token
        seed_lbl = heading(self.t("seed_text"), font_size=26, color=THEME.fg, weight="SEMIBOLD")
        slot_pill = word_pill("?", accent=THEME.primary, font_size=24, pad_x=0.24, pad_y=0.08, filled=True)
        ctx_inner = VGroup(seed_lbl, slot_pill).arrange(RIGHT, buff=0.28)
        ctx_bar = ui_card(
            width=max(5.4, ctx_inner.width + 0.9),
            height=0.84,
            corner_radius=0.20,
            stroke_color=THEME.primary,
            stroke_width=1.6,
        )
        ctx_bar.move_to(UP * 2.28)
        ctx_inner.move_to(ctx_bar.get_center())
        ctx_header = VGroup(ctx_bar, ctx_inner)

        # Left main card: Horizontal Top-5 bar chart + long-tail row
        chart_card = ui_card(width=7.75, height=4.45, corner_radius=0.22)
        chart_card.move_to(LEFT * 2.0 + DOWN * 0.55)

        c_title = heading(self.t("chart_title"), font_size=22, color=THEME.fg, weight="SEMIBOLD")
        c_title.next_to(chart_card.get_top(), DOWN, buff=0.28).align_to(chart_card.get_left(), LEFT).shift(RIGHT * 0.36)
        c_sum = mono(self.t("chart_sum"), font_size=17, color=THEME.primary)
        c_sum.align_to(chart_card.get_right() + LEFT * 0.36, RIGHT).align_to(c_title, DOWN)
        c_div = Line(
            chart_card.get_left() + RIGHT * 0.36,
            chart_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div.set_y(c_title.get_bottom()[1] - 0.20)
        c_div.set_x(chart_card.get_x())

        candidates = [
            (self.t("cand_1"), 0.44, THEME.primary, False),
            (self.t("cand_2"), 0.23, THEME.chart_1, False),
            (self.t("cand_3"), 0.14, THEME.chart_6, False),
            (self.t("cand_4"), 0.09, THEME.chart_2, False),
            (self.t("cand_5"), 0.05, THEME.chart_4, False),
            (self.t("cand_rest"), 0.05, THEME.muted_fg, True),
        ]

        label_x = chart_card.get_left()[0] + 0.36
        bar_left_x = label_x + 2.42
        bar_max_w = 3.45
        pct_right_x = chart_card.get_right()[0] - 0.36
        first_row_y = c_div.get_y() - 0.44
        row_step = 0.58

        row_groups = VGroup()
        bar_fills = []
        row_centers_y = []

        for idx, (lbl_str, prob, col, is_rest) in enumerate(candidates):
            ry = first_row_y - idx * row_step
            row_centers_y.append(ry)
            lbl = mono(
                lbl_str,
                font_size=14 if is_rest else 18,
                color=THEME.muted_fg if is_rest else THEME.fg,
                weight="NORMAL" if is_rest else "MEDIUM",
            )
            lbl.move_to([label_x + lbl.width / 2, ry, 0])

            track = RoundedRectangle(
                width=bar_max_w,
                height=0.30,
                corner_radius=0.09,
                fill_color=THEME.muted,
                fill_opacity=0.85 if not is_rest else 0.5,
                stroke_width=0,
            )
            track.move_to([bar_left_x + bar_max_w / 2, ry, 0])

            # Scale visually so 44% fills ~85% of bar width, keeping bars bold & legible
            visual_frac = min(1.0, prob / 0.50)
            fill_w = max(0.16, bar_max_w * visual_frac)
            fill = RoundedRectangle(
                width=fill_w,
                height=0.30,
                corner_radius=0.09,
                fill_color=col,
                fill_opacity=0.95 if not is_rest else 0.45,
                stroke_width=0,
            )
            fill.align_to(track, LEFT).set_y(ry)
            bar_fills.append(fill)

            pct = mono(
                f"{prob * 100:4.1f}%",
                font_size=17,
                color=col if not is_rest else THEME.muted_fg,
                weight="BOLD" if idx == 0 else "MEDIUM",
            )
            pct.move_to([pct_right_x - pct.width / 2, ry, 0])

            row_groups.add(VGroup(lbl, track, fill, pct))

        # Subtle dashed separator above the long-tail row
        tail_sep = DashedLine(
            [chart_card.get_left()[0] + 0.36, row_centers_y[4] - 0.29, 0],
            [chart_card.get_right()[0] - 0.36, row_centers_y[4] - 0.29, 0],
            color=THEME.border,
            stroke_width=1.0,
            dash_length=0.10,
        )

        # Right side card: 50,000+ vocabulary & long-tail curve
        info_card = ui_card(width=3.85, height=4.45, corner_radius=0.22)
        info_card.move_to(RIGHT * 4.08 + DOWN * 0.55)

        v_num = heading(self.t("vocab_num"), font_size=36, color=THEME.primary)
        v_num.next_to(info_card.get_top(), DOWN, buff=0.34).set_x(info_card.get_x())
        v_sub_lines = [body(line, font_size=17, color=THEME.muted_fg) for line in self.t("vocab_sub").split("\n")]
        v_sub = VGroup(*v_sub_lines).arrange(DOWN, buff=0.08)
        v_sub.next_to(v_num, DOWN, buff=0.14).set_x(info_card.get_x())

        i_div = Line(
            info_card.get_left() + RIGHT * 0.32,
            info_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        i_div.set_y(v_sub.get_bottom()[1] - 0.24)
        i_div.set_x(info_card.get_x())

        # Mini long-tail probability distribution visual (14 vertical micro-bars)
        mini_heights = [1.05, 0.58, 0.36, 0.23, 0.14, 0.08, 0.06, 0.05, 0.04, 0.04, 0.03, 0.03, 0.03, 0.03]
        mini_bars = VGroup()
        for idx, h in enumerate(mini_heights):
            col = THEME.primary if idx < 5 else THEME.muted_fg
            op = 0.95 if idx < 5 else 0.42
            mb = RoundedRectangle(
                width=0.15,
                height=h,
                corner_radius=0.04,
                fill_color=col,
                fill_opacity=op,
                stroke_width=0,
            )
            mini_bars.add(mb)
        mini_bars.arrange(RIGHT, buff=0.075, aligned_edge=DOWN)
        mini_bars.next_to(i_div, DOWN, buff=0.30).set_x(info_card.get_x())

        mini_base = Line(
            mini_bars.get_left() + DOWN * 0.05,
            mini_bars.get_right() + DOWN * 0.05,
            color=THEME.border,
            stroke_width=1.2,
        )
        mini_base.set_y(mini_bars.get_bottom()[1] - 0.04)

        split_top = mono(self.t("split_top"), font_size=16, color=THEME.primary, weight="BOLD")
        split_rest = mono(self.t("split_rest"), font_size=16, color=THEME.muted_fg, weight="MEDIUM")
        split_grp = VGroup(split_top, split_rest).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        split_grp.next_to(mini_base, DOWN, buff=0.28).set_x(info_card.get_x())

        # Highlight frame for row #1 ("Farbe" / "color") + "Chosen" pill
        win_frame = RoundedRectangle(
            width=chart_card.width - 0.46,
            height=0.46,
            corner_radius=0.12,
            fill_color=THEME.primary,
            fill_opacity=0.10,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        win_frame.move_to([chart_card.get_x(), row_centers_y[0], 0])

        chosen_pill = word_pill(
            self.t("chosen_badge"), accent=THEME.primary, font_size=16, pad_x=0.20, pad_y=0.08, filled=True
        )
        chosen_pill.move_to([ctx_bar.get_right()[0] + chosen_pill.width / 2 + 0.28, ctx_bar.get_y(), 0])
        # Update context slot to show chosen token
        chosen_slot = word_pill(
            self.t("cand_1"), accent=THEME.primary, font_size=24, pad_x=0.22, pad_y=0.08, filled=True
        )
        chosen_slot.move_to(slot_pill.get_center())
        # Expand ctx_bar cleanly if needed so chosen_slot fits inside
        needed_ctx_w = seed_lbl.width + chosen_slot.width + 1.25
        target_ctx_bar = ui_card(
            width=max(ctx_bar.width, needed_ctx_w),
            height=0.84,
            corner_radius=0.20,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        ).move_to(ctx_bar.get_center())

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(ctx_header, shift=DOWN * 0.15),
                FadeIn(chart_card, c_title, c_sum, c_div),
                FadeIn(info_card, v_num, v_sub, i_div),
                run_time=0.85,
            )
            self.play(
                LaggedStart(*[FadeIn(r, shift=RIGHT * 0.18) for r in row_groups], lag_ratio=0.14),
                FadeIn(tail_sep),
                run_time=1.8,
            )

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(
                LaggedStart(*[FadeIn(b, shift=UP * 0.12) for b in mini_bars], lag_ratio=0.04),
                FadeIn(mini_base, split_grp),
                run_time=1.2,
            )
            self.wait(0.6)
            # Highlight winning candidate #1 in Sky and pop it into the top context bar
            target_seed = seed_lbl.copy()
            target_slot = chosen_slot.copy()
            VGroup(target_seed, target_slot).arrange(RIGHT, buff=0.26).move_to(target_ctx_bar.get_center())
            chosen_pill.next_to(target_ctx_bar, RIGHT, buff=0.25)

            self.play(
                FadeIn(win_frame),
                Transform(ctx_bar, target_ctx_bar),
                Transform(seed_lbl, target_seed),
                Transform(slot_pill, target_slot),
                FadeIn(chosen_pill, shift=LEFT * 0.15),
                run_time=1.0,
                rate_func=smooth,
            )
            self.play(Indicate(slot_pill, color=THEME.primary, scale_factor=1.08), run_time=0.7)

        self._act2_objects = VGroup(
            ctx_header, chosen_pill,
            chart_card, c_title, c_sum, c_div, row_groups, tail_sep, win_frame,
            info_card, v_num, v_sub, i_div, mini_bars, mini_base, split_grp,
        )

    # ------------------------------------------------------------------
    # ACT 3: Animated Temperature Slider (T = 0.1 spike vs. T = 1.2 flat)
    # ------------------------------------------------------------------
    def _act3_temperature_slider(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        temp_tracker = ValueTracker(1.0)
        # Base logits chosen so T=0.1 -> 97.7% sharp spike, T=1.2 -> 33.1/24.1/17.9/14.2/10.7% flat!
        logits = np.array([2.40, 2.02, 1.66, 1.38, 1.05])

        # Top slider control card
        slider_card = ui_card(width=11.6, height=1.42, corner_radius=0.22)
        slider_card.move_to(UP * 1.92)

        t_title = heading(self.t("temp_label"), font_size=22, color=THEME.fg, weight="SEMIBOLD")
        t_title.move_to([slider_card.get_left()[0] + 0.42 + t_title.width / 2, slider_card.get_y() + 0.30, 0])

        # Slider geometry inside slider_card
        sl_left_x = slider_card.get_left()[0] + 0.42
        sl_right_x = slider_card.get_right()[0] - 4.05
        sl_w = sl_right_x - sl_left_x
        sl_y = slider_card.get_y() - 0.24

        sl_track = RoundedRectangle(
            width=sl_w,
            height=0.14,
            corner_radius=0.07,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_width=0,
        )
        sl_track.move_to([(sl_left_x + sl_right_x) / 2, sl_y, 0])

        # Tick marks at 0.1, 1.0, 1.2, 2.0
        ticks_grp = VGroup()
        for val in (0.1, 1.0, 1.2, 2.0):
            tx = sl_left_x + (val / 2.0) * sl_w
            tk = Line([tx, sl_y - 0.11, 0], [tx, sl_y - 0.20, 0], color=THEME.border, stroke_width=1.4)
            tl = mono(f"{val:.1f}", font_size=12, color=THEME.muted_fg)
            tl.move_to([tx, sl_y - 0.32, 0])
            ticks_grp.add(tk, tl)

        def temp_color(t_val: float):
            alpha = float(np.clip((t_val - 0.25) / 0.85, 0.0, 1.0))
            return interpolate_color(ManimColor(THEME.primary), ManimColor(THEME.chart_3), alpha)

        # Tiny text cache so identical strings copy cleanly without redundant Pango rendering
        txt_cache: dict[tuple[str, str, int], VMobject] = {}

        def cached_mono(key: str, s: str, size: int, color_hex: str, weight: str = "BOLD") -> VMobject:
            ck = (f"{key}:{color_hex}:{weight}", s, size)
            if ck not in txt_cache:
                txt_cache[ck] = mono(s, font_size=size, color=color_hex, weight=weight)
            return txt_cache[ck].copy()

        sl_fill = always_redraw(lambda: (
            RoundedRectangle(
                width=max(0.14, float(np.clip(temp_tracker.get_value() / 2.0, 0.0, 1.0)) * sl_w),
                height=0.14,
                corner_radius=0.07,
                fill_color=temp_color(temp_tracker.get_value()),
                fill_opacity=1.0,
                stroke_width=0,
            ).align_to(sl_track, LEFT).set_y(sl_y)
        ))

        sl_knob = always_redraw(lambda: (
            Circle(
                radius=0.17,
                fill_color=temp_color(temp_tracker.get_value()),
                fill_opacity=1.0,
                stroke_color=THEME.fg,
                stroke_width=2.4,
            ).move_to([
                sl_left_x + float(np.clip(temp_tracker.get_value() / 2.0, 0.0, 1.0)) * sl_w,
                sl_y,
                0,
            ])
        ))

        readout_x = slider_card.get_right()[0] - 2.05

        def make_readout() -> VGroup:
            tv = temp_tracker.get_value()
            col = temp_color(tv).to_hex()
            t_str = f"T = {tv:.1f}"
            num_txt = cached_mono("tread", t_str, 26, col, "BOLD")
            num_txt.move_to([readout_x, slider_card.get_y() + 0.25, 0])

            if tv <= 0.35:
                tag_str = self.t("temp_low_tag")
            elif tv >= 0.95:
                tag_str = self.t("temp_high_tag")
            else:
                tag_str = self.t("temp_mid_tag")
            tag_txt = body(tag_str, font_size=15, color=col, weight="MEDIUM")
            tag_box = RoundedRectangle(
                width=max(2.95, tag_txt.width + 0.44),
                height=0.42,
                corner_radius=0.21,
                fill_color=col,
                fill_opacity=0.14,
                stroke_color=col,
                stroke_width=1.4,
            )
            tag_box.move_to([readout_x, slider_card.get_y() - 0.26, 0])
            tag_txt.move_to(tag_box.get_center())
            return VGroup(num_txt, tag_box, tag_txt)

        sl_readout = always_redraw(make_readout)

        # Bottom chart card: Live Top-5 bars responding to Temperature
        bar_card = ui_card(width=11.6, height=4.05, corner_radius=0.22)
        bar_card.move_to(DOWN * 1.05)

        b_hdr = heading(self.t("temp_chart_hdr"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        b_hdr.next_to(bar_card.get_top(), DOWN, buff=0.26).align_to(bar_card.get_left(), LEFT).shift(RIGHT * 0.42)

        b_seed = mono(f'"{self.t("seed_text")} …"', font_size=16, color=THEME.muted_fg)
        b_seed.align_to(bar_card.get_right() + LEFT * 0.42, RIGHT).align_to(b_hdr, DOWN)

        b_div = Line(
            bar_card.get_left() + RIGHT * 0.42,
            bar_card.get_right() + LEFT * 0.42,
            color=THEME.border,
            stroke_width=1.1,
        )
        b_div.set_y(b_hdr.get_bottom()[1] - 0.18)
        b_div.set_x(bar_card.get_x())

        tok_names = [self.t(f"cand_{i}") for i in range(1, 6)]
        tok_cols = [THEME.primary, THEME.chart_1, THEME.chart_6, THEME.chart_2, THEME.chart_4]

        lbl_x = bar_card.get_left()[0] + 0.44
        trk_left_x = lbl_x + 2.52
        trk_w = 6.90
        pct_r_x = bar_card.get_right()[0] - 0.42
        row0_y = b_div.get_y() - 0.44
        r_step = 0.62

        static_rows = VGroup()
        dyn_bars = []
        dyn_pcts = []
        row_ys = []

        for idx, (name, col) in enumerate(zip(tok_names, tok_cols)):
            ry = row0_y - idx * r_step
            row_ys.append(ry)

            rk = mono(f"#{idx + 1}", font_size=15, color=THEME.muted_fg)
            rk.move_to([lbl_x + 0.18, ry, 0])

            nm = mono(name, font_size=19, color=THEME.fg, weight="MEDIUM")
            nm.move_to([lbl_x + 0.56 + nm.width / 2, ry, 0])

            trk = RoundedRectangle(
                width=trk_w,
                height=0.34,
                corner_radius=0.10,
                fill_color=THEME.muted,
                fill_opacity=0.85,
                stroke_width=0,
            )
            trk.move_to([trk_left_x + trk_w / 2, ry, 0])
            static_rows.add(rk, nm, trk)

            def make_bar(i=idx, c=col, y_pos=ry):
                p = float(_softmax_temp(logits, temp_tracker.get_value())[i])
                w = max(0.08, trk_w * p)
                cr = min(0.10, w / 2.2)
                bar = RoundedRectangle(
                    width=w,
                    height=0.34,
                    corner_radius=cr,
                    fill_color=c,
                    fill_opacity=0.95 if p > 0.01 else 0.35,
                    stroke_width=0,
                )
                bar.move_to([trk_left_x + w / 2, y_pos, 0])
                return bar

            def make_pct(i=idx, c=col, y_pos=ry):
                p = float(_softmax_temp(logits, temp_tracker.get_value())[i])
                s = f"{p * 100:4.1f}%"
                t_mobj = cached_mono(f"p{i}", s, 18, c if p >= 0.05 else THEME.muted_fg, "BOLD" if p >= 0.12 else "MEDIUM")
                t_mobj.move_to([pct_r_x - t_mobj.width / 2, y_pos, 0])
                return t_mobj

            dyn_bars.append(always_redraw(make_bar))
            dyn_pcts.append(always_redraw(make_pct))

        # Sampling highlight frame that scans and lands on Rank #4 ("sonnige" / "sunny")
        scan_frame = RoundedRectangle(
            width=bar_card.width - 0.52,
            height=0.50,
            corner_radius=0.13,
            fill_color=THEME.chart_3,
            fill_opacity=0.11,
            stroke_color=THEME.chart_3,
            stroke_width=2.2,
        )
        scan_frame.move_to([bar_card.get_x(), row_ys[0], 0])

        sampled_pill = word_pill(
            self.t("sampled_badge"), accent=THEME.chart_3, font_size=16, pad_x=0.22, pad_y=0.07, filled=True
        )
        # Place sampled_pill cleanly inside the right side of the Rank #4 track (bar only fills ~14.2%)
        sampled_pill.move_to([trk_left_x + trk_w * 0.62, row_ys[3], 0])

        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(slider_card, t_title, sl_track, ticks_grp, sl_fill, sl_knob, sl_readout),
                FadeIn(bar_card, b_hdr, b_seed, b_div, static_rows, *dyn_bars, *dyn_pcts),
                run_time=1.0,
            )
            self.wait(0.8)
            # Slide Temperature down to T = 0.1 -> dramatic sharp spike onto Rank #1!
            self.play(temp_tracker.animate.set_value(0.1), run_time=2.2, rate_func=smooth)

        with self.speak(self.t("vo6"), pad_after=0.5):
            # Slide Temperature up to T = 1.2 -> bars flatten smoothly!
            self.play(temp_tracker.animate.set_value(1.2), run_time=2.5, rate_func=smooth)
            self.wait(0.6)
            # Show random sampling landing on Rank #4!
            self.play(FadeIn(scan_frame), run_time=0.28)
            for target_r in (1, 2, 3):
                self.play(scan_frame.animate.set_y(row_ys[target_r]), run_time=0.28, rate_func=smooth)
            self.play(FadeIn(sampled_pill, shift=LEFT * 0.18), run_time=0.55)
            self.play(Indicate(sampled_pill, color=THEME.chart_3, scale_factor=1.08), run_time=0.65)

        # Clear updaters cleanly before fading out
        for m in (sl_fill, sl_knob, sl_readout, *dyn_bars, *dyn_pcts):
            m.clear_updaters()

        self._act3_objects = VGroup(
            slider_card, t_title, sl_track, ticks_grp, sl_fill, sl_knob, sl_readout,
            bar_card, b_hdr, b_seed, b_div, static_rows, *dyn_bars, *dyn_pcts,
            scan_frame, sampled_pill,
        )

    # ------------------------------------------------------------------
    # ACT 4: Autoregressive Feedback Loop (step by step)
    # ------------------------------------------------------------------
    def _act4_autoregressive_loop(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Top sentence bar
        sent_card = ui_card(width=11.6, height=1.18, corner_radius=0.22, stroke_color=THEME.border)
        sent_card.move_to(UP * 2.02)

        sent_hdr = kicker(self.t("loop_hdr"), color=THEME.muted_fg)
        sent_hdr.scale(0.82)
        sent_hdr.next_to(sent_card.get_top(), DOWN, buff=0.14).align_to(sent_card.get_left(), LEFT).shift(RIGHT * 0.38)

        seed_mobj = heading(self.t("seed_text"), font_size=24, color=THEME.fg, weight="SEMIBOLD")
        seed_mobj.align_to(sent_card.get_left() + RIGHT * 0.38, LEFT).set_y(sent_card.get_y() - 0.14)

        # Left card: Language Model box with stylized mini neural layers
        model_card = ui_card(
            width=4.0, height=2.45, corner_radius=0.22, stroke_color=THEME.primary, stroke_width=1.8
        )
        model_card.move_to(LEFT * 3.45 + DOWN * 0.45)

        m_title = heading(self.t("model_title"), font_size=22, color=THEME.primary, weight="BOLD")
        m_title.next_to(model_card.get_top(), DOWN, buff=0.26).set_x(model_card.get_x())
        m_sub = body(self.t("model_sub"), font_size=15, color=THEME.muted_fg)
        m_sub.next_to(m_title, DOWN, buff=0.08).set_x(model_card.get_x())

        # Mini 3-layer network glyph inside model_card
        layer_xs = [-0.95, 0.0, 0.95]
        layer_counts = [3, 4, 3]
        nodes_by_layer: list[list[Dot]] = []
        net_edges = VGroup()
        net_nodes = VGroup()
        net_cy = model_card.get_y() - 0.42
        for lx, cnt in zip(layer_xs, layer_counts):
            col_nodes: list[Dot] = []
            ys = np.linspace(-0.46, 0.46, cnt)
            for ny in ys:
                d = Dot([model_card.get_x() + lx, net_cy + ny, 0], radius=0.07, color=THEME.primary)
                col_nodes.append(d)
                net_nodes.add(d)
            nodes_by_layer.append(col_nodes)
        for l_a, l_b in zip(nodes_by_layer[:-1], nodes_by_layer[1:]):
            for na in l_a:
                for nb in l_b:
                    net_edges.add(
                        Line(
                            na.get_center(), nb.get_center(),
                            color=THEME.border, stroke_width=1.2, stroke_opacity=0.65
                        )
                    )
        model_group = VGroup(model_card, m_title, m_sub, net_edges, net_nodes)

        # Right card: Mini Top-3 prediction panel
        pred_card = ui_card(width=5.2, height=2.45, corner_radius=0.22, stroke_color=THEME.border)
        pred_card.move_to(RIGHT * 2.85 + DOWN * 0.45)

        p_title = heading(self.t("pred_title"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        p_title.next_to(pred_card.get_top(), DOWN, buff=0.24).align_to(pred_card.get_left(), LEFT).shift(RIGHT * 0.34)
        p_div = Line(
            pred_card.get_left() + RIGHT * 0.34,
            pred_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.1,
        )
        p_div.set_y(p_title.get_bottom()[1] - 0.16)
        p_div.set_x(pred_card.get_x())

        def build_mini_top3(items: list[tuple[str, float, bool]]) -> VGroup:
            grp = VGroup()
            lbl_left = pred_card.get_left()[0] + 0.34
            bar_l = lbl_left + 1.48
            bar_w = 2.18
            pct_r = pred_card.get_right()[0] - 0.32
            y0 = p_div.get_y() - 0.36
            step = 0.52
            for idx, (tok_s, prob, is_win) in enumerate(items):
                ry = y0 - idx * step
                col = THEME.primary if is_win else THEME.muted_fg
                tk = mono(tok_s, font_size=16, color=THEME.primary if is_win else THEME.fg, weight="BOLD" if is_win else "MEDIUM")
                tk.move_to([lbl_left + tk.width / 2, ry, 0])
                tr = RoundedRectangle(
                    width=bar_w, height=0.24, corner_radius=0.07,
                    fill_color=THEME.muted, fill_opacity=0.85, stroke_width=0,
                )
                tr.move_to([bar_l + bar_w / 2, ry, 0])
                fw = max(0.14, bar_w * min(1.0, prob / 0.72))
                fl = RoundedRectangle(
                    width=fw, height=0.24, corner_radius=0.07,
                    fill_color=THEME.primary if is_win else THEME.chart_1,
                    fill_opacity=0.95 if is_win else 0.42, stroke_width=0,
                )
                fl.align_to(tr, LEFT).set_y(ry)
                pc = mono(f"{int(round(prob * 100)):2d}%", font_size=15, color=col, weight="BOLD" if is_win else "MEDIUM")
                pc.move_to([pct_r - pc.width / 2, ry, 0])
                grp.add(VGroup(tk, tr, fl, pc))
            return grp

        steps_data = [
            # (list of (label, prob, is_winner), winner_row_index, winner_color)
            (
                [(self.t("step1_a"), 0.44, False), (self.t("step1_b"), 0.23, False), (self.t("step1_c"), 0.14, True)],
                2, THEME.chart_3,
            ),
            (
                [(self.t("step2_a"), 0.66, True), (self.t("step2_b"), 0.14, False), (self.t("step2_c"), 0.09, False)],
                0, THEME.primary,
            ),
            (
                [(self.t("step3_a"), 0.54, True), (self.t("step3_b"), 0.22, False), (self.t("step3_c"), 0.11, False)],
                0, THEME.chart_2,
            ),
            (
                [(self.t("step4_a"), 0.48, True), (self.t("step4_b"), 0.29, False), (self.t("step4_c"), 0.14, False)],
                0, THEME.chart_1,
            ),
        ]

        # Arrows connecting the closed feedback loop
        arr_down = Arrow(
            [model_card.get_x(), sent_card.get_bottom()[1] - 0.06, 0],
            [model_card.get_x(), model_card.get_top()[1] + 0.06, 0],
            buff=0, color=THEME.muted_fg, stroke_width=3.0, tip_length=0.18,
        )
        lbl_down = body(self.t("arrow_in"), font_size=15, color=THEME.muted_fg, weight="MEDIUM")
        lbl_down.next_to(arr_down, LEFT, buff=0.14)

        arr_mid = Arrow(
            [model_card.get_right()[0] + 0.08, model_card.get_y(), 0],
            [pred_card.get_left()[0] - 0.08, pred_card.get_y(), 0],
            buff=0, color=THEME.primary, stroke_width=3.2, tip_length=0.18,
        )
        lbl_mid = mono(self.t("arrow_mid"), font_size=15, color=THEME.primary, weight="MEDIUM")
        lbl_mid.next_to(arr_mid, UP, buff=0.12)

        arr_up = Arrow(
            [pred_card.get_x(), pred_card.get_top()[1] + 0.06, 0],
            [pred_card.get_x(), sent_card.get_bottom()[1] - 0.06, 0],
            buff=0, color=THEME.chart_2, stroke_width=3.2, tip_length=0.18,
        )
        lbl_up = mono(self.t("arrow_up"), font_size=15, color=THEME.chart_2, weight="BOLD")
        lbl_up.next_to(arr_up, RIGHT, buff=0.14)

        # Bottom summary strip
        foot_txt = body(self.t("loop_footer"), font_size=18, color=THEME.fg, weight="MEDIUM")
        foot_box = ui_card(
            width=foot_txt.width + 0.85,
            height=0.68,
            corner_radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=1.4,
        )
        foot_box.move_to(DOWN * 2.48)
        foot_txt.move_to(foot_box.get_center())
        loop_footer = VGroup(foot_box, foot_txt)

        # Pre-compute destination pills inside sent_card so every step snaps cleanly
        appended_pills = VGroup()
        prev_right = seed_mobj.get_right()[0]
        pill_y = seed_mobj.get_y()
        for items, win_idx, win_col in steps_data:
            win_str = items[win_idx][0]
            p = word_pill(win_str, accent=win_col, font_size=20, pad_x=0.18, pad_y=0.08)
            p.move_to([prev_right + 0.16 + p.width / 2, pill_y, 0])
            prev_right = p.get_right()[0]
            appended_pills.add(p)

        stop_pill = word_pill(
            self.t("stop_tok"), accent=THEME.chart_8, font_size=16, pad_x=0.16, pad_y=0.07, filled=True
        )
        stop_pill.move_to([prev_right + 0.24 + stop_pill.width / 2, pill_y, 0])

        current_top3 = build_mini_top3(steps_data[0][0])

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(sent_card, sent_hdr, seed_mobj),
                FadeIn(model_group, shift=RIGHT * 0.15),
                FadeIn(pred_card, p_title, p_div, current_top3, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.play(
                GrowArrow(arr_down), FadeIn(lbl_down),
                GrowArrow(arr_mid), FadeIn(lbl_mid),
                GrowArrow(arr_up), FadeIn(lbl_up),
                FadeIn(loop_footer, shift=UP * 0.15),
                run_time=1.0,
            )
            # Pulse the feedback loop arrows once to make the cycle unmistakable
            self.play(Indicate(arr_up, color=THEME.chart_2, scale_factor=1.12), run_time=0.65)

        # VO 8: Run all 4 autoregressive steps live!
        landed_pills = VGroup()
        with self.speak(self.t("vo8"), pad_after=0.45):
            for step_idx, (items, win_idx, win_col) in enumerate(steps_data):
                if step_idx > 0:
                    next_top3 = build_mini_top3(items)
                    self.play(
                        LaggedStart(
                            *[Indicate(d, color=THEME.chart_3, scale_factor=1.45) for d in net_nodes],
                            lag_ratio=0.04,
                        ),
                        Transform(current_top3, next_top3, rate_func=smooth),
                        run_time=0.68,
                    )

                # Spawn a glowing token pill at the winning row and fly it along a curved arc into sent_card
                start_pt = current_top3[win_idx].get_center()
                dest_pill = appended_pills[step_idx]
                flying_pill = dest_pill.copy().move_to(start_pt)
                arc_path = ArcBetweenPoints(start_pt, dest_pill.get_center(), angle=-0.45)

                self.play(FadeIn(flying_pill, scale=0.8), run_time=0.24)
                self.play(
                    MoveAlongPath(flying_pill, arc_path),
                    run_time=0.72,
                    rate_func=smooth,
                )
                landed_pills.add(flying_pill)

            # Finally reveal the [ STOP ] token at the end of the completed sentence
            self.play(FadeIn(stop_pill, scale=0.85), run_time=0.55)
            self.play(Indicate(stop_pill, color=THEME.chart_8, scale_factor=1.12), run_time=0.6)

        self._act4_objects = VGroup(
            sent_card, sent_hdr, seed_mobj, landed_pills, stop_pill,
            model_group, pred_card, p_title, p_div, current_top3,
            arr_down, lbl_down, arr_mid, lbl_mid, arr_up, lbl_up,
            loop_footer,
        )

    # ------------------------------------------------------------------
    # ACT 5: Brilliance & Slips (visual trajectory comparison) + CTA
    # ------------------------------------------------------------------
    def _act5_brilliance_slips_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Left card: Strength — smooth fluent trajectory inside plausible corridor
        good_card = ui_card(width=5.6, height=4.15, corner_radius=0.22, stroke_color=THEME.chart_2, stroke_width=1.8)
        good_card.move_to(LEFT * 3.05 + DOWN * 0.18)

        g_title = heading(self.t("good_title"), font_size=22, color=THEME.chart_2, weight="BOLD")
        g_title.next_to(good_card.get_top(), DOWN, buff=0.30).align_to(good_card.get_left(), LEFT).shift(RIGHT * 0.36)
        g_div = Line(
            good_card.get_left() + RIGHT * 0.36,
            good_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.1,
        )
        g_div.set_y(g_title.get_bottom()[1] - 0.20)
        g_div.set_x(good_card.get_x())

        # Plausible corridor polygon inside good_card
        g_cy = good_card.get_y() - 0.05
        g_left = good_card.get_left()[0] + 0.45
        g_right = good_card.get_right()[0] - 0.45
        g_band = Polygon(
            [g_left, g_cy + 0.55, 0],
            [g_right, g_cy + 0.55, 0],
            [g_right, g_cy - 0.55, 0],
            [g_left, g_cy - 0.55, 0],
            fill_color=THEME.chart_2,
            fill_opacity=0.10,
            stroke_color=THEME.chart_2,
            stroke_opacity=0.32,
            stroke_width=1.2,
        )
        g_band_lbl = body(self.t("good_band"), font_size=14, color=THEME.chart_2, weight="MEDIUM")
        g_band_lbl.move_to([good_card.get_x(), g_cy + 0.78, 0])

        g_pts = [
            np.array([g_left + 0.35, g_cy - 0.05, 0]),
            np.array([g_left + 1.55, g_cy + 0.16, 0]),
            np.array([g_left + 2.80, g_cy - 0.10, 0]),
            np.array([g_left + 4.10, g_cy + 0.12, 0]),
        ]
        g_arrows = VGroup(*[
            Arrow(a, b, buff=0.18, color=THEME.chart_2, stroke_width=3.2, tip_length=0.16)
            for a, b in zip(g_pts[:-1], g_pts[1:])
        ])
        g_nodes = VGroup()
        for idx, pt in enumerate(g_pts):
            ring = Circle(
                radius=0.16, fill_color=THEME.chart_2, fill_opacity=0.22,
                stroke_color=THEME.chart_2, stroke_width=2.0,
            ).move_to(pt)
            dot = Dot(pt, radius=0.075, color=THEME.chart_2)
            lbl = mono(f"t{idx + 1}", font_size=13, color=THEME.fg).next_to(ring, DOWN, buff=0.10)
            g_nodes.add(VGroup(ring, dot, lbl))

        g_note = body(self.t("good_note"), font_size=15.5, color=THEME.muted_fg, weight="MEDIUM")
        g_note.next_to(good_card.get_bottom(), UP, buff=0.32).set_x(good_card.get_x())

        # Right card: Limit — one off-track token steers all subsequent steps away
        bad_card = ui_card(width=5.6, height=4.15, corner_radius=0.22, stroke_color=THEME.chart_8, stroke_width=1.8)
        bad_card.move_to(RIGHT * 3.05 + DOWN * 0.18)

        b_title = heading(self.t("bad_title"), font_size=22, color=THEME.chart_8, weight="BOLD")
        b_title.next_to(bad_card.get_top(), DOWN, buff=0.30).align_to(bad_card.get_left(), LEFT).shift(RIGHT * 0.36)
        b_div = Line(
            bad_card.get_left() + RIGHT * 0.36,
            bad_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.1,
        )
        b_div.set_y(b_title.get_bottom()[1] - 0.20)
        b_div.set_x(bad_card.get_x())

        b_cy = bad_card.get_y() + 0.22
        b_left = bad_card.get_left()[0] + 0.45
        b_right = bad_card.get_right()[0] - 0.45
        b_band = Polygon(
            [b_left, b_cy + 0.42, 0],
            [b_right, b_cy + 0.42, 0],
            [b_right, b_cy - 0.36, 0],
            [b_left, b_cy - 0.36, 0],
            fill_color=THEME.chart_2,
            fill_opacity=0.07,
            stroke_color=THEME.border,
            stroke_opacity=0.45,
            stroke_width=1.1,
        )
        # Ghosted dashed "what could have been" line inside corridor
        b_pts = [
            np.array([b_left + 0.35, b_cy + 0.02, 0]),
            np.array([b_left + 1.55, b_cy - 0.65, 0]),  # slip!
            np.array([b_left + 2.80, b_cy - 1.02, 0]),  # steered further off
            np.array([b_left + 4.10, b_cy - 1.24, 0]),
        ]
        ghost_line = DashedLine(
            b_pts[0] + RIGHT * 0.20,
            np.array([b_left + 4.10, b_cy + 0.05, 0]),
            color=THEME.chart_2,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.12,
        )

        b_arrows = VGroup(
            Arrow(b_pts[0], b_pts[1], buff=0.18, color=THEME.chart_3, stroke_width=3.2, tip_length=0.16),
            Arrow(b_pts[1], b_pts[2], buff=0.18, color=THEME.chart_8, stroke_width=3.2, tip_length=0.16),
            Arrow(b_pts[2], b_pts[3], buff=0.18, color=THEME.chart_8, stroke_width=3.2, tip_length=0.16),
        )
        b_cols = [THEME.chart_2, THEME.chart_3, THEME.chart_8, THEME.chart_8]
        b_nodes = VGroup()
        for idx, (pt, col) in enumerate(zip(b_pts, b_cols)):
            ring = Circle(
                radius=0.16, fill_color=col, fill_opacity=0.22,
                stroke_color=col, stroke_width=2.0,
            ).move_to(pt)
            dot = Dot(pt, radius=0.075, color=col)
            b_nodes.add(VGroup(ring, dot))

        slip_tag = word_pill(self.t("bad_slip"), accent=THEME.chart_3, font_size=13, pad_x=0.14, pad_y=0.05)
        slip_tag.next_to(b_nodes[1], DOWN, buff=0.14)

        lock_tag = mono(self.t("bad_lock"), font_size=13, color=THEME.chart_8, weight="BOLD")
        lock_tag.next_to(b_nodes[2], UP, buff=0.14)

        b_note = body(self.t("bad_note"), font_size=15.5, color=THEME.muted_fg, weight="MEDIUM")
        b_note.next_to(bad_card.get_bottom(), UP, buff=0.32).set_x(bad_card.get_x())

        with self.speak(self.t("vo9"), pad_after=0.45):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(good_card, g_title, g_div, g_band, g_band_lbl, g_note, shift=RIGHT * 0.15),
                run_time=0.85,
            )
            self.play(
                LaggedStart(
                    FadeIn(g_nodes[0]), GrowArrow(g_arrows[0]),
                    FadeIn(g_nodes[1]), GrowArrow(g_arrows[1]),
                    FadeIn(g_nodes[2]), GrowArrow(g_arrows[2]),
                    FadeIn(g_nodes[3]),
                    lag_ratio=0.16,
                ),
                run_time=1.35,
            )
            self.play(
                FadeIn(bad_card, b_title, b_div, b_band, ghost_line, b_note, shift=LEFT * 0.15),
                run_time=0.85,
            )
            self.play(
                LaggedStart(
                    FadeIn(b_nodes[0]), GrowArrow(b_arrows[0]),
                    FadeIn(b_nodes[1], slip_tag), GrowArrow(b_arrows[1]),
                    FadeIn(b_nodes[2], lock_tag), GrowArrow(b_arrows[2]),
                    FadeIn(b_nodes[3]),
                    lag_ratio=0.18,
                ),
                run_time=1.65,
            )
            self.play(Indicate(b_nodes[1][0], color=THEME.chart_3, scale_factor=1.3), run_time=0.7)

        comparison_grp = VGroup(
            good_card, g_title, g_div, g_band, g_band_lbl, g_arrows, g_nodes, g_note,
            bad_card, b_title, b_div, b_band, ghost_line, b_arrows, b_nodes, slip_tag, lock_tag, b_note,
        )

        # Final CTA banner connecting directly to the interactive lab above on behind-ai.ch/next-token
        cta_title = heading(self.t("cta_title"), font_size=30, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_chips = VGroup(
            word_pill(self.t("cta_chip1"), accent=THEME.primary, font_size=16, pad_x=0.20, pad_y=0.08),
            word_pill(self.t("cta_chip2"), accent=THEME.chart_3, font_size=16, pad_x=0.20, pad_y=0.08),
            word_pill(self.t("cta_chip3"), accent=THEME.chart_2, font_size=16, pad_x=0.20, pad_y=0.08),
        ).arrange(RIGHT, buff=0.28)
        cta_content = VGroup(cta_title, cta_sub, cta_chips).arrange(DOWN, buff=0.24)
        cta_box = ui_card(
            width=max(9.4, cta_content.width + 1.2),
            height=cta_content.height + 0.9,
            corner_radius=0.24,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_content.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_content)

        with self.speak(self.t("vo10"), pad_after=0.75):
            self.play(
                FadeOut(comparison_grp, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
                rate_func=smooth,
            )
            self.wait(0.8)
            self.play(
                LaggedStart(
                    Indicate(cta_chips[0], color=THEME.primary, scale_factor=1.08),
                    Indicate(cta_chips[1], color=THEME.chart_3, scale_factor=1.08),
                    Indicate(cta_chips[2], color=THEME.chart_2, scale_factor=1.08),
                    lag_ratio=0.35,
                ),
                run_time=1.8,
            )

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
