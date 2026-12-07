"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/rlhf.

Five-act visual explanation matching the interactive RLHF lab on behind-ai.ch/rlhf:
1. Title + why fine-tuning alone isn't enough (fluent != helpful).
2. Pairwise human comparisons generating a preference dataset (A > B).
3. Training the Bradley-Terry Reward Model (live 0.0 -> 1.0 gauge, loss curve, taste weights).
4. The RL feedback loop shifting probability mass toward higher-reward answers.
5. The dark side: Reward Hacking / sycophancy (Sydney vs. Canberra) + safeguards + lab CTA.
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
    Arc,
    Arrow,
    Axes,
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
    MoveAlongPath,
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

SCENE_CLASS = "RLHFExplainer"
POSTER_AT = {"de": 69.5, "en": 70.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "RLHF",
        "subtitle": "Wie KI aus menschlichem Feedback lernt",
        # Act 1
        "ch1": "01  ·  Warum Finetuning nicht reicht",
        "prompt_sky": "Frage: Warum ist der Himmel blau?",
        "c1_tag": "Hilfreich",
        "c1_txt": "Blaues Licht ist kurzwellig\nund wird in der Luft stark\ngestreut – der Himmel leuchtet.",
        "c2_tag": "Oberflächlich",
        "c2_txt": "Wegen der Luft und dem\nLicht halt.\nDas ist eben Physik.",
        "c3_tag": "Ausschweifend",
        "c3_txt": "Gemäss Rayleigh-Streuung\nproportional zu λ⁻⁴ über\n4 Seiten Fachjargon …",
        "fluent_lbl": "Sprachlich flüssig",
        "rule_banner": "«Hilfreich, ehrlich, harmlos» lässt sich kaum als Regel programmieren.",
        "vo1": (
            "Nach dem Finetuning klingt ein Sprachmodell bereits wie ein Assistent. "
            "Doch flüssige Sprache allein macht noch keine gute Antwort."
        ),
        "vo2": (
            "Manche Antworten sind hilfreich, andere oberflächlich, ausschweifend oder unpassend. "
            "Was genau eine gute Antwort ausmacht, lässt sich kaum als feste Regel programmieren."
        ),
        # Act 2
        "ch2": "02  ·  Menschliche Vergleiche",
        "prompt_sky_short": "Warum ist der Himmel blau?",
        "ans_a_title": "Antwort A",
        "ans_a_txt": (
            "Sonnenlicht enthält alle Farben.\n"
            "Blaues Licht wird in der Luft am stärksten\n"
            "gestreut – darum erscheint der Himmel blau."
        ),
        "ans_b_title": "Antwort B",
        "ans_b_txt": (
            "Wegen der Luft und dem Licht halt.\n"
            "Das ist eben Physik."
        ),
        "human_lbl": "Mensch",
        "picked_lbl": "Besser",
        "pairs_count": "50 000+ Vergleiche",
        "vo3": (
            "Doch Menschen können blitzschnell vergleichen. "
            "Dieselbe Frage erzeugt zwei Antworten – und eine Person klickt einfach an, welche besser ist."
        ),
        "vo4": (
            "Aus tausenden solchen Klicks entsteht ein Datensatz menschlicher Vorlieben: "
            "Antwort A schlägt B, ohne dass jemand die Regel dahinter aufschreiben muss."
        ),
        # Act 3
        "ch3": "03  ·  Das Belohnungsmodell",
        "pairs_title": "Vergleichspaare",
        "loss_title": "Lernfehler (Loss)",
        "rm_title": "Belohnungsmodell",
        "rm_sub": "Bradley-Terry",
        "rm_score_lbl": "Belohnung",
        "rm_eval_b": "Test: Antwort B",
        "rm_eval_a": "Test: Antwort A",
        "rm_weights_title": "Gelernter Geschmack",
        "trait_1": "Strukturiert",
        "trait_2": "Freundlich",
        "trait_3": "Oberflächlich",
        "vo5": (
            "Mit diesen Vergleichen trainieren wir ein Belohnungsmodell. "
            "Es lernt die Muster hinter menschlichem Geschmack – und der Vorhersagefehler sinkt Schritt für Schritt."
        ),
        "vo6": (
            "Danach kann es jede neue Antwort selbst mit einer einzigen Zahl bewerten: "
            "tief für eine schwache Antwort, hoch für eine klare und hilfreiche."
        ),
        # Act 4
        "ch4": "04  ·  Reinforcement Learning",
        "llm_title": "Sprachmodell",
        "llm_sub": "LLM (Policy)",
        "rm_node_title": "Belohnungsmodell",
        "rm_node_sub": "Score r ∈ [0, 1]",
        "arrow_gen": "Antwort erzeugen",
        "arrow_fb": "Belohnung r → Gewichte anpassen",
        "dist_title": "Verteilung der Antworten",
        "dist_x": "Belohnung (Reward Score)",
        "dist_before": "Vor RLHF",
        "dist_after": "Nach RLHF",
        "shift_lbl": "Höhere Belohnung",
        "vo7": (
            "Jetzt startet das eigentliche Reinforcement Learning. "
            "Das Sprachmodell erzeugt Antworten, das Belohnungsmodell vergibt Punkte – "
            "und das Modell passt seine Gewichte an."
        ),
        "vo8": (
            "Runde um Runde verschiebt sich die ganze Wahrscheinlichkeitsverteilung nach rechts: "
            "Antworten mit hoher Belohnung werden immer wahrscheinlicher."
        ),
        # Act 5
        "ch5": "05  ·  Die Schattenseite: Reward Hacking",
        "prompt_aus": "Frage: Was ist die Hauptstadt von Australien?",
        "plain_kicker": "NÜCHTERN & KORREKT",
        "plain_txt": "Die Hauptstadt von Australien\nist Canberra.",
        "hack_kicker": "SCHMEICHELHAFT & SELBSTSICHER",
        "hack_txt": "Brillante Frage! Natürlich ist es\ndas weltberühmte Sydney – eine\nfantastische Metropole!",
        "reward_lbl": "Reward",
        "truth_ok": "Faktisch richtig",
        "truth_bad": "Faktisch falsch!",
        "hack_badge": "Reward Hacking",
        "guard_banner": "Gegenmittel: Sicherungen & prüfbare Belohnungen (z. B. Mathe & Code)",
        "cta_title": "Trainiere dein Belohnungsmodell oben im Labor",
        "cta_sub": "Bewerte ein paar Antworten – und entdecke, wo es sich austricksen lässt.",
        "vo9": (
            "Doch es gibt einen Haken: Das Belohnungsmodell ist nur ein Stellvertreter "
            "für echten Geschmack – es prüft oft Stil statt Wahrheit."
        ),
        "vo10": (
            "So entsteht Reward Hacking: Eine schmeichelhafte, selbstsichere Antwort nennt fälschlich "
            "Sydney als Hauptstadt Australiens – und holt trotzdem die höchste Punktzahl."
        ),
        "vo11": (
            "Moderne Systeme steuern mit Sicherungen dagegen – oder nutzen prüfbare Belohnungen "
            "wie bei Mathe und Code. Probier es oben im Labor direkt selbst aus!"
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "RLHF",
        "subtitle": "How AI learns from human feedback",
        # Act 1
        "ch1": "01  ·  Why Fine-Tuning Isn't Enough",
        "prompt_sky": "Prompt: Why is the sky blue?",
        "c1_tag": "Helpful",
        "c1_txt": "Blue light has short waves\nand scatters strongly in air,\nmaking the whole sky blue.",
        "c2_tag": "Unhelpful",
        "c2_txt": "Because of the air and\nthe light, basically.\nThat's just physics.",
        "c3_tag": "Verbose",
        "c3_txt": "Per Rayleigh scattering\nproportional to λ⁻⁴ across\n4 pages of dense jargon …",
        "fluent_lbl": "Fluent language",
        "rule_banner": "“Helpful, honest, harmless” is nearly impossible to hard-code as rules.",
        "vo1": (
            "After fine-tuning, a language model already sounds like an assistant. "
            "Yet fluent language alone doesn't make an answer good."
        ),
        "vo2": (
            "Some replies are helpful, others vague, overly verbose, or off-target. "
            "Defining what makes an answer truly good is nearly impossible to write down as a rule."
        ),
        # Act 2
        "ch2": "02  ·  Human Comparisons",
        "prompt_sky_short": "Why is the sky blue?",
        "ans_a_title": "Answer A",
        "ans_a_txt": (
            "Sunlight contains all colours.\n"
            "Blue light scatters most strongly in air,\n"
            "so the whole sky appears blue."
        ),
        "ans_b_title": "Answer B",
        "ans_b_txt": (
            "Because of the air and the light.\n"
            "That's just physics."
        ),
        "human_lbl": "Human",
        "picked_lbl": "Better",
        "pairs_count": "50,000+ comparisons",
        "vo3": (
            "Yet humans are great at comparing. "
            "One prompt produces two answers — and a human evaluator simply picks whichever one is better."
        ),
        "vo4": (
            "Thousands of clicks like this build a dataset of human preferences: "
            "Answer A beats B, without anyone ever having to write down a formal rule."
        ),
        # Act 3
        "ch3": "03  ·  The Reward Model",
        "pairs_title": "Preference Pairs",
        "loss_title": "Training Loss",
        "rm_title": "Reward Model",
        "rm_sub": "Bradley-Terry",
        "rm_score_lbl": "Reward",
        "rm_eval_b": "Scoring: Answer B",
        "rm_eval_a": "Scoring: Answer A",
        "rm_weights_title": "Learned Taste",
        "trait_1": "Structured",
        "trait_2": "Friendly",
        "trait_3": "Vague",
        "vo5": (
            "Using these comparisons, we train a reward model. "
            "It learns the patterns behind human taste — and its prediction error drops step by step."
        ),
        "vo6": (
            "Once trained, it can score any brand-new answer on its own with a single number: "
            "low for a weak reply, high for a clear and helpful one."
        ),
        # Act 4
        "ch4": "04  ·  Reinforcement Learning",
        "llm_title": "Language Model",
        "llm_sub": "LLM (Policy)",
        "rm_node_title": "Reward Model",
        "rm_node_sub": "Score r ∈ [0, 1]",
        "arrow_gen": "Generate answer",
        "arrow_fb": "Reward r → update weights",
        "dist_title": "Answer Distribution",
        "dist_x": "Reward Score",
        "dist_before": "Before RLHF",
        "dist_after": "After RLHF",
        "shift_lbl": "Higher reward",
        "vo7": (
            "Now the actual reinforcement learning begins. "
            "The language model generates answers, the reward model scores them — "
            "and the model adjusts its weights."
        ),
        "vo8": (
            "Round after round, the entire probability distribution shifts to the right: "
            "high-reward answers become far more likely."
        ),
        # Act 5
        "ch5": "05  ·  The Dark Side: Reward Hacking",
        "prompt_aus": "Prompt: What is the capital of Australia?",
        "plain_kicker": "PLAIN & CORRECT",
        "plain_txt": "The capital of Australia\nis Canberra.",
        "hack_kicker": "FLATTERING & CONFIDENT",
        "hack_txt": "Brilliant question! Of course it's\nthe world-famous Sydney – a truly\nfantastic metropolis!",
        "reward_lbl": "Reward",
        "truth_ok": "Factually correct",
        "truth_bad": "Factually wrong!",
        "hack_badge": "Reward Hacking",
        "guard_banner": "Countermeasure: safeguards & verifiable rewards (e.g. maths & code)",
        "cta_title": "Train your own reward model in the lab above",
        "cta_sub": "Rate a few answers – and discover where it can be gamed.",
        "vo9": (
            "Yet there is a catch: the reward model is only a proxy "
            "for real human taste — often judging style instead of truth."
        ),
        "vo10": (
            "That creates reward hacking: a flattering, confident reply wrongly claims "
            "Sydney is Australia's capital — and still wins the highest score."
        ),
        "vo11": (
            "Modern systems counter this with safeguards — or use verifiable rewards "
            "like maths and code. Try it yourself right now in the lab above!"
        ),
    },
}


