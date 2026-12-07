"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/rlvr.

5-act animated explainer (~90-105s) following the behind-ai design system:
- Act 1: Title + RLHF bottleneck (slow, expensive, gameable) -> automatic verification
- Act 2: Verifiable domains (Math, Code, Logic) feeding a fast binary Verifier gate
- Act 3: Parallel rollout tree (GRPO-style) — 4 solution paths, 2 fail (0), 2 succeed (+1)
- Act 4: Policy update (probability shift + accuracy curve) & emergent self-correction
- Act 5: Where RLVR shines vs. where RLHF is still needed + CTA to the RLVR lab above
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
    Arrow,
    Axes,
    Circle,
    Create,
    CubicBezier,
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

SCENE_CLASS = "RlvrExplainer"
POSTER_AT = {"de": 67.5, "en": 66.2}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "RLVR",
        "subtitle": "Reinforcement Learning mit überprüfbaren Belohnungen",
        # Act 1
        "ch1": "01  ·  Das Engpass-Problem",
        "a1_resp_kicker": "MODELL-ANTWORT",
        "a1_task": "17 × 14 = ?",
        "a1_quote": "«Ganz klar 248!\nDas stimmt sicher.»",
        "a1_truth": "Echte Lösung: 238 ✗",
        "a1_rlhf_title": "RLHF-Belohnungsmodell",
        "a1_rlhf_sub": "Schätzt menschlichen Geschmack",
        "a1_rlhf_score": "+0.89",
        "a1_rlhf_verdict": "Klingt selbstsicher → hohe Punktzahl!",
        "a1_bad1": "Langsam",
        "a1_bad2": "Teuer",
        "a1_bad3": "Austricksbar",
        "a1_ver_title": "RLVR-Prüfer (Code)",
        "a1_ver_code": "if ans == 17 * 14: return 1",
        "a1_ver_score": "0.00 ✗",
        "a1_ver_verdict": "248 ≠ 238  →  nicht überredbar!",
        "a1_question": "Was, wenn ein Programm Korrektheit automatisch prüft?",
        "vo1": (
            "Bei RLHF bewerten Menschen oder ein gelerntes Geschmacksmodell die Antworten. "
            "Das ist langsam, teuer und subjektiv – und lässt sich austricksen: "
            "Eine selbstsichere, aber falsche Antwort kann trotzdem hoch punkten."
        ),
        "vo2": (
            "Was aber, wenn wir nicht raten müssen, ob eine Antwort stimmt? "
            "Bei RLVR ersetzt ein einfaches Programm die Bewertung: "
            "Es rechnet nach – und lässt sich von schönem Gerede nicht überreden."
        ),
        # Act 2
        "ch2": "02  ·  Prüfbare Aufgaben",
        "a2_d1_title": "Mathe",
        "a2_d1_expr": "2x + 7 = 19  →  x = 6",
        "a2_d1_chk": "2(6)+7 = 19 ✓",
        "a2_d2_title": "Code",
        "a2_d2_expr": "sort([3, 1, 2]) == [1, 2, 3]",
        "a2_d2_chk": "3/3 PASS ✓",
        "a2_d3_title": "Logik",
        "a2_d3_expr": "A → B,  B → C  ⊢  A → C",
        "a2_d3_chk": "Beweis ✓",
        "a2_gate_kicker": "VERIFIER",
        "a2_gate_title": "Prüf-Gate",
        "a2_gate_code": "check(y)\n→ 1 oder 0",
        "a2_gate_speed": "< 1 ms",
        "a2_out_ok": "✓ +1",
        "a2_out_ok_sub": "Richtig",
        "a2_out_no": "✗ 0",
        "a2_out_no_sub": "Falsch",
        "a2_strip": "Objektiv  ·  Blitzschnell  ·  Kein Mensch nötig",
        "vo3": (
            "Überall dort, wo richtig eindeutig prüfbar ist, glänzt diese Idee: "
            "In der Mathematik wird die Gleichung eingesetzt, beim Programmieren laufen Unit-Tests, "
            "und in der Logik prüft ein Programm jeden Beweisschritt."
        ),
        "vo4": (
            "Alle Antworten laufen durch ein blitzschnelles Prüf-Gate. "
            "Am Ausgang steht ein glasklares Signal: eins für richtig, null für falsch – "
            "ganz ohne menschliches Mitlesen."
        ),
        # Act 3
        "ch3": "03  ·  Parallele Lösungswege",
        "a3_prob_kicker": "AUFGABE",
        "a3_prob_expr": "17 × 14 = ?",
        "a3_model_pill": "LLM  (4×)",
        "a3_p1": "17×10 = 170,  +40  →  210",
        "a3_p2": "17×10 + 17×4 = 170 + 68  →  238",
        "a3_p3": "20×14 = 280,  −30  →  250",
        "a3_p4": "17×7×2 = 119×2  →  238",
        "a3_ver_hdr": "Verifier",
        "a3_r0": "✗ r = 0",
        "a3_r1": "✓ r = +1",
        "a3_summary": "2 richtig (+1)  ·  2 falsch (0)  →  klares Lernsignal",
        "vo5": (
            "Im Training probiert das Modell zu einer einzigen Aufgabe mehrere Lösungswege "
            "gleichzeitig aus – hier vier verschiedene Rechenwege für siebzehn mal vierzehn."
        ),
        "vo6": (
            "Der Prüfer bewertet alle vier Versuche sofort: "
            "Zwei verrechnen sich und bekommen null. "
            "Zwei landen exakt bei 238 und erhalten plus eins."
        ),
        # Act 4
        "ch4": "04  ·  Verstärkung & Selbstkorrektur",
        "a4_pol_title": "Policy-Update (RL)",
        "a4_pol_sub": "Richtige Wege werden wahrscheinlicher",
        "a4_steps_lbl": "RL-Schritte",
        "a4_acc_lbl": "Treffer",
        "a4_em_title": "Emergentes Denken",
        "a4_em_sub": "Entsteht ohne menschliche Vorlagen",
        "a4_cot1": "17 × 14 = 17×10 + 17×4",
        "a4_cot2": "= 170 + 78 = 248  ✗",
        "a4_cot_aha": "«Moment, nochmal prüfen...»",
        "a4_cot3": "17 × 4 = 40 + 28 = 68",
        "a4_cot4": "170 + 68 = 238  ✓ (+1)",
        "a4_em_badge": "Selbstkorrektur verdient mehr +1!",
        "vo7": (
            "Jetzt verstärkt das Reinforcement Learning genau die erfolgreichen Wege: "
            "Ihre Wahrscheinlichkeit steigt, falsche Abkürzungen schrumpfen – "
            "und die Trefferquote klettert Schritt für Schritt nach oben."
        ),
        "vo8": (
            "Das Erstaunliche dabei: Strategien wie Innehalten und Selbstkorrektur – "
            "«Moment, nochmal prüfen» – entstehen ganz von selbst. "
            "Niemand hat sie vorgemacht; sie zahlen sich beim Prüfer einfach öfter aus."
        ),
        # Act 5
        "ch5": "05  ·  Stärken, Grenzen & Labor",
        "a5_rlvr_badge": "Prüfbar",
        "a5_r1_t": "Mathe & Beweise",
        "a5_r1_c": "= 238 ✓",
        "a5_r2_t": "Programmieren",
        "a5_r2_c": "PASS ✓",
        "a5_r3_t": "Logik & Zählen",
        "a5_r3_c": "count() ✓",
        "a5_rlvr_foot": "Eindeutig richtig oder falsch",
        "a5_rlhf_badge": "Offen",
        "a5_h1_t": "Kreatives Schreiben",
        "a5_h1_c": "★ Stil",
        "a5_h2_t": "Gute Erklärungen",
        "a5_h2_c": "★ Ton",
        "a5_h3_t": "Hilfsbereitschaft",
        "a5_h3_c": "★ Urteil",
        "a5_rlhf_foot": "Menschliches Urteil bleibt nötig",
        "a5_synth": "Moderne Reasoning-Modelle kombinieren beides: RLVR für Logik + RLHF für Stil",
        "cta_title": "Probier es oben im RLVR-Labor direkt selbst aus",
        "cta_sub": "Lass das Modell Buchstaben zählen – und vergleiche Prüfer vs. Eindruck.",
        "vo9": (
            "RLVR ist unschlagbar bei Mathe, Code und Logik – überall dort, wo ein Programm prüfen kann. "
            "Für kreative Texte, Tonfall und Empathie braucht es aber weiterhin RLHF. "
            "Moderne Reasoning-Modelle verbinden darum einfach beides."
        ),
        "vo10": (
            "Probier es oben im RLVR-Labor gleich selbst aus: "
            "Lass das Modell Buchstaben zählen, starte den Code-Prüfer – "
            "und schau, was passiert, wenn du zwischen Prüfer und blossem Eindruck umschaltest."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "RLVR",
        "subtitle": "Reinforcement Learning with Verifiable Rewards",
        # Act 1
        "ch1": "01  ·  The Bottleneck",
        "a1_resp_kicker": "MODEL ANSWER",
        "a1_task": "17 × 14 = ?",
        "a1_quote": "“Clearly 248!\nI am 100% sure.”",
        "a1_truth": "True answer: 238 ✗",
        "a1_rlhf_title": "RLHF Reward Model",
        "a1_rlhf_sub": "Guesses human preference",
        "a1_rlhf_score": "+0.89",
        "a1_rlhf_verdict": "Sounds confident → high score!",
        "a1_bad1": "Slow",
        "a1_bad2": "Expensive",
        "a1_bad3": "Gameable",
        "a1_ver_title": "RLVR Verifier (Code)",
        "a1_ver_code": "if ans == 17 * 14: return 1",
        "a1_ver_score": "0.00 ✗",
        "a1_ver_verdict": "248 ≠ 238  →  cannot be fooled!",
        "a1_question": "What if a program verifies correctness automatically?",
        "vo1": (
            "In RLHF, humans or a learned taste model score each answer. "
            "That is slow, expensive, and subjective — and easy to game: "
            "a confident but wrong answer can still earn a high reward."
        ),
        "vo2": (
            "But what if we don't have to guess whether an answer is right? "
            "In RLVR, a simple program replaces the judge: "
            "it checks the result directly — and cannot be talked into anything."
        ),
        # Act 2
        "ch2": "02  ·  Verifiable Domains",
        "a2_d1_title": "Math",
        "a2_d1_expr": "2x + 7 = 19  →  x = 6",
        "a2_d1_chk": "2(6)+7 = 19 ✓",
        "a2_d2_title": "Code",
        "a2_d2_expr": "sort([3, 1, 2]) == [1, 2, 3]",
        "a2_d2_chk": "3/3 PASS ✓",
        "a2_d3_title": "Logic",
        "a2_d3_expr": "A → B,  B → C  ⊢  A → C",
        "a2_d3_chk": "Proof ✓",
        "a2_gate_kicker": "VERIFIER",
        "a2_gate_title": "Check Gate",
        "a2_gate_code": "check(y)\n→ 1 or 0",
        "a2_gate_speed": "< 1 ms",
        "a2_out_ok": "✓ +1",
        "a2_out_ok_sub": "Correct",
        "a2_out_no": "✗ 0",
        "a2_out_no_sub": "Wrong",
        "a2_strip": "Objective  ·  Instant  ·  No human needed",
        "vo3": (
            "This shines wherever correctness is unambiguously checkable: "
            "in math you plug the answer back into the equation, in code you run unit tests, "
            "and in logic a checker validates every proof step."
        ),
        "vo4": (
            "Every attempt passes through an instant verifier gate. "
            "Out comes a crystal-clear binary signal: one for right, zero for wrong — "
            "with zero human supervision."
        ),
        # Act 3
        "ch3": "03  ·  Parallel Rollouts",
        "a3_prob_kicker": "PROBLEM",
        "a3_prob_expr": "17 × 14 = ?",
        "a3_model_pill": "LLM  (4×)",
        "a3_p1": "17×10 = 170,  +40  →  210",
        "a3_p2": "17×10 + 17×4 = 170 + 68  →  238",
        "a3_p3": "20×14 = 280,  −30  →  250",
        "a3_p4": "17×7×2 = 119×2  →  238",
        "a3_ver_hdr": "Verifier",
        "a3_r0": "✗ r = 0",
        "a3_r1": "✓ r = +1",
        "a3_summary": "2 right (+1)  ·  2 wrong (0)  →  clear learning signal",
        "vo5": (
            "During training, the model generates several lines of reasoning in parallel "
            "for a single problem — here, four different ways to compute seventeen times fourteen."
        ),
        "vo6": (
            "The verifier grades all four rollouts in an instant: "
            "two make arithmetic slips and get zero. "
            "Two land squarely on 238 and earn plus one."
        ),
        # Act 4
        "ch4": "04  ·  Reinforcement & Self-Correction",
        "a4_pol_title": "Policy Update (RL)",
        "a4_pol_sub": "Winning paths become more likely",
        "a4_steps_lbl": "RL steps",
        "a4_acc_lbl": "Accuracy",
        "a4_em_title": "Emergent Reasoning",
        "a4_em_sub": "Emerges without human demos",
        "a4_cot1": "17 × 14 = 17×10 + 17×4",
        "a4_cot2": "= 170 + 78 = 248  ✗",
        "a4_cot_aha": "“Wait, let me double-check...”",
        "a4_cot3": "17 × 4 = 40 + 28 = 68",
        "a4_cot4": "170 + 68 = 238  ✓ (+1)",
        "a4_em_badge": "Self-checking earns more +1!",
        "vo7": (
            "Reinforcement learning then boosts the winning trajectories: "
            "their probability rises, flawed shortcuts shrink away, "
            "and overall accuracy climbs step by step."
        ),
        "vo8": (
            "The surprise is what emerges organically: strategies like pausing to self-correct — "
            "“Wait, let me double-check” — appear without human demonstrations, "
            "simply because double-checking wins more plus-one rewards."
        ),
        # Act 5
        "ch5": "05  ·  Strengths, Limits & Lab",
        "a5_rlvr_badge": "Verifiable",
        "a5_r1_t": "Math & Proofs",
        "a5_r1_c": "= 238 ✓",
        "a5_r2_t": "Programming",
        "a5_r2_c": "PASS ✓",
        "a5_r3_t": "Logic & Counting",
        "a5_r3_c": "count() ✓",
        "a5_rlvr_foot": "Unambiguously right or wrong",
        "a5_rlhf_badge": "Open-ended",
        "a5_h1_t": "Creative Writing",
        "a5_h1_c": "★ Style",
        "a5_h2_t": "Clear Explanations",
        "a5_h2_c": "★ Tone",
        "a5_h3_t": "Helpfulness",
        "a5_h3_c": "★ Taste",
        "a5_rlhf_foot": "Human judgment still needed",
        "a5_synth": "Modern reasoning models combine both: RLVR for logic + RLHF for style",
        "cta_title": "Try it yourself in the RLVR lab above",
        "cta_sub": "Let the model count letters — and compare verifier vs. impression.",
        "vo9": (
            "RLVR excels at math, code, and logic — anywhere a program can check the answer. "
            "For creative writing, tone, and helpfulness, RLHF is still essential. "
            "Modern reasoning models simply combine both."
        ),
        "vo10": (
            "Try it yourself in the RLVR lab right above: "
            "let the model count letters, run the code verifier, "
            "and see what happens when you switch between the verifier and a guessed impression."
        ),
    },
}


