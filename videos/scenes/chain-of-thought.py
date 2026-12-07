"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/chain-of-thought.

Explains why LLMs stumble on multi-step problems in a single forward pass,
how Chain-of-Thought turns generated tokens into external working memory
and extra compute passes through the Transformer stack, and the trade-off
of modern reasoning models.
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

SCENE_CLASS = "ChainOfThoughtExplainer"
POSTER_AT = {"de": 58.5, "en": 61.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "Chain-of-Thought",
        "subtitle": "Wie Mitdenken Sprachmodelle genauer macht",
        # Act 1
        "ch1": "01  ·  Das Problem",
        "prompt_full": "Berechne:  (17 × 6) + (23 × 4) − 15²",
        "prompt_short": "(17 × 6) + (23 × 4) − 15²  =  ?",
        "layer_lbl": "Transformer-Schicht",
        "fixed_stack_t": "Feste Schichten",
        "fixed_stack_d": "Immer gleich tief",
        "one_pass_t": "1 Token = 1 Durchlauf",
        "one_pass_d": "Kein inneres Notizblatt",
        "overload_msg": "Zu viele Rechenschritte für einen einzigen Durchlauf",
        "wrong_badge": "✗ Falsch",
        "correct_badge": "✓ Richtig",
        "vo1": (
            "Ein Sprachmodell hat kein inneres Notizblatt. "
            "Für jedes einzelne Token, das es ausgibt, durchläuft die Eingabe "
            "genau einmal dieselbe feste Anzahl an Schichten."
        ),
        "vo2": (
            "Muss das Modell eine mehrstufige Aufgabe sofort beantworten, "
            "muss es alle Zwischenschritte in einem einzigen Durchlauf erledigen – "
            "und verrechnet sich dabei leicht."
        ),
        # Act 2
        "ch2": "02  ·  Sofort antworten",
        "direct_title": "Direkt",
        "direct_tag": "1 Durchlauf",
        "cot_title": "Schritt für Schritt",
        "cot_tag": "5 Durchläufe",
        "direct_note": "Sofort geraten  –  kein Zwischenschritt",
        "compute_lbl": "Rechenaufwand",
        "vo3": (
            "Schauen wir uns beide Wege im direkten Vergleich an. "
            "Links muss das Modell sofort antworten: ein Durchlauf, ein Token, fertig. "
            "Die Zahl minus einundzwanzig klingt plausibel – ist aber falsch."
        ),
        # Act 3
        "ch3": "03  ·  Laut mitdenken",
        "ctx_lbl": "neuer Kontext",
        "vo4": (
            "Rechts darf dasselbe Modell laut mitdenken. "
            "Schreibt es zuerst siebzehn mal sechs gleich hundertzwei, "
            "wandert dieser Zwischenschritt direkt zurück in den Kontext."
        ),
        "vo5": (
            "Jedes neue Token löst einen weiteren kompletten Durchlauf durch alle Schichten aus. "
            "So kauft sich das Modell buchstäblich mehr Rechenzeit – "
            "und nutzt den Text als äusseren Arbeitsspeicher."
        ),
        # Act 4A + 4B
        "ch4": "04  ·  Prüfen & Einordnen",
        "vo6": (
            "Jeder einzelne Schritt ist einfach genug für einen Durchlauf. "
            "Am Ende liest das Modell seine eigenen Ergebnisse ab – "
            "und landet sicher bei minus einunddreissig."
        ),
        "rm_title": "Reasoning-Modelle",
        "rm_q": "Frage:  (17 × 6) + (23 × 4) − 15²",
        "rm_think_hdr": "<think>  Verborgene Denk-Tokens",
        "rm_ans": "Antwort:  −31   ✓",
        "rm_foot": "Automatisch – oft verkürzt oder verborgen",
        "trade_title": "Genauigkeit vs. Aufwand",
        "axis_x": "Denk-Tokens (Zeit & Kosten) →",
        "axis_y": "Genauigkeit",
        "pt_direct": "Direkt",
        "pt_cot": "Chain-of-Thought",
        "trade_foot": "Höhere Trefferquote – aber keine Garantie",
        "vo7": (
            "Entdeckt wurde das mit einem simplen Zusatz wie: Denke Schritt für Schritt. "
            "Moderne Reasoning-Modelle tun genau das von selbst – "
            "oft mit verborgenen Denk-Tokens vor der eigentlichen Antwort."
        ),
        "vo8": (
            "Der Preis dafür liegt auf der Hand: mehr Tokens kosten mehr Zeit und Rechenleistung. "
            "Dafür steigt die Trefferquote drastisch – "
            "auch wenn der Gedankengang selbst Fehler enthalten kann."
        ),
        # Act 5
        "ch5": "05  ·  Selbst ausprobieren",
        "sum1_t": "Sofort",
        "sum1_d": "Ein Durchlauf,\nhohe Fehlergefahr",
        "sum2_t": "Mitdenken",
        "sum2_d": "Jedes Token kauft\nneue Rechenzeit",
        "sum3_t": "Arbeitsspeicher",
        "sum3_d": "Sichtbarer Weg,\nprüfbares Ergebnis",
        "cta_title": "Vergleiche beide Modi oben direkt selbst",
        "cta_sub": "Stell demselben Modell eigene Aufgaben – sofort vs. Schritt für Schritt.",
        "vo9": (
            "Mitdenken ist also keine Magie: Jedes ausgeschriebene Zwischenergebnis "
            "wird neuer Kontext und schenkt dem Modell echte Rechenzeit."
        ),
        "vo10": (
            "Probier es oben direkt selbst aus – und vergleiche für eigene Aufgaben, "
            "wann sofort antworten scheitert und Schritt für Schritt trifft."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "Chain-of-Thought",
        "subtitle": "How thinking step by step makes LLMs more accurate",
        # Act 1
        "ch1": "01  ·  The Problem",
        "prompt_full": "Calculate:  (17 × 6) + (23 × 4) − 15²",
        "prompt_short": "(17 × 6) + (23 × 4) − 15²  =  ?",
        "layer_lbl": "Transformer Layer",
        "fixed_stack_t": "Fixed layers",
        "fixed_stack_d": "Always the same depth",
        "one_pass_t": "1 token = 1 pass",
        "one_pass_d": "No hidden scratchpad",
        "overload_msg": "Too many steps to squeeze into a single forward pass",
        "wrong_badge": "✗ Wrong",
        "correct_badge": "✓ Correct",
        "vo1": (
            "A language model has no hidden scratchpad. "
            "For every single token it outputs, the input passes through "
            "the exact same fixed stack of layers just once."
        ),
        "vo2": (
            "When forced to answer a multi-step problem right away, "
            "it has to cram every intermediate calculation into a single pass — "
            "and easily gets it wrong."
        ),
        # Act 2
        "ch2": "02  ·  Direct Answer",
        "direct_title": "Direct",
        "direct_tag": "1 pass",
        "cot_title": "Chain-of-Thought",
        "cot_tag": "5 passes",
        "direct_note": "Guessed at once  –  no working",
        "compute_lbl": "Compute",
        "vo3": (
            "Let's compare both modes side by side. "
            "On the left, the model must answer immediately: one forward pass, one token, done. "
            "Minus twenty-one sounds plausible — yet it is wrong."
        ),
        # Act 3
        "ch3": "03  ·  Thinking Out Loud",
        "ctx_lbl": "new context",
        "vo4": (
            "On the right, the exact same model is allowed to think out loud. "
            "When it first writes seventeen times six equals one hundred two, "
            "that intermediate step feeds straight back into its context."
        ),
        "vo5": (
            "Every new token triggers another full pass through all layers. "
            "That way, the model literally buys itself more compute — "
            "and turns its own text into external working memory."
        ),
        # Act 4A + 4B
        "ch4": "04  ·  Verification & Trade-off",
        "vo6": (
            "Each single step is simple enough for one pass. "
            "At the end, the model reads off its own results — "
            "and lands reliably on minus thirty-one."
        ),
        "rm_title": "Reasoning Models",
        "rm_q": "Prompt:  (17 × 6) + (23 × 4) − 15²",
        "rm_think_hdr": "<think>  Hidden thinking tokens",
        "rm_ans": "Answer:  −31   ✓",
        "rm_foot": "Built in — often shortened or hidden",
        "trade_title": "Accuracy vs. Compute",
        "axis_x": "Thinking tokens (time & cost) →",
        "axis_y": "Accuracy",
        "pt_direct": "Direct",
        "pt_cot": "Chain-of-Thought",
        "trade_foot": "Higher accuracy — yet still no guarantee",
        "vo7": (
            "This started with a simple prompt trick: think step by step. "
            "Modern reasoning models do it automatically — "
            "often generating hidden thinking tokens before giving the final answer."
        ),
        "vo8": (
            "The trade-off is clear: more tokens take more time and compute. "
            "In return, accuracy jumps dramatically — "
            "even though the chain of thought itself is never error-free."
        ),
        # Act 5
        "ch5": "05  ·  Try It Yourself",
        "sum1_t": "Direct",
        "sum1_d": "One pass,\neasy to slip",
        "sum2_t": "Step by step",
        "sum2_d": "Every token buys\nmore compute",
        "sum3_t": "Working memory",
        "sum3_d": "Visible working,\nverifiable result",
        "cta_title": "Compare both modes live right above",
        "cta_sub": "Test the same model on your own problems — Direct vs. Chain-of-Thought.",
        "vo9": (
            "So thinking out loud isn't magic: every written step "
            "becomes new context and buys the model real computation."
        ),
        "vo10": (
            "Try it yourself right above — give the same model your own problem "
            "and watch Direct versus Chain-of-Thought side by side."
        ),
    },
}


