"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/training.

5-act visual explanation of LLM Pretraining:
- Act 1: Freshly initialized neural network (random weight dials -> flat noisy guesses).
- Act 2: The Pretraining loop (context -> prediction -> compare to truth -> red Loss -> backprop nudge).
- Act 3: Animated NumberPlane Loss curve dropping while true-word probability rises 12% -> 84%.
- Act 4: Why next-word prediction forces understanding (grammar, world facts, reasoning layers).
- Act 5: Frontier compute & energy scale + frozen weights + CTA to live mini-model above.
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
    mono,
    top_bar,
    ui_card,
    word_pill,
)
from lib.voiceover import BehindAIScene

SCENE_CLASS = "TrainingExplainer"
POSTER_AT = {"de": 55.5, "en": 51.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "Pretraining",
        "subtitle": "Wie ein neuronales Netz aus Zufall Sprache lernt",
        # Act 1
        "ch1": "01  ·  Start bei null",
        "ctx_prefix": "Die Katze sitzt auf der",
        "dials_title": "Zufällige Gewichte (θ)",
        "dials_sub": "Millionen Stellschrauben ohne Wissen",
        "pred0_title": "Vorhersage (Schritt 0)",
        "pred0_sub": "Flache, zufällige Schätzungen",
        "w_true": "Matte",
        "w_d1": "Wolke",
        "w_d2": "Gabel",
        "w_d3": "Musik",
        "w_d4": "Stein",
        "vo1": (
            "Ein frisch erstelltes neuronales Netz weiss am Anfang gar nichts. "
            "Seine Millionen von Stellschrauben – die Gewichte – stehen komplett auf Zufall."
        ),
        "vo2": (
            "Fragt man es nach dem nächsten Wort in einem Satz, rät es völlig blind. "
            "Alle Wörter wirken für das Netz fast gleich wahrscheinlich."
        ),
        # Act 2
        "ch2": "02  ·  Die Lernschleife",
        "box_ctx": "Kontext",
        "ctx_l1": "Die Katze",
        "ctx_l2": "sitzt auf der",
        "box_net": "Netz (θ)",
        "box_pred": "Vorhersage",
        "box_truth": "Echtes Wort",
        "truth_sub": "aus dem Text",
        "loss_title": "Fehler (Loss)",
        "loss_note_hi": "Richtiges Wort nur bei 12%",
        "loss_note_lo": "Fehler sinkt nach dem Schritt",
        "backprop_lbl": "Rückwärts: Gewichte leicht drehen (Δθ)",
        "vo3": (
            "Genau hier beginnt das Pretraining. Das Netz liest einen Textanfang, "
            "macht eine Vorhersage und vergleicht sie mit dem echten nächsten Wort. "
            "Der Abstand dazwischen ist der Fehler – der Loss."
        ),
        "vo4": (
            "Jetzt kommt der Trick: Dieser Fehler fliesst rückwärts durch das Netz "
            "und dreht jede Stellschraube ein winziges Stück in die richtige Richtung."
        ),
        # Act 3
        "ch3": "03  ·  Milliarden Schritte",
        "curve_title": "Fehlerkurve (Loss)",
        "curve_x": "Trainings-Tokens (Billionen)",
        "curve_y": "Loss",
        "random_ref": "Zufall",
        "prob_title": "Nächstes Wort",
        "prob_ctx": "«Die Katze sitzt auf der …»",
        "status_noise": "Anfangs: reiner Zufall",
        "status_sharp": "Treffsicher: klare Sprache",
        "vo5": (
            "Ein einzelner Schritt verändert fast nichts. "
            "Doch wiederholt man diese Schleife Milliarden Male über riesige Textmengen, "
            "fällt die Fehlerkurve stetig nach unten."
        ),
        "vo6": (
            "Gleichzeitig wird die Vorhersage immer treffsicherer: "
            "Das richtige nächste Wort steigt von zwölf auf vierundachtzig Prozent, "
            "während der Zufall verschwindet."
        ),
        # Act 4
        "ch4": "04  ·  Verstehen durch Vorhersage",
        "net_layers_title": "Innere Schichten im Netz",
        "net_layers_sub": "Entstehen allein aus dem Druck zur Vorhersage",
        "layer_1": "Grammatik",
        "layer_2": "Weltwissen",
        "layer_3": "Logik",
        "ex1_ctx": "Der Hund bellt, die Hunde …",
        "ex1_ans": "bellen",
        "ex2_ctx": "Die Hauptstadt von Japan ist …",
        "ex2_ans": "Tokio",
        "ex3_ctx": "3 + 5 = 8, also 8 − 3 = …",
        "ex3_ans": "5",
        "vo7": (
            "Warum entsteht aus einem so einfachen Spiel echte Fähigkeit? "
            "Weil reines Raten irgendwann nicht mehr reicht, um den Fehler weiter zu senken."
        ),
        "vo8": (
            "Um zuverlässig das nächste Wort zu treffen, muss das Netz innere Schichten ausbilden: "
            "für Grammatik, für Weltwissen und sogar für logische Zusammenhänge."
        ),
        # Act 5
        "ch5": "05  ·  Skalierung & Aufwand",
        "s1_kicker": "Daten",
        "s1_val": "~15 Billionen",
        "s1_d1": "Tokens aus Büchern,",
        "s1_d2": "Artikeln & Code",
        "s2_kicker": "Rechenleistung",
        "s2_val": "10 000+ GPUs",
        "s2_d1": "Wochen bis Monate",
        "s2_d2": "Training am Stück",
        "s3_kicker": "Energie",
        "s3_val": "Megawatt",
        "s3_d1": "Strombedarf einer",
        "s3_d2": "ganzen Kleinstadt",
        "phase_1": "Pretraining",
        "phase_2": "Gewichte fest (θ)",
        "phase_3": "Einsatz & Finetuning",
        "cta_title": "Trainiere das Mini-Modell oben live im Browser",
        "cta_sub": "Drück auf Start und sieh zu, wie der Loss fällt und Sprache entsteht.",
        "vo9": (
            "Bei grossen KI-Modellen hat dieses Lernen gewaltige Ausmasse: "
            "Billionen Tokens, zehntausende Grafikkarten über Wochen – "
            "und der Strombedarf einer ganzen Kleinstadt. Danach stehen alle Gewichte fest."
        ),
        "vo10": (
            "Das Prinzip funktioniert aber auch ganz klein. "
            "Drück oben auf Start und sieh live zu, wie aus Zufall Schritt für Schritt Sprache wird."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Training",
        "title": "Pre-training",
        "subtitle": "How a neural network learns language from scratch",
        # Act 1
        "ch1": "01  ·  Starting from Zero",
        "ctx_prefix": "The cat sits on the",
        "dials_title": "Random Weights (θ)",
        "dials_sub": "Millions of untrained dials",
        "pred0_title": "Prediction (Step 0)",
        "pred0_sub": "Flat, noisy guesses",
        "w_true": "mat",
        "w_d1": "cloud",
        "w_d2": "fork",
        "w_d3": "music",
        "w_d4": "stone",
        "vo1": (
            "A freshly created neural network knows nothing at all. "
            "Its millions of tunable dials — the weights — start out completely random."
        ),
        "vo2": (
            "Ask it to predict the next word in a sentence, and it guesses blindly. "
            "Almost every word looks equally likely."
        ),
        # Act 2
        "ch2": "02  ·  The Learning Loop",
        "box_ctx": "Context",
        "ctx_l1": "The cat",
        "ctx_l2": "sits on the",
        "box_net": "Model (θ)",
        "box_pred": "Prediction",
        "box_truth": "True Token",
        "truth_sub": "from the text",
        "loss_title": "Error (Loss)",
        "loss_note_hi": "True token was only at 12%",
        "loss_note_lo": "Loss drops after the nudge",
        "backprop_lbl": "Backward: nudge weights slightly (Δθ)",
        "vo3": (
            "This is where pre-training begins. The network reads a context, "
            "outputs probabilities, and compares them to the true next token. "
            "The gap between them is the error — the loss."
        ),
        "vo4": (
            "Now comes the key step: that error flows backward through the network, "
            "nudging every single weight a tiny bit in the right direction."
        ),
        # Act 3
        "ch3": "03  ·  Billions of Steps",
        "curve_title": "Loss Curve",
        "curve_x": "Training tokens (trillions)",
        "curve_y": "Loss",
        "random_ref": "Random",
        "prob_title": "Next Word",
        "prob_ctx": '"The cat sits on the …"',
        "status_noise": "At start: pure noise",
        "status_sharp": "Confident: plausible language",
        "vo5": (
            "One step barely changes anything. "
            "Repeat this loop billions of times across massive text corpora, "
            "and the loss curve drops smoothly downward."
        ),
        "vo6": (
            "At the same time, the prediction sharpens dramatically: "
            "the right continuation climbs from twelve to eighty-four percent, "
            "while noisy guesses fade away."
        ),
        # Act 4
        "ch4": "04  ·  Understanding via Prediction",
        "net_layers_title": "Internal Network Layers",
        "net_layers_sub": "Emerge purely from prediction pressure",
        "layer_1": "Grammar",
        "layer_2": "World Facts",
        "layer_3": "Reasoning",
        "ex1_ctx": "The dog barks, the dogs …",
        "ex1_ans": "bark",
        "ex2_ctx": "The capital of Japan is …",
        "ex2_ans": "Tokyo",
        "ex3_ctx": "3 + 5 = 8, so 8 − 3 = …",
        "ex3_ans": "5",
        "vo7": (
            "Why does such a simple game lead to deep capability? "
            "Because pure guessing quickly hits a ceiling if you want to keep lowering the loss."
        ),
        "vo8": (
            "To reliably predict what comes next, the network is forced to build internal layers — "
            "capturing grammar, world facts, and even step-by-step reasoning."
        ),
        # Act 5
        "ch5": "05  ·  Scale & Cost",
        "s1_kicker": "Data",
        "s1_val": "~15 Trillion",
        "s1_d1": "tokens from books,",
        "s1_d2": "web & code",
        "s2_kicker": "Compute",
        "s2_val": "10,000+ GPUs",
        "s2_d1": "weeks to months",
        "s2_d2": "of continuous runs",
        "s3_kicker": "Energy",
        "s3_val": "Megawatts",
        "s3_d1": "power demand of",
        "s3_d2": "a small town",
        "phase_1": "Pre-training",
        "phase_2": "Weights frozen (θ)",
        "phase_3": "Use & Fine-tuning",
        "cta_title": "Train the live mini-model above in your browser",
        "cta_sub": "Press start and watch the loss drop as noise turns into language.",
        "vo9": (
            "At frontier scale, pre-training is enormous: "
            "trillions of tokens, tens of thousands of GPUs running for weeks, "
            "and the electricity of a small town. Once finished, all weights freeze."
        ),
        "vo10": (
            "Yet the exact same mechanism runs right here. "
            "Press start on the mini-model above and watch random noise turn into language, step by step."
        ),
    },
}