def _fit_width(mob, max_width: float):
    """Scale down a mobject only if it exceeds max_width."""
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def _tag_chip(text: str, accent: str, font_size: float = 15, filled: bool = False) -> VGroup:
    """Compact dynamic-width chip badge."""
    txt = mono(
        text,
        font_size=font_size,
        color=THEME.primary_fg if filled else accent,
        weight="BOLD",
    )
    box = RoundedRectangle(
        width=txt.width + 0.34,
        height=txt.height + 0.18,
        corner_radius=0.12,
        fill_color=accent if filled else THEME.bg,
        fill_opacity=1.0 if filled else 0.9,
        stroke_color=accent,
        stroke_width=1.5,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


class RlvrExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /rlvr (~90-105s)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_bottleneck()
        self._act2_verifiable_domains()
        self._act3_parallel_rollouts()
        self._act4_policy_and_self_correction()
        self._act5_rlvr_vs_rlhf_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Human Rater / RLHF Bottleneck -> Automatic Verifier
    # ------------------------------------------------------------------
    def _act1_title_and_bottleneck(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=64, color=THEME.fg)
        subtitle = body(self.t("subtitle"), font_size=26, color=THEME.muted_fg)
        _fit_width(subtitle, 11.4)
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
        self.wait(0.4)

        self.chapter = top_bar(self.t("ch1"))

        # Left card: Confident wrong model response
        resp_card = ui_card(width=4.65, height=3.25, stroke_color=THEME.border)
        resp_card.move_to(LEFT * 3.55 + UP * 0.35)

        r_kick = kicker(self.t("a1_resp_kicker"), color=THEME.muted_fg)
        r_kick.scale(0.82)
        r_kick.next_to(resp_card.get_top(), DOWN, buff=0.28).align_to(
            resp_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        r_task = mono(self.t("a1_task"), font_size=22, color=THEME.primary, weight="BOLD")
        r_task.next_to(r_kick, DOWN, buff=0.18, aligned_edge=LEFT)

        quote_txt = body(self.t("a1_quote"), font_size=20, color=THEME.fg, weight="MEDIUM")
        _fit_width(quote_txt, 3.65)
        quote_box = ui_card(
            width=4.0,
            height=1.18,
            corner_radius=0.16,
            fill_color=THEME.muted,
            stroke_color=THEME.border,
            stroke_width=1.2,
        )
        quote_box.move_to(resp_card.get_center() + DOWN * 0.18)
        quote_txt.move_to(quote_box.get_center())

        r_truth = mono(self.t("a1_truth"), font_size=16, color=THEME.chart_8, weight="BOLD")
        r_truth.next_to(resp_card.get_bottom(), UP, buff=0.24)
        resp_group = VGroup(resp_card, r_kick, r_task, quote_box, quote_txt, r_truth)

        # Connecting arrow
        flow_arrow = Arrow(
            resp_card.get_right() + RIGHT * 0.08,
            RIGHT * 0.50 + UP * 0.35,
            buff=0.05,
            color=THEME.muted_fg,
            stroke_width=3.2,
            tip_length=0.22,
        )

        # Right card (Stage 1): RLHF Reward Model (fooled!)
        rlhf_card = ui_card(width=5.35, height=3.25, stroke_color=THEME.chart_3, stroke_width=2.0)
        rlhf_card.move_to(RIGHT * 3.22 + UP * 0.35)

        rlhf_title = heading(self.t("a1_rlhf_title"), font_size=22, color=THEME.fg)
        _fit_width(rlhf_title, 4.7)
        rlhf_title.next_to(rlhf_card.get_top(), DOWN, buff=0.30).align_to(
            rlhf_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        rlhf_sub = body(self.t("a1_rlhf_sub"), font_size=16, color=THEME.muted_fg)
        _fit_width(rlhf_sub, 4.7)
        rlhf_sub.next_to(rlhf_title, DOWN, buff=0.08, aligned_edge=LEFT)

        rlhf_div = Line(
            rlhf_card.get_left() + RIGHT * 0.32,
            rlhf_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        rlhf_div.set_y(rlhf_sub.get_bottom()[1] - 0.22)
        rlhf_div.set_x(rlhf_card.get_x())

        bar_w = 4.65
        rlhf_track = RoundedRectangle(
            width=bar_w,
            height=0.30,
            corner_radius=0.15,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_width=0,
        )
        rlhf_track.move_to(rlhf_card.get_center() + DOWN * 0.28)

        rlhf_fill_init = RoundedRectangle(
            width=0.25,
            height=0.30,
            corner_radius=0.15,
            fill_color=THEME.chart_3,
            fill_opacity=1.0,
            stroke_width=0,
        ).align_to(rlhf_track, LEFT)
        rlhf_fill_init.set_y(rlhf_track.get_y())

        rlhf_fill_high = RoundedRectangle(
            width=bar_w * 0.89,
            height=0.30,
            corner_radius=0.15,
            fill_color=THEME.chart_3,
            fill_opacity=1.0,
            stroke_width=0,
        ).align_to(rlhf_track, LEFT)
        rlhf_fill_high.set_y(rlhf_track.get_y())

        rlhf_score = mono(self.t("a1_rlhf_score"), font_size=24, color=THEME.chart_3, weight="BOLD")
        rlhf_score.next_to(rlhf_track, UP, buff=0.16).align_to(rlhf_track, RIGHT)

        rlhf_verdict = body(self.t("a1_rlhf_verdict"), font_size=16, color=THEME.chart_3, weight="MEDIUM")
        _fit_width(rlhf_verdict, 4.7)
        rlhf_verdict.next_to(rlhf_track, DOWN, buff=0.24).align_to(rlhf_track, LEFT)

        rlhf_group = VGroup(
            rlhf_card, rlhf_title, rlhf_sub, rlhf_div, rlhf_track, rlhf_fill_init, rlhf_score, rlhf_verdict
        )

        # Bottleneck pills at bottom
        p_slow = word_pill(self.t("a1_bad1"), accent=THEME.chart_3, font_size=21, pad_x=0.32, pad_y=0.14)
        p_exp = word_pill(self.t("a1_bad2"), accent=THEME.chart_3, font_size=21, pad_x=0.32, pad_y=0.14)
        p_game = word_pill(self.t("a1_bad3"), accent=THEME.chart_8, font_size=21, pad_x=0.32, pad_y=0.14)
        bad_pills = VGroup(p_slow, p_exp, p_game).arrange(RIGHT, buff=0.55)
        bad_pills.move_to(DOWN * 2.25)

        with self.speak(self.t("vo1"), pad_after=0.3) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.25),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(resp_group, shift=RIGHT * 0.2),
                GrowArrow(flow_arrow),
                FadeIn(rlhf_card, rlhf_title, rlhf_sub, rlhf_div, rlhf_track, rlhf_fill_init, shift=LEFT * 0.2),
                run_time=1.05,
            )
            self.play(
                LaggedStart(
                    FadeIn(p_slow, shift=UP * 0.15),
                    FadeIn(p_exp, shift=UP * 0.15),
                    FadeIn(p_game, shift=UP * 0.15),
                    lag_ratio=0.22,
                ),
                run_time=1.0,
            )
            self.wait(max(0.2, vo.remaining - 2.2))
            self.play(
                Transform(rlhf_fill_init, rlhf_fill_high),
                FadeIn(rlhf_score, rlhf_verdict),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(Indicate(rlhf_score, color=THEME.chart_8, scale_factor=1.18), run_time=0.65)

        # Right card (Stage 2): RLVR Code Verifier (cannot be fooled!)
        ver_card = ui_card(width=5.35, height=3.25, stroke_color=THEME.chart_2, stroke_width=2.2)
        ver_card.move_to(rlhf_card.get_center())

        ver_title = heading(self.t("a1_ver_title"), font_size=22, color=THEME.chart_2)
        _fit_width(ver_title, 4.7)
        ver_title.next_to(ver_card.get_top(), DOWN, buff=0.30).align_to(
            ver_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        ver_code = mono(self.t("a1_ver_code"), font_size=15, color=THEME.primary, weight="MEDIUM")
        _fit_width(ver_code, 4.7)
        ver_code.next_to(ver_title, DOWN, buff=0.11, aligned_edge=LEFT)

        ver_div = Line(
            ver_card.get_left() + RIGHT * 0.32,
            ver_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        ver_div.set_y(ver_code.get_bottom()[1] - 0.22)
        ver_div.set_x(ver_card.get_x())

        ver_track = RoundedRectangle(
            width=bar_w,
            height=0.30,
            corner_radius=0.15,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_width=0,
        ).move_to(ver_card.get_center() + DOWN * 0.28)

        ver_fill = RoundedRectangle(
            width=0.22,
            height=0.30,
            corner_radius=0.15,
            fill_color=THEME.chart_8,
            fill_opacity=1.0,
            stroke_width=0,
        ).align_to(ver_track, LEFT)
        ver_fill.set_y(ver_track.get_y())

        ver_score = mono(self.t("a1_ver_score"), font_size=24, color=THEME.chart_8, weight="BOLD")
        ver_score.next_to(ver_track, UP, buff=0.16).align_to(ver_track, RIGHT)

        ver_verdict = body(self.t("a1_ver_verdict"), font_size=16, color=THEME.chart_2, weight="MEDIUM")
        _fit_width(ver_verdict, 4.7)
        ver_verdict.next_to(ver_track, DOWN, buff=0.24).align_to(ver_track, LEFT)

        ver_group = VGroup(ver_card, ver_title, ver_code, ver_div, ver_track, ver_fill, ver_score, ver_verdict)

        q_txt = body(self.t("a1_question"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        _fit_width(q_txt, 10.6)
        q_box = ui_card(
            width=q_txt.width + 0.9,
            height=0.82,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        q_box.move_to(DOWN * 2.25)
        q_txt.move_to(q_box.get_center())
        q_banner = VGroup(q_box, q_txt)

        with self.speak(self.t("vo2"), pad_after=0.4) as vo:
            self.play(
                FadeOut(bad_pills, shift=DOWN * 0.15),
                FadeIn(q_banner, shift=UP * 0.15),
                run_time=0.75,
            )
            self.wait(max(0.2, vo.remaining - 2.6))
            self.play(
                FadeOut(rlhf_group, shift=UP * 0.18),
                FadeIn(ver_group, shift=UP * 0.18),
                flow_arrow.animate.set_color(THEME.chart_2),
                run_time=0.95,
            )
            self.play(Indicate(ver_card, color=THEME.chart_2, scale_factor=1.03), run_time=0.6)

        self._act1_objects = VGroup(resp_group, flow_arrow, ver_group, q_banner)

    # ------------------------------------------------------------------
    # ACT 2: Verifiable Domains -> Fast Green Verifier Gate
    # ------------------------------------------------------------------
    def _act2_verifiable_domains(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        def domain_card(title_str: str, expr_str: str, chk_str: str, col: str, y_pos: float) -> VGroup:
            card = ui_card(width=5.15, height=1.34, stroke_color=THEME.border)
            card.move_to(LEFT * 3.35 + UP * y_pos)

            stripe = RoundedRectangle(
                width=0.08,
                height=0.86,
                corner_radius=0.04,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(card.get_left(), RIGHT, buff=0.22)

            ttl = heading(title_str, font_size=20, color=THEME.fg, weight="SEMIBOLD")
            ttl.next_to(stripe, RIGHT, buff=0.20).align_to(stripe, UP).shift(DOWN * 0.02)

            chk = _tag_chip(chk_str, THEME.chart_2, font_size=13)
            chk.align_to(card.get_right() + LEFT * 0.22, RIGHT).set_y(ttl.get_y())

            expr = mono(expr_str, font_size=16, color=THEME.muted_fg)
            _fit_width(expr, 4.45)
            expr.next_to(ttl, DOWN, buff=0.18, aligned_edge=LEFT)

            return VGroup(card, stripe, ttl, chk, expr)

        d_math = domain_card(
            self.t("a2_d1_title"), self.t("a2_d1_expr"), self.t("a2_d1_chk"), THEME.chart_1, 1.78
        )
        d_code = domain_card(
            self.t("a2_d2_title"), self.t("a2_d2_expr"), self.t("a2_d2_chk"), THEME.chart_6, 0.14
        )
        d_logic = domain_card(
            self.t("a2_d3_title"), self.t("a2_d3_expr"), self.t("a2_d3_chk"), THEME.chart_4, -1.50
        )
        domains = VGroup(d_math, d_code, d_logic)

        # Central Verifier Gate
        gate_pos = RIGHT * 1.60 + UP * 0.14
        gate_glow = ui_card(
            width=2.92,
            height=2.82,
            corner_radius=0.28,
            fill_color=THEME.chart_2,
            fill_opacity=0.08,
            stroke_color=THEME.chart_2,
            stroke_width=2.8,
        ).move_to(gate_pos)
        gate_glow.set_stroke(opacity=0.35)

        gate_box = ui_card(
            width=2.72,
            height=2.62,
            corner_radius=0.24,
            stroke_color=THEME.chart_2,
            stroke_width=2.4,
        ).move_to(gate_pos)

        g_kick = kicker(self.t("a2_gate_kicker"), color=THEME.chart_2)
        g_kick.scale(0.85)
        g_title = heading(self.t("a2_gate_title"), font_size=22, color=THEME.fg)
        _fit_width(g_title, 2.3)
        g_code = mono(self.t("a2_gate_code"), font_size=16, color=THEME.primary, weight="MEDIUM")
        g_speed = _tag_chip(self.t("a2_gate_speed"), THEME.chart_2, font_size=13)
        g_inner = VGroup(g_kick, g_title, g_code, g_speed).arrange(DOWN, buff=0.20)
        g_inner.move_to(gate_box.get_center())
        gate_group = VGroup(gate_glow, gate_box, g_inner)

        # Smooth Bezier wires from domains -> gate outer edge
        in_wires = VGroup()
        for idx, d in enumerate((d_math, d_code, d_logic)):
            p0 = d[0].get_right() + RIGHT * 0.04
            p3 = gate_glow.get_left() + UP * (0.55 - idx * 0.55) + LEFT * 0.02
            dx = (p3[0] - p0[0]) * 0.55
            wire = CubicBezier(
                p0,
                p0 + RIGHT * dx,
                p3 + LEFT * dx,
                p3,
                color=THEME.chart_2,
                stroke_width=2.4,
                stroke_opacity=0.75,
            )
            in_wires.add(wire)

        # Right output pills (+1 / 0)
        def out_badge(main_str: str, sub_str: str, col: str, y_pos: float) -> VGroup:
            m = mono(main_str, font_size=22, color=col, weight="BOLD")
            s = body(sub_str, font_size=15, color=THEME.muted_fg, weight="MEDIUM")
            inner = VGroup(m, s).arrange(DOWN, buff=0.08)
            box = ui_card(
                width=max(1.92, inner.width + 0.52),
                height=1.10,
                corner_radius=0.18,
                stroke_color=col,
                stroke_width=2.0,
            )
            box.move_to(RIGHT * 4.92 + UP * y_pos)
            inner.move_to(box.get_center())
            return VGroup(box, inner)

        out_ok = out_badge(self.t("a2_out_ok"), self.t("a2_out_ok_sub"), THEME.chart_2, 0.92)
        out_no = out_badge(self.t("a2_out_no"), self.t("a2_out_no_sub"), THEME.chart_8, -0.64)

        arr_ok = Arrow(
            gate_box.get_right() + UP * 0.35,
            out_ok[0].get_left(),
            buff=0.10,
            color=THEME.chart_2,
            stroke_width=3.0,
            tip_length=0.20,
        )
        arr_no = Arrow(
            gate_box.get_right() + DOWN * 0.35,
            out_no[0].get_left(),
            buff=0.10,
            color=THEME.chart_8,
            stroke_width=3.0,
            tip_length=0.20,
        )

        # Bottom summary strip
        strip_txt = body(self.t("a2_strip"), font_size=18, color=THEME.primary, weight="SEMIBOLD")
        _fit_width(strip_txt, 10.6)
        strip_box = ui_card(
            width=strip_txt.width + 0.85,
            height=0.66,
            corner_radius=0.16,
            stroke_color=THEME.border,
            stroke_width=1.4,
        ).move_to(DOWN * 2.74)
        strip_txt.move_to(strip_box.get_center())
        strip_group = VGroup(strip_box, strip_txt)

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                LaggedStart(
                    FadeIn(d_math, shift=RIGHT * 0.25),
                    FadeIn(d_code, shift=RIGHT * 0.25),
                    FadeIn(d_logic, shift=RIGHT * 0.25),
                    lag_ratio=0.32,
                ),
                run_time=1.8,
            )
            self.play(
                LaggedStart(*[Create(w) for w in in_wires], lag_ratio=0.18),
                FadeIn(gate_group, scale=0.92),
                run_time=1.2,
            )

        # Signal pulses traveling into the Verifier gate
        pulses = VGroup(
            Dot(in_wires[0].get_start(), radius=0.085, color=THEME.chart_1),
            Dot(in_wires[1].get_start(), radius=0.085, color=THEME.chart_6),
            Dot(in_wires[2].get_start(), radius=0.085, color=THEME.chart_4),
        )

        with self.speak(self.t("vo4"), pad_after=0.4) as vo:
            self.play(
                *[MoveAlongPath(pulses[i], in_wires[i]) for i in range(3)],
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(
                FadeOut(pulses),
                Indicate(gate_box, color=THEME.chart_2, scale_factor=1.05),
                GrowArrow(arr_ok),
                GrowArrow(arr_no),
                FadeIn(out_ok, shift=LEFT * 0.15),
                FadeIn(out_no, shift=LEFT * 0.15),
                run_time=1.0,
            )
            self.wait(max(0.2, vo.remaining - 1.2))
            self.play(FadeIn(strip_group, shift=UP * 0.15), run_time=0.65)

        self._act2_objects = VGroup(
            domains, in_wires, gate_group, arr_ok, arr_no, out_ok, out_no, strip_group
        )

    # ------------------------------------------------------------------
    # ACT 3: Parallel Rollout Tree (GRPO-style intuition)
    # ------------------------------------------------------------------
    def _act3_parallel_rollouts(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left Prompt + LLM node
        prob_card = ui_card(width=2.65, height=2.35, stroke_color=THEME.primary, stroke_width=2.0)
        prob_card.move_to(LEFT * 4.65 + UP * 0.10)

        p_kick = kicker(self.t("a3_prob_kicker"), color=THEME.primary)
        p_kick.scale(0.82)
        p_expr = mono(self.t("a3_prob_expr"), font_size=24, color=THEME.fg, weight="BOLD")
        p_div = Line(
            prob_card.get_left() + RIGHT * 0.28,
            prob_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.2,
        )
        p_model = _tag_chip(self.t("a3_model_pill"), THEME.chart_1, font_size=15)

        p_kick.next_to(prob_card.get_top(), DOWN, buff=0.28)
        p_expr.next_to(p_kick, DOWN, buff=0.22)
        p_div.set_y(p_expr.get_bottom()[1] - 0.26)
        p_div.set_x(prob_card.get_x())
        p_model.next_to(p_div, DOWN, buff=0.26)
        prob_group = VGroup(prob_card, p_kick, p_expr, p_div, p_model)

        # 4 Parallel Chain-of-Thought rollout cards (spacious gap above bottom summary)
        rollout_specs = [
            ("P1", self.t("a3_p1"), False, 2.16),
            ("P2", self.t("a3_p2"), True, 0.90),
            ("P3", self.t("a3_p3"), False, -0.36),
            ("P4", self.t("a3_p4"), True, -1.62),
        ]

        path_cards = VGroup()
        branches = VGroup()
        ver_arrows = VGroup()
        reward_badges = VGroup()

        for tag_str, trace_str, is_ok, y_pos in rollout_specs:
            card = ui_card(width=5.45, height=0.96, corner_radius=0.16, stroke_color=THEME.border)
            card.move_to(RIGHT * 0.62 + UP * y_pos)

            tag = _tag_chip(tag_str, THEME.muted_fg, font_size=14)
            tag.next_to(card.get_left(), RIGHT, buff=0.18)

            trace = mono(trace_str, font_size=17, color=THEME.fg)
            _fit_width(trace, 4.35)
            trace.next_to(tag, RIGHT, buff=0.18)
            path_cards.add(VGroup(card, tag, trace))

            # Branch curve from Prompt card -> Path card
            p0 = prob_card.get_right() + RIGHT * 0.03
            p3 = card.get_left() + LEFT * 0.03
            dx = (p3[0] - p0[0]) * 0.55
            branch = CubicBezier(
                p0,
                p0 + RIGHT * dx,
                p3 + LEFT * dx,
                p3,
                color=THEME.muted_fg,
                stroke_width=2.2,
                stroke_opacity=0.65,
            )
            branches.add(branch)

            # Right Verifier reward badge
            col = THEME.chart_2 if is_ok else THEME.chart_8
            r_str = self.t("a3_r1") if is_ok else self.t("a3_r0")
            r_txt = mono(r_str, font_size=18, color=col, weight="BOLD")
            r_box = ui_card(
                width=max(1.78, r_txt.width + 0.42),
                height=0.72,
                corner_radius=0.16,
                stroke_color=col,
                stroke_width=2.0,
            )
            r_box.move_to(RIGHT * 5.05 + UP * y_pos)
            r_txt.move_to(r_box.get_center())
            reward_badges.add(VGroup(r_box, r_txt))

            v_arr = Arrow(
                card.get_right() + RIGHT * 0.04,
                r_box.get_left() + LEFT * 0.04,
                buff=0.04,
                color=col,
                stroke_width=2.6,
                tip_length=0.18,
            )
            ver_arrows.add(v_arr)

        ver_hdr = kicker(self.t("a3_ver_hdr"), color=THEME.primary)
        ver_hdr.scale(0.88)
        ver_hdr.move_to(RIGHT * 5.05 + UP * 2.90)

        sum_txt = body(self.t("a3_summary"), font_size=18, color=THEME.fg, weight="MEDIUM")
        _fit_width(sum_txt, 10.6)
        sum_box = ui_card(
            width=sum_txt.width + 0.80,
            height=0.64,
            corner_radius=0.16,
            stroke_color=THEME.chart_2,
            stroke_width=1.6,
        ).move_to(DOWN * 2.78)
        sum_txt.move_to(sum_box.get_center())
        summary_banner = VGroup(sum_box, sum_txt)

        with self.speak(self.t("vo5"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(prob_group, shift=RIGHT * 0.2), run_time=0.75)
            self.play(
                LaggedStart(
                    *[Create(branches[i]) for i in range(4)],
                    lag_ratio=0.16,
                ),
                LaggedStart(
                    *[FadeIn(path_cards[i], shift=RIGHT * 0.2) for i in range(4)],
                    lag_ratio=0.16,
                ),
                run_time=1.85,
            )

        with self.speak(self.t("vo6"), pad_after=0.45):
            self.play(FadeIn(ver_hdr, shift=DOWN * 0.1), run_time=0.45)

            # Grade failing paths (P1 & P3) first, then winning paths (P2 & P4)
            self.play(
                branches[0].animate.set_stroke(color=THEME.chart_8, opacity=0.45, width=2.0),
                branches[2].animate.set_stroke(color=THEME.chart_8, opacity=0.45, width=2.0),
                path_cards[0][0].animate.set_stroke(color=THEME.chart_8, width=1.8),
                path_cards[2][0].animate.set_stroke(color=THEME.chart_8, width=1.8),
                path_cards[0][2].animate.set_opacity(0.62),
                path_cards[2][2].animate.set_opacity(0.62),
                GrowArrow(ver_arrows[0]),
                GrowArrow(ver_arrows[2]),
                FadeIn(reward_badges[0], shift=LEFT * 0.15),
                FadeIn(reward_badges[2], shift=LEFT * 0.15),
                run_time=1.1,
            )
            self.wait(0.35)
            self.play(
                branches[1].animate.set_stroke(color=THEME.chart_2, opacity=1.0, width=3.6),
                branches[3].animate.set_stroke(color=THEME.chart_2, opacity=1.0, width=3.6),
                path_cards[1][0].animate.set_stroke(color=THEME.chart_2, width=2.5),
                path_cards[3][0].animate.set_stroke(color=THEME.chart_2, width=2.5),
                path_cards[1][1][0].animate.set_stroke(color=THEME.chart_2),
                path_cards[1][1][1].animate.set_color(THEME.chart_2),
                path_cards[3][1][0].animate.set_stroke(color=THEME.chart_2),
                path_cards[3][1][1].animate.set_color(THEME.chart_2),
                GrowArrow(ver_arrows[1]),
                GrowArrow(ver_arrows[3]),
                FadeIn(reward_badges[1], shift=LEFT * 0.15),
                FadeIn(reward_badges[3], shift=LEFT * 0.15),
                run_time=1.15,
            )
            self.play(FadeIn(summary_banner, shift=UP * 0.15), run_time=0.65)

        self._act3_objects = VGroup(
            prob_group, branches, path_cards, ver_hdr, ver_arrows, reward_badges, summary_banner
        )

    # ------------------------------------------------------------------
    # ACT 4: Policy Update (Probabilities + Accuracy Curve) & Self-Correction
    # ------------------------------------------------------------------
    def _act4_policy_and_self_correction(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Left Panel: Policy Update + Accuracy Curve
        left_card = ui_card(width=5.55, height=5.35, stroke_color=THEME.border)
        left_card.move_to(LEFT * 3.12 + DOWN * 0.10)

        l_title = heading(self.t("a4_pol_title"), font_size=22, color=THEME.fg)
        _fit_width(l_title, 4.9)
        l_title.next_to(left_card.get_top(), DOWN, buff=0.28).align_to(
            left_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        l_sub = body(self.t("a4_pol_sub"), font_size=15, color=THEME.muted_fg)
        _fit_width(l_sub, 4.9)
        l_sub.next_to(l_title, DOWN, buff=0.07, aligned_edge=LEFT)

        l_div = Line(
            left_card.get_left() + RIGHT * 0.32,
            left_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_sub.get_bottom()[1] - 0.18)
        l_div.set_x(left_card.get_x())

        # 4 probability bars (Before -> After RL)
        bar_specs = [
            ("P1 ✗", 0.26, 0.05, THEME.chart_8),
            ("P2 ✓", 0.24, 0.46, THEME.chart_2),
            ("P3 ✗", 0.26, 0.04, THEME.chart_8),
            ("P4 ✓", 0.24, 0.45, THEME.chart_2),
        ]
        bar_max_w = 3.15
        bar_tracks = VGroup()
        bar_fills_init = VGroup()
        bar_fills_final = VGroup()
        bar_labels = VGroup()
        pct_init_grp = VGroup()
        pct_final_grp = VGroup()

        top_bar_y = l_div.get_y() - 0.34
        for idx, (lbl_s, p0, p1, col) in enumerate(bar_specs):
            y_pos = top_bar_y - idx * 0.46
            lbl = mono(lbl_s, font_size=15, color=col, weight="BOLD")
            lbl.move_to(RIGHT * (left_card.get_left()[0] + 0.68) + UP * y_pos)

            track = RoundedRectangle(
                width=bar_max_w,
                height=0.24,
                corner_radius=0.10,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            track.next_to(lbl, RIGHT, buff=0.18)

            f0 = RoundedRectangle(
                width=max(0.16, bar_max_w * p0),
                height=0.24,
                corner_radius=0.10,
                fill_color=col,
                fill_opacity=0.85,
                stroke_width=0,
            ).align_to(track, LEFT)
            f0.set_y(track.get_y())

            f1 = RoundedRectangle(
                width=max(0.16, bar_max_w * p1),
                height=0.24,
                corner_radius=0.10,
                fill_color=col,
                fill_opacity=1.0 if p1 > p0 else 0.38,
                stroke_width=0,
            ).align_to(track, LEFT)
            f1.set_y(track.get_y())

            t0 = mono(f"{int(round(p0 * 100))}%", font_size=15, color=THEME.muted_fg)
            t0.next_to(track, RIGHT, buff=0.16)

            t1 = mono(
                f"{int(round(p1 * 100))}%",
                font_size=15,
                color=col if p1 > p0 else THEME.muted_fg,
                weight="BOLD" if p1 > p0 else "MEDIUM",
            )
            t1.next_to(track, RIGHT, buff=0.16)

            bar_labels.add(lbl)
            bar_tracks.add(track)
            bar_fills_init.add(f0)
            bar_fills_final.add(f1)
            pct_init_grp.add(t0)
            pct_final_grp.add(t1)

        # Mini Training Accuracy Curve below bars
        l_div2 = Line(
            left_card.get_left() + RIGHT * 0.32,
            left_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.0,
            stroke_opacity=0.65,
        )
        l_div2.set_y(top_bar_y - 3 * 0.46 - 0.34)
        l_div2.set_x(left_card.get_x())

        axes = Axes(
            x_range=[0, 10, 2.5],
            y_range=[0, 100, 50],
            x_length=4.45,
            y_length=1.35,
            tips=False,
            axis_config={
                "stroke_color": THEME.border,
                "stroke_width": 1.6,
                "include_ticks": False,
            },
        )
        axes.move_to(RIGHT * left_card.get_x() + UP * (left_card.get_bottom()[1] + 1.05))

        curve = axes.plot(
            lambda x: 24 + 68 / (1 + np.exp(-0.68 * (x - 4.2))),
            x_range=[0, 10],
            color=THEME.chart_2,
            stroke_width=3.2,
        )
        end_pt = axes.c2p(10, 24 + 68 / (1 + np.exp(-0.68 * (10 - 4.2))))
        end_dot = Dot(end_pt, radius=0.075, color=THEME.chart_2)
        end_pct = mono("91%", font_size=16, color=THEME.chart_2, weight="BOLD")
        end_pct.next_to(end_dot, UP, buff=0.10).shift(LEFT * 0.12)

        ax_x_lbl = body(self.t("a4_steps_lbl"), font_size=13, color=THEME.muted_fg)
        ax_x_lbl.next_to(axes.x_axis, DOWN, buff=0.10).align_to(axes.x_axis, RIGHT)
        ax_y_lbl = body(self.t("a4_acc_lbl"), font_size=13, color=THEME.muted_fg)
        ax_y_lbl.next_to(axes.y_axis, UP, buff=0.08).align_to(axes.y_axis, LEFT)

        left_static = VGroup(
            left_card, l_title, l_sub, l_div, bar_labels, bar_tracks, l_div2, axes, ax_x_lbl, ax_y_lbl
        )

        # Right Panel: Emergent Self-Correction Trace
        right_card = ui_card(width=5.85, height=5.35, stroke_color=THEME.border)
        right_card.move_to(RIGHT * 3.02 + DOWN * 0.10)

        r_title = heading(self.t("a4_em_title"), font_size=22, color=THEME.fg)
        _fit_width(r_title, 5.2)
        r_title.next_to(right_card.get_top(), DOWN, buff=0.28).align_to(
            right_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        r_sub = body(self.t("a4_em_sub"), font_size=15, color=THEME.muted_fg)
        _fit_width(r_sub, 5.2)
        r_sub.next_to(r_title, DOWN, buff=0.07, aligned_edge=LEFT)

        r_div = Line(
            right_card.get_left() + RIGHT * 0.32,
            right_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_sub.get_bottom()[1] - 0.18)
        r_div.set_x(right_card.get_x())

        cot_box = ui_card(
            width=5.20,
            height=3.05,
            corner_radius=0.18,
            fill_color=THEME.bg,
            stroke_color=THEME.border,
            stroke_width=1.4,
        )
        cot_box.move_to(RIGHT * right_card.get_x() + UP * (r_div.get_y() - 1.72))

        cot1 = mono(self.t("a4_cot1"), font_size=17, color=THEME.muted_fg)
        _fit_width(cot1, 4.75)
        cot1.next_to(cot_box.get_top(), DOWN, buff=0.26).align_to(cot_box.get_left(), LEFT).shift(RIGHT * 0.24)

        cot2 = mono(self.t("a4_cot2"), font_size=17, color=THEME.chart_8)
        _fit_width(cot2, 4.75)
        cot2.next_to(cot1, DOWN, buff=0.18, aligned_edge=LEFT)

        aha_txt = heading(self.t("a4_cot_aha"), font_size=18, color=THEME.chart_3, weight="SEMIBOLD")
        _fit_width(aha_txt, 4.4)
        aha_pill = ui_card(
            width=aha_txt.width + 0.44,
            height=0.52,
            corner_radius=0.14,
            fill_color=THEME.card,
            stroke_color=THEME.chart_3,
            stroke_width=1.8,
        )
        aha_pill.next_to(cot2, DOWN, buff=0.26, aligned_edge=LEFT)
        aha_txt.move_to(aha_pill.get_center())
        aha_group = VGroup(aha_pill, aha_txt)

        cot3 = mono(self.t("a4_cot3"), font_size=17, color=THEME.fg)
        _fit_width(cot3, 4.75)
        cot3.next_to(aha_pill, DOWN, buff=0.26, aligned_edge=LEFT)

        cot4 = mono(self.t("a4_cot4"), font_size=18, color=THEME.chart_2, weight="BOLD")
        _fit_width(cot4, 4.75)
        cot4.next_to(cot3, DOWN, buff=0.16, aligned_edge=LEFT)

        em_badge_txt = body(self.t("a4_em_badge"), font_size=16, color=THEME.primary, weight="SEMIBOLD")
        _fit_width(em_badge_txt, 4.8)
        em_badge_box = ui_card(
            width=em_badge_txt.width + 0.56,
            height=0.56,
            corner_radius=0.14,
            stroke_color=THEME.primary,
            stroke_width=1.6,
        )
        em_badge_box.next_to(right_card.get_bottom(), UP, buff=0.26)
        em_badge_box.set_x(right_card.get_x())
        em_badge_txt.move_to(em_badge_box.get_center())
        em_badge = VGroup(em_badge_box, em_badge_txt)

        right_frame = VGroup(right_card, r_title, r_sub, r_div, cot_box)

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(left_static, bar_fills_init, pct_init_grp, shift=RIGHT * 0.18),
                FadeIn(right_frame, shift=LEFT * 0.18),
                run_time=0.95,
            )
            self.play(
                *[Transform(bar_fills_init[i], bar_fills_final[i]) for i in range(4)],
                *[Transform(pct_init_grp[i], pct_final_grp[i]) for i in range(4)],
                Create(curve),
                run_time=1.85,
                rate_func=smooth,
            )
            self.play(FadeIn(end_dot, end_pct, scale=0.85), run_time=0.5)

        with self.speak(self.t("vo8"), pad_after=0.45):
            self.play(FadeIn(cot1, shift=UP * 0.1), run_time=0.6)
            self.play(FadeIn(cot2, shift=UP * 0.1), run_time=0.7)
            self.wait(0.35)
            self.play(FadeIn(aha_group, scale=0.92), run_time=0.7)
            self.play(Indicate(aha_pill, color=THEME.chart_3, scale_factor=1.06), run_time=0.65)
            self.play(
                FadeIn(cot3, shift=UP * 0.1),
                FadeIn(cot4, shift=UP * 0.1),
                right_card.animate.set_stroke(color=THEME.chart_2, width=2.0),
                run_time=0.95,
            )
            self.play(FadeIn(em_badge, shift=UP * 0.15), run_time=0.65)

        self._act4_objects = VGroup(
            left_static,
            bar_fills_init,
            pct_init_grp,
            curve,
            end_dot,
            end_pct,
            right_frame,
            cot1,
            cot2,
            aha_group,
            cot3,
            cot4,
            em_badge,
        )

    # ------------------------------------------------------------------
    # ACT 5: Where RLVR Shines vs. RLHF + Outro CTA to Interactive Lab
    # ------------------------------------------------------------------
    def _act5_rlvr_vs_rlhf_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def domain_panel(
            header_name: str,
            badge_str: str,
            accent: str,
            items: list[tuple[str, str]],
            foot_str: str,
            x_center: float,
        ) -> VGroup:
            card = ui_card(width=5.65, height=4.25, stroke_color=accent, stroke_width=2.0)
            card.move_to(RIGHT * x_center + UP * 0.22)

            hdr = heading(header_name, font_size=28, color=accent)
            hdr.next_to(card.get_top(), DOWN, buff=0.30).align_to(card.get_left(), LEFT).shift(RIGHT * 0.34)

            badge = _tag_chip(badge_str, accent, font_size=14, filled=True)
            badge.align_to(card.get_right() + LEFT * 0.34, RIGHT).set_y(hdr.get_y())

            div = Line(
                card.get_left() + RIGHT * 0.34,
                card.get_right() + LEFT * 0.34,
                color=THEME.border,
                stroke_width=1.2,
            )
            div.set_y(hdr.get_bottom()[1] - 0.24)
            div.set_x(card.get_x())

            rows = VGroup()
            for idx, (label_s, chip_s) in enumerate(items):
                row_y = div.get_y() - 0.48 - idx * 0.78
                row_bg = ui_card(
                    width=4.95,
                    height=0.60,
                    corner_radius=0.14,
                    fill_color=THEME.bg,
                    stroke_color=THEME.border,
                    stroke_width=1.1,
                ).move_to(RIGHT * x_center + UP * row_y)

                dot = Dot(radius=0.07, color=accent)
                dot.next_to(row_bg.get_left(), RIGHT, buff=0.22)

                lbl = heading(label_s, font_size=18, color=THEME.fg, weight="MEDIUM")
                _fit_width(lbl, 2.85)
                lbl.next_to(dot, RIGHT, buff=0.16)

                ch = _tag_chip(chip_s, accent, font_size=13)
                ch.align_to(row_bg.get_right() + LEFT * 0.16, RIGHT).set_y(row_y)

                rows.add(VGroup(row_bg, dot, lbl, ch))

            foot = body(foot_str, font_size=16, color=accent, weight="SEMIBOLD")
            _fit_width(foot, 5.0)
            foot.next_to(card.get_bottom(), UP, buff=0.26)
            foot.set_x(card.get_x())

            return VGroup(card, hdr, badge, div, rows, foot)

        rlvr_panel = domain_panel(
            "RLVR",
            self.t("a5_rlvr_badge"),
            THEME.chart_2,
            [
                (self.t("a5_r1_t"), self.t("a5_r1_c")),
                (self.t("a5_r2_t"), self.t("a5_r2_c")),
                (self.t("a5_r3_t"), self.t("a5_r3_c")),
            ],
            self.t("a5_rlvr_foot"),
            x_center=-3.05,
        )

        rlhf_panel = domain_panel(
            "RLHF",
            self.t("a5_rlhf_badge"),
            THEME.chart_4,
            [
                (self.t("a5_h1_t"), self.t("a5_h1_c")),
                (self.t("a5_h2_t"), self.t("a5_h2_c")),
                (self.t("a5_h3_t"), self.t("a5_h3_c")),
            ],
            self.t("a5_rlhf_foot"),
            x_center=3.05,
        )

        # Synthesis banner below
        synth_txt = body(self.t("a5_synth"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        _fit_width(synth_txt, 11.1)
        synth_box = ui_card(
            width=synth_txt.width + 0.85,
            height=0.72,
            corner_radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        ).move_to(DOWN * 2.58)
        synth_txt.move_to(synth_box.get_center())
        synth_group = VGroup(synth_box, synth_txt)

        with self.speak(self.t("vo9"), pad_after=0.4) as vo:
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(rlvr_panel, shift=RIGHT * 0.2), run_time=1.05)
            self.wait(0.6)
            self.play(FadeIn(rlhf_panel, shift=LEFT * 0.2), run_time=1.05)
            self.wait(max(0.2, vo.remaining - 1.5))
            self.play(FadeIn(synth_group, shift=UP * 0.18), run_time=0.8)

        # Outro CTA Banner directly connecting to the RLVR lab above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        _fit_width(cta_title, 10.6)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        _fit_width(cta_sub, 10.6)
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.6, cta_txt.width + 1.1),
            height=1.45,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        # Subtle upward arrow indicator hinting at the interactive lab above
        lab_hint_ring = Circle(
            radius=0.22,
            stroke_color=THEME.chart_2,
            stroke_width=2.0,
            fill_color=THEME.chart_2,
            fill_opacity=0.15,
        ).next_to(cta_box, UP, buff=0.35)
        lab_arrow = Arrow(
            lab_hint_ring.get_bottom() + UP * 0.06,
            lab_hint_ring.get_top() + DOWN * 0.06,
            buff=0.0,
            color=THEME.chart_2,
            stroke_width=3.0,
            tip_length=0.14,
        )
        lab_ptr = VGroup(lab_hint_ring, lab_arrow)

        with self.speak(self.t("vo10"), pad_after=0.7) as vo:
            self.play(
                FadeOut(rlvr_panel, rlhf_panel, synth_group, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                FadeIn(lab_ptr, shift=UP * 0.15),
                run_time=0.95,
            )
            self.wait(max(0.3, vo.remaining - 1.2))
            self.play(lab_ptr.animate.shift(UP * 0.14), run_time=0.45, rate_func=smooth)
            self.play(lab_ptr.animate.shift(DOWN * 0.14), run_time=0.45, rate_func=smooth)

        self.wait(0.5)
        self.play(FadeOut(cta_group, lab_ptr, self.chapter), run_time=0.65)
