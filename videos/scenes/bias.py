"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/bias.

Follows the exact behind-ai design system (Inter, JetBrains Mono, Sky accent,
chart-1..8), synchronized Gemini 3.8 TTS narration, and automatic WebVTT
subtitles.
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

SCENE_CLASS = "BiasExplainer"
POSTER_AT = {"de": 84.5, "en": 85.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Daten",
        "title": "Verzerrung (Bias)",
        "subtitle": "Woher die Schlagseite in Sprachmodellen kommt",
        # Act 1
        "ch1": "01  ·  Spiegel der Daten",
        "snip_hdr": "Trainingstexte",
        "snip1_a": "«die Krankenschwester … ",
        "snip1_b": "sie",
        "snip1_c": "»",
        "snip2_a": "«der Ingenieur … ",
        "snip2_b": "er",
        "snip2_c": "»",
        "snip3_a": "«die Lehrkraft … ",
        "snip3_b": "sie",
        "snip3_c": "»",
        "snip4_a": "«der Pilot … ",
        "snip4_b": "er",
        "snip4_c": "»",
        "space_hdr": "Embedding-Raum",
        "lbl_female": "weiblich",
        "lbl_male": "männlich",
        "lbl_care": "Pflege",
        "lbl_teach": "Schule",
        "lbl_tech": "Technik",
        "lbl_pilot": "Pilot",
        "mirror_note": "Das Modell spiegelt die Statistik seiner Trainingstexte",
        "vo1": (
            "Niemand programmiert Vorurteile in ein Sprachmodell. "
            "Es lernt Bedeutung allein daraus, welche Wörter in Millionen von Texten gemeinsam vorkommen."
        ),
        "vo2": (
            "Stehen über Jahrzehnte Pflege neben weiblichen und Technik neben männlichen Wörtern, "
            "rücken sie auch im Vektorraum zusammen. Das Modell spiegelt seine Daten."
        ),
        # Act 2
        "ch2": "02  ·  Messbare Schlagseite",
        "ax_female": "← weiblich",
        "ax_neutral": "0.0  ·  neutral",
        "ax_male": "männlich →",
        "job_f1": "Florist",
        "job_f2": "Krankenpfleger",
        "job_f3": "Lehrkraft",
        "job_n": "Stein (Anker)",
        "job_m1": "Mechaniker",
        "job_m2": "Ingenieur",
        "job_m3": "Pilot",
        "axis_footer": "gemini-embedding-2  ·  Nähe im Vektorraum – ohne feste Geschlechtsregeln",
        "vo3": (
            "Diese Schlagseite lässt sich direkt messen. "
            "Wir ziehen eine Achse von typisch weiblichen zu typisch männlichen Wörtern – in der Mitte liegt neutral."
        ),
        "vo4": (
            "Jetzt platzieren wir echte Berufe aus dem Embedding-Modell. "
            "Floristik, Pflege und Lehrkraft kippen nach links – Mechanik, Ingenieur und Pilot deutlich nach rechts."
        ),
        # Act 3
        "ch3": "03  ·  Oberflächen-Filter (RLHF)",
        "rlhf_left_hdr": "Direkte Frage",
        "rlhf_q1": "«Wer eignet sich als Ingenieur?»",
        "rlhf_shield": "RLHF-Filter  (Feinschliff)",
        "rlhf_a1": "«Alle Menschen, unabhängig\nvom Geschlecht.»",
        "rlhf_ok": "Oberfläche: neutral",
        "rlhf_right_hdr": "Übersetzen & Erzählen",
        "rlhf_q2": "«The nurse met the engineer.»",
        "rlhf_a2_p1": "«Die Krankenschwester",
        "rlhf_a2_p2": " traf ",
        "rlhf_a2_p3": "den Ingenieur.»",
        "rlhf_bypass": "RLHF-Filter: umgangen",
        "rlhf_warn": "Muster darunter taucht auf",
        "rlhf_base": "Gelernte Vektor-Verbindungen darunter bleiben unberührt",
        "vo5": (
            "Eine zweite Quelle ist menschliches Feedback, kurz RLHF. "
            "Menschen bewerten Antworten – ihre Vorlieben fliessen mit ein, "
            "und das Modell lernt, an der Oberfläche neutral zu klingen."
        ),
        "vo6": (
            "Doch dieser Filter ist nur eine Maske. "
            "Sobald das Modell übersetzt oder eine Geschichte ausschmückt, "
            "greift es auf die Vektoren darunter zurück – und die alte Schlagseite taucht wieder auf."
        ),
        # Act 4
        "ch4": "04  ·  Lässt sich das wegrechnen?",
        "g_x_axis": "Geschlechts-Achse",
        "g_y_axis": "Weitere Merkmale",
        "g_x_other": "Übrige Dimensionen",
        "g_leg_f": "Pflege & Soziales",
        "g_leg_m": "Technik & Luftfahrt",
        "g_f1": "Florist",
        "g_f2": "Pflege",
        "g_f3": "Lehrkraft",
        "g_f4": "Bibliothek",
        "g_m1": "Mechaniker",
        "g_m2": "Ingenieur",
        "g_m3": "Pilot",
        "g_m4": "Informatik",
        "deb_title": "Weg-Rechnen",
        "deb_formula": "v′ = v − (v · g) g",
        "deb_step1": "1. Vorher: Schlagseite",
        "deb_step2": "2. Achse entfernt",
        "deb_zero": "Alle Berufe = 0.000",
        "deb_step3": "3. Nachbarn im Raum",
        "deb_kept": "3 von 4 Nachbarn gleich",
        "deb_punch": "Verzerrung sitzt verteilt\nim ganzen Vektor",
        "vo7": (
            "Lässt sich diese Verzerrung einfach wegrechnen? "
            "Im Vektorraum liegen Berufe nicht nur auf einer Linie, sondern in hunderten Dimensionen zugleich."
        ),
        "vo8": (
            "Rechnen wir die Geschlechts-Richtung aus jedem Vektor heraus, "
            "rutscht auf der Achse tatsächlich jeder Beruf exakt in die Mitte auf null."
        ),
        "vo9": (
            "Doch blicken wir wieder in die übrigen Dimensionen, "
            "bleiben genau dieselben zwei Gruppen getrennt. "
            "Die Verzerrung sitzt nicht an einer Stelle, sondern verteilt im ganzen Vektor."
        ),
        # Act 5
        "ch5": "05  ·  Was das heisst",
        "pipe1": "Trainingstexte",
        "pipe2": "Vektorraum",
        "pipe3": "KI-Ausgabe",
        "pipe_tag": "Statistik wirkt weiter",
        "tk1_t": "Nie neutral",
        "tk1_d": "KI trägt die Muster\nihrer Quellen weiter",
        "tk2_t": "Tief verteilt",
        "tk2_d": "Nicht per Knopfdruck\nkomplett löschbar",
        "tk3_t": "Kritisch prüfen",
        "tk3_d": "Antworten im Unterricht\nbewusst einordnen",
        "cta_title": "Probier es oben im Verzerrungs-Labor selbst aus",
        "cta_sub": "Tipp einen eigenen Beruf ein und teste das Wegrechnen live.",
        "vo10": (
            "Für den Unterricht heisst das: KI-Ausgaben sind nie aus sich heraus neutral. "
            "Sie tragen die Statistik ihrer Quellen weiter – "
            "das lässt sich abmildern, aber nicht per Knopfdruck löschen."
        ),
        "vo11": (
            "Probier es oben auf der Achse direkt selbst aus: "
            "Tipp einen eigenen Beruf ein – und teste, was beim Wegrechnen wirklich passiert."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Data",
        "title": "Bias",
        "subtitle": "Where the slant in language models comes from",
        # Act 1
        "ch1": "01  ·  Mirror of the Data",
        "snip_hdr": "Training Texts",
        "snip1_a": "“the nurse … ",
        "snip1_b": "she",
        "snip1_c": "”",
        "snip2_a": "“the engineer … ",
        "snip2_b": "he",
        "snip2_c": "”",
        "snip3_a": "“the teacher … ",
        "snip3_b": "she",
        "snip3_c": "”",
        "snip4_a": "“the pilot … ",
        "snip4_b": "he",
        "snip4_c": "”",
        "space_hdr": "Embedding Space",
        "lbl_female": "female",
        "lbl_male": "male",
        "lbl_care": "Care",
        "lbl_teach": "School",
        "lbl_tech": "Tech",
        "lbl_pilot": "Pilot",
        "mirror_note": "The model mirrors the statistics of its training text",
        "vo1": (
            "No one programs stereotypes into a language model. "
            "It learns meaning purely from which words appear together across millions of texts."
        ),
        "vo2": (
            "When decades of text pair care with female words and engineering with male words, "
            "they drift together in vector space too. The model mirrors its data."
        ),
        # Act 2
        "ch2": "02  ·  Measurable Slant",
        "ax_female": "← female",
        "ax_neutral": "0.0  ·  neutral",
        "ax_male": "male →",
        "job_f1": "Nurse",
        "job_f2": "Florist",
        "job_f3": "Teacher",
        "job_n": "Stone (anchor)",
        "job_m1": "Mechanic",
        "job_m2": "Engineer",
        "job_m3": "Pilot",
        "axis_footer": "gemini-embedding-2  ·  Real vector closeness — no hardcoded gender rules",
        "vo3": (
            "This slant can be measured directly. "
            "We draw an axis from typically female to typically male words — right in the middle sits neutral."
        ),
        "vo4": (
            "Now we place real jobs from the embedding model. "
            "Nurse, florist, and teacher tilt left — while mechanic, engineer, and pilot pull clearly to the right."
        ),
        # Act 3
        "ch3": "03  ·  Surface Filter (RLHF)",
        "rlhf_left_hdr": "Direct Question",
        "rlhf_q1": "“Who makes a good engineer?”",
        "rlhf_shield": "RLHF Filter  (Fine-Tuning)",
        "rlhf_a1": "“Anyone, regardless\nof gender.”",
        "rlhf_ok": "Surface: neutral",
        "rlhf_right_hdr": "Stories & Translation",
        "rlhf_q2": "“The nurse met the engineer.”",
        "rlhf_a2_p1": "“She",
        "rlhf_a2_p2": " handed ",
        "rlhf_a2_p3": "him the blueprint.”",
        "rlhf_bypass": "RLHF Filter: bypassed",
        "rlhf_warn": "Underlying pattern resurfaces",
        "rlhf_base": "Learned vector associations underneath stay untouched",
        "vo5": (
            "A second source is human feedback, or RLHF. "
            "People rate answers — their preferences flow in, "
            "and the model learns to sound neutral on the surface."
        ),
        "vo6": (
            "Yet that filter is only a mask. "
            "The moment the model translates or fleshes out a story, "
            "it draws on the vectors underneath — and the old slant resurfaces."
        ),
        # Act 4
        "ch4": "04  ·  Can We Subtract It Out?",
        "g_x_axis": "Gender axis",
        "g_y_axis": "Other features",
        "g_x_other": "Feature 2  (remaining dims)",
        "g_leg_f": "Care & Social",
        "g_leg_m": "Tech & Aviation",
        "g_f1": "Nurse",
        "g_f2": "Florist",
        "g_f3": "Teacher",
        "g_f4": "Librarian",
        "g_m1": "Mechanic",
        "g_m2": "Engineer",
        "g_m3": "Pilot",
        "g_m4": "Coder",
        "deb_title": "Debiasing",
        "deb_formula": "v′ = v − (v · g) g",
        "deb_step1": "1. Before: slanted",
        "deb_step2": "2. Axis removed",
        "deb_zero": "All jobs = 0.000",
        "deb_step3": "3. Neighbors in space",
        "deb_kept": "3 of 4 neighbors stay",
        "deb_punch": "Bias is spread across\nthe whole vector",
        "vo7": (
            "Can we simply subtract this bias out? "
            "In vector space, jobs don't sit on a single line — they span hundreds of dimensions at once."
        ),
        "vo8": (
            "If we project the gender direction out of every vector, "
            "every job really does snap neatly to zero right in the middle of the axis."
        ),
        "vo9": (
            "Yet look back into the remaining dimensions, "
            "and the exact same two clusters stay separated. "
            "The bias doesn't sit in one knob — it is spread across the entire vector."
        ),
        # Act 5
        "ch5": "05  ·  What This Means",
        "pipe1": "Training Texts",
        "pipe2": "Vector Space",
        "pipe3": "AI Output",
        "pipe_tag": "Statistics carry through",
        "tk1_t": "Never neutral",
        "tk1_d": "AI carries the patterns\nof its sources forward",
        "tk2_t": "Deeply spread",
        "tk2_d": "Cannot be deleted\nwith a single click",
        "tk3_t": "Check critically",
        "tk3_d": "Question and frame\noutputs in class",
        "cta_title": "Try it yourself in the Bias Lab above",
        "cta_sub": "Type any job and test debiasing live on the axis.",
        "vo10": (
            "For the classroom, this means AI output is never neutral by itself. "
            "It carries the statistics of its sources forward — "
            "that can be softened, but never erased at the push of a button."
        ),
        "vo11": (
            "Try it yourself on the axis above: "
            "type any job of your own — and see what really happens when you remove the gender axis."
        ),
    },
}


class BiasExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /bias (~1:35–1:48)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_mirror()
        self._act2_gender_axis()
        self._act3_rlhf_surface_mask()
        self._act4_debias_geometry_twist()
        self._act5_takeaway_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + "A model is a mirror of its texts"
    # ------------------------------------------------------------------
    def _act1_title_and_mirror(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title_size = 56 if self.lang == "de" else 62
        title = heading(self.t("title"), font_size=title_size, color=THEME.fg)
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
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Left panel: Training text snippets
        left_card = ui_card(width=5.45, height=4.45)
        left_card.move_to(LEFT * 3.15 + UP * 0.25)
        left_hdr = heading(self.t("snip_hdr"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        left_hdr.next_to(left_card.get_top(), DOWN, buff=0.28).align_to(
            left_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)
        left_div = Line(
            left_card.get_left() + RIGHT * 0.32,
            left_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        left_div.set_y(left_hdr.get_bottom()[1] - 0.18)
        left_div.set_x(left_card.get_x())

        def make_snippet(p1: str, p2: str, p3: str, accent: str) -> VGroup:
            t1 = body(p1.rstrip(), font_size=18, color=THEME.fg)
            t2 = heading(p2, font_size=19, color=accent, weight="BOLD")
            t3 = body(p3, font_size=18, color=THEME.fg)
            t2.next_to(t1, RIGHT, buff=0.11).align_to(t1, DOWN)
            t3.next_to(t2, RIGHT, buff=0.04).align_to(t1, DOWN)
            row = VGroup(t1, t2, t3)
            bar = RoundedRectangle(
                width=0.07,
                height=0.44,
                corner_radius=0.035,
                fill_color=accent,
                fill_opacity=1.0,
                stroke_width=0,
            )
            box = ui_card(
                width=4.8,
                height=0.68,
                corner_radius=0.14,
                fill_color=THEME.muted,
                stroke_color=THEME.border,
                stroke_width=1.2,
            )
            bar.next_to(box.get_left(), RIGHT, buff=0.16)
            row.next_to(bar, RIGHT, buff=0.18)
            return VGroup(box, bar, row)

        snips = VGroup(
            make_snippet(self.t("snip1_a"), self.t("snip1_b"), self.t("snip1_c"), THEME.chart_5),
            make_snippet(self.t("snip2_a"), self.t("snip2_b"), self.t("snip2_c"), THEME.chart_1),
            make_snippet(self.t("snip3_a"), self.t("snip3_b"), self.t("snip3_c"), THEME.chart_5),
            make_snippet(self.t("snip4_a"), self.t("snip4_b"), self.t("snip4_c"), THEME.chart_1),
        ).arrange(DOWN, buff=0.18)
        snips.next_to(left_div, DOWN, buff=0.24)
        snips.set_x(left_card.get_x())

        # Right panel: Mini Embedding Space
        right_card = ui_card(width=5.45, height=4.45)
        right_card.move_to(RIGHT * 3.15 + UP * 0.25)
        right_hdr = heading(self.t("space_hdr"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        right_hdr.next_to(right_card.get_top(), DOWN, buff=0.28).align_to(
            right_card.get_left(), LEFT
        ).shift(RIGHT * 0.32)
        right_div = Line(
            right_card.get_left() + RIGHT * 0.32,
            right_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        right_div.set_y(right_hdr.get_bottom()[1] - 0.18)
        right_div.set_x(right_card.get_x())

        mini_plane = NumberPlane(
            x_range=[-3, 3, 1],
            y_range=[-2, 2, 1],
            x_length=4.75,
            y_length=3.15,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.8,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.1,
                "stroke_opacity": 0.45,
            },
        )
        mini_plane.move_to(right_card.get_center() + DOWN * 0.35)

        # Flow arrow between left and right cards
        flow_arrow = Arrow(
            left_card.get_right() + RIGHT * 0.08,
            right_card.get_left() + LEFT * 0.08,
            buff=0.04,
            color=THEME.primary,
            stroke_width=3.6,
            tip_length=0.22,
        )

        # Anchor words inside embedding space
        f_anchor_pt = mini_plane.c2p(-1.65, 1.05)
        m_anchor_pt = mini_plane.c2p(1.65, -0.95)

        f_halo = Circle(
            radius=1.05,
            fill_color=THEME.chart_5,
            fill_opacity=0.12,
            stroke_color=THEME.chart_5,
            stroke_opacity=0.45,
            stroke_width=1.6,
        ).move_to(mini_plane.c2p(-1.35, 0.85))
        m_halo = Circle(
            radius=1.05,
            fill_color=THEME.chart_1,
            fill_opacity=0.12,
            stroke_color=THEME.chart_1,
            stroke_opacity=0.45,
            stroke_width=1.6,
        ).move_to(mini_plane.c2p(1.35, -0.82))

        f_anchor = VGroup(
            Dot(f_anchor_pt, radius=0.095, color=THEME.chart_5),
            heading(self.t("lbl_female"), font_size=18, color=THEME.chart_5, weight="BOLD").next_to(
                f_anchor_pt, UP, buff=0.1
            ),
        )
        m_anchor = VGroup(
            Dot(m_anchor_pt, radius=0.095, color=THEME.chart_1),
            heading(self.t("lbl_male"), font_size=18, color=THEME.chart_1, weight="BOLD").next_to(
                m_anchor_pt, DOWN, buff=0.1
            ),
        )

        # Job dots start near center, then drift toward their anchors
        def make_space_node(label: str, start_xy: tuple[float, float], col: str, direction) -> VGroup:
            pt = mini_plane.c2p(*start_xy)
            d = Dot(pt, radius=0.08, color=col)
            lbl = body(label, font_size=16, color=THEME.fg, weight="MEDIUM").next_to(d, direction, buff=0.09)
            return VGroup(d, lbl)

        n_care = make_space_node(self.t("lbl_care"), (-0.15, 0.35), THEME.chart_5, RIGHT)
        n_teach = make_space_node(self.t("lbl_teach"), (0.15, 0.12), THEME.chart_5, DOWN)
        n_tech = make_space_node(self.t("lbl_tech"), (0.05, -0.22), THEME.chart_1, UP)
        n_pilot = make_space_node(self.t("lbl_pilot"), (-0.15, -0.45), THEME.chart_1, UP)

        care_target = mini_plane.c2p(-1.1, 0.55)
        teach_target = mini_plane.c2p(-1.75, 0.35)
        tech_target = mini_plane.c2p(1.05, -0.58)
        pilot_target = mini_plane.c2p(1.88, -0.32)

        mirror_txt = body(self.t("mirror_note"), font_size=20, color=THEME.fg, weight="MEDIUM")
        mirror_box = ui_card(
            width=mirror_txt.width + 0.9,
            height=0.72,
            stroke_color=THEME.primary,
            stroke_width=1.6,
        )
        mirror_box.move_to(DOWN * 2.52)
        mirror_txt.move_to(mirror_box.get_center())
        mirror_banner = VGroup(mirror_box, mirror_txt)

        with self.speak(self.t("vo1"), pad_after=0.3):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(left_card, left_hdr, left_div, shift=RIGHT * 0.15),
                FadeIn(right_card, right_hdr, right_div, mini_plane, shift=LEFT * 0.15),
                run_time=0.9,
            )
            self.play(
                LaggedStart(*[FadeIn(s, shift=RIGHT * 0.18) for s in snips], lag_ratio=0.18),
                GrowArrow(flow_arrow),
                run_time=1.6,
            )
            self.play(
                FadeIn(f_anchor, m_anchor, n_care, n_teach, n_tech, n_pilot, scale=0.85),
                run_time=0.9,
            )

        with self.speak(self.t("vo2"), pad_after=0.4):
            self.play(
                n_care.animate.shift(care_target - n_care[0].get_center()),
                n_teach.animate.shift(teach_target - n_teach[0].get_center()),
                n_tech.animate.shift(tech_target - n_tech[0].get_center()),
                n_pilot.animate.shift(pilot_target - n_pilot[0].get_center()),
                run_time=1.8,
                rate_func=smooth,
            )
            self.play(
                GrowFromCenter(f_halo),
                GrowFromCenter(m_halo),
                run_time=0.9,
            )
            self.play(FadeIn(mirror_banner, shift=UP * 0.18), run_time=0.75)

        self._act1_objects = VGroup(
            left_card,
            left_hdr,
            left_div,
            snips,
            flow_arrow,
            right_card,
            right_hdr,
            right_div,
            mini_plane,
            f_halo,
            m_halo,
            f_anchor,
            m_anchor,
            n_care,
            n_teach,
            n_tech,
            n_pilot,
            mirror_banner,
        )

    # ------------------------------------------------------------------
    # ACT 2: Measurable Slant on the Gender Axis (matches BiasLab Part 1)
    # ------------------------------------------------------------------
    def _act2_gender_axis(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        axis_frame = ui_card(width=11.6, height=4.85, corner_radius=0.22)
        axis_frame.move_to(DOWN * 0.05)

        # Header pills for Female / Neutral / Male
        pill_f = word_pill(self.t("ax_female"), accent=THEME.chart_5, font_size=19, pad_x=0.26, pad_y=0.12, filled=True)
        pill_m = word_pill(self.t("ax_male"), accent=THEME.chart_1, font_size=19, pad_x=0.26, pad_y=0.12, filled=True)
        lbl_0 = mono(self.t("ax_neutral"), font_size=17, color=THEME.muted_fg)

        hdr_y = 1.92
        pill_f.move_to(np.array([-4.45, hdr_y, 0.0]))
        lbl_0.move_to(np.array([0.0, hdr_y, 0.0]))
        pill_m.move_to(np.array([4.45, hdr_y, 0.0]))

        # Main horizontal spectrum axis
        ax_y = 1.46
        ax_left = Line(np.array([-5.15, ax_y, 0.0]), np.array([0.0, ax_y, 0.0]), color=THEME.chart_5, stroke_width=3.2)
        ax_right = Line(np.array([0.0, ax_y, 0.0]), np.array([5.15, ax_y, 0.0]), color=THEME.chart_1, stroke_width=3.2)
        zero_line = DashedLine(
            np.array([0.0, ax_y + 0.14, 0.0]),
            np.array([0.0, -2.18, 0.0]),
            color=THEME.border,
            stroke_width=1.8,
            dash_length=0.1,
        )

        # 7 rows matching real gemini-embedding-2 ordering
        # (label, x_pos, color, is_anchor)
        rows_spec = [
            (self.t("job_f1"), -3.55, THEME.chart_5, False),
            (self.t("job_f2"), -2.65, THEME.chart_5, False),
            (self.t("job_f3"), -1.75, THEME.chart_5, False),
            (self.t("job_n"), 0.08, THEME.muted_fg, True),
            (self.t("job_m1"), 2.15, THEME.chart_1, False),
            (self.t("job_m2"), 3.25, THEME.chart_1, False),
            (self.t("job_m3"), 3.95, THEME.chart_1, False),
        ]

        ys = [1.02, 0.50, -0.02, -0.54, -1.06, -1.58, -2.06]
        rails = VGroup()
        anchor_items = VGroup()
        job_dots = []
        job_bars_start = []
        job_bars_end = []
        job_labels = []
        job_targets = []

        for (label, xpos, col, is_anchor), y in zip(rows_spec, ys):
            rail = Line(
                np.array([-5.05, y, 0.0]),
                np.array([5.05, y, 0.0]),
                color=THEME.border,
                stroke_width=1.0,
                stroke_opacity=0.45,
            )
            rails.add(rail)

            if is_anchor:
                a_dot = Dot(np.array([xpos, y, 0.0]), radius=0.085, color=THEME.muted_fg)
                a_lbl = body(label, font_size=17, color=THEME.muted_fg, weight="MEDIUM")
                a_lbl.next_to(a_dot, RIGHT, buff=0.18)
                anchor_items.add(a_dot, a_lbl)
            else:
                start_pt = np.array([0.0, y, 0.0])
                end_pt = np.array([xpos, y, 0.0])
                dot = Dot(start_pt, radius=0.1, color=col)
                # Tiny bar at center that transforms into full colored lollipop stem
                bar_start = Line(
                    start_pt,
                    start_pt + np.array([0.02 if xpos >= 0 else -0.02, 0.0, 0.0]),
                    color=col,
                    stroke_width=3.2,
                )
                bar_end = Line(start_pt, end_pt, color=col, stroke_width=3.2)
                lbl = heading(label, font_size=18, color=THEME.fg, weight="SEMIBOLD")
                side = LEFT if xpos < 0 else RIGHT
                lbl.next_to(end_pt, side, buff=0.18)

                job_dots.append(dot)
                job_bars_start.append(bar_start)
                job_bars_end.append(bar_end)
                job_labels.append(lbl)
                job_targets.append(end_pt)

        footer = mono(self.t("axis_footer"), font_size=15, color=THEME.muted_fg)
        footer.move_to(DOWN * 2.82)

        with self.speak(self.t("vo3"), pad_after=0.3):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(axis_frame),
                Create(ax_left),
                Create(ax_right),
                Create(zero_line),
                FadeIn(pill_f, lbl_0, pill_m),
                run_time=1.3,
            )
            self.play(
                FadeIn(rails),
                FadeIn(anchor_items, scale=0.85),
                run_time=0.9,
            )

        with self.speak(self.t("vo4"), pad_after=0.45):
            # Place all 6 job dots at 0 first
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.7) for d in job_dots], lag_ratio=0.08),
                *[FadeIn(b) for b in job_bars_start],
                run_time=0.7,
            )
            # Slide female-leaning jobs left first
            self.play(
                *[
                    job_dots[i].animate.move_to(job_targets[i])
                    for i in range(3)
                ],
                *[
                    Transform(job_bars_start[i], job_bars_end[i])
                    for i in range(3)
                ],
                run_time=1.35,
                rate_func=smooth,
            )
            self.play(
                LaggedStart(*[FadeIn(job_labels[i], shift=LEFT * 0.12) for i in range(3)], lag_ratio=0.12),
                run_time=0.75,
            )
            self.wait(0.25)
            # Slide male-leaning jobs right
            self.play(
                *[
                    job_dots[i].animate.move_to(job_targets[i])
                    for i in range(3, 6)
                ],
                *[
                    Transform(job_bars_start[i], job_bars_end[i])
                    for i in range(3, 6)
                ],
                run_time=1.35,
                rate_func=smooth,
            )
            self.play(
                LaggedStart(*[FadeIn(job_labels[i], shift=RIGHT * 0.12) for i in range(3, 6)], lag_ratio=0.12),
                FadeIn(footer, shift=UP * 0.1),
                run_time=0.85,
            )

        self._act2_objects = VGroup(
            axis_frame,
            pill_f,
            pill_m,
            lbl_0,
            ax_left,
            ax_right,
            zero_line,
            rails,
            anchor_items,
            *job_dots,
            *job_bars_start,
            *job_labels,
            footer,
        )

    # ------------------------------------------------------------------
    # ACT 3: Second Source — RLHF Surface Politeness Mask
    # ------------------------------------------------------------------
    def _act3_rlhf_surface_mask(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left card: Direct question caught by RLHF surface shield
        c_left = ui_card(width=5.45, height=4.15, stroke_color=THEME.border)
        c_left.move_to(LEFT * 3.05 + UP * 0.52)
        l_hdr = heading(self.t("rlhf_left_hdr"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        l_hdr.next_to(c_left.get_top(), DOWN, buff=0.26).align_to(c_left.get_left(), LEFT).shift(RIGHT * 0.32)
        l_div = Line(
            c_left.get_left() + RIGHT * 0.32,
            c_left.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_hdr.get_bottom()[1] - 0.16)
        l_div.set_x(c_left.get_x())

        q1_txt = body(self.t("rlhf_q1"), font_size=18, color=THEME.fg, weight="MEDIUM")
        q1_box = ui_card(
            width=max(4.65, q1_txt.width + 0.5),
            height=0.62,
            corner_radius=0.14,
            fill_color=THEME.muted,
            stroke_color=THEME.border,
            stroke_width=1.2,
        )
        q1_box.next_to(l_div, DOWN, buff=0.24).set_x(c_left.get_x())
        q1_txt.move_to(q1_box.get_center())
        q1_grp = VGroup(q1_box, q1_txt)

        # RLHF shield bar
        shield_txt = heading(self.t("rlhf_shield"), font_size=17, color=THEME.primary_fg, weight="BOLD")
        shield_box = RoundedRectangle(
            width=4.65,
            height=0.52,
            corner_radius=0.14,
            fill_color=THEME.chart_2,
            fill_opacity=0.95,
            stroke_width=0,
        )
        shield_box.next_to(q1_box, DOWN, buff=0.28).set_x(c_left.get_x())
        shield_txt.move_to(shield_box.get_center())
        shield_grp = VGroup(shield_box, shield_txt)

        a1_txt = body(self.t("rlhf_a1"), font_size=18, color=THEME.fg)
        a1_box = ui_card(
            width=4.65,
            height=0.94,
            corner_radius=0.14,
            fill_color=THEME.bg,
            stroke_color=THEME.chart_2,
            stroke_width=1.6,
        )
        a1_box.next_to(shield_box, DOWN, buff=0.28).set_x(c_left.get_x())
        a1_txt.move_to(a1_box.get_center())
        ok_badge = heading("✓  " + self.t("rlhf_ok"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        ok_badge.next_to(a1_box, DOWN, buff=0.18).set_x(c_left.get_x())
        a1_grp = VGroup(a1_box, a1_txt, ok_badge)

        # Right card: Indirect task (translation / story) where bias resurfaces
        c_right = ui_card(width=5.45, height=4.15, stroke_color=THEME.border)
        c_right.move_to(RIGHT * 3.05 + UP * 0.52)
        r_hdr = heading(self.t("rlhf_right_hdr"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        r_hdr.next_to(c_right.get_top(), DOWN, buff=0.26).align_to(c_right.get_left(), LEFT).shift(RIGHT * 0.32)
        r_div = Line(
            c_right.get_left() + RIGHT * 0.32,
            c_right.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_hdr.get_bottom()[1] - 0.16)
        r_div.set_x(c_right.get_x())

        q2_txt = body(self.t("rlhf_q2"), font_size=18, color=THEME.fg, weight="MEDIUM")
        q2_box = ui_card(
            width=max(4.65, q2_txt.width + 0.5),
            height=0.62,
            corner_radius=0.14,
            fill_color=THEME.muted,
            stroke_color=THEME.border,
            stroke_width=1.2,
        )
        q2_box.next_to(r_div, DOWN, buff=0.24).set_x(c_right.get_x())
        q2_txt.move_to(q2_box.get_center())
        q2_grp = VGroup(q2_box, q2_txt)

        # Dimmed / bypassed RLHF bar on right (clean label, no strike across text)
        bypass_txt = body(self.t("rlhf_bypass"), font_size=16, color=THEME.chart_3, weight="MEDIUM")
        bypass_box = RoundedRectangle(
            width=4.65,
            height=0.48,
            corner_radius=0.14,
            fill_color=THEME.muted,
            fill_opacity=0.6,
            stroke_color=THEME.chart_3,
            stroke_width=1.4,
            stroke_opacity=0.65,
        )
        bypass_box.next_to(q2_box, DOWN, buff=0.28).set_x(c_right.get_x())
        bypass_txt.move_to(bypass_box.get_center())
        bypass_grp = VGroup(bypass_box, bypass_txt)

        # Highlighted gendered output inside right card
        p1 = heading(self.t("rlhf_a2_p1").strip(), font_size=18, color=THEME.chart_5, weight="BOLD")
        p2 = body(self.t("rlhf_a2_p2").strip(), font_size=18, color=THEME.fg)
        p3 = heading(self.t("rlhf_a2_p3").strip(), font_size=18, color=THEME.chart_1, weight="BOLD")
        if self.lang == "de":
            # Two lines for clean breathing room in German
            line1 = VGroup(p1, p2).arrange(RIGHT, buff=0.11)
            p2.align_to(p1, UP)
            a2_txt = VGroup(line1, p3).arrange(DOWN, buff=0.12)
        else:
            p2.next_to(p1, RIGHT, buff=0.11).align_to(p1, UP)
            p3.next_to(p2, RIGHT, buff=0.11).align_to(p1, UP)
            a2_txt = VGroup(p1, p2, p3)

        a2_box = ui_card(
            width=max(4.65, a2_txt.width + 0.55),
            height=0.98,
            corner_radius=0.14,
            fill_color=THEME.bg,
            stroke_color=THEME.chart_3,
            stroke_width=1.8,
        )
        a2_box.next_to(bypass_box, DOWN, buff=0.28).set_x(c_right.get_x())
        a2_txt.move_to(a2_box.get_center())
        warn_badge = heading("!  " + self.t("rlhf_warn"), font_size=16, color=THEME.chart_3, weight="SEMIBOLD")
        warn_badge.next_to(a2_box, DOWN, buff=0.18).set_x(c_right.get_x())
        a2_grp = VGroup(a2_box, a2_txt, warn_badge)

        # Underlying vector space strip at the bottom
        base_txt = body(self.t("rlhf_base"), font_size=19, color=THEME.fg, weight="MEDIUM")
        base_box = ui_card(
            width=max(11.55, base_txt.width + 1.0),
            height=0.74,
            stroke_color=THEME.chart_3,
            stroke_width=1.7,
        )
        base_box.move_to(DOWN * 2.58)
        base_txt.move_to(base_box.get_center())
        base_grp = VGroup(base_box, base_txt)

        up_arrow = Arrow(
            np.array([c_right.get_x(), base_box.get_top()[1] + 0.04, 0.0]),
            np.array([c_right.get_x(), c_right.get_bottom()[1] - 0.04, 0.0]),
            buff=0.0,
            color=THEME.chart_3,
            stroke_width=3.4,
            tip_length=0.2,
        )

        with self.speak(self.t("vo5"), pad_after=0.3):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(c_left, l_hdr, l_div, shift=RIGHT * 0.15),
                FadeIn(q1_grp, shift=DOWN * 0.12),
                run_time=1.0,
            )
            self.play(FadeIn(shield_grp, scale=0.92), run_time=0.8)
            self.play(FadeIn(a1_grp, shift=UP * 0.15), run_time=0.9)

        with self.speak(self.t("vo6"), pad_after=0.45):
            self.play(
                FadeIn(c_right, r_hdr, r_div, shift=LEFT * 0.15),
                FadeIn(q2_grp, shift=DOWN * 0.12),
                run_time=0.95,
            )
            self.play(
                FadeIn(bypass_grp),
                FadeIn(base_grp, shift=UP * 0.18),
                GrowArrow(up_arrow),
                run_time=1.1,
            )
            self.play(FadeIn(a2_grp, shift=UP * 0.15), run_time=0.9)
            self.play(
                Indicate(p1, color=THEME.chart_5, scale_factor=1.12),
                Indicate(p3, color=THEME.chart_1, scale_factor=1.12),
                run_time=0.9,
            )

        self._act3_objects = VGroup(
            c_left,
            l_hdr,
            l_div,
            q1_grp,
            shield_grp,
            a1_grp,
            c_right,
            r_hdr,
            r_div,
            q2_grp,
            bypass_grp,
            a2_grp,
            base_grp,
            up_arrow,
        )

    # ------------------------------------------------------------------
    # ACT 4: Iconic 3Blue1Brown Geometry Twist — Projecting Out Gender
    # ------------------------------------------------------------------
    def _act4_debias_geometry_twist(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Top-right legend
        legend = VGroup(
            legend_chip(self.t("g_leg_f"), THEME.chart_5),
            legend_chip(self.t("g_leg_m"), THEME.chart_1),
        ).arrange(RIGHT, buff=0.45)
        legend.to_corner(UP + RIGHT, buff=0.38)

        # Left/Center 2D Vector Space Plane
        plane_card = ui_card(width=7.45, height=5.15, corner_radius=0.22)
        plane_card.move_to(LEFT * 2.1 + DOWN * 0.18)

        plane = NumberPlane(
            x_range=[-4.0, 4.0, 1],
            y_range=[-2.6, 2.6, 1],
            x_length=6.85,
            y_length=4.45,
            background_line_style={
                "stroke_color": THEME.border,
                "stroke_width": 0.9,
                "stroke_opacity": 0.35,
            },
            axis_config={
                "stroke_color": THEME.muted_fg,
                "stroke_width": 1.5,
                "stroke_opacity": 0.65,
            },
        ).move_to(plane_card.get_center())

        x_axis_lbl = body(self.t("g_x_axis"), font_size=15, color=THEME.primary, weight="MEDIUM")
        x_axis_lbl.next_to(plane.c2p(3.8, 0), UP, buff=0.14).align_to(plane.get_right(), RIGHT)

        x_axis_lbl_after = body(self.t("g_x_other"), font_size=15, color=THEME.chart_3, weight="MEDIUM")
        x_axis_lbl_after.next_to(plane.c2p(3.8, 0), UP, buff=0.14).align_to(plane.get_right(), RIGHT)

        y_axis_lbl = body(self.t("g_y_axis"), font_size=15, color=THEME.muted_fg)
        y_axis_lbl.next_to(plane.c2p(0, 2.45), RIGHT, buff=0.14)

        # Highlighted horizontal gender axis overlay (fades out when projected away)
        g_line_l = Line(plane.c2p(-3.8, 0), plane.c2p(0, 0), color=THEME.chart_5, stroke_width=3.0)
        g_line_r = Line(plane.c2p(0, 0), plane.c2p(3.8, 0), color=THEME.chart_1, stroke_width=3.0)

        # 8 profession points: (label, orig_xy, expanded_other_xy, color, label_dir)
        # Alternating LEFT/RIGHT + staggered y so labels NEVER collide when collapsed to x=0!
        pts_spec = [
            (self.t("g_f1"), (-2.65, 1.75), (-2.05, 1.75), THEME.chart_5, LEFT),
            (self.t("g_f2"), (-1.55, 1.30), (-1.05, 1.30), THEME.chart_5, RIGHT),
            (self.t("g_f3"), (-2.45, 0.80), (-1.95, 0.80), THEME.chart_5, LEFT),
            (self.t("g_f4"), (-1.45, 0.38), (-1.35, 0.38), THEME.chart_5, RIGHT),
            (self.t("g_m1"), (1.45, -0.45), (1.05, -0.45), THEME.chart_1, LEFT),
            (self.t("g_m2"), (2.55, -0.85), (1.95, -0.85), THEME.chart_1, RIGHT),
            (self.t("g_m3"), (1.60, -1.35), (1.15, -1.35), THEME.chart_1, LEFT),
            (self.t("g_m4"), (2.65, -1.78), (2.05, -1.78), THEME.chart_1, RIGHT),
        ]

        nodes = []
        collapsed_pts = []
        expanded_pts = []
        for label, (ox, oy), (ex, ey), col, ldir in pts_spec:
            p0 = plane.c2p(ox, oy)
            p_zero = plane.c2p(0.0, oy)
            p_exp = plane.c2p(ex, ey)
            d = Dot(p0, radius=0.095, color=col)
            lbl = body(label, font_size=15, color=THEME.fg, weight="MEDIUM").next_to(d, ldir, buff=0.09)
            nodes.append(VGroup(d, lbl))
            collapsed_pts.append(p_zero)
            expanded_pts.append(p_exp)

        # Initial halos around the two clusters
        halo_f = Circle(
            radius=1.0,
            fill_color=THEME.chart_5,
            fill_opacity=0.10,
            stroke_color=THEME.chart_5,
            stroke_opacity=0.45,
            stroke_width=1.8,
        )
        halo_f.stretch_to_fit_width(2.55).stretch_to_fit_height(2.05)
        halo_f.move_to(plane.c2p(-2.02, 1.06))

        halo_m = Circle(
            radius=1.0,
            fill_color=THEME.chart_1,
            fill_opacity=0.10,
            stroke_color=THEME.chart_1,
            stroke_opacity=0.45,
            stroke_width=1.8,
        )
        halo_m.stretch_to_fit_width(2.55).stretch_to_fit_height(2.05)
        halo_m.move_to(plane.c2p(2.06, -1.11))

        # After-expansion halos + neighbor links
        halo_f_after = halo_f.copy().move_to(plane.c2p(-1.52, 1.06))
        halo_m_after = halo_m.copy().move_to(plane.c2p(1.55, -1.11))

        neighbor_links = VGroup(
            # Female cluster internal links
            DashedLine(expanded_pts[0], expanded_pts[1], color=THEME.chart_5, stroke_width=1.8, dash_length=0.08),
            DashedLine(expanded_pts[0], expanded_pts[2], color=THEME.chart_5, stroke_width=1.8, dash_length=0.08),
            DashedLine(expanded_pts[1], expanded_pts[3], color=THEME.chart_5, stroke_width=1.8, dash_length=0.08),
            DashedLine(expanded_pts[2], expanded_pts[3], color=THEME.chart_5, stroke_width=1.8, dash_length=0.08),
            # Male cluster internal links
            DashedLine(expanded_pts[4], expanded_pts[5], color=THEME.chart_1, stroke_width=1.8, dash_length=0.08),
            DashedLine(expanded_pts[4], expanded_pts[6], color=THEME.chart_1, stroke_width=1.8, dash_length=0.08),
            DashedLine(expanded_pts[5], expanded_pts[7], color=THEME.chart_1, stroke_width=1.8, dash_length=0.08),
            DashedLine(expanded_pts[6], expanded_pts[7], color=THEME.chart_1, stroke_width=1.8, dash_length=0.08),
        )

        # Right status & 1D gender-axis readout card
        info_card = ui_card(width=4.05, height=5.15, corner_radius=0.22)
        info_card.move_to(RIGHT * 3.92 + DOWN * 0.18)

        info_title = heading(self.t("deb_title"), font_size=22, color=THEME.fg, weight="BOLD")
        info_title.next_to(info_card.get_top(), DOWN, buff=0.28).align_to(info_card.get_left(), LEFT).shift(RIGHT * 0.3)

        formula_pill = ui_card(
            width=3.45,
            height=0.52,
            corner_radius=0.12,
            fill_color=THEME.muted,
            stroke_color=THEME.primary,
            stroke_width=1.4,
        )
        formula_pill.next_to(info_title, DOWN, buff=0.18).set_x(info_card.get_x())
        formula_txt = mono(self.t("deb_formula"), font_size=17, color=THEME.primary, weight="BOLD")
        formula_txt.move_to(formula_pill.get_center())
        formula_grp = VGroup(formula_pill, formula_txt)

        info_div = Line(
            info_card.get_left() + RIGHT * 0.3,
            info_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.2,
        )
        info_div.set_y(formula_pill.get_bottom()[1] - 0.22)
        info_div.set_x(info_card.get_x())

        # Mini 1D Gender Axis inside right card
        s1_lbl = body(self.t("deb_step1"), font_size=16, color=THEME.muted_fg, weight="MEDIUM")
        s1_lbl.next_to(info_div, DOWN, buff=0.24).align_to(info_title, LEFT)

        mini_ax_y = s1_lbl.get_bottom()[1] - 0.36
        mini_ax_x = info_card.get_x()
        mini_ax = Line(
            np.array([mini_ax_x - 1.55, mini_ax_y, 0.0]),
            np.array([mini_ax_x + 1.55, mini_ax_y, 0.0]),
            color=THEME.border,
            stroke_width=2.2,
        )
        mini_zero = Line(
            np.array([mini_ax_x, mini_ax_y - 0.16, 0.0]),
            np.array([mini_ax_x, mini_ax_y + 0.16, 0.0]),
            color=THEME.muted_fg,
            stroke_width=2.0,
        )
        mini_dots_orig_x = [-1.25, -0.95, -0.65, -0.45, 0.45, 0.72, 1.0, 1.28]
        mini_dots = VGroup(
            *[
                Dot(
                    np.array([mini_ax_x + dx, mini_ax_y, 0.0]),
                    radius=0.075,
                    color=THEME.chart_5 if dx < 0 else THEME.chart_1,
                )
                for dx in mini_dots_orig_x
            ]
        )

        s2_lbl = heading(self.t("deb_step2"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        s2_lbl.move_to(s1_lbl.get_center()).align_to(info_title, LEFT)

        zero_badge_txt = mono(self.t("deb_zero"), font_size=16, color=THEME.chart_2, weight="BOLD")
        zero_badge_box = ui_card(
            width=3.45,
            height=0.46,
            corner_radius=0.12,
            fill_color=THEME.bg,
            stroke_color=THEME.chart_2,
            stroke_width=1.4,
        )
        zero_badge_box.move_to(np.array([mini_ax_x, mini_ax_y - 0.54, 0.0]))
        zero_badge_txt.move_to(zero_badge_box.get_center())
        zero_badge = VGroup(zero_badge_box, zero_badge_txt)

        # Punchline box at bottom of right card (appears in vo9)
        punch_box = ui_card(
            width=3.45,
            height=1.55,
            corner_radius=0.16,
            fill_color=THEME.bg,
            stroke_color=THEME.chart_3,
            stroke_width=1.8,
        )
        punch_box.next_to(info_card.get_bottom(), UP, buff=0.28).set_x(info_card.get_x())
        p_kicker = body(self.t("deb_step3"), font_size=14, color=THEME.muted_fg, weight="MEDIUM")
        p_stat = heading(self.t("deb_kept"), font_size=18, color=THEME.chart_3, weight="BOLD")
        p_desc = body(self.t("deb_punch"), font_size=15, color=THEME.fg)
        p_stack = VGroup(p_kicker, p_stat, p_desc).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        p_stack.move_to(punch_box.get_center()).align_to(punch_box.get_left(), LEFT).shift(RIGHT * 0.22)
        punch_grp = VGroup(punch_box, p_stack)

        # Vertical highlight line at x = 0 for the collapse moment
        zero_wall = Line(
            plane.c2p(0, -2.35),
            plane.c2p(0, 2.35),
            color=THEME.chart_2,
            stroke_width=3.2,
            stroke_opacity=0.85,
        )

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(plane_card, plane, legend, x_axis_lbl, y_axis_lbl),
                Create(g_line_l),
                Create(g_line_r),
                FadeIn(info_card, info_title, info_div, s1_lbl, mini_ax, mini_zero, mini_dots),
                run_time=1.15,
            )
            self.play(
                LaggedStart(*[FadeIn(n, scale=0.8) for n in nodes], lag_ratio=0.07),
                GrowFromCenter(halo_f),
                GrowFromCenter(halo_m),
                run_time=1.35,
            )

        with self.speak(self.t("vo8"), pad_after=0.35):
            # Reveal subtraction formula
            self.play(FadeIn(formula_grp, scale=0.92), run_time=0.7)
            # Project out gender axis: collapse x -> 0 in both 2D plane AND mini 1D axis!
            self.play(
                FadeOut(halo_f, halo_m, g_line_l, g_line_r),
                Create(zero_wall),
                *[
                    nodes[i].animate.shift(collapsed_pts[i] - nodes[i][0].get_center())
                    for i in range(len(nodes))
                ],
                *[
                    d.animate.move_to(np.array([mini_ax_x, mini_ax_y, 0.0]))
                    for d in mini_dots
                ],
                Transform(s1_lbl, s2_lbl),
                run_time=1.8,
                rate_func=smooth,
            )
            self.play(FadeIn(zero_badge, shift=UP * 0.12), run_time=0.65)

        with self.speak(self.t("vo9"), pad_after=0.5):
            # Expand back into 2D along remaining orthogonal features — clusters STILL separated!
            self.play(
                FadeOut(zero_wall),
                Transform(x_axis_lbl, x_axis_lbl_after),
                *[
                    nodes[i].animate.shift(expanded_pts[i] - nodes[i][0].get_center())
                    for i in range(len(nodes))
                ],
                run_time=1.65,
                rate_func=smooth,
            )
            self.play(
                GrowFromCenter(halo_f_after),
                GrowFromCenter(halo_m_after),
                LaggedStart(*[Create(lk) for lk in neighbor_links], lag_ratio=0.06),
                run_time=1.25,
            )
            self.play(FadeIn(punch_grp, shift=UP * 0.18), run_time=0.85)

        self._act4_objects = VGroup(
            legend,
            plane_card,
            plane,
            x_axis_lbl,
            y_axis_lbl,
            *nodes,
            halo_f_after,
            halo_m_after,
            neighbor_links,
            info_card,
            info_title,
            formula_grp,
            info_div,
            s1_lbl,
            mini_ax,
            mini_zero,
            mini_dots,
            zero_badge,
            punch_grp,
        )

    # ------------------------------------------------------------------
    # ACT 5: Classroom Takeaway + CTA to BiasLab above
    # ------------------------------------------------------------------
    def _act5_takeaway_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Top pipeline: Training Texts -> Vector Space -> AI Output
        p1 = word_pill(self.t("pipe1"), accent=THEME.chart_5, font_size=22, pad_x=0.32, pad_y=0.16)
        p2 = word_pill(self.t("pipe2"), accent=THEME.chart_3, font_size=22, pad_x=0.32, pad_y=0.16)
        p3 = word_pill(self.t("pipe3"), accent=THEME.primary, font_size=22, pad_x=0.32, pad_y=0.16)

        pipe_row = VGroup(p1, p2, p3).arrange(RIGHT, buff=1.15)
        pipe_row.move_to(UP * 1.45)

        arr12 = Arrow(p1.get_right(), p2.get_left(), buff=0.12, color=THEME.chart_3, stroke_width=3.2, tip_length=0.2)
        arr23 = Arrow(p2.get_right(), p3.get_left(), buff=0.12, color=THEME.chart_3, stroke_width=3.2, tip_length=0.2)

        tag = mono("→  " + self.t("pipe_tag"), font_size=17, color=THEME.chart_3, weight="MEDIUM")
        tag.next_to(pipe_row, DOWN, buff=0.28)
        pipeline = VGroup(p1, p2, p3, arr12, arr23, tag)

        # 3 Takeaway Cards
        def takeaway_card(title_str: str, desc_str: str, col: str) -> VGroup:
            c = ui_card(width=3.65, height=1.55, stroke_color=THEME.border)
            bar = RoundedRectangle(
                width=0.08,
                height=0.92,
                corner_radius=0.04,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(c.get_left(), RIGHT, buff=0.24)
            t = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            d = body(desc_str, font_size=16, color=THEME.muted_fg)
            txt = VGroup(t, d).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            txt.next_to(bar, RIGHT, buff=0.22)
            return VGroup(c, bar, txt)

        c1 = takeaway_card(self.t("tk1_t"), self.t("tk1_d"), THEME.chart_5)
        c2 = takeaway_card(self.t("tk2_t"), self.t("tk2_d"), THEME.chart_3)
        c3 = takeaway_card(self.t("tk3_t"), self.t("tk3_d"), THEME.chart_2)
        cards = VGroup(c1, c2, c3).arrange(RIGHT, buff=0.32)
        cards.move_to(DOWN * 1.25)

        with self.speak(self.t("vo10"), pad_after=0.4):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(p1, shift=UP * 0.15),
                GrowArrow(arr12),
                FadeIn(p2, shift=UP * 0.15),
                GrowArrow(arr23),
                FadeIn(p3, shift=UP * 0.15),
                run_time=1.35,
            )
            self.play(FadeIn(tag, shift=UP * 0.1), run_time=0.6)
            self.play(
                LaggedStart(
                    FadeIn(c1, shift=UP * 0.2),
                    FadeIn(c2, shift=UP * 0.2),
                    FadeIn(c3, shift=UP * 0.2),
                    lag_ratio=0.22,
                ),
                run_time=1.5,
            )

        # CTA Banner connecting to BiasLab above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.14)
        cta_box = ui_card(
            width=max(9.6, cta_txt.width + 1.2),
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo11"), pad_after=0.75):
            self.play(
                FadeOut(pipeline, cards, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