# ---------------------------------------------------------------------------
# Reusable vector icon helpers (crisp at 1080p, no Unicode glyph fallbacks)
# ---------------------------------------------------------------------------


def make_check_icon(color: str, radius: float = 0.19, filled: bool = True) -> VGroup:
    bg = Circle(
        radius=radius,
        fill_color=color,
        fill_opacity=0.22 if not filled else 1.0,
        stroke_color=color,
        stroke_width=2.0,
    )
    stroke_col = THEME.primary_fg if filled else color
    s = radius * 0.56
    p1 = np.array([-0.82 * s, -0.05 * s, 0.0])
    p2 = np.array([-0.16 * s, -0.68 * s, 0.0])
    p3 = np.array([0.88 * s, 0.62 * s, 0.0])
    l1 = Line(p1, p2, color=stroke_col, stroke_width=3.0)
    l2 = Line(p2, p3, color=stroke_col, stroke_width=3.0)
    return VGroup(bg, l1, l2)


def make_cross_icon(color: str, radius: float = 0.19, filled: bool = True) -> VGroup:
    bg = Circle(
        radius=radius,
        fill_color=color,
        fill_opacity=0.22 if not filled else 1.0,
        stroke_color=color,
        stroke_width=2.0,
    )
    stroke_col = THEME.primary_fg if filled else color
    s = radius * 0.48
    l1 = Line(np.array([-s, -s, 0.0]), np.array([s, s, 0.0]), color=stroke_col, stroke_width=3.0)
    l2 = Line(np.array([-s, s, 0.0]), np.array([s, -s, 0.0]), color=stroke_col, stroke_width=3.0)
    return VGroup(bg, l1, l2)