def make_layer_stack(
    n_layers: int = 4,
    width: float = 3.6,
    layer_h: float = 0.30,
    buff: float = 0.10,
    label_prefix: str | None = None,
    accent: str | None = None,
) -> VGroup:
    """Create a sleek vertical stack of Transformer layers."""
    stroke = accent or THEME.border
    layers = VGroup()
    for i in range(n_layers):
        rect = RoundedRectangle(
            width=width,
            height=layer_h,
            corner_radius=0.08,
            fill_color=THEME.muted,
            fill_opacity=0.95,
            stroke_color=stroke,
            stroke_width=1.4,
        )
        if label_prefix:
            lbl = mono(f"{label_prefix} {i + 1}", font_size=14, color=THEME.muted_fg)
            lbl.move_to(rect.get_center())
            layers.add(VGroup(rect, lbl))
        else:
            layers.add(VGroup(rect))
    layers.arrange(DOWN, buff=buff)
    return layers


def make_badge(text: str, color: str, font_size: float = 17) -> VGroup:
    """Compact colored pill badge with dynamic width."""
    txt = heading(text, font_size=font_size, color=color, weight="SEMIBOLD")
    box = RoundedRectangle(
        width=txt.width + 0.36,
        height=txt.height + 0.18,
        corner_radius=0.14,
        fill_color=color,
        fill_opacity=0.16,
        stroke_color=color,
        stroke_width=1.5,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def make_compute_meter(
    label: str,
    count_str: str,
    filled_segments: int,
    total_segments: int = 5,
    bar_width: float = 4.95,
    color: str = THEME.primary,
) -> tuple[VGroup, VGroup, VGroup]:
    """Return (full_group, segments_vgroup, count_text) for an animatable compute bar."""
    seg_buff = 0.09
    seg_w = (bar_width - seg_buff * (total_segments - 1)) / total_segments
    segs = VGroup()
    for i in range(total_segments):
        is_on = i < filled_segments
        seg = RoundedRectangle(
            width=seg_w,
            height=0.19,
            corner_radius=0.07,
            fill_color=color if is_on else THEME.muted,
            fill_opacity=1.0,
            stroke_width=0,
        )
        segs.add(seg)
    segs.arrange(RIGHT, buff=seg_buff)

    lbl = body(label, font_size=15, color=THEME.muted_fg, weight="MEDIUM")
    cnt = mono(count_str, font_size=16, color=color if filled_segments > 0 else THEME.muted_fg, weight="BOLD")
    lbl.next_to(segs, UP, buff=0.12, aligned_edge=LEFT)
    cnt.next_to(segs, UP, buff=0.12, aligned_edge=RIGHT)
    return VGroup(lbl, cnt, segs), segs, cnt


class ChainOfThoughtExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /chain-of-thought (~1:35)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_bottleneck()
        self._act2_side_by_side_direct()
        self._act3_chain_of_thought_passes()
        self._act4_verify_and_tradeoff()
        self._act5_summary_and_cta()

    # ------------------------------------------------------------------
    # Helper: animate a glowing forward-pass pulse down a layer stack
    # ------------------------------------------------------------------
    def _pulse_stack(
        self,
        stack: VGroup,
        color: str,
        run_time: float = 0.65,
        reset_after: bool = True,
    ) -> None:
        rects = [layer[0] for layer in stack]
        per_step = run_time / (len(rects) + 1)
        for rect in rects:
            self.play(
                rect.animate.set_fill(color, opacity=0.35).set_stroke(color, width=2.2),
                run_time=per_step,
            )
        if reset_after:
            self.play(
                *[
                    rect.animate.set_fill(THEME.muted, opacity=0.95).set_stroke(THEME.border, width=1.4)
                    for rect in rects
                ],
                run_time=per_step,
            )

    # ------------------------------------------------------------------
    # ACT 1: Title + Why single-pass LLMs stumble on multi-step math
    # ------------------------------------------------------------------
    def _act1_title_and_bottleneck(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=60, color=THEME.fg)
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
            run_time=0.9,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Prompt pill at top
        prompt_txt = mono(self.t("prompt_full"), font_size=22, color=THEME.fg, weight="SEMIBOLD")
        prompt_card = ui_card(
            width=prompt_txt.width + 0.9,
            height=0.72,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        prompt_card.move_to(UP * 2.22)
        prompt_txt.move_to(prompt_card.get_center())
        prompt_grp = VGroup(prompt_card, prompt_txt)

        # Fixed Transformer stack in center
        stack = make_layer_stack(
            n_layers=4,
            width=3.85,
            layer_h=0.31,
            buff=0.10,
            label_prefix=self.t("layer_lbl"),
        )
        stack.move_to(UP * 0.08)

        arr_in = Arrow(
            prompt_card.get_bottom(),
            stack.get_top(),
            buff=0.14,
            color=THEME.muted_fg,
            stroke_width=2.4,
            tip_length=0.18,
        )

        # Left & right side annotations
        left_t = heading(self.t("fixed_stack_t"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        left_d = body(self.t("fixed_stack_d"), font_size=16, color=THEME.muted_fg)
        left_ann = VGroup(left_t, left_d).arrange(DOWN, buff=0.08, aligned_edge=RIGHT)
        left_ann.next_to(stack, LEFT, buff=0.45)

        right_t = heading(self.t("one_pass_t"), font_size=20, color=THEME.primary, weight="SEMIBOLD")
        right_d = body(self.t("one_pass_d"), font_size=16, color=THEME.muted_fg)
        right_ann = VGroup(right_t, right_d).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        right_ann.next_to(stack, RIGHT, buff=0.45)

        # Output slot below stack
        out_q = word_pill("?", accent=THEME.primary, font_size=28, pad_x=0.42, pad_y=0.14)
        out_q.move_to(DOWN * 1.56)
        arr_out = Arrow(
            stack.get_bottom(),
            out_q.get_top(),
            buff=0.12,
            color=THEME.muted_fg,
            stroke_width=2.4,
            tip_length=0.18,
        )

        with self.speak(self.t("vo1"), pad_after=0.3) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(FadeIn(prompt_grp, shift=DOWN * 0.15), run_time=0.7)
            self.play(
                GrowArrow(arr_in),
                LaggedStart(*[FadeIn(layer, shift=DOWN * 0.12) for layer in stack], lag_ratio=0.12),
                run_time=1.0,
            )
            self.play(FadeIn(left_ann, shift=RIGHT * 0.15), FadeIn(right_ann, shift=LEFT * 0.15), run_time=0.75)
            self._pulse_stack(stack, THEME.primary, run_time=0.85, reset_after=True)
            self.play(GrowArrow(arr_out), FadeIn(out_q, scale=0.85), run_time=0.6)

        # vo2: Sub-problems squeeze into one pass -> overload -> wrong answer -21
        sub1 = word_pill("17 × 6", accent=THEME.chart_1, font_size=18, pad_x=0.24, pad_y=0.10)
        sub2 = word_pill("23 × 4", accent=THEME.chart_6, font_size=18, pad_x=0.24, pad_y=0.10)
        sub3 = word_pill("15²", accent=THEME.chart_4, font_size=18, pad_x=0.24, pad_y=0.10)
        subs = VGroup(sub1, sub2, sub3).arrange(RIGHT, buff=0.24)
        subs.move_to(UP * 1.40)

        out_wrong_num = word_pill("−21", accent=THEME.chart_8, font_size=28, pad_x=0.38, pad_y=0.14)
        out_wrong_badge = make_badge(self.t("wrong_badge"), THEME.chart_8, font_size=18)
        out_wrong_grp = VGroup(out_wrong_num, out_wrong_badge).arrange(RIGHT, buff=0.24)
        out_wrong_grp.move_to(DOWN * 1.56)

        overload_txt = body(self.t("overload_msg"), font_size=19, color=THEME.fg, weight="MEDIUM")
        overload_box = ui_card(
            width=overload_txt.width + 0.85,
            height=0.72,
            stroke_color=THEME.chart_8,
            stroke_width=1.8,
        )
        overload_box.move_to(DOWN * 2.55)
        overload_txt.move_to(overload_box.get_center())
        overload = VGroup(overload_box, overload_txt)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                FadeOut(arr_in),
                LaggedStart(
                    FadeIn(sub1, shift=DOWN * 0.12),
                    FadeIn(sub2, shift=DOWN * 0.12),
                    FadeIn(sub3, shift=DOWN * 0.12),
                    lag_ratio=0.18,
                ),
                run_time=1.0,
            )
            # Squeeze all three sub-calculations simultaneously into the single stack
            self.play(
                sub1.animate.scale(0.55).move_to(stack.get_center() + LEFT * 0.35),
                sub2.animate.scale(0.55).move_to(stack.get_center()),
                sub3.animate.scale(0.55).move_to(stack.get_center() + RIGHT * 0.35),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(FadeOut(subs), run_time=0.25)
            self._pulse_stack(stack, THEME.chart_8, run_time=0.8, reset_after=False)
            self.play(
                FadeOut(out_q),
                FadeIn(out_wrong_grp, scale=0.9),
                arr_out.animate.set_color(THEME.chart_8),
                run_time=0.7,
            )
            self.play(FadeIn(overload, shift=UP * 0.18), run_time=0.75)

        self._act1_objects = VGroup(
            prompt_grp, stack, left_ann, right_ann, arr_out, out_wrong_grp, overload
        )

    # ------------------------------------------------------------------
    # ACT 2: Side-by-side comparison — Left: Direct Mode (1 pass -> wrong)
    # ------------------------------------------------------------------
    def _act2_side_by_side_direct(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Shared prompt bar at top center
        sp_txt = mono(self.t("prompt_short"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        sp_box = ui_card(
            width=sp_txt.width + 0.85,
            height=0.60,
            stroke_color=THEME.border,
            stroke_width=1.6,
        )
        sp_box.move_to(UP * 2.38)
        sp_txt.move_to(sp_box.get_center())
        self.shared_prompt = VGroup(sp_box, sp_txt)

        card_w, card_h = 5.75, 4.68
        card_y = -0.45

        # ---- LEFT CARD: DIRECT ----
        l_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.border, stroke_width=1.7)
        l_card.move_to(LEFT * 3.05 + UP * card_y)
        l_title = heading(self.t("direct_title"), font_size=23, color=THEME.fg, weight="BOLD")
        l_title.next_to(l_card.get_top(), DOWN, buff=0.26).align_to(l_card.get_left(), LEFT).shift(RIGHT * 0.34)
        l_tag = make_badge(self.t("direct_tag"), THEME.chart_8, font_size=15)
        l_tag.align_to(l_card.get_right(), RIGHT).shift(LEFT * 0.34).set_y(l_title.get_y())
        l_div = Line(
            l_card.get_left() + RIGHT * 0.32,
            l_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_title.get_bottom()[1] - 0.20)
        l_div.set_x(l_card.get_x())

        # Mini Transformer inside Left Card
        l_stack = make_layer_stack(n_layers=4, width=1.42, layer_h=0.23, buff=0.075)
        l_stack.move_to(np.array([-4.78, -0.22, 0]))
        l_llm_lbl = mono("LLM", font_size=14, color=THEME.muted_fg).next_to(l_stack, DOWN, buff=0.14)

        # Direct Answer box inside Left Card
        l_ans_box = ui_card(
            width=2.55,
            height=1.50,
            stroke_color=THEME.chart_8,
            stroke_width=1.8,
        )
        l_ans_box.move_to(np.array([-1.75, -0.22, 0]))
        l_ans_num = mono("−21", font_size=36, color=THEME.chart_8, weight="BOLD")
        l_ans_badge = make_badge(self.t("wrong_badge"), THEME.chart_8, font_size=16)
        l_ans_inner = VGroup(l_ans_num, l_ans_badge).arrange(DOWN, buff=0.16)
        l_ans_inner.move_to(l_ans_box.get_center())
        l_ans_grp = VGroup(l_ans_box, l_ans_inner)

        l_arr = Arrow(
            l_stack.get_right(),
            l_ans_box.get_left(),
            buff=0.12,
            color=THEME.chart_8,
            stroke_width=2.4,
            tip_length=0.16,
        )

        l_note = body(self.t("direct_note"), font_size=15, color=THEME.muted_fg)
        l_note.move_to(np.array([-3.05, -1.42, 0]))

        l_meter, _, _ = make_compute_meter(
            self.t("compute_lbl"),
            "1×",
            filled_segments=1,
            total_segments=5,
            bar_width=5.05,
            color=THEME.chart_8,
        )
        l_meter.move_to(np.array([-3.05, -2.18, 0]))

        # ---- RIGHT CARD: CHAIN-OF-THOUGHT (shell, dimmed in Act 2) ----
        r_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.border, stroke_width=1.7)
        r_card.move_to(RIGHT * 3.05 + UP * card_y)
        r_title = heading(self.t("cot_title"), font_size=23, color=THEME.primary, weight="BOLD")
        r_title.next_to(r_card.get_top(), DOWN, buff=0.26).align_to(r_card.get_left(), LEFT).shift(RIGHT * 0.34)
        r_tag = make_badge(self.t("cot_tag"), THEME.primary, font_size=15)
        r_tag.align_to(r_card.get_right(), RIGHT).shift(LEFT * 0.34).set_y(r_title.get_y())
        r_div = Line(
            r_card.get_left() + RIGHT * 0.32,
            r_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_title.get_bottom()[1] - 0.20)
        r_div.set_x(r_card.get_x())

        r_stack = make_layer_stack(n_layers=4, width=1.42, layer_h=0.23, buff=0.075)
        r_stack.move_to(np.array([1.28, -0.35, 0]))
        r_llm_lbl = mono("LLM", font_size=14, color=THEME.muted_fg).next_to(r_stack, DOWN, buff=0.14)

        r_meter, r_segs, r_cnt = make_compute_meter(
            self.t("compute_lbl"),
            "0×",
            filled_segments=0,
            total_segments=5,
            bar_width=5.05,
            color=THEME.primary,
        )
        r_meter.move_to(np.array([3.05, -2.18, 0]))

        r_shell = VGroup(r_card, r_title, r_tag, r_div, r_stack, r_llm_lbl, r_meter)

        # Clean dim overlays preserve every child's exact fill_opacity (unlike VGroup.set_opacity)
        r_dim = RoundedRectangle(
            width=card_w + 0.06,
            height=card_h + 0.06,
            corner_radius=0.22,
            fill_color=THEME.bg,
            fill_opacity=0.68,
            stroke_width=0,
        ).move_to(r_card.get_center())
        l_dim = RoundedRectangle(
            width=card_w + 0.06,
            height=card_h + 0.06,
            corner_radius=0.22,
            fill_color=THEME.bg,
            fill_opacity=0.36,
            stroke_width=0,
        ).move_to(l_card.get_center())

        with self.speak(self.t("vo3"), pad_after=0.4):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(self.shared_prompt, shift=DOWN * 0.12),
                FadeIn(l_card, l_title, l_tag, l_div, l_stack, l_llm_lbl, l_meter),
                FadeIn(r_shell),
                FadeIn(r_dim),
                run_time=0.95,
            )
            self._pulse_stack(l_stack, THEME.chart_8, run_time=0.75, reset_after=False)
            self.play(GrowArrow(l_arr), FadeIn(l_ans_grp, scale=0.92), run_time=0.75)
            self.play(FadeIn(l_note, shift=UP * 0.1), run_time=0.55)
            self.play(Indicate(l_ans_badge, color=THEME.chart_8, scale_factor=1.12), run_time=0.65)

        self._left_panel = VGroup(
            l_card, l_title, l_tag, l_div, l_stack, l_llm_lbl, l_arr, l_ans_grp, l_note, l_meter
        )
        self._r_card = r_card
        self._r_shell = r_shell
        self._r_stack = r_stack
        self._r_segs = r_segs
        self._r_cnt = r_cnt
        self._r_meter = r_meter
        self._r_dim = r_dim
        self._l_dim = l_dim

    # ------------------------------------------------------------------
    # ACT 3: Right Card — Chain-of-Thought: Every token triggers a new pass!
    # ------------------------------------------------------------------
    def _act3_chain_of_thought_passes(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Helper for clean monospace step pills inside the right card
        def make_step_pill(expr: str, color: str, y_pos: float) -> VGroup:
            box = RoundedRectangle(
                width=2.98,
                height=0.38,
                corner_radius=0.10,
                fill_color=THEME.bg,
                fill_opacity=0.92,
                stroke_color=color,
                stroke_width=1.5,
            )
            box.move_to(np.array([4.16, y_pos, 0]))
            txt = mono(expr, font_size=17, color=THEME.fg, weight="MEDIUM")
            txt.move_to(box.get_center())
            return VGroup(box, txt)

        step1 = make_step_pill("17 × 6  =  102", THEME.chart_1, 0.72)
        step2 = make_step_pill("23 × 4  =  92", THEME.chart_6, 0.24)
        step3 = make_step_pill("15²  =  225", THEME.chart_4, -0.24)
        step4 = make_step_pill("102 + 92 − 225", THEME.chart_3, -0.72)

        # Output arrow from Transformer stack to steps column
        r_arr_out = Arrow(
            self._r_stack.get_right(),
            np.array([2.60, -0.35, 0]),
            buff=0.08,
            color=THEME.primary,
            stroke_width=2.4,
            tip_length=0.15,
        )

        # Curved feedback arrow: generated step -> feeds back into Transformer top as new context!
        fb_start = np.array([2.64, 0.72, 0])
        fb_end = np.array([1.28, 0.28, 0])
        fb_arrow = CurvedArrow(
            fb_start,
            fb_end,
            angle=0.72,
            color=THEME.primary,
            stroke_width=2.4,
            tip_length=0.16,
        )
        fb_lbl = body(self.t("ctx_lbl"), font_size=14, color=THEME.primary, weight="SEMIBOLD")
        fb_lbl.move_to(np.array([1.72, 0.96, 0]))

        def update_counter(new_text: str, seg_idx: int, col: str = THEME.primary) -> list:
            new_cnt = mono(new_text, font_size=16, color=col, weight="BOLD")
            new_cnt.move_to(self._r_cnt.get_center())
            return [
                Transform(self._r_cnt, new_cnt),
                self._r_segs[seg_idx].animate.set_fill(col, opacity=1.0),
            ]

        # vo4: Activate Right card, Pass 1 -> "17 × 6 = 102" -> feedback loop back into context
        with self.speak(self.t("vo4"), pad_after=0.3):
            self.play(
                Transform(self.chapter, new_chapter),
                FadeOut(self._r_dim),
                FadeIn(self._l_dim),
                self._r_card.animate.set_stroke(THEME.primary, width=2.0),
                run_time=0.8,
            )
            self._pulse_stack(self._r_stack, THEME.chart_1, run_time=0.7, reset_after=True)
            self.play(
                GrowArrow(r_arr_out),
                FadeIn(step1, shift=RIGHT * 0.15),
                *update_counter("1×", 0, THEME.primary),
                run_time=0.75,
            )
            self.play(Create(fb_arrow), FadeIn(fb_lbl), run_time=0.85)
            dot1 = Dot(fb_start, radius=0.075, color=THEME.primary)
            self.add(dot1)
            self.play(MoveAlongPath(dot1, fb_arrow), run_time=0.75, rate_func=smooth)
            self.remove(dot1)

        # vo5: Passes 2, 3, 4 — each token buys another full forward pass!
        with self.speak(self.t("vo5"), pad_after=0.35):
            # Pass 2
            self._pulse_stack(self._r_stack, THEME.chart_6, run_time=0.58, reset_after=True)
            self.play(
                FadeIn(step2, shift=RIGHT * 0.15),
                *update_counter("2×", 1, THEME.primary),
                run_time=0.55,
            )
            dot2 = Dot(fb_start, radius=0.07, color=THEME.chart_6)
            self.add(dot2)
            self.play(MoveAlongPath(dot2, fb_arrow), run_time=0.55, rate_func=smooth)
            self.remove(dot2)

            # Pass 3
            self._pulse_stack(self._r_stack, THEME.chart_4, run_time=0.58, reset_after=True)
            self.play(
                FadeIn(step3, shift=RIGHT * 0.15),
                *update_counter("3×", 2, THEME.primary),
                run_time=0.55,
            )
            dot3 = Dot(fb_start, radius=0.07, color=THEME.chart_4)
            self.add(dot3)
            self.play(MoveAlongPath(dot3, fb_arrow), run_time=0.55, rate_func=smooth)
            self.remove(dot3)

            # Pass 4
            self._pulse_stack(self._r_stack, THEME.chart_3, run_time=0.58, reset_after=True)
            self.play(
                FadeIn(step4, shift=RIGHT * 0.15),
                *update_counter("4×", 3, THEME.primary),
                run_time=0.55,
            )

        self._cot_steps = VGroup(step1, step2, step3, step4)
        self._cot_extras = VGroup(r_arr_out, fb_arrow, fb_lbl)

    # ------------------------------------------------------------------
    # ACT 4: Final verified answer (-31 ✓) + Reasoning Models & Trade-off
    # ------------------------------------------------------------------
    def _act4_verify_and_tradeoff(self) -> None:
        # ---- BEAT 4A: Final pass lands on -31 ✓ right inside comparison! ----
        ans_box = RoundedRectangle(
            width=2.98,
            height=0.54,
            corner_radius=0.12,
            fill_color=THEME.chart_2,
            fill_opacity=0.16,
            stroke_color=THEME.chart_2,
            stroke_width=2.0,
        )
        ans_box.move_to(np.array([4.16, -1.32, 0]))
        ans_val = mono("= −31", font_size=21, color=THEME.chart_2, weight="BOLD")
        ans_chk = heading(self.t("correct_badge"), font_size=16, color=THEME.chart_2, weight="BOLD")
        ans_row = VGroup(ans_val, ans_chk).arrange(RIGHT, buff=0.22)
        ans_row.move_to(ans_box.get_center())
        ans_grp = VGroup(ans_box, ans_row)

        new_cnt5 = mono("5×", font_size=16, color=THEME.chart_2, weight="BOLD")
        new_cnt5.move_to(self._r_cnt.get_center())

        with self.speak(self.t("vo6"), pad_after=0.55):
            # Bring left panel back to full clarity for dramatic side-by-side peak
            self.play(FadeOut(self._l_dim), run_time=0.45)
            # Final pass through Transformer stack
            self._pulse_stack(self._r_stack, THEME.chart_2, run_time=0.72, reset_after=False)
            self.play(
                FadeIn(ans_grp, scale=0.9),
                Transform(self._r_cnt, new_cnt5),
                *[seg.animate.set_fill(THEME.chart_2, opacity=1.0) for seg in self._r_segs],
                self._r_card.animate.set_stroke(THEME.chart_2, width=2.0),
                run_time=0.85,
            )
            self.play(Indicate(ans_grp, color=THEME.chart_2, scale_factor=1.06), run_time=0.75)

        comparison_all = VGroup(
            self.shared_prompt,
            self._left_panel,
            self._r_shell,
            self._cot_steps,
            self._cot_extras,
            ans_grp,
        )

        # ---- BEAT 4B: Hidden reasoning tokens + Accuracy vs. Compute curve ----
        new_chapter = top_bar(self.t("ch4"))
        card_w, card_h = 5.75, 4.95
        card_y = -0.15

        # Left Card: Modern Reasoning Model Pipeline
        rm_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.border, stroke_width=1.7)
        rm_card.move_to(LEFT * 3.05 + UP * card_y)
        rm_title = heading(self.t("rm_title"), font_size=23, color=THEME.fg, weight="BOLD")
        rm_title.next_to(rm_card.get_top(), DOWN, buff=0.28).align_to(rm_card.get_left(), LEFT).shift(RIGHT * 0.34)
        rm_div = Line(
            rm_card.get_left() + RIGHT * 0.32,
            rm_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        rm_div.set_y(rm_title.get_bottom()[1] - 0.20)
        rm_div.set_x(rm_card.get_x())

        rm_q_txt = mono(self.t("rm_q"), font_size=15, color=THEME.fg, weight="MEDIUM")
        rm_q_box = RoundedRectangle(
            width=4.95,
            height=0.52,
            corner_radius=0.12,
            fill_color=THEME.bg,
            fill_opacity=0.95,
            stroke_color=THEME.chart_1,
            stroke_width=1.5,
        )
        rm_q_box.move_to(np.array([-3.05, 1.12, 0]))
        rm_q_txt.move_to(rm_q_box.get_center())
        rm_q = VGroup(rm_q_box, rm_q_txt)

        # Dashed hidden thinking container
        think_center = np.array([-3.05, -0.28, 0])
        think_border = DashedVMobject(
            RoundedRectangle(
                width=4.95,
                height=1.52,
                corner_radius=0.16,
                stroke_color=THEME.chart_4,
                stroke_width=1.8,
                fill_opacity=0,
            ).move_to(think_center),
            num_dashes=34,
        )
        think_fill = RoundedRectangle(
            width=4.95,
            height=1.52,
            corner_radius=0.16,
            fill_color=THEME.chart_4,
            fill_opacity=0.07,
            stroke_width=0,
        ).move_to(think_center)
        think_hdr = mono(self.t("rm_think_hdr"), font_size=14, color=THEME.chart_4, weight="SEMIBOLD")
        think_hdr.next_to(think_fill.get_top(), DOWN, buff=0.14).align_to(think_fill.get_left(), LEFT).shift(RIGHT * 0.22)

        # Compact shimmering reasoning token chips inside the hidden box
        tok_labels_r1 = ["17×6", "→", "102", "23×4", "→", "92"]
        tok_labels_r2 = ["15²", "→", "225", "194−225", "→", "−31"]
        tok_chips = VGroup()
        for row_idx, labels in enumerate((tok_labels_r1, tok_labels_r2)):
            row = VGroup()
            for lbl in labels:
                if lbl == "→":
                    t_m = mono(lbl, font_size=14, color=THEME.muted_fg)
                    row.add(t_m)
                else:
                    t_m = mono(lbl, font_size=14, color=THEME.fg)
                    t_b = RoundedRectangle(
                        width=t_m.width + 0.22,
                        height=0.33,
                        corner_radius=0.08,
                        fill_color=THEME.card,
                        fill_opacity=0.95,
                        stroke_color=THEME.chart_4,
                        stroke_opacity=0.65,
                        stroke_width=1.2,
                    )
                    t_m.move_to(t_b.get_center())
                    row.add(VGroup(t_b, t_m))
            row.arrange(RIGHT, buff=0.10)
            row.move_to(np.array([-3.05, -0.30 - row_idx * 0.42, 0]))
            tok_chips.add(row)

        rm_arr1 = Arrow(
            rm_q_box.get_bottom(),
            think_fill.get_top(),
            buff=0.05,
            color=THEME.muted_fg,
            stroke_width=2.2,
            tip_length=0.14,
            max_tip_length_to_length_ratio=0.45,
        )

        rm_ans_box = RoundedRectangle(
            width=4.95,
            height=0.56,
            corner_radius=0.12,
            fill_color=THEME.chart_2,
            fill_opacity=0.15,
            stroke_color=THEME.chart_2,
            stroke_width=1.8,
        ).move_to(np.array([-3.05, -1.72, 0]))
        rm_ans_txt = mono(self.t("rm_ans"), font_size=18, color=THEME.chart_2, weight="BOLD")
        rm_ans_txt.move_to(rm_ans_box.get_center())
        rm_ans = VGroup(rm_ans_box, rm_ans_txt)

        rm_arr2 = Arrow(
            think_fill.get_bottom(),
            rm_ans_box.get_top(),
            buff=0.05,
            color=THEME.chart_2,
            stroke_width=2.2,
            tip_length=0.14,
            max_tip_length_to_length_ratio=0.45,
        )
        rm_foot = body(self.t("rm_foot"), font_size=14, color=THEME.muted_fg)
        rm_foot.move_to(np.array([-3.05, -2.30, 0]))

        # Right Card: Accuracy vs. Thinking Tokens Curve
        tr_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.border, stroke_width=1.7)
        tr_card.move_to(RIGHT * 3.05 + UP * card_y)
        tr_title = heading(self.t("trade_title"), font_size=23, color=THEME.fg, weight="BOLD")
        tr_title.next_to(tr_card.get_top(), DOWN, buff=0.28).align_to(tr_card.get_left(), LEFT).shift(RIGHT * 0.34)
        tr_div = Line(
            tr_card.get_left() + RIGHT * 0.32,
            tr_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        tr_div.set_y(tr_title.get_bottom()[1] - 0.20)
        tr_div.set_x(tr_card.get_x())

        axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 100, 25],
            x_length=4.35,
            y_length=2.65,
            tips=False,
            axis_config={
                "color": THEME.muted_fg,
                "stroke_width": 1.6,
                "include_ticks": True,
                "tick_size": 0.06,
            },
        )
        axes.move_to(np.array([3.28, -0.22, 0]))

        # Horizontal faint grid lines at 50% and 100%
        grid_lines = VGroup()
        y_tick_lbls = VGroup()
        for val in (0, 50, 100):
            pt_l = axes.c2p(0, val)
            pt_r = axes.c2p(10, val)
            if val > 0:
                gl = Line(pt_l, pt_r, color=THEME.border, stroke_width=0.9, stroke_opacity=0.45)
                grid_lines.add(gl)
            tl = mono(f"{val}%", font_size=13, color=THEME.muted_fg)
            tl.next_to(pt_l, LEFT, buff=0.12)
            y_tick_lbls.add(tl)

        x_lbl = body(self.t("axis_x"), font_size=14, color=THEME.muted_fg)
        x_lbl.next_to(axes.x_axis, DOWN, buff=0.22)
        y_lbl = body(self.t("axis_y"), font_size=14, color=THEME.muted_fg)
        y_lbl.next_to(axes.c2p(0, 100), UP, buff=0.14).align_to(axes.y_axis, LEFT).shift(LEFT * 0.15)

        def acc_fn(x: float) -> float:
            return 16.0 + 78.0 * (1.0 - math.exp(-0.44 * x))

        curve = axes.plot(acc_fn, x_range=[0.35, 9.6], color=THEME.primary, stroke_width=3.6)

        pt_d_pos = axes.c2p(0.65, acc_fn(0.65))
        dot_d = Dot(pt_d_pos, radius=0.095, color=THEME.chart_8)
        lbl_d = heading(self.t("pt_direct"), font_size=16, color=THEME.chart_8, weight="SEMIBOLD")
        lbl_d.next_to(dot_d, RIGHT, buff=0.14).shift(DOWN * 0.04)

        pt_c_pos = axes.c2p(7.2, acc_fn(7.2))
        dot_c = Dot(pt_c_pos, radius=0.095, color=THEME.chart_2)
        ring_c = Circle(radius=0.18, stroke_color=THEME.chart_2, stroke_width=2.0, fill_opacity=0).move_to(pt_c_pos)
        lbl_c = heading(self.t("pt_cot"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        lbl_c.next_to(ring_c, DOWN, buff=0.14).shift(LEFT * 0.35)

        tr_foot = body(self.t("trade_foot"), font_size=14, color=THEME.chart_3, weight="MEDIUM")
        tr_foot.move_to(np.array([3.05, -2.30, 0]))

        # vo7: Hidden reasoning tokens panel
        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(comparison_all, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(rm_card, rm_title, rm_div, tr_card, tr_title, tr_div),
                run_time=0.7,
            )
            self.play(FadeIn(rm_q, shift=DOWN * 0.1), GrowArrow(rm_arr1), run_time=0.65)
            self.play(FadeIn(think_fill, think_border, think_hdr), run_time=0.65)
            self.play(
                LaggedStart(
                    *[FadeIn(chip, scale=0.85) for row in tok_chips for chip in row],
                    lag_ratio=0.08,
                ),
                run_time=1.4,
            )
            self.play(GrowArrow(rm_arr2), FadeIn(rm_ans, scale=0.92), FadeIn(rm_foot), run_time=0.75)

        # vo8: Accuracy vs. Compute curve
        with self.speak(self.t("vo8"), pad_after=0.45):
            self.play(
                Create(axes),
                FadeIn(grid_lines, y_tick_lbls, x_lbl, y_lbl),
                run_time=0.9,
            )
            self.play(FadeIn(dot_d, lbl_d, scale=0.85), run_time=0.55)
            self.play(Create(curve), run_time=1.55, rate_func=smooth)
            self.play(FadeIn(dot_c, ring_c, lbl_c, scale=0.85), run_time=0.65)
            self.play(FadeIn(tr_foot, shift=UP * 0.12), run_time=0.65)

        self._act4_objects = VGroup(
            rm_card, rm_title, rm_div, rm_q, rm_arr1,
            think_fill, think_border, think_hdr, tok_chips,
            rm_arr2, rm_ans, rm_foot,
            tr_card, tr_title, tr_div, axes, grid_lines, y_tick_lbls,
            x_lbl, y_lbl, curve, dot_d, lbl_d, dot_c, ring_c, lbl_c, tr_foot,
        )

    # ------------------------------------------------------------------
    # ACT 5: Visual 3-stage recap + CTA to interactive lab above
    # ------------------------------------------------------------------
    def _act5_summary_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def sum_card(metric: str, title_str: str, desc_str: str, col: str) -> VGroup:
            c = ui_card(width=3.55, height=2.25, stroke_color=THEME.border, stroke_width=1.6)
            top_accent = RoundedRectangle(
                width=1.1,
                height=0.07,
                corner_radius=0.035,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(c.get_top(), DOWN, buff=0.24)
            if metric == "✓":
                m = heading(metric, font_size=38, color=col, weight="BOLD")
            else:
                m = mono(metric, font_size=34, color=col, weight="BOLD")
            t = heading(title_str, font_size=22, color=THEME.fg, weight="BOLD")
            desc_lines = VGroup(
                *[body(line, font_size=16, color=THEME.muted_fg) for line in desc_str.split("\n")]
            ).arrange(DOWN, buff=0.08)
            content = VGroup(m, t, desc_lines).arrange(DOWN, buff=0.16)
            content.move_to(c.get_center() + DOWN * 0.08)
            return VGroup(c, top_accent, content)

        s1 = sum_card("1×", self.t("sum1_t"), self.t("sum1_d"), THEME.chart_8)
        s2 = sum_card("N×", self.t("sum2_t"), self.t("sum2_d"), THEME.primary)
        s3 = sum_card("✓", self.t("sum3_t"), self.t("sum3_d"), THEME.chart_2)

        cards_row = VGroup(s1, s2, s3).arrange(RIGHT, buff=0.58)
        cards_row.move_to(UP * 0.10)

        a12 = Arrow(s1.get_right(), s2.get_left(), buff=0.10, color=THEME.muted_fg, stroke_width=2.2, tip_length=0.16)
        a23 = Arrow(s2.get_right(), s3.get_left(), buff=0.10, color=THEME.primary, stroke_width=2.2, tip_length=0.16)
        summary_grp = VGroup(s1, a12, s2, a23, s3)

        with self.speak(self.t("vo9"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(s1, shift=UP * 0.2),
                    GrowArrow(a12),
                    FadeIn(s2, shift=UP * 0.2),
                    GrowArrow(a23),
                    FadeIn(s3, shift=UP * 0.2),
                    lag_ratio=0.22,
                ),
                run_time=1.8,
            )

        # Final CTA Banner
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.2),
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.8):
            self.play(
                FadeOut(summary_grp, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.9,
            )

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