def make_dial(
    radius: float = 0.28,
    angle: float = 0.6,
    color: str = THEME.primary,
    val_text: str | None = None,
) -> VGroup:
    """Circular parameter dial (Stellschraube) with rotatable needle."""
    ring = Circle(
        radius=radius,
        fill_color=THEME.muted,
        fill_opacity=1.0,
        stroke_color=THEME.border,
        stroke_width=1.8,
    )
    tick = Line(
        ring.get_center() + UP * (radius * 0.72),
        ring.get_center() + UP * (radius * 0.96),
        color=THEME.muted_fg,
        stroke_width=1.4,
    )
    needle_end = ring.get_center() + np.array(
        [radius * 0.76 * math.cos(angle), radius * 0.76 * math.sin(angle), 0.0]
    )
    needle = Line(
        ring.get_center(),
        needle_end,
        color=color,
        stroke_width=2.8,
    )
    hub = Dot(ring.get_center(), radius=0.045, color=color)
    parts = [ring, tick, needle, hub]
    if val_text is not None:
        lbl = mono(val_text, font_size=12, color=THEME.muted_fg)
        lbl.next_to(ring, DOWN, buff=0.07)
        parts.append(lbl)
    return VGroup(*parts)


class TrainingExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /training (~1:35–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_random_network()
        self._act2_pretraining_loop()
        self._act3_loss_curve_and_probs()
        self._act4_emergent_understanding()
        self._act5_scale_and_outro()

    # ------------------------------------------------------------------
    # ACT 1: Title + Fresh neural network with random dials & noisy guesses
    # ------------------------------------------------------------------
    def _act1_random_network(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=62, color=THEME.fg)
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
            run_time=0.85,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.55)
        self.wait(0.4)

        self.chapter = top_bar(self.t("ch1"))

        # Top context pill bar
        ctx_text = heading(self.t("ctx_prefix"), font_size=24, color=THEME.fg, weight="MEDIUM")
        q_pill = word_pill("?", accent=THEME.primary, font_size=22, pad_x=0.24, pad_y=0.1, filled=True)
        ctx_inner = VGroup(ctx_text, q_pill).arrange(RIGHT, buff=0.24)
        ctx_box = ui_card(
            width=ctx_inner.width + 0.75,
            height=0.78,
            stroke_color=THEME.border,
            stroke_width=1.6,
        )
        ctx_box.move_to(UP * 2.25)
        ctx_inner.move_to(ctx_box.get_center())
        ctx_banner = VGroup(ctx_box, ctx_inner)

        # Left card: Random Weight Dials (3x3)
        left_card = ui_card(width=4.75, height=4.45)
        left_card.move_to(LEFT * 3.25 + DOWN * 0.58)
        l_title = heading(self.t("dials_title"), font_size=22, color=THEME.fg)
        l_title.next_to(left_card.get_top(), DOWN, buff=0.28).align_to(left_card.get_left(), LEFT).shift(RIGHT * 0.34)
        l_sub = body(self.t("dials_sub"), font_size=15, color=THEME.muted_fg)
        l_sub.next_to(l_title, DOWN, buff=0.07, aligned_edge=LEFT)
        l_div = Line(
            left_card.get_left() + RIGHT * 0.34,
            left_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_sub.get_bottom()[1] - 0.18)
        l_div.set_x(left_card.get_x())

        dial_specs = [
            (0.45, "+0.41", THEME.primary),
            (2.35, "-0.83", THEME.chart_3),
            (-1.10, "-0.27", THEME.chart_4),
            (3.75, "-0.64", THEME.chart_1),
            (1.15, "+0.19", THEME.chart_3),
            (-0.35, "+0.72", THEME.primary),
            (2.80, "-0.51", THEME.chart_4),
            (-1.85, "-0.12", THEME.chart_1),
            (0.90, "+0.58", THEME.chart_3),
        ]
        dials = VGroup()
        for ang, val_str, col in dial_specs:
            dials.add(make_dial(radius=0.29, angle=ang, color=col, val_text=val_str))
        dials.arrange_in_grid(rows=3, cols=3, buff=(0.58, 0.24))
        dials.move_to(np.array([left_card.get_x(), (l_div.get_y() + left_card.get_bottom()[1]) * 0.5 + 0.02, 0.0]))

        # Flow arrow between cards
        mid_arrow = Arrow(
            left_card.get_right() + RIGHT * 0.12,
            RIGHT * 0.52 + DOWN * 0.58,
            buff=0.0,
            color=THEME.muted_fg,
            stroke_width=3.0,
            tip_length=0.2,
        )

        # Right card: Flat noisy probability guesses
        right_card = ui_card(width=5.15, height=4.45)
        right_card.move_to(RIGHT * 3.18 + DOWN * 0.58)
        r_title = heading(self.t("pred0_title"), font_size=22, color=THEME.fg)
        r_title.next_to(right_card.get_top(), DOWN, buff=0.28).align_to(right_card.get_left(), LEFT).shift(RIGHT * 0.34)
        r_sub = body(self.t("pred0_sub"), font_size=15, color=THEME.muted_fg)
        r_sub.next_to(r_title, DOWN, buff=0.07, aligned_edge=LEFT)
        r_div = Line(
            right_card.get_left() + RIGHT * 0.34,
            right_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_sub.get_bottom()[1] - 0.18)
        r_div.set_x(right_card.get_x())

        guess_specs = [
            (self.t("w_true"), 0.19, "19%"),
            (self.t("w_d1"), 0.22, "22%"),
            (self.t("w_d2"), 0.21, "21%"),
            (self.t("w_d3"), 0.18, "18%"),
            (self.t("w_d4"), 0.20, "20%"),
        ]
        bar_w = 2.45
        guess_rows = VGroup()
        bar_fills = []
        for idx, (word, ratio, pct_str) in enumerate(guess_specs):
            row_y = r_div.get_y() - 0.48 - idx * 0.58
            w_lbl = heading(word, font_size=18, color=THEME.fg, weight="MEDIUM")
            w_lbl.move_to(np.array([right_card.get_left()[0] + 0.34, row_y, 0.0]), aligned_edge=LEFT)
            track = RoundedRectangle(
                width=bar_w,
                height=0.22,
                corner_radius=0.11,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            track.move_to(np.array([right_card.get_left()[0] + 1.55, row_y, 0.0]), aligned_edge=LEFT)
            fill = RoundedRectangle(
                width=max(0.2, bar_w * ratio),
                height=0.22,
                corner_radius=0.11,
                fill_color=THEME.chart_3 if idx in (1, 2) else THEME.muted_fg,
                fill_opacity=0.85,
                stroke_width=0,
            )
            fill.align_to(track, LEFT).set_y(row_y)
            bar_fills.append(fill)
            pct = mono(pct_str, font_size=16, color=THEME.muted_fg)
            pct.move_to(np.array([right_card.get_right()[0] - 0.34, row_y, 0.0]), aligned_edge=RIGHT)
            guess_rows.add(VGroup(w_lbl, track, fill, pct))

        with self.speak(self.t("vo1"), pad_after=0.3):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(left_card, l_title, l_sub, l_div, shift=UP * 0.15),
                run_time=0.75,
            )
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.82) for d in dials], lag_ratio=0.08),
                run_time=1.4,
            )
            # Jitter needles randomly to emphasize untuned random state
            jitter_anims = []
            rng = np.random.default_rng(7)
            for d in dials:
                delta = float(rng.uniform(-1.1, 1.1))
                jitter_anims.append(
                    d[2].animate.rotate(delta, about_point=d[0].get_center())
                )
            self.play(*jitter_anims, run_time=1.1, rate_func=smooth)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(FadeIn(ctx_banner, shift=DOWN * 0.15), run_time=0.65)
            self.play(
                GrowArrow(mid_arrow),
                FadeIn(right_card, r_title, r_sub, r_div, shift=LEFT * 0.15),
                run_time=0.85,
            )
            self.play(
                LaggedStart(*[FadeIn(row, shift=RIGHT * 0.15) for row in guess_rows], lag_ratio=0.14),
                run_time=1.35,
            )
            # Subtle pulse on the flat noisy bars
            self.play(
                LaggedStart(*[Indicate(f, color=THEME.chart_3, scale_factor=1.08) for f in bar_fills], lag_ratio=0.1),
                run_time=1.1,
            )

        self._act1_objects = VGroup(
            ctx_banner,
            left_card, l_title, l_sub, l_div, dials,
            mid_arrow,
            right_card, r_title, r_sub, r_div, guess_rows,
        )

    # ------------------------------------------------------------------
    # ACT 2: The Pretraining Loop (forward -> compare -> red Loss -> backprop)
    # ------------------------------------------------------------------
    def _act2_pretraining_loop(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        top_y = 1.15
        box_h = 2.45

        # 1. Context card
        b1 = ui_card(width=2.55, height=box_h)
        b1.move_to(np.array([-4.80, top_y, 0.0]))
        b1_hdr = kicker(self.t("box_ctx"), color=THEME.muted_fg)
        b1_hdr.next_to(b1.get_top(), DOWN, buff=0.22)
        b1_txt = VGroup(
            body(self.t("ctx_l1"), font_size=19, color=THEME.fg, weight="MEDIUM"),
            body(self.t("ctx_l2"), font_size=19, color=THEME.fg, weight="MEDIUM"),
        ).arrange(DOWN, buff=0.08)
        b1_txt.move_to(b1.get_center() + UP * 0.1)
        b1_slot = word_pill("?", accent=THEME.primary, font_size=18, pad_x=0.26, pad_y=0.08)
        b1_slot.next_to(b1.get_bottom(), UP, buff=0.24)
        grp_b1 = VGroup(b1, b1_hdr, b1_txt, b1_slot)

        # 2. Network (dials) card
        b2 = ui_card(width=2.25, height=box_h, stroke_color=THEME.primary, stroke_width=1.8)
        b2.move_to(np.array([-1.85, top_y, 0.0]))
        b2_hdr = kicker(self.t("box_net"), color=THEME.primary)
        b2_hdr.next_to(b2.get_top(), DOWN, buff=0.22)
        net_dials = VGroup(
            make_dial(radius=0.26, angle=0.5, color=THEME.primary),
            make_dial(radius=0.26, angle=2.4, color=THEME.chart_3),
            make_dial(radius=0.26, angle=-1.2, color=THEME.chart_4),
            make_dial(radius=0.26, angle=3.8, color=THEME.chart_1),
        ).arrange_in_grid(rows=2, cols=2, buff=0.34)
        net_dials.move_to(b2.get_center() + DOWN * 0.16)
        grp_b2 = VGroup(b2, b2_hdr, net_dials)

        # 3. Prediction bars card
        b3 = ui_card(width=3.55, height=box_h)
        b3.move_to(np.array([1.60, top_y, 0.0]))
        b3_hdr = kicker(self.t("box_pred"), color=THEME.muted_fg)
        b3_hdr.next_to(b3.get_top(), DOWN, buff=0.22)

        pred_data = [
            (self.t("w_true"), 0.12, "12%", THEME.chart_2),
            (self.t("w_d1"), 0.31, "31%", THEME.muted_fg),
            (self.t("w_d2"), 0.29, "29%", THEME.muted_fg),
            (self.t("w_d4"), 0.28, "28%", THEME.muted_fg),
        ]
        p_bar_w = 1.35
        pred_rows = VGroup()
        pred_bars: list[RoundedRectangle] = []
        pred_pcts = []
        pred_tracks: list[RoundedRectangle] = []
        for idx, (word, ratio, pct_s, col) in enumerate(pred_data):
            ry = b3.get_top()[1] - 0.78 - idx * 0.44
            wl = body(word, font_size=16, color=THEME.fg if idx == 0 else THEME.muted_fg, weight="SEMIBOLD" if idx == 0 else "NORMAL")
            wl.move_to(np.array([b3.get_left()[0] + 0.24, ry, 0.0]), aligned_edge=LEFT)
            tr = RoundedRectangle(
                width=p_bar_w, height=0.18, corner_radius=0.09,
                fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0,
            )
            tr.move_to(np.array([b3.get_left()[0] + 1.24, ry, 0.0]), aligned_edge=LEFT)
            fl = RoundedRectangle(
                width=max(0.14, p_bar_w * ratio), height=0.18, corner_radius=0.09,
                fill_color=col, fill_opacity=0.95, stroke_width=0,
            )
            fl.align_to(tr, LEFT).set_y(ry)
            pc = mono(pct_s, font_size=14, color=col if idx == 0 else THEME.muted_fg)
            pc.move_to(np.array([b3.get_right()[0] - 0.22, ry, 0.0]), aligned_edge=RIGHT)
            pred_rows.add(VGroup(wl, tr, fl, pc))
            pred_bars.append(fl)
            pred_pcts.append(pc)
            pred_tracks.append(tr)
        grp_b3 = VGroup(b3, b3_hdr, pred_rows)

        # 4. True next token card
        b4 = ui_card(width=2.15, height=box_h, stroke_color=THEME.chart_2, stroke_width=1.8)
        b4.move_to(np.array([5.00, top_y, 0.0]))
        b4_hdr = kicker(self.t("box_truth"), color=THEME.chart_2)
        b4_hdr.next_to(b4.get_top(), DOWN, buff=0.22)
        truth_pill = word_pill(self.t("w_true"), accent=THEME.chart_2, font_size=22, pad_x=0.26, pad_y=0.12, filled=True)
        truth_pill.move_to(b4.get_center() + DOWN * 0.02)
        truth_sub = body(self.t("truth_sub"), font_size=14, color=THEME.muted_fg)
        truth_sub.next_to(truth_pill, DOWN, buff=0.22)
        grp_b4 = VGroup(b4, b4_hdr, truth_pill, truth_sub)

        # Forward arrows
        arr_12 = Arrow(b1.get_right(), b2.get_left(), buff=0.08, color=THEME.primary, stroke_width=2.8, tip_length=0.18)
        arr_23 = Arrow(b2.get_right(), b3.get_left(), buff=0.08, color=THEME.primary, stroke_width=2.8, tip_length=0.18)
        arr_34 = DashedLine(b3.get_right() + RIGHT * 0.08, b4.get_left() + LEFT * 0.08, color=THEME.chart_2, stroke_width=2.4, dash_length=0.08)

        # Bottom Loss Card (Red)
        loss_card = ui_card(width=4.45, height=1.68, stroke_color=THEME.chart_8, stroke_width=2.0)
        loss_card.move_to(np.array([3.30, -1.68, 0.0]))
        loss_title = heading(self.t("loss_title"), font_size=21, color=THEME.chart_8)
        loss_title.next_to(loss_card.get_top(), DOWN, buff=0.22).align_to(loss_card.get_left(), LEFT).shift(RIGHT * 0.32)
        loss_val = mono("2.12", font_size=22, color=THEME.chart_8, weight="BOLD")
        loss_val.align_to(loss_card.get_right() + LEFT * 0.32, RIGHT).set_y(loss_title.get_y())

        loss_bar_w = 3.8
        loss_track = RoundedRectangle(
            width=loss_bar_w, height=0.24, corner_radius=0.12,
            fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0,
        )
        loss_track.move_to(np.array([loss_card.get_x(), loss_card.get_y() - 0.05, 0.0]))
        loss_fill = RoundedRectangle(
            width=loss_bar_w * 0.82, height=0.24, corner_radius=0.12,
            fill_color=THEME.chart_8, fill_opacity=1.0, stroke_width=0,
        )
        loss_fill.align_to(loss_track, LEFT).set_y(loss_track.get_y())

        loss_note = body(self.t("loss_note_hi"), font_size=15, color=THEME.muted_fg)
        loss_note.next_to(loss_track, DOWN, buff=0.16).align_to(loss_track, LEFT)
        grp_loss = VGroup(loss_card, loss_title, loss_val, loss_track, loss_fill, loss_note)

        # Compare arrows dropping into Loss card
        cmp_left = Arrow(
            np.array([2.25, b3.get_bottom()[1] - 0.04, 0.0]),
            np.array([2.25, loss_card.get_top()[1] + 0.04, 0.0]),
            buff=0.0, color=THEME.chart_8, stroke_width=2.6, tip_length=0.17,
        )
        cmp_right = Arrow(
            np.array([4.65, b4.get_bottom()[1] - 0.04, 0.0]),
            np.array([4.65, loss_card.get_top()[1] + 0.04, 0.0]),
            buff=0.0, color=THEME.chart_8, stroke_width=2.6, tip_length=0.17,
        )

        # Backward arrow sweeping from Loss Card left & up into Network Dials (b2)
        bend_pt = np.array([b2.get_x(), loss_card.get_y(), 0.0])
        bp_h = Line(
            loss_card.get_left() + LEFT * 0.04,
            bend_pt,
            color=THEME.chart_8,
            stroke_width=3.6,
        )
        bp_v = Arrow(
            bend_pt + DOWN * 0.02,
            b2.get_bottom() + DOWN * 0.06,
            buff=0.0,
            color=THEME.chart_8,
            stroke_width=3.6,
            tip_length=0.22,
        )
        bp_dot = Dot(bend_pt, radius=0.055, color=THEME.chart_8)

        bp_txt = body(self.t("backprop_lbl"), font_size=17, color=THEME.fg, weight="MEDIUM")
        bp_badge_bg = ui_card(
            width=bp_txt.width + 0.56,
            height=0.58,
            corner_radius=0.16,
            stroke_color=THEME.chart_8,
            stroke_width=1.6,
        )
        bp_badge_bg.move_to(np.array([-1.65, -2.62, 0.0]))
        bp_txt.move_to(bp_badge_bg.get_center())
        bp_badge = VGroup(bp_badge_bg, bp_txt)

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(grp_b1, shift=RIGHT * 0.15), run_time=0.65)
            self.play(GrowArrow(arr_12), FadeIn(grp_b2, shift=RIGHT * 0.15), run_time=0.75)
            self.play(GrowArrow(arr_23), FadeIn(grp_b3, shift=RIGHT * 0.15), run_time=0.85)
            self.play(Create(arr_34), FadeIn(grp_b4, shift=LEFT * 0.15), run_time=0.85)
            self.play(
                GrowArrow(cmp_left),
                GrowArrow(cmp_right),
                FadeIn(grp_loss, shift=UP * 0.18),
                run_time=0.95,
            )

        # Updated targets for visual nudge after backprop (sums to 100%: 28 + 25 + 24 + 23)
        nudged_specs = [
            (0.28, "28%", THEME.chart_2),
            (0.25, "25%", THEME.muted_fg),
            (0.24, "24%", THEME.muted_fg),
            (0.23, "23%", THEME.muted_fg),
        ]
        bar_nudge_anims = []
        for idx, (nr, npct, ncol) in enumerate(nudged_specs):
            nb = RoundedRectangle(
                width=max(0.14, p_bar_w * nr), height=0.18, corner_radius=0.09,
                fill_color=ncol, fill_opacity=1.0 if idx == 0 else 0.9, stroke_width=0,
            ).align_to(pred_tracks[idx], LEFT).set_y(pred_tracks[idx].get_y())
            np_txt = mono(npct, font_size=14, color=ncol)
            np_txt.move_to(pred_pcts[idx].get_right(), aligned_edge=RIGHT)
            bar_nudge_anims.append(Transform(pred_bars[idx], nb))
            bar_nudge_anims.append(Transform(pred_pcts[idx], np_txt))

        nudged_loss_fill = RoundedRectangle(
            width=loss_bar_w * 0.56, height=0.24, corner_radius=0.12,
            fill_color=THEME.chart_3, fill_opacity=1.0, stroke_width=0,
        ).align_to(loss_track, LEFT).set_y(loss_track.get_y())
        nudged_loss_val = mono("1.27", font_size=22, color=THEME.chart_3, weight="BOLD")
        nudged_loss_val.move_to(loss_val.get_right(), aligned_edge=RIGHT)
        nudged_loss_note = body(self.t("loss_note_lo"), font_size=15, color=THEME.chart_2)
        nudged_loss_note.move_to(loss_note.get_left(), aligned_edge=LEFT)

        with self.speak(self.t("vo4"), pad_after=0.5):
            self.play(Create(bp_h), FadeIn(bp_dot), run_time=0.75)
            self.play(GrowArrow(bp_v), FadeIn(bp_badge, shift=UP * 0.12), run_time=0.75)
            # Nudge each weight dial slightly & highlight border without solid-filling the card
            nudge_dials = [
                net_dials[0][2].animate.rotate(0.42, about_point=net_dials[0][0].get_center()),
                net_dials[1][2].animate.rotate(-0.35, about_point=net_dials[1][0].get_center()),
                net_dials[2][2].animate.rotate(0.55, about_point=net_dials[2][0].get_center()),
                net_dials[3][2].animate.rotate(-0.48, about_point=net_dials[3][0].get_center()),
            ]
            self.play(
                *nudge_dials,
                b2.animate.set_stroke(THEME.chart_3, width=3.2),
                run_time=0.95,
                rate_func=smooth,
            )
            # Immediately show the true word probability edging up & loss dipping
            self.play(
                b2.animate.set_stroke(THEME.primary, width=1.8),
                *bar_nudge_anims,
                Transform(loss_fill, nudged_loss_fill),
                Transform(loss_val, nudged_loss_val),
                Transform(loss_note, nudged_loss_note),
                run_time=1.1,
                rate_func=smooth,
            )

        self._act2_objects = VGroup(
            grp_b1, grp_b2, grp_b3, grp_b4,
            arr_12, arr_23, arr_34,
            cmp_left, cmp_right, grp_loss,
            bp_h, bp_dot, bp_v, bp_badge,
        )

    # ------------------------------------------------------------------
    # ACT 3: Animated NumberPlane Loss Curve + Probability 12% -> 84%
    # ------------------------------------------------------------------
    def _act3_loss_curve_and_probs(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left card: NumberPlane Loss Curve
        left_card = ui_card(width=6.75, height=5.15)
        left_card.move_to(LEFT * 2.55 + DOWN * 0.15)
        l_title = heading(self.t("curve_title"), font_size=22, color=THEME.fg)
        l_title.next_to(left_card.get_top(), DOWN, buff=0.28).align_to(left_card.get_left(), LEFT).shift(RIGHT * 0.34)

        plane = NumberPlane(
            x_range=[0, 10, 2],
            y_range=[0, 4, 1],
            x_length=5.25,
            y_length=3.3,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.38,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.5,
                "stroke_opacity": 0.75,
            },
        )
        plane.move_to(left_card.get_center() + DOWN * 0.12 + RIGHT * 0.32)

        # Clean numeric tick labels (unambiguous across DE + EN)
        ticks = VGroup()
        for xv in (0, 2, 4, 6, 8, 10):
            tk = mono(str(xv), font_size=12, color=THEME.muted_fg)
            tk.next_to(plane.c2p(xv, 0), DOWN, buff=0.09)
            ticks.add(tk)
        y_ticks = VGroup()
        for yv in (1, 2, 3, 4):
            tk = mono(str(yv), font_size=12, color=THEME.muted_fg)
            tk.next_to(plane.c2p(0, yv), LEFT, buff=0.1)
            y_ticks.add(tk)
        ticks.add(y_ticks)

        # Axis labels cleanly separated from ticks
        x_lbl = body(self.t("curve_x"), font_size=15, color=THEME.muted_fg)
        x_lbl.next_to(plane, DOWN, buff=0.34)
        y_lbl = body(self.t("curve_y"), font_size=15, color=THEME.muted_fg)
        y_lbl.rotate(math.pi / 2)
        y_lbl.next_to(y_ticks, LEFT, buff=0.18).set_y(plane.c2p(0, 2.0)[1])

        # Dashed "Random" reference line at y = 3.4
        rand_line = DashedLine(
            plane.c2p(0, 3.4),
            plane.c2p(10, 3.4),
            color=THEME.chart_8,
            stroke_width=1.6,
            dash_length=0.1,
            stroke_opacity=0.65,
        )
        rand_lbl = body(self.t("random_ref"), font_size=14, color=THEME.chart_8, weight="MEDIUM")
        rand_lbl.next_to(plane.c2p(9.9, 3.4), UP, buff=0.07).align_to(plane.c2p(9.9, 3.4), RIGHT)

        def loss_fn(x: float) -> float:
            # Smooth realistic pretraining decay from 3.40 -> 0.58 with tiny organic ripple
            base = 0.52 + 2.88 * math.exp(-0.42 * x)
            ripple = 0.045 * math.sin(2.6 * x) * math.exp(-0.22 * x)
            return base + ripple

        progress = ValueTracker(0.02)

        # Cache formatted mono labels so 60fps always_redraw stays lightning-fast
        loss_txt_cache: dict[str, VGroup] = {}

        def get_loss_badge() -> VGroup:
            t_val = progress.get_value() * 10.0
            lv = loss_fn(t_val)
            key = f"{lv:.2f}"
            if key not in loss_txt_cache:
                col = THEME.chart_8 if lv > 2.0 else (THEME.chart_3 if lv > 1.1 else THEME.chart_2)
                txt = mono(f"Loss {key}", font_size=17, color=col, weight="BOLD")
                pill = RoundedRectangle(
                    width=txt.width + 0.36,
                    height=0.42,
                    corner_radius=0.12,
                    fill_color=THEME.muted,
                    fill_opacity=1.0,
                    stroke_color=col,
                    stroke_width=1.4,
                )
                pill.align_to(left_card.get_right() + LEFT * 0.32, RIGHT).set_y(l_title.get_y())
                txt.move_to(pill.get_center())
                loss_txt_cache[key] = VGroup(pill, txt)
            return loss_txt_cache[key].copy()

        live_loss_badge = always_redraw(get_loss_badge)

        loss_curve = always_redraw(
            lambda: plane.plot(
                loss_fn,
                x_range=[0.0, max(0.06, progress.get_value() * 10.0), 0.05],
                color=THEME.primary,
                stroke_width=4.0,
            )
        )
        loss_dot = always_redraw(
            lambda: Dot(
                plane.c2p(progress.get_value() * 10.0, loss_fn(progress.get_value() * 10.0)),
                radius=0.095,
                color=THEME.chart_2 if progress.get_value() > 0.65 else THEME.primary,
            )
        )

        # Right card: Live rising probability distribution (12% -> 84% in chart_2 emerald)
        right_card = ui_card(width=4.75, height=5.15)
        right_card.move_to(RIGHT * 3.55 + DOWN * 0.15)
        r_title = heading(self.t("prob_title"), font_size=22, color=THEME.fg)
        r_title.next_to(right_card.get_top(), DOWN, buff=0.28).align_to(right_card.get_left(), LEFT).shift(RIGHT * 0.34)
        r_ctx = body(self.t("prob_ctx"), font_size=16, color=THEME.primary, weight="MEDIUM")
        r_ctx.next_to(r_title, DOWN, buff=0.08, aligned_edge=LEFT)
        r_div = Line(
            right_card.get_left() + RIGHT * 0.34,
            right_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_ctx.get_bottom()[1] - 0.18)
        r_div.set_x(right_card.get_x())

        bar_w = 2.25
        bar_specs = [
            (self.t("w_true"), 0.12, 0.84, THEME.chart_2, True),
            (self.t("w_d1"), 0.31, 0.06, THEME.muted_fg, False),
            (self.t("w_d2"), 0.29, 0.05, THEME.muted_fg, False),
            (self.t("w_d4"), 0.28, 0.05, THEME.muted_fg, False),
        ]
        static_bar_chrome = VGroup()
        dynamic_bars = VGroup()
        pct_cache: dict[tuple[int, int], object] = {}

        for idx, (word, p0, p1, col, is_true) in enumerate(bar_specs):
            row_y = r_div.get_y() - 0.56 - idx * 0.72
            w_lbl = heading(
                word,
                font_size=19,
                color=THEME.fg if is_true else THEME.muted_fg,
                weight="BOLD" if is_true else "MEDIUM",
            )
            w_lbl.move_to(np.array([right_card.get_left()[0] + 0.34, row_y, 0.0]), aligned_edge=LEFT)
            track = RoundedRectangle(
                width=bar_w,
                height=0.26,
                corner_radius=0.13,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            track.move_to(np.array([right_card.get_left()[0] + 1.44, row_y, 0.0]), aligned_edge=LEFT)
            static_bar_chrome.add(w_lbl, track)

            def make_bar_updater(t_obj=track, s0=p0, s1=p1, c=col, hi=is_true, ry=row_y, i=idx):
                def _build() -> VGroup:
                    u = smooth(progress.get_value())
                    val = s0 + (s1 - s0) * u
                    pct_int = int(round(val * 100))
                    fw = max(0.14, bar_w * val)
                    fill = RoundedRectangle(
                        width=fw,
                        height=0.26,
                        corner_radius=0.13,
                        fill_color=c,
                        fill_opacity=1.0 if hi else 0.65,
                        stroke_width=0,
                    )
                    fill.align_to(t_obj, LEFT).set_y(ry)
                    ckey = (i, pct_int)
                    if ckey not in pct_cache:
                        lbl = mono(
                            f"{pct_int}%",
                            font_size=17 if hi else 15,
                            color=c if hi else THEME.muted_fg,
                            weight="BOLD" if hi else "MEDIUM",
                        )
                        lbl.move_to(np.array([right_card.get_right()[0] - 0.32, ry, 0.0]), aligned_edge=RIGHT)
                        pct_cache[ckey] = lbl
                    return VGroup(fill, pct_cache[ckey].copy())

                return always_redraw(_build)

            dynamic_bars.add(make_bar_updater())

        # Bottom status pill inside right card
        st_noise_txt = body(self.t("status_noise"), font_size=16, color=THEME.chart_3, weight="MEDIUM")
        st_noise_box = RoundedRectangle(
            width=right_card.width - 0.68,
            height=0.52,
            corner_radius=0.14,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_color=THEME.chart_3,
            stroke_width=1.4,
        )
        st_noise_box.next_to(right_card.get_bottom(), UP, buff=0.28).set_x(right_card.get_x())
        st_noise_txt.move_to(st_noise_box.get_center())
        status_pill = VGroup(st_noise_box, st_noise_txt)

        st_sharp_txt = body(self.t("status_sharp"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        st_sharp_box = RoundedRectangle(
            width=right_card.width - 0.68,
            height=0.52,
            corner_radius=0.14,
            fill_color=THEME.muted,
            fill_opacity=1.0,
            stroke_color=THEME.chart_2,
            stroke_width=1.8,
        )
        st_sharp_box.move_to(st_noise_box.get_center())
        st_sharp_txt.move_to(st_sharp_box.get_center())
        status_sharp = VGroup(st_sharp_box, st_sharp_txt)

        with self.speak(self.t("vo5"), pad_after=0.25):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(left_card, l_title, right_card, r_title, r_ctx, r_div),
                Create(plane),
                FadeIn(x_lbl, y_lbl, ticks, rand_line, rand_lbl),
                FadeIn(static_bar_chrome, status_pill),
                run_time=1.25,
            )
            self.add(loss_curve, loss_dot, live_loss_badge, dynamic_bars)
            # First half of training curve
            self.play(progress.animate.set_value(0.45), run_time=3.2, rate_func=smooth)

        with self.speak(self.t("vo6"), pad_after=0.6):
            # Complete curve to full maturity -> 84% emerald bar!
            self.play(progress.animate.set_value(1.0), run_time=3.4, rate_func=smooth)
            self.play(Transform(status_pill, status_sharp), run_time=0.65)
            # Clean hold at peak visual clarity (great poster frame!)
            self.wait(0.8)

        self._act3_objects = VGroup(
            left_card, l_title, plane, x_lbl, y_lbl, ticks, rand_line, rand_lbl,
            loss_curve, loss_dot, live_loss_badge,
            right_card, r_title, r_ctx, r_div, static_bar_chrome, dynamic_bars, status_pill,
        )

    # ------------------------------------------------------------------
    # ACT 4: Why predicting the next word forces understanding
    # ------------------------------------------------------------------
    def _act4_emergent_understanding(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Left card: Multi-layer neural network visualization
        net_card = ui_card(width=6.05, height=5.2)
        net_card.move_to(LEFT * 2.90 + DOWN * 0.15)
        n_title = heading(self.t("net_layers_title"), font_size=22, color=THEME.fg)
        n_title.next_to(net_card.get_top(), DOWN, buff=0.26).align_to(net_card.get_left(), LEFT).shift(RIGHT * 0.34)
        n_sub = body(self.t("net_layers_sub"), font_size=15, color=THEME.muted_fg)
        n_sub.next_to(n_title, DOWN, buff=0.06, aligned_edge=LEFT)
        n_div = Line(
            net_card.get_left() + RIGHT * 0.34,
            net_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        n_div.set_y(n_sub.get_bottom()[1] - 0.16)
        n_div.set_x(net_card.get_x())

        # 3 vertical layer columns inside net_card
        col_xs = [net_card.get_x() - 1.95, net_card.get_x(), net_card.get_x() + 1.95]
        row_ys = [0.68, 0.08, -0.52, -1.12, -1.72]
        layer_colors = [THEME.chart_1, THEME.chart_3, THEME.chart_4]
        layer_names = [self.t("layer_1"), self.t("layer_2"), self.t("layer_3")]

        layer_nodes: list[VGroup] = []
        layer_halos: list[VGroup] = []
        layer_labels: list[VGroup] = []
        node_positions: list[list[np.ndarray]] = []

        for c_idx, (cx, col, lname) in enumerate(zip(col_xs, layer_colors, layer_names)):
            nodes_col = VGroup()
            halos_col = VGroup()
            pos_list = []
            for ry in row_ys:
                pt = np.array([cx, ry, 0.0])
                pos_list.append(pt)
                halo = Circle(
                    radius=0.21,
                    fill_color=col,
                    fill_opacity=0.0,
                    stroke_color=col,
                    stroke_width=0.0,
                ).move_to(pt)
                node = Circle(
                    radius=0.13,
                    fill_color=THEME.muted,
                    fill_opacity=1.0,
                    stroke_color=THEME.border,
                    stroke_width=2.0,
                ).move_to(pt)
                halos_col.add(halo)
                nodes_col.add(node)
            node_positions.append(pos_list)
            layer_nodes.append(nodes_col)
            layer_halos.append(halos_col)

            lbl_txt = heading(lname, font_size=15, color=THEME.muted_fg, weight="SEMIBOLD")
            lbl_txt.move_to(np.array([cx, net_card.get_bottom()[1] + 0.42, 0.0]))
            layer_labels.append(lbl_txt)

        # Edges between col 0 -> 1 and col 1 -> 2
        edges_01 = VGroup()
        edges_12 = VGroup()
        for i, p0 in enumerate(node_positions[0]):
            for j, p1 in enumerate(node_positions[1]):
                if abs(i - j) <= 2:
                    edges_01.add(
                        Line(p0, p1, color=THEME.border, stroke_width=1.2, stroke_opacity=0.4)
                    )
        for i, p1 in enumerate(node_positions[1]):
            for j, p2 in enumerate(node_positions[2]):
                if abs(i - j) <= 2:
                    edges_12.add(
                        Line(p1, p2, color=THEME.border, stroke_width=1.2, stroke_opacity=0.4)
                    )

        # Right side: 3 capability example cards
        def capability_card(tag_str: str, ctx_str: str, ans_str: str, col: str, y_pos: float) -> VGroup:
            c = ui_card(width=5.25, height=1.52, stroke_color=THEME.border)
            c.move_to(np.array([3.32, y_pos, 0.0]))
            stripe = RoundedRectangle(
                width=0.09,
                height=1.04,
                corner_radius=0.045,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(c.get_left(), RIGHT, buff=0.22)
            tag = kicker(tag_str, color=col)
            tag.next_to(c.get_top(), DOWN, buff=0.22).align_to(stripe, LEFT).shift(RIGHT * 0.28)
            ctx_t = body(ctx_str, font_size=17, color=THEME.fg, weight="MEDIUM")
            ans_p = word_pill(ans_str, accent=col, font_size=16, pad_x=0.18, pad_y=0.07, filled=True)
            row = VGroup(ctx_t, ans_p).arrange(RIGHT, buff=0.18)
            row.next_to(tag, DOWN, buff=0.18, aligned_edge=LEFT)
            # Safety fit if text is wide
            max_row_w = c.width - 0.78
            if row.width > max_row_w:
                row.scale(max_row_w / row.width)
                row.next_to(tag, DOWN, buff=0.18, aligned_edge=LEFT)
            return VGroup(c, stripe, tag, row)

        cap1 = capability_card(self.t("layer_1"), self.t("ex1_ctx"), self.t("ex1_ans"), THEME.chart_1, 1.68)
        cap2 = capability_card(self.t("layer_2"), self.t("ex2_ctx"), self.t("ex2_ans"), THEME.chart_3, -0.15)
        cap3 = capability_card(self.t("layer_3"), self.t("ex3_ctx"), self.t("ex3_ans"), THEME.chart_4, -1.98)

        conn1 = Arrow(
            np.array([net_card.get_right()[0] + 0.04, 1.68, 0.0]),
            cap1[0].get_left() + LEFT * 0.04,
            buff=0.0, color=THEME.chart_1, stroke_width=2.5, tip_length=0.16,
        )
        conn2 = Arrow(
            np.array([net_card.get_right()[0] + 0.04, -0.15, 0.0]),
            cap2[0].get_left() + LEFT * 0.04,
            buff=0.0, color=THEME.chart_3, stroke_width=2.5, tip_length=0.16,
        )
        conn3 = Arrow(
            np.array([net_card.get_right()[0] + 0.04, -1.98, 0.0]),
            cap3[0].get_left() + LEFT * 0.04,
            buff=0.0, color=THEME.chart_4, stroke_width=2.5, tip_length=0.16,
        )

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(net_card, n_title, n_sub, n_div),
                Create(edges_01),
                Create(edges_12),
                *[FadeIn(col_g) for col_g in layer_nodes],
                *[FadeIn(h_g) for h_g in layer_halos],
                *[FadeIn(lbl) for lbl in layer_labels],
                run_time=1.35,
            )

        def light_layer(idx: int, col: str, edges_group: VGroup | None):
            anims = [
                layer_labels[idx].animate.set_color(col),
            ]
            for n, h in zip(layer_nodes[idx], layer_halos[idx]):
                anims.append(n.animate.set_fill(col, opacity=0.95).set_stroke(col, width=2.2))
                anims.append(h.animate.set_fill(col, opacity=0.22).set_stroke(col, width=1.6))
            if edges_group is not None:
                anims.append(edges_group.animate.set_color(col).set_stroke(opacity=0.62, width=1.6))
            return anims

        with self.speak(self.t("vo8"), pad_after=0.5):
            # Layer 1: Grammar
            self.play(
                *light_layer(0, THEME.chart_1, None),
                GrowArrow(conn1),
                FadeIn(cap1, shift=LEFT * 0.2),
                run_time=1.1,
            )
            self.wait(0.35)
            # Layer 2: World Facts
            self.play(
                *light_layer(1, THEME.chart_3, edges_01),
                GrowArrow(conn2),
                FadeIn(cap2, shift=LEFT * 0.2),
                run_time=1.1,
            )
            self.wait(0.35)
            # Layer 3: Reasoning
            self.play(
                *light_layer(2, THEME.chart_4, edges_12),
                GrowArrow(conn3),
                FadeIn(cap3, shift=LEFT * 0.2),
                run_time=1.1,
            )

        self._act4_objects = VGroup(
            net_card, n_title, n_sub, n_div,
            edges_01, edges_12,
            *layer_nodes, *layer_halos, *layer_labels,
            conn1, conn2, conn3,
            cap1, cap2, cap3,
        )

    # ------------------------------------------------------------------
    # ACT 5: Frontier Compute & Energy Cost + Phase Strip + CTA Outro
    # ------------------------------------------------------------------
    def _act5_scale_and_outro(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Custom visual icons for each scale card (pure geometry, no bullet lists!)
        def make_data_icon() -> VGroup:
            widths = [1.85, 1.45, 2.05, 1.65, 1.25]
            bars = VGroup()
            for i, w in enumerate(widths):
                b = RoundedRectangle(
                    width=w, height=0.14, corner_radius=0.07,
                    fill_color=THEME.chart_1, fill_opacity=0.45 + 0.12 * i, stroke_width=0,
                )
                bars.add(b)
            bars.arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            return bars

        def make_gpu_icon() -> VGroup:
            chips = VGroup()
            for i in range(8):
                chip = RoundedRectangle(
                    width=0.38, height=0.38, corner_radius=0.08,
                    fill_color=THEME.chart_3, fill_opacity=0.35 + 0.08 * (i % 4),
                    stroke_color=THEME.chart_3, stroke_width=1.6,
                )
                chips.add(chip)
            chips.arrange_in_grid(rows=2, cols=4, buff=0.12)
            return chips

        def make_energy_icon() -> VGroup:
            segs = VGroup()
            colors = [THEME.chart_2, THEME.chart_3, THEME.chart_3, THEME.chart_8, THEME.chart_8, THEME.chart_8]
            for i, c in enumerate(colors):
                h = 0.24 + i * 0.12
                seg = RoundedRectangle(
                    width=0.22, height=h, corner_radius=0.06,
                    fill_color=c, fill_opacity=0.92, stroke_width=0,
                )
                segs.add(seg)
            segs.arrange(RIGHT, buff=0.1, aligned_edge=DOWN)
            return segs

        def scale_card(k_str: str, val_str: str, d1_str: str, d2_str: str, col: str, icon: VGroup) -> VGroup:
            c = ui_card(width=3.74, height=3.65, stroke_color=THEME.border)
            accent = RoundedRectangle(
                width=2.8, height=0.07, corner_radius=0.035,
                fill_color=col, fill_opacity=1.0, stroke_width=0,
            ).next_to(c.get_top(), DOWN, buff=0.16).set_x(c.get_x())
            icon.move_to(c.get_top() + DOWN * 0.96)
            k_lbl = kicker(k_str, color=col)
            k_lbl.move_to(c.get_center() + DOWN * 0.08)
            val = heading(val_str, font_size=28, color=THEME.fg, weight="BOLD")
            val.next_to(k_lbl, DOWN, buff=0.18)
            desc = VGroup(
                body(d1_str, font_size=16, color=THEME.muted_fg),
                body(d2_str, font_size=16, color=THEME.muted_fg),
            ).arrange(DOWN, buff=0.08)
            desc.next_to(val, DOWN, buff=0.22)
            return VGroup(c, accent, icon, k_lbl, val, desc)

        sc1 = scale_card(self.t("s1_kicker"), self.t("s1_val"), self.t("s1_d1"), self.t("s1_d2"), THEME.chart_1, make_data_icon())
        sc2 = scale_card(self.t("s2_kicker"), self.t("s2_val"), self.t("s2_d1"), self.t("s2_d2"), THEME.chart_3, make_gpu_icon())
        sc3 = scale_card(self.t("s3_kicker"), self.t("s3_val"), self.t("s3_d1"), self.t("s3_d2"), THEME.chart_8, make_energy_icon())
        scale_row = VGroup(sc1, sc2, sc3).arrange(RIGHT, buff=0.34)
        scale_row.move_to(UP * 0.48)

        # Bottom phase strip: Pretraining -> Weights frozen -> Inference & Finetuning
        p1 = word_pill(self.t("phase_1"), accent=THEME.primary, font_size=19, pad_x=0.28, pad_y=0.12)
        p2 = word_pill(self.t("phase_2"), accent=THEME.chart_2, font_size=19, pad_x=0.28, pad_y=0.12, filled=True)
        p3 = word_pill(self.t("phase_3"), accent=THEME.chart_4, font_size=19, pad_x=0.28, pad_y=0.12)
        pa1 = Arrow(ORIGIN, RIGHT * 0.65, buff=0.0, color=THEME.muted_fg, stroke_width=2.6, tip_length=0.16)
        pa2 = Arrow(ORIGIN, RIGHT * 0.65, buff=0.0, color=THEME.muted_fg, stroke_width=2.6, tip_length=0.16)
        phase_chain = VGroup(p1, pa1, p2, pa2, p3).arrange(RIGHT, buff=0.24)
        phase_box = ui_card(
            width=max(scale_row.width, phase_chain.width + 0.9),
            height=1.08,
            stroke_color=THEME.border,
        )
        phase_box.move_to(DOWN * 2.25)
        phase_chain.move_to(phase_box.get_center())
        phase_strip = VGroup(phase_box, phase_chain)

        with self.speak(self.t("vo9"), pad_after=0.4):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(sc1, shift=UP * 0.22),
                    FadeIn(sc2, shift=UP * 0.22),
                    FadeIn(sc3, shift=UP * 0.22),
                    lag_ratio=0.32,
                ),
                run_time=1.8,
            )
            self.wait(0.8)
            self.play(FadeIn(phase_strip, shift=UP * 0.18), run_time=0.85)
            self.play(Indicate(p2, color=THEME.chart_2, scale_factor=1.06), run_time=0.75)

        # CTA Banner connecting directly to the live mini-model above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.25),
            height=1.52,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.75) as vo:
            self.play(
                FadeOut(scale_row, phase_strip, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )
            self.wait(max(0.4, vo.remaining - 0.5))

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