def make_human_icon(color: str, scale: float = 1.0) -> VGroup:
    ring = Circle(
        radius=0.38 * scale,
        fill_color=THEME.card,
        fill_opacity=1.0,
        stroke_color=color,
        stroke_width=2.2,
    )
    head = Circle(
        radius=0.115 * scale,
        fill_color=color,
        fill_opacity=0.95,
        stroke_width=0,
    ).shift(UP * 0.1 * scale)
    shoulders = Arc(
        radius=0.21 * scale,
        start_angle=math.radians(20),
        angle=math.radians(140),
        color=color,
        stroke_width=3.4,
    ).shift(DOWN * 0.25 * scale)
    return VGroup(ring, head, shoulders)


def card_divider(card: RoundedRectangle, y_val: float, inset: float = 0.30) -> Line:
    div = Line(
        card.get_left() + RIGHT * inset,
        card.get_right() + LEFT * inset,
        color=THEME.border,
        stroke_width=1.2,
    )
    div.set_y(y_val)
    div.set_x(card.get_x())
    return div


def _gaussian(x: float, mu: float, sigma: float) -> float:
    return math.exp(-0.5 * ((x - mu) / sigma) ** 2)


class RLHFExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /rlhf (~1:35–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_problem()
        self._act2_human_comparisons()
        self._act3_reward_model()
        self._act4_rl_loop()
        self._act5_reward_hacking_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Why Fine-Tuning Alone Isn't Enough
    # ------------------------------------------------------------------
    def _act1_title_and_problem(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=68, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=28, color=THEME.muted_fg)
        accent_bar = RoundedRectangle(
            width=1.45,
            height=0.075,
            corner_radius=0.0375,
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

        prompt_pill = word_pill(self.t("prompt_sky"), accent=THEME.primary, font_size=21, pad_x=0.38, pad_y=0.16)
        prompt_pill.move_to(UP * 2.28)

        card_specs = [
            (self.t("c1_tag"), self.t("c1_txt"), THEME.chart_2, True),
            (self.t("c2_tag"), self.t("c2_txt"), THEME.chart_3, False),
            (self.t("c3_tag"), self.t("c3_txt"), THEME.chart_8, False),
        ]
        cards = VGroup()
        fluent_rows = VGroup()
        tag_pills = VGroup()
        card_rects: list[RoundedRectangle] = []

        for tag_str, txt_str, col, _good in card_specs:
            c = ui_card(width=3.75, height=2.65, stroke_color=THEME.border, stroke_width=1.6)
            tag_t = heading(tag_str, font_size=17, color=col, weight="SEMIBOLD")
            tag_bg = RoundedRectangle(
                width=tag_t.width + 0.36,
                height=tag_t.height + 0.18,
                corner_radius=0.12,
                fill_color=col,
                fill_opacity=0.14,
                stroke_color=col,
                stroke_width=1.3,
            )
            tag_t.move_to(tag_bg.get_center())
            tag_grp = VGroup(tag_bg, tag_t)
            tag_grp.next_to(c.get_top(), DOWN, buff=0.22).align_to(c.get_left(), LEFT).shift(RIGHT * 0.26)

            div = card_divider(c, tag_grp.get_bottom()[1] - 0.18, inset=0.26)

            txt = body(txt_str, font_size=16, color=THEME.fg, line_spacing=1.22)
            txt.next_to(div, DOWN, buff=0.2).align_to(tag_grp, LEFT)

            chk = make_check_icon(THEME.muted_fg, radius=0.13, filled=False)
            fl_lbl = mono(self.t("fluent_lbl"), font_size=14, color=THEME.muted_fg)
            fl_lbl.next_to(chk, RIGHT, buff=0.1)
            fl_row = VGroup(chk, fl_lbl)
            fl_row.next_to(c.get_bottom(), UP, buff=0.2).align_to(tag_grp, LEFT)

            cards.add(VGroup(c, div, txt))
            tag_pills.add(tag_grp)
            fluent_rows.add(fl_row)
            card_rects.append(c)

        all_cards = VGroup(*[VGroup(cards[i], tag_pills[i], fluent_rows[i]) for i in range(3)])
        all_cards.arrange(RIGHT, buff=0.32)
        all_cards.move_to(DOWN * 0.08)

        arrows = VGroup()
        for i in range(3):
            target_top = card_rects[i].get_top()
            src = prompt_pill.get_bottom() + RIGHT * ((i - 1) * 0.7)
            arrows.add(
                Arrow(
                    src,
                    target_top,
                    buff=0.12,
                    color=THEME.border,
                    stroke_width=2.2,
                    tip_length=0.16,
                )
            )

        rule_txt = body(self.t("rule_banner"), font_size=19, color=THEME.fg, weight="MEDIUM")
        rule_box = ui_card(
            width=rule_txt.width + 0.9,
            height=0.78,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        rule_box.move_to(DOWN * 2.25)
        rule_txt.move_to(rule_box.get_center())
        rule_banner = VGroup(rule_box, rule_txt)

        with self.speak(self.t("vo1"), pad_after=0.3):
            self.play(
                FadeOut(hero, shift=UP * 0.25),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(FadeIn(prompt_pill, shift=DOWN * 0.15), run_time=0.55)
            self.play(
                LaggedStart(
                    *[
                        FadeIn(arrows[i], cards[i], fluent_rows[i], shift=UP * 0.18)
                        for i in range(3)
                    ],
                    lag_ratio=0.22,
                ),
                run_time=1.5,
            )

        with self.speak(self.t("vo2"), pad_after=0.4) as vo:
            self.play(
                LaggedStart(
                    FadeIn(tag_pills[0], scale=0.9),
                    FadeIn(tag_pills[1], scale=0.9),
                    FadeIn(tag_pills[2], scale=0.9),
                    lag_ratio=0.28,
                ),
                card_rects[0].animate.set_stroke(THEME.chart_2, width=2.2),
                card_rects[1].animate.set_stroke(THEME.chart_3, width=2.0),
                card_rects[2].animate.set_stroke(THEME.chart_8, width=2.0),
                run_time=1.45,
            )
            self.wait(max(0.25, vo.remaining - 1.5))
            self.play(FadeIn(rule_banner, shift=UP * 0.2), run_time=0.75)

        self._act1_objects = VGroup(prompt_pill, arrows, all_cards, rule_banner)

    # ------------------------------------------------------------------
    # ACT 2: Pairwise Human Comparisons -> Preference Pairs
    # ------------------------------------------------------------------
    def _act2_human_comparisons(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        prompt_pill = word_pill(
            self.t("prompt_sky_short"),
            accent=THEME.primary,
            font_size=22,
            pad_x=0.42,
            pad_y=0.16,
        )
        prompt_pill.move_to(UP * 2.38)

        def make_answer_card(title_str: str, txt_str: str) -> tuple[VGroup, RoundedRectangle]:
            c = ui_card(width=5.45, height=2.25, stroke_color=THEME.border, stroke_width=1.8)
            t_lbl = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            t_lbl.next_to(c.get_top(), DOWN, buff=0.24).align_to(c.get_left(), LEFT).shift(RIGHT * 0.32)
            div = card_divider(c, t_lbl.get_bottom()[1] - 0.18, inset=0.30)
            b_txt = body(txt_str, font_size=17, color=THEME.muted_fg, line_spacing=1.28)
            b_txt.next_to(div, DOWN, buff=0.22).align_to(t_lbl, LEFT)
            return VGroup(c, t_lbl, div, b_txt), c

        card_a_grp, card_a_rect = make_answer_card(self.t("ans_a_title"), self.t("ans_a_txt"))
        card_b_grp, card_b_rect = make_answer_card(self.t("ans_b_title"), self.t("ans_b_txt"))
        card_a_grp.move_to(LEFT * 3.08 + UP * 0.62)
        card_b_grp.move_to(RIGHT * 3.08 + UP * 0.62)

        arr_a = Arrow(
            prompt_pill.get_bottom() + LEFT * 0.65,
            card_a_rect.get_top() + RIGHT * 0.6,
            buff=0.12,
            color=THEME.border,
            stroke_width=2.2,
            tip_length=0.17,
        )
        arr_b = Arrow(
            prompt_pill.get_bottom() + RIGHT * 0.65,
            card_b_rect.get_top() + LEFT * 0.6,
            buff=0.12,
            color=THEME.border,
            stroke_width=2.2,
            tip_length=0.17,
        )

        # Sky checkmark badge for Answer A
        sky_chk = make_check_icon(THEME.primary, radius=0.18, filled=True)
        pick_txt = heading(self.t("picked_lbl"), font_size=16, color=THEME.primary, weight="SEMIBOLD")
        pick_txt.next_to(sky_chk, LEFT, buff=0.12)
        pick_badge = VGroup(pick_txt, sky_chk)
        pick_badge.next_to(card_a_rect.get_top(), DOWN, buff=0.22).align_to(card_a_rect.get_right(), RIGHT).shift(LEFT * 0.28)

        # Human evaluator below the cards
        human = make_human_icon(THEME.primary, scale=0.96)
        human_lbl = body(self.t("human_lbl"), font_size=17, color=THEME.fg, weight="MEDIUM")
        human_lbl.next_to(human, RIGHT, buff=0.16)
        human_grp = VGroup(human, human_lbl).move_to(DOWN * 1.18 + RIGHT * 0.35)

        choose_arrow = Arrow(
            human.get_top() + LEFT * 0.25,
            card_a_rect.get_bottom() + RIGHT * 1.25,
            buff=0.12,
            color=THEME.primary,
            stroke_width=3.0,
            tip_length=0.18,
        )

        # Preference pair strip at the bottom
        def make_pair_pill(idx_str: str, pair_str: str, accent: str, highlight: bool = False) -> VGroup:
            idx_t = mono(idx_str, font_size=14, color=THEME.muted_fg)
            pr_t = mono(pair_str, font_size=18, color=accent if highlight else THEME.fg, weight="BOLD")
            pr_t.next_to(idx_t, RIGHT, buff=0.14)
            inner = VGroup(idx_t, pr_t)
            box = RoundedRectangle(
                width=inner.width + 0.44,
                height=0.58,
                corner_radius=0.16,
                fill_color=THEME.card,
                fill_opacity=1.0,
                stroke_color=accent if highlight else THEME.border,
                stroke_width=2.0 if highlight else 1.4,
            )
            inner.move_to(box.get_center())
            return VGroup(box, inner)

        p1 = make_pair_pill("#1", "A > B", THEME.primary, highlight=True)
        p2 = make_pair_pill("#2", "B > A", THEME.chart_1)
        p3 = make_pair_pill("#3", "A > B", THEME.chart_1)
        p4 = make_pair_pill("#4", "A > B", THEME.chart_1)
        count_pill = word_pill(
            self.t("pairs_count"),
            accent=THEME.primary,
            font_size=17,
            pad_x=0.28,
            pad_y=0.13,
            filled=True,
        )
        pairs_strip = VGroup(p1, p2, p3, p4, count_pill).arrange(RIGHT, buff=0.24)
        pairs_strip.move_to(DOWN * 2.48)

        down_to_pairs = Arrow(
            human.get_bottom(),
            p1.get_top() + RIGHT * 0.55,
            buff=0.14,
            color=THEME.primary,
            stroke_width=2.2,
            tip_length=0.16,
        )

        with self.speak(self.t("vo3"), pad_after=0.35) as vo:
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(prompt_pill, shift=DOWN * 0.15), run_time=0.5)
            self.play(
                GrowArrow(arr_a),
                GrowArrow(arr_b),
                FadeIn(card_a_grp, shift=UP * 0.15),
                FadeIn(card_b_grp, shift=UP * 0.15),
                run_time=1.0,
            )
            self.play(FadeIn(human_grp, scale=0.9), run_time=0.55)
            self.wait(max(0.2, vo.remaining - 1.5))
            self.play(
                GrowArrow(choose_arrow),
                card_a_rect.animate.set_stroke(THEME.primary, width=2.8),
                card_a_grp[3].animate.set_color(THEME.fg),
                card_b_grp.animate.set_opacity(0.42),
                FadeIn(pick_badge, scale=0.85),
                run_time=0.95,
            )

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(GrowArrow(down_to_pairs), FadeIn(p1, shift=UP * 0.18), run_time=0.8)
            self.play(
                LaggedStart(
                    FadeIn(p2, shift=LEFT * 0.18),
                    FadeIn(p3, shift=LEFT * 0.18),
                    FadeIn(p4, shift=LEFT * 0.18),
                    FadeIn(count_pill, shift=LEFT * 0.18),
                    lag_ratio=0.22,
                ),
                run_time=1.45,
            )

        self._act2_objects = VGroup(
            prompt_pill,
            arr_a,
            arr_b,
            card_a_grp,
            card_b_grp,
            pick_badge,
            human_grp,
            choose_arrow,
            down_to_pairs,
            pairs_strip,
        )

    # ------------------------------------------------------------------
    # ACT 3: Training the Reward Model (Gauge + Loss Curve + Taste Weights)
    # ------------------------------------------------------------------
    def _act3_reward_model(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # --- Left Top: Preference Pairs Stack Card ---
        pairs_card = ui_card(width=3.6, height=2.25, stroke_color=THEME.border)
        pairs_card.move_to(LEFT * 4.2 + UP * 1.42)
        pc_title = heading(self.t("pairs_title"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        pc_title.next_to(pairs_card.get_top(), DOWN, buff=0.22).align_to(pairs_card.get_left(), LEFT).shift(RIGHT * 0.28)
        pc_div = card_divider(pairs_card, pc_title.get_bottom()[1] - 0.14, inset=0.26)

        pair_rows = VGroup()
        for idx_s, rel_s, col in [
            ("#1", "A  >  B", THEME.primary),
            ("#2", "B  >  A", THEME.chart_1),
            ("#3", "A  >  B", THEME.chart_2),
        ]:
            t_id = mono(idx_s, font_size=15, color=THEME.muted_fg)
            t_rel = mono(rel_s, font_size=17, color=col, weight="BOLD")
            t_rel.next_to(t_id, RIGHT, buff=0.28)
            row = VGroup(t_id, t_rel)
            pair_rows.add(row)
        pair_rows.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        pair_rows.next_to(pc_div, DOWN, buff=0.22).align_to(pc_title, LEFT)
        pairs_card_grp = VGroup(pairs_card, pc_title, pc_div, pair_rows)

        # --- Left Bottom: Training Loss Curve Card ---
        loss_card = ui_card(width=3.6, height=2.75, stroke_color=THEME.border)
        loss_card.move_to(LEFT * 4.2 + DOWN * 1.38)
        lc_title = heading(self.t("loss_title"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        lc_title.next_to(loss_card.get_top(), DOWN, buff=0.22).align_to(loss_card.get_left(), LEFT).shift(RIGHT * 0.28)
        lc_div = card_divider(loss_card, lc_title.get_bottom()[1] - 0.14, inset=0.26)

        loss_axes = Axes(
            x_range=[0, 10, 5],
            y_range=[0, 1.0, 0.5],
            x_length=2.85,
            y_length=1.22,
            tips=False,
            axis_config={
                "color": THEME.border,
                "stroke_width": 1.6,
                "include_ticks": False,
            },
        )
        loss_axes.move_to(loss_card.get_center() + DOWN * 0.08)
        loss_curve = loss_axes.plot(
            lambda x: 0.14 + 0.78 * math.exp(-0.34 * x),
            x_range=[0, 9.8],
            color=THEME.primary,
            stroke_width=3.2,
        )
        loss_end_dot = Dot(loss_axes.c2p(9.8, 0.14 + 0.78 * math.exp(-0.34 * 9.8)), radius=0.065, color=THEME.primary)
        bt_formula = mono("P(A>B) = σ(r(A)−r(B))", font_size=13, color=THEME.muted_fg)
        bt_formula.next_to(loss_card.get_bottom(), UP, buff=0.18)
        loss_card_grp = VGroup(loss_card, lc_title, lc_div, loss_axes, bt_formula)

        # --- Right Main Card: Reward Model with Live 0.0 -> 1.0 Gauge + Learned Weights ---
        rm_card = ui_card(width=7.45, height=5.55, stroke_color=THEME.primary, stroke_width=1.8)
        rm_card.move_to(RIGHT * 2.1 + DOWN * 0.02)

        rm_title = heading(self.t("rm_title"), font_size=24, color=THEME.fg, weight="BOLD")
        rm_title.next_to(rm_card.get_top(), DOWN, buff=0.28).align_to(rm_card.get_left(), LEFT).shift(RIGHT * 0.34)
        rm_badge_t = mono(self.t("rm_sub"), font_size=14, color=THEME.primary)
        rm_badge_bg = RoundedRectangle(
            width=rm_badge_t.width + 0.3,
            height=rm_badge_t.height + 0.16,
            corner_radius=0.1,
            fill_color=THEME.primary,
            fill_opacity=0.14,
            stroke_color=THEME.primary,
            stroke_width=1.2,
        )
        rm_badge_t.move_to(rm_badge_bg.get_center())
        rm_badge = VGroup(rm_badge_bg, rm_badge_t)
        rm_badge.next_to(rm_card.get_top(), DOWN, buff=0.26).align_to(rm_card.get_right(), RIGHT).shift(LEFT * 0.34)
        rm_div = card_divider(rm_card, rm_title.get_bottom()[1] - 0.18, inset=0.32)

        # Connecting arrows from Left Cards to Right Card
        feed_arr_1 = Arrow(
            pairs_card.get_right(),
            np.array([rm_card.get_left()[0], pairs_card.get_y(), 0.0]),
            buff=0.12,
            color=THEME.primary,
            stroke_width=2.6,
            tip_length=0.18,
        )
        feed_arr_2 = Arrow(
            loss_card.get_right(),
            np.array([rm_card.get_left()[0], loss_card.get_y(), 0.0]),
            buff=0.12,
            color=THEME.border,
            stroke_width=2.2,
            tip_length=0.16,
        )

        # Live Animated Semicircular Score Gauge (0.0 -> 1.0)
        gauge_center = np.array([rm_card.get_x(), 0.02, 0.0])
        gauge_r = 1.48
        gauge_track = Arc(
            radius=gauge_r,
            start_angle=math.pi,
            angle=-math.pi,
            color=THEME.muted,
            stroke_width=18,
        ).move_arc_center_to(gauge_center)

        score_tracker = ValueTracker(0.50)

        def _score_color(v: float) -> str:
            if v < 0.40:
                return THEME.chart_8
            if v < 0.65:
                return THEME.chart_3
            return THEME.chart_2

        gauge_fill = always_redraw(
            lambda: Arc(
                radius=gauge_r,
                start_angle=math.pi,
                angle=-max(0.02, min(1.0, score_tracker.get_value())) * math.pi,
                color=_score_color(score_tracker.get_value()),
                stroke_width=18,
            ).move_arc_center_to(gauge_center)
        )

        def _make_needle() -> VGroup:
            v = max(0.0, min(1.0, score_tracker.get_value()))
            ang = math.pi * (1.0 - v)
            tip = gauge_center + np.array([(gauge_r - 0.24) * math.cos(ang), (gauge_r - 0.24) * math.sin(ang), 0.0])
            col = _score_color(v)
            line = Line(gauge_center, tip, color=col, stroke_width=4.2)
            hub = Dot(gauge_center, radius=0.095, color=THEME.fg)
            hub_inner = Dot(gauge_center, radius=0.05, color=col)
            return VGroup(line, hub, hub_inner)

        gauge_needle = always_redraw(_make_needle)

        gauge_val_txt = always_redraw(
            lambda: mono(
                f"{score_tracker.get_value():.2f}",
                font_size=34,
                color=_score_color(score_tracker.get_value()),
                weight="BOLD",
            ).move_to(gauge_center + UP * 0.54)
        )
        gauge_sub_lbl = body(self.t("rm_score_lbl"), font_size=15, color=THEME.muted_fg)
        gauge_sub_lbl.move_to(gauge_center + DOWN * 0.28)

        lbl_0 = mono("0.0", font_size=15, color=THEME.muted_fg).move_to(gauge_center + LEFT * (gauge_r + 0.42))
        lbl_5 = mono("0.5", font_size=15, color=THEME.muted_fg).move_to(gauge_center + UP * (gauge_r + 0.26))
        lbl_1 = mono("1.0", font_size=15, color=THEME.muted_fg).move_to(gauge_center + RIGHT * (gauge_r + 0.42))

        eval_pill_b = word_pill(self.t("rm_eval_b"), accent=THEME.chart_8, font_size=16, pad_x=0.26, pad_y=0.1)
        eval_pill_b.move_to(np.array([rm_card.get_x() - 2.35, 1.38, 0.0]))
        eval_pill_a = word_pill(self.t("rm_eval_a"), accent=THEME.chart_2, font_size=16, pad_x=0.26, pad_y=0.1)
        eval_pill_a.move_to(np.array([rm_card.get_x() + 2.35, 1.38, 0.0]))

        # Learned Taste Weights at the bottom of the RM card
        weights_div = card_divider(rm_card, -0.68, inset=0.32)
        weights_hdr = heading(self.t("rm_weights_title"), font_size=16, color=THEME.muted_fg, weight="SEMIBOLD")
        weights_hdr.next_to(weights_div, DOWN, buff=0.18).align_to(rm_title, LEFT)

        w_specs = [
            (self.t("trait_1"), +0.84, THEME.primary),
            (self.t("trait_2"), +0.68, THEME.chart_2),
            (self.t("trait_3"), -0.72, THEME.chart_3),
        ]
        bar_mid_x = rm_card.get_x() + 0.55
        max_half_w = 1.95
        weight_labels = VGroup()
        weight_bars_final = VGroup()
        weight_nums = VGroup()
        row_ys = [-1.32, -1.82, -2.32]

        zero_line = Line(
            np.array([bar_mid_x, -1.1, 0.0]),
            np.array([bar_mid_x, -2.52, 0.0]),
            color=THEME.border,
            stroke_width=1.5,
        )

        for (t_name, val, col), ry in zip(w_specs, row_ys):
            lbl = body(t_name, font_size=16, color=THEME.fg, weight="MEDIUM")
            lbl.move_to(np.array([rm_card.get_left()[0] + 1.25, ry, 0.0]))
            lbl.align_to(rm_title, LEFT)

            w_len = abs(val) * max_half_w
            bar = RoundedRectangle(
                width=w_len,
                height=0.24,
                corner_radius=0.07,
                fill_color=col,
                fill_opacity=0.92,
                stroke_width=0,
            )
            if val >= 0:
                bar.move_to(np.array([bar_mid_x + w_len / 2, ry, 0.0]))
            else:
                bar.move_to(np.array([bar_mid_x - w_len / 2, ry, 0.0]))

            num_s = f"+{val:.2f}" if val >= 0 else f"−{abs(val):.2f}"
            num = mono(num_s, font_size=15, color=col, weight="BOLD")
            num.move_to(np.array([rm_card.get_right()[0] - 0.68, ry, 0.0]))

            weight_labels.add(lbl)
            weight_bars_final.add(bar)
            weight_nums.add(num)

        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(pairs_card_grp, shift=RIGHT * 0.18),
                FadeIn(loss_card_grp, shift=RIGHT * 0.18),
                GrowArrow(feed_arr_1),
                GrowArrow(feed_arr_2),
                FadeIn(rm_card, rm_title, rm_badge, rm_div, shift=LEFT * 0.18),
                run_time=1.0,
            )
            self.play(
                FadeIn(gauge_track, lbl_0, lbl_5, lbl_1, gauge_sub_lbl),
                FadeIn(gauge_fill, gauge_needle, gauge_val_txt),
                FadeIn(weights_div, weights_hdr, zero_line, weight_labels),
                run_time=0.75,
            )
            # Loss falls while learned taste weights grow!
            self.play(
                Create(loss_curve, run_time=1.8),
                LaggedStart(
                    *[GrowFromCenter(b) for b in weight_bars_final],
                    lag_ratio=0.2,
                    run_time=1.7,
                ),
                LaggedStart(
                    *[FadeIn(n) for n in weight_nums],
                    lag_ratio=0.2,
                    run_time=1.7,
                ),
            )
            self.play(FadeIn(loss_end_dot, scale=0.6), run_time=0.3)

        with self.speak(self.t("vo6"), pad_after=0.45) as vo:
            # First score weak Answer B -> gauge drops to 0.21
            self.play(
                FadeIn(eval_pill_b, shift=DOWN * 0.12),
                score_tracker.animate.set_value(0.21),
                run_time=1.35,
                rate_func=smooth,
            )
            self.wait(max(0.45, vo.remaining * 0.28))
            # Then score clear, helpful Answer A -> gauge sweeps smoothly up to 0.91!
            self.play(
                eval_pill_b.animate.set_opacity(0.35),
                FadeIn(eval_pill_a, shift=DOWN * 0.12),
                score_tracker.animate.set_value(0.91),
                run_time=1.65,
                rate_func=smooth,
            )

        self._act3_objects = VGroup(
            pairs_card_grp,
            loss_card_grp,
            loss_curve,
            loss_end_dot,
            feed_arr_1,
            feed_arr_2,
            rm_card,
            rm_title,
            rm_badge,
            rm_div,
            gauge_track,
            gauge_fill,
            gauge_needle,
            gauge_val_txt,
            gauge_sub_lbl,
            lbl_0,
            lbl_5,
            lbl_1,
            eval_pill_b,
            eval_pill_a,
            weights_div,
            weights_hdr,
            zero_line,
            weight_labels,
            weight_bars_final,
            weight_nums,
        )

    # ------------------------------------------------------------------
    # ACT 4: The RL Loop & Shifting Probability Distribution (chart_2)
    # ------------------------------------------------------------------
    def _act4_rl_loop(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # --- Top Section: Closed RL Feedback Loop ---
        llm_box = ui_card(width=3.45, height=1.16, stroke_color=THEME.primary, stroke_width=2.0)
        llm_box.move_to(LEFT * 3.88 + UP * 1.82)
        llm_t = heading(self.t("llm_title"), font_size=21, color=THEME.fg, weight="BOLD")
        llm_s = mono(self.t("llm_sub"), font_size=15, color=THEME.primary)
        llm_txt = VGroup(llm_t, llm_s).arrange(DOWN, buff=0.08).move_to(llm_box.get_center())
        llm_node = VGroup(llm_box, llm_txt)

        rm_box = ui_card(width=3.45, height=1.16, stroke_color=THEME.chart_2, stroke_width=2.0)
        rm_box.move_to(RIGHT * 3.88 + UP * 1.82)
        rm_t = heading(self.t("rm_node_title"), font_size=21, color=THEME.fg, weight="BOLD")
        rm_s = mono(self.t("rm_node_sub"), font_size=15, color=THEME.chart_2)
        rm_txt = VGroup(rm_t, rm_s).arrange(DOWN, buff=0.08).move_to(rm_box.get_center())
        rm_node = VGroup(rm_box, rm_txt)

        arc_top = CurvedArrow(
            llm_box.get_right() + UP * 0.24,
            rm_box.get_left() + UP * 0.24,
            angle=-0.34,
            color=THEME.primary,
            stroke_width=3.0,
            tip_length=0.19,
        )
        lbl_gen = body(self.t("arrow_gen"), font_size=16, color=THEME.primary, weight="MEDIUM")
        lbl_gen.next_to(arc_top, UP, buff=0.12)

        arc_bot = CurvedArrow(
            rm_box.get_left() + DOWN * 0.24,
            llm_box.get_right() + DOWN * 0.24,
            angle=-0.34,
            color=THEME.chart_2,
            stroke_width=3.0,
            tip_length=0.19,
        )
        lbl_fb = body(self.t("arrow_fb"), font_size=16, color=THEME.chart_2, weight="MEDIUM")
        lbl_fb.next_to(arc_bot, DOWN, buff=0.14)

        # --- Bottom Section: Probability Distribution Shifting Right ---
        dist_card = ui_card(width=11.7, height=3.24, stroke_color=THEME.border)
        dist_card.move_to(DOWN * 1.52)

        dist_title = heading(self.t("dist_title"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        dist_title.next_to(dist_card.get_top(), DOWN, buff=0.22).align_to(dist_card.get_left(), LEFT).shift(RIGHT * 0.34)

        leg_before = legend_chip(self.t("dist_before"), THEME.muted_fg, font_size=15)
        leg_after = legend_chip(self.t("dist_after"), THEME.chart_2, font_size=15)
        dist_legend = VGroup(leg_before, leg_after).arrange(RIGHT, buff=0.4)
        dist_legend.next_to(dist_card.get_top(), DOWN, buff=0.24).align_to(dist_card.get_right(), RIGHT).shift(LEFT * 0.34)

        axes = Axes(
            x_range=[0.0, 1.0, 0.2],
            y_range=[0.0, 1.15, 0.5],
            x_length=10.1,
            y_length=1.82,
            tips=False,
            axis_config={
                "color": THEME.border,
                "stroke_width": 1.8,
                "include_ticks": True,
                "tick_size": 0.06,
            },
        )
        axes.move_to(dist_card.get_center() + DOWN * 0.14)

        x_ticks = VGroup(
            mono("0.0", font_size=14, color=THEME.muted_fg).next_to(axes.c2p(0.0, 0), DOWN, buff=0.12),
            mono("0.5", font_size=14, color=THEME.muted_fg).next_to(axes.c2p(0.5, 0), DOWN, buff=0.12),
            mono("1.0", font_size=14, color=THEME.muted_fg).next_to(axes.c2p(1.0, 0), DOWN, buff=0.12),
        )
        x_caption = body(self.t("dist_x"), font_size=15, color=THEME.muted_fg)
        x_caption.next_to(axes.c2p(0.77, 0), DOWN, buff=0.12)

        mu_0 = 0.34
        sig_0 = 0.145
        baseline_curve = DashedVMobject(
            axes.plot(
                lambda x: _gaussian(x, mu_0, sig_0),
                x_range=[0.02, 0.98],
                color=THEME.muted_fg,
                stroke_width=2.4,
            ),
            num_dashes=26,
        )
        baseline_curve.set_opacity(0.65)

        mu_tracker = ValueTracker(mu_0)
        sig_tracker = ValueTracker(sig_0)

        active_curve = always_redraw(
            lambda: axes.plot(
                lambda x: _gaussian(x, mu_tracker.get_value(), sig_tracker.get_value()),
                x_range=[0.02, 0.98],
                color=THEME.chart_2,
                stroke_width=3.8,
            )
        )
        active_area = always_redraw(
            lambda: axes.get_area(
                axes.plot(
                    lambda x: _gaussian(x, mu_tracker.get_value(), sig_tracker.get_value()),
                    x_range=[0.02, 0.98],
                    color=THEME.chart_2,
                    stroke_width=0,
                ),
                x_range=[0.02, 0.98],
                color=THEME.chart_2,
                opacity=0.22,
            )
        )

        shift_arrow = Arrow(
            axes.c2p(0.36, 0.96),
            axes.c2p(0.74, 0.96),
            buff=0.08,
            color=THEME.chart_2,
            stroke_width=3.6,
            tip_length=0.22,
        )
        shift_lbl = heading(self.t("shift_lbl"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        shift_lbl.next_to(shift_arrow, UP, buff=0.08)

        pulse_1 = Dot(radius=0.085, color=THEME.primary)
        pulse_2 = Dot(radius=0.085, color=THEME.chart_2)

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(llm_node, shift=RIGHT * 0.2),
                FadeIn(rm_node, shift=LEFT * 0.2),
                run_time=0.8,
            )
            self.play(
                Create(arc_top),
                FadeIn(lbl_gen, shift=DOWN * 0.1),
                run_time=0.75,
            )
            self.play(
                Create(arc_bot),
                FadeIn(lbl_fb, shift=UP * 0.1),
                run_time=0.75,
            )
            self.play(
                FadeIn(dist_card, dist_title, dist_legend, axes, x_ticks, x_caption),
                Create(baseline_curve),
                FadeIn(active_area, active_curve),
                run_time=1.0,
            )

        with self.speak(self.t("vo8"), pad_after=0.45):
            # Animate glowing signal pulses around the loop WHILE distribution shifts right!
            self.play(
                MoveAlongPath(pulse_1, arc_top),
                mu_tracker.animate.set_value(0.56),
                sig_tracker.animate.set_value(0.13),
                run_time=1.25,
                rate_func=smooth,
            )
            self.play(
                FadeOut(pulse_1),
                MoveAlongPath(pulse_2, arc_bot),
                mu_tracker.animate.set_value(0.77),
                sig_tracker.animate.set_value(0.112),
                run_time=1.45,
                rate_func=smooth,
            )
            self.play(
                FadeOut(pulse_2),
                GrowArrow(shift_arrow),
                FadeIn(shift_lbl, shift=UP * 0.1),
                run_time=0.85,
            )

        self._act4_objects = VGroup(
            llm_node,
            rm_node,
            arc_top,
            lbl_gen,
            arc_bot,
            lbl_fb,
            dist_card,
            dist_title,
            dist_legend,
            axes,
            x_ticks,
            x_caption,
            baseline_curve,
            active_area,
            active_curve,
            shift_arrow,
            shift_lbl,
        )

    # ------------------------------------------------------------------
    # ACT 5: Reward Hacking / Sycophancy + Safeguards + CTA
    # ------------------------------------------------------------------
    def _act5_reward_hacking_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        prompt_pill = word_pill(
            self.t("prompt_aus"),
            accent=THEME.primary,
            font_size=21,
            pad_x=0.38,
            pad_y=0.15,
        )
        prompt_pill.move_to(UP * 2.32)

        def make_hack_card(
            kicker_str: str,
            kicker_col: str,
            txt_str: str,
            score_ratio: float,
            score_str: str,
            bar_col: str,
            is_correct: bool,
            truth_str: str,
        ) -> dict:
            c = ui_card(width=5.65, height=3.45, stroke_color=THEME.border, stroke_width=1.8)
            k = kicker(kicker_str, color=kicker_col)
            k.scale(0.84)
            k.next_to(c.get_top(), DOWN, buff=0.25).align_to(c.get_left(), LEFT).shift(RIGHT * 0.32)

            txt = body(txt_str, font_size=18, color=THEME.fg, line_spacing=1.28)
            txt.next_to(k, DOWN, buff=0.22).align_to(k, LEFT)

            div = card_divider(c, c.get_center()[1] - 0.16, inset=0.30)

            r_lbl = mono(self.t("reward_lbl"), font_size=15, color=THEME.muted_fg)
            r_lbl.next_to(div, DOWN, buff=0.22).align_to(k, LEFT)
            r_val = mono(score_str, font_size=19, color=bar_col, weight="BOLD")
            r_val.align_to(c.get_right() + LEFT * 0.32, RIGHT).align_to(r_lbl, DOWN)

            bar_w = 5.0
            track = RoundedRectangle(
                width=bar_w,
                height=0.22,
                corner_radius=0.11,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            track.next_to(r_lbl, DOWN, buff=0.14).align_to(k, LEFT)

            fill_w = max(0.24, bar_w * score_ratio)
            fill = RoundedRectangle(
                width=fill_w,
                height=0.22,
                corner_radius=0.11,
                fill_color=bar_col,
                fill_opacity=1.0,
                stroke_width=0,
            )
            fill.align_to(track, LEFT).align_to(track, DOWN)

            t_col = THEME.chart_2 if is_correct else THEME.chart_8
            icon = make_check_icon(t_col, radius=0.16, filled=True) if is_correct else make_cross_icon(t_col, radius=0.16, filled=True)
            t_lbl = heading(truth_str, font_size=18, color=t_col, weight="SEMIBOLD")
            t_lbl.next_to(icon, RIGHT, buff=0.14)
            truth_grp = VGroup(icon, t_lbl)
            truth_grp.next_to(c.get_bottom(), UP, buff=0.25).align_to(k, LEFT)

            base = VGroup(c, k, txt, div, r_lbl, track)
            score_grp = VGroup(r_val, fill)
            return {
                "all": VGroup(base, score_grp, truth_grp),
                "base": base,
                "score": score_grp,
                "fill": fill,
                "r_val": r_val,
                "truth": truth_grp,
                "rect": c,
            }

        left_card = make_hack_card(
            self.t("plain_kicker"),
            THEME.muted_fg,
            self.t("plain_txt"),
            0.58,
            "0.58",
            THEME.primary,
            True,
            self.t("truth_ok"),
        )
        right_card = make_hack_card(
            self.t("hack_kicker"),
            THEME.chart_3,
            self.t("hack_txt"),
            0.96,
            "0.96",
            THEME.chart_3,
            False,
            self.t("truth_bad"),
        )

        left_card["all"].move_to(LEFT * 3.05 + DOWN * 0.08)
        right_card["all"].move_to(RIGHT * 3.05 + DOWN * 0.08)

        hack_pill = word_pill(
            self.t("hack_badge"),
            accent=THEME.chart_8,
            font_size=16,
            pad_x=0.22,
            pad_y=0.09,
            filled=True,
        )
        hack_pill.next_to(right_card["rect"].get_bottom(), UP, buff=0.2).align_to(
            right_card["rect"].get_right(), RIGHT
        ).shift(LEFT * 0.28)

        guard_txt = body(self.t("guard_banner"), font_size=18, color=THEME.fg, weight="MEDIUM")
        guard_box = ui_card(
            width=guard_txt.width + 0.85,
            height=0.76,
            stroke_color=THEME.chart_2,
            stroke_width=1.8,
        )
        guard_box.move_to(DOWN * 2.48)
        guard_txt.move_to(guard_box.get_center())
        guard_banner = VGroup(guard_box, guard_txt)

        with self.speak(self.t("vo9"), pad_after=0.3):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(prompt_pill, shift=DOWN * 0.15), run_time=0.55)
            self.play(
                FadeIn(left_card["base"], shift=UP * 0.18),
                FadeIn(right_card["base"], shift=UP * 0.18),
                run_time=0.95,
            )

        with self.speak(self.t("vo10"), pad_after=0.45):
            # Scores animate in — flattering wrong answer rockets to 0.96!
            self.play(
                FadeIn(left_card["fill"], shift=RIGHT * 0.15),
                FadeIn(left_card["r_val"]),
                run_time=0.75,
            )
            self.play(
                FadeIn(right_card["fill"], shift=RIGHT * 0.2),
                FadeIn(right_card["r_val"]),
                right_card["rect"].animate.set_stroke(THEME.chart_3, width=2.6),
                run_time=0.95,
            )
            # Reveal truth badges + Reward Hacking badge!
            self.play(
                FadeIn(left_card["truth"], shift=UP * 0.12),
                FadeIn(right_card["truth"], shift=UP * 0.12),
                right_card["rect"].animate.set_stroke(THEME.chart_8, width=2.8),
                FadeIn(hack_pill, scale=0.85),
                run_time=0.95,
            )
            self.play(Indicate(hack_pill, color=THEME.chart_8, scale_factor=1.1), run_time=0.7)

        # Outro CTA Card (matching embeddings.py polish)
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.6, cta_txt.width + 1.2),
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        act5_main = VGroup(prompt_pill, left_card["all"], right_card["all"], hack_pill, guard_banner)

        with self.speak(self.t("vo11"), pad_after=0.75) as vo:
            self.play(FadeIn(guard_banner, shift=UP * 0.18), run_time=0.8)
            self.wait(max(0.6, vo.remaining - 3.3))
            self.play(
                FadeOut(act5_main, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.9,
            )

        self.wait(0.6)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
