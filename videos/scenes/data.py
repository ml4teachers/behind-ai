"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/data.

5-act visual explanation of LLM pre-training data:
1. Scale of training data (converging corpus streams into a 15T-token counter)
2. Corpus composition bar chart + unplanned web mix vs. deliberate weighting
3. Animated AI quality filter pipeline (FineWeb-Edu: >90% discarded vs. clean signal)
4. Worldview & Knowledge Cutoff timeline hitting a crisp cutoff wall
5. Data levers shaping model capabilities + CTA to the interactive DataExplorer above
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
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Line,
    MoveAlongPath,
    RoundedRectangle,
    Transform,
    ValueTracker,
    VGroup,
    always_redraw,
    linear,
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

SCENE_CLASS = "DataExplainer"
POSTER_AT = {"de": 58.0, "en": 57.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Daten",
        "title": "Trainingsdaten",
        "subtitle": "Woher ein Sprachmodell sein Wissen bekommt",
        # Act 1
        "ch1": "01  ·  Die Datenflut",
        "src_web": "Webseiten",
        "src_wiki": "Wikipedia",
        "src_books": "Bücher & Texte",
        "src_code": "Quellcode",
        "corpus_title": "Pretraining-Korpus",
        "corpus_sub": "Gesamte Trainingsmenge",
        "corpus_unit": "Billionen Tokens",
        "corpus_words": "≈ 11 Billionen Wörter",
        "corpus_human": "≈ 300 000 Jahre Lesen",
        "corpus_note": "rund um die Uhr, ohne Pause",
        "vo1": (
            "Ein Sprachmodell kennt nur, was in seinen Trainingsdaten steht. "
            "Bevor es ein einziges Wort antwortet, liest es fast das ganze öffentliche Internet."
        ),
        "vo2": (
            "Webseiten, Wikipedia, Bücher und Quellcode fliessen zusammen – "
            "zu rund fünfzehn Billionen Tokens. Ein Mensch bräuchte dafür hunderttausende Jahre Lesen."
        ),
        # Act 2
        "ch2": "02  ·  Was steckt darin?",
        "mix_title": "Typischer Pretraining-Mix",
        "mix_sub": "Ungefährer Anteil im Korpus",
        "bar_web": "Web-Crawl (CommonCrawl)",
        "bar_code": "Quellcode & Technik",
        "bar_books": "Bücher & Fachartikel",
        "bar_wiki": "Wikipedia & Lexika",
        "snap_title": "Roher Web-Querschnitt",
        "snap_sub": "Ungeplant & bunt gemischt",
        "tag_howto": "Ratgeber",
        "tag_ads": "Werbung",
        "tag_paper": "Fachartikel",
        "tag_chat": "Geplauder",
        "weight_title": "Gezielte Gewichtung",
        "weight_books": "Bücher",
        "weight_code": "Quellcode",
        "vo3": (
            "Den mit Abstand grössten Teil liefert ein roher Querschnitt des Webs – "
            "fast achtzig Prozent. Wikipedia, Bücher und Code machen nur einen kleinen Anteil aus."
        ),
        "vo4": (
            "Niemand plant diese Themen-Mischung: Ratgeber stehen direkt neben Werbung und Fachartikeln. "
            "Darum gewichten Forschungsteams gezielt stärkere Quellen wie Bücher oder Code höher."
        ),
        # Act 3
        "ch3": "03  ·  Der grosse Filter",
        "raw_label": "Rohes Web",
        "raw_pct": "100 %",
        "gate_title": "KI-Filter",
        "gate_sub": "FineWeb-Edu",
        "gate_rule": "Score ≥ 3 / 5",
        "gate_s1": "Duplikate raus",
        "gate_s2": "Spam & Müll",
        "gate_s3": "Bildungswert",
        "frag_good1": "Photosynthese",
        "frag_good2": "Python-Guide",
        "frag_good3": "Klimaphysik",
        "frag_bad1": "GRATIS KLICK!!",
        "frag_bad2": "Cookie-Banner",
        "frag_bad3": "Kopie × 48",
        "keep_title": "Trainingsdaten",
        "keep_pct": "6–10 %",
        "drop_title": "Verworfen",
        "drop_pct": "> 90 %",
        "vo5": (
            "Ungeplant heisst aber nicht ungefiltert. Über neunzig Prozent der rohen Webtexte "
            "fliegen wieder raus – Duplikate, Werbung, Cookie-Banner und Sprach-Müll."
        ),
        "vo6": (
            "Sogar ein KI-Klassifikator hilft dabei: Er bewertet den Bildungswert jedes Texts. "
            "Nur was die Hürde schafft, überlebt – heute wählen also KI-Systeme die Daten der nächsten KI aus."
        ),
        # Act 4
        "ch4": "04  ·  Wissensgrenze & Blickwinkel",
        "tl_known": "Im Trainingskorpus",
        "tl_cutoff": "Wissensgrenze",
        "tl_unknown": "Danach: unbekannt",
        "tl_today": "Heute",
        "tl_query": "Was geschah gestern?",
        "take1_t": "Eingefrorener Stand",
        "take1_d": "Kein Wissen über Ereignisse\nnach dem Trainings-Stichtag",
        "take2_t": "Spiegel der Daten",
        "take2_d": "Übernimmt Sprachen, Themen\n& blinde Flecken des Webs",
        "vo7": (
            "Und weil das Modell nur aus diesem Korpus lernt, entsteht eine scharfe Wissensgrenze. "
            "Alles nach dem Trainings-Stichtag existiert für das Modell schlicht nicht."
        ),
        "vo8": (
            "Gleichzeitig übernimmt es den Blickwinkel seiner Quellen: Welche Sprachen stark "
            "vertreten sind, welche Themen fehlen und welche Vorurteile im Web stehen."
        ),
        # Act 5
        "ch5": "05  ·  Daten prägen Fähigkeiten",
        "lev_title": "Daten-Hebel",
        "lev_sub": "Qualität & Mischung steuern",
        "lev1": "Mehr Quellcode",
        "lev2": "Mehr Bücher & Wissen",
        "lev3": "Strenger KI-Filter",
        "cap_title": "Modell-Fähigkeiten",
        "cap_sub": "Direkte Wirkung im Modell",
        "cap1": "Logik & Programmieren",
        "cap2": "Fakten & Tiefgang",
        "cap3": "Verlässlichkeit",
        "lever_note": "Nicht nur die Menge zählt – Qualität und Auswahl sind der Hebel.",
        "vo9": (
            "Darum ist die Datenauswahl einer der wichtigsten Hebel im KI-Bau. "
            "Nicht nur die schiere Menge zählt – sondern Qualität, Vielfalt und bewusste Zusammensetzung."
        ),
        "cta_title": "Entdecke echte Web-Daten direkt oben im Explorer",
        "cta_sub": "Klick auf Punkte, entscheide selbst – und vergleiche mit dem echten KI-Filter.",
        "vo10": (
            "Schau dir oben im Explorer echte Stichproben aus dem Web an: "
            "Entscheide selbst, was bleiben soll – und vergleiche dein Urteil mit dem echten KI-Filter."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Data",
        "title": "Training Data",
        "subtitle": "Where a language model gets its knowledge",
        # Act 1
        "ch1": "01  ·  The Flood of Data",
        "src_web": "Web Pages",
        "src_wiki": "Wikipedia",
        "src_books": "Books & Texts",
        "src_code": "Source Code",
        "corpus_title": "Pre-training Corpus",
        "corpus_sub": "Total training volume",
        "corpus_unit": "Trillion Tokens",
        "corpus_words": "≈ 11 Trillion Words",
        "corpus_human": "≈ 300,000 yrs reading",
        "corpus_note": "nonstop, 24 hours a day",
        "vo1": (
            "A language model only knows what is in its training data. "
            "Before it writes a single answer, it reads almost the entire public web."
        ),
        "vo2": (
            "Web pages, Wikipedia, books, and source code all flow together — "
            "totaling around 15 trillion tokens. A human would need hundreds of thousands of years to read it."
        ),
        # Act 2
        "ch2": "02  ·  What Is Inside?",
        "mix_title": "Typical Pre-training Mix",
        "mix_sub": "Approximate share of the corpus",
        "bar_web": "Web Crawl (CommonCrawl)",
        "bar_code": "Code & Technical",
        "bar_books": "Books & Papers",
        "bar_wiki": "Wikipedia & Refs",
        "snap_title": "Raw Web Snapshot",
        "snap_sub": "Unplanned & wildly mixed",
        "tag_howto": "How-tos",
        "tag_ads": "Ads",
        "tag_paper": "Papers",
        "tag_chat": "Small talk",
        "weight_title": "Deliberate Weighting",
        "weight_books": "Books",
        "weight_code": "Source Code",
        "vo3": (
            "By far the largest slice comes from a raw crawl of the open web — "
            "nearly eighty percent. Wikipedia, books, and code make up only a small fraction."
        ),
        "vo4": (
            "Nobody plans this topic mix: how-to guides sit right next to ads and research papers. "
            "That is why research teams deliberately upweight stronger sources like books and code."
        ),
        # Act 3
        "ch3": "03  ·  The Great Filter",
        "raw_label": "Raw Web",
        "raw_pct": "100%",
        "gate_title": "AI Filter",
        "gate_sub": "FineWeb-Edu",
        "gate_rule": "Score ≥ 3 / 5",
        "gate_s1": "Deduplicate",
        "gate_s2": "Drop spam",
        "gate_s3": "Edu score",
        "frag_good1": "Photosynthesis",
        "frag_good2": "Python Guide",
        "frag_good3": "Climate Physics",
        "frag_bad1": "FREE CLICK!!",
        "frag_bad2": "Cookie Notice",
        "frag_bad3": "Duplicate × 48",
        "keep_title": "Clean Corpus",
        "keep_pct": "6–10%",
        "drop_title": "Discarded",
        "drop_pct": "> 90%",
        "vo5": (
            "Unplanned does not mean unfiltered. Over ninety percent of the raw web "
            "gets thrown away — duplicates, ads, cookie banners, and language junk."
        ),
        "vo6": (
            "Even an AI classifier helps out: it rates the educational value of every page. "
            "Only texts clearing the bar survive — meaning today's AI systems curate the data for the next ones."
        ),
        # Act 4
        "ch4": "04  ·  Knowledge Cutoff & Worldview",
        "tl_known": "Inside the Corpus",
        "tl_cutoff": "Knowledge Cutoff",
        "tl_unknown": "After: unknown",
        "tl_today": "Today",
        "tl_query": "What happened yesterday?",
        "take1_t": "Frozen in Time",
        "take1_d": "No knowledge of events\nafter training ends",
        "take2_t": "Mirror of Its Data",
        "take2_d": "Inherits the web's languages,\ntopics & blind spots",
        "vo7": (
            "And because the model only learns from this corpus, it hits a sharp knowledge cutoff. "
            "Anything after the training date simply does not exist to the model."
        ),
        "vo8": (
            "At the same time, it inherits the worldview of its sources: which languages dominate, "
            "which topics are missing, and which biases live online."
        ),
        # Act 5
        "ch5": "05  ·  Data Shapes Capability",
        "lev_title": "Data Levers",
        "lev_sub": "Steering quality & mix",
        "lev1": "More Source Code",
        "lev2": "More Books & Science",
        "lev3": "Stricter AI Filter",
        "cap_title": "Model Capabilities",
        "cap_sub": "Direct effect inside the model",
        "cap1": "Logic & Coding",
        "cap2": "Facts & Depth",
        "cap3": "Reliability",
        "lever_note": "Quantity isn't everything — quality and curation are the lever.",
        "vo9": (
            "That is why data selection is one of the biggest levers in building AI. "
            "Sheer volume isn't enough — quality, diversity, and deliberate composition make the difference."
        ),
        "cta_title": "Explore real web samples right above",
        "cta_sub": "Click any dot, judge it yourself — and compare with the real AI filter.",
        "vo10": (
            "Explore real web samples right above: "
            "decide for yourself what deserves to stay — and compare your judgment with the real AI filter."
        ),
    },
}


class DataExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /data (~1:25–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_scale()
        self._act2_composition_mix()
        self._act3_quality_filter()
        self._act4_knowledge_cutoff()
        self._act5_capability_and_outro()

    # ------------------------------------------------------------------
    # ACT 1: Title + Scale of Training Data (converging corpus streams)
    # ------------------------------------------------------------------
    def _act1_title_and_scale(self) -> None:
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

        # Left column: 4 source nodes
        sources_spec = [
            (self.t("src_web"), THEME.chart_1, 1.72),
            (self.t("src_wiki"), THEME.chart_2, 0.56),
            (self.t("src_books"), THEME.chart_3, -0.60),
            (self.t("src_code"), THEME.chart_4, -1.76),
        ]
        # Dynamic uniform width so both DE and EN labels fit with generous padding
        sample_labels = [heading(lbl, font_size=21, weight="SEMIBOLD") for lbl, _, _ in sources_spec]
        src_w = max(m.width for m in sample_labels) + 1.05
        src_h = 0.78

        source_cards = VGroup()
        source_colors: list[str] = []
        for (lbl_str, col, y_pos), lbl_mob in zip(sources_spec, sample_labels):
            card = ui_card(width=src_w, height=src_h, corner_radius=0.18, stroke_color=col, stroke_width=1.8)
            card.move_to(np.array([-4.35, y_pos, 0.0]))
            dot = Dot(radius=0.085, color=col)
            dot.next_to(card.get_left(), RIGHT, buff=0.26)
            lbl_mob.set_color(THEME.fg)
            lbl_mob.next_to(dot, RIGHT, buff=0.18)
            source_cards.add(VGroup(card, dot, lbl_mob))
            source_colors.append(col)

        # Right side: Massive Corpus Counter Card
        corpus_card = ui_card(width=4.65, height=4.45, corner_radius=0.24, stroke_color=THEME.primary, stroke_width=1.9)
        corpus_card.move_to(np.array([3.65, -0.02, 0.0]))

        c_title = heading(self.t("corpus_title"), font_size=24, color=THEME.fg)
        c_title.next_to(corpus_card.get_top(), DOWN, buff=0.34).align_to(corpus_card.get_left(), LEFT).shift(RIGHT * 0.36)
        c_sub = body(self.t("corpus_sub"), font_size=16, color=THEME.muted_fg)
        c_sub.next_to(c_title, DOWN, buff=0.08, aligned_edge=LEFT)

        c_div1 = Line(
            corpus_card.get_left() + RIGHT * 0.36,
            corpus_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div1.set_y(c_sub.get_bottom()[1] - 0.22)
        c_div1.set_x(corpus_card.get_x())

        # Animated counter using ValueTracker + always_redraw(mono) — zero LaTeX!
        token_tracker = ValueTracker(0.0)
        counter_anchor = np.array([corpus_card.get_x(), c_div1.get_y() - 0.72, 0.0])

        def _render_counter() -> VGroup:
            val = token_tracker.get_value()
            num_str = f"{val:04.1f}" if val < 10.0 else f"{val:04.1f}"
            if abs(val - 15.0) < 0.05:
                num_str = "15.0"
            num_mob = mono(num_str, font_size=54, color=THEME.primary, weight="BOLD")
            num_mob.move_to(counter_anchor)
            return num_mob

        counter_mob = always_redraw(_render_counter)

        unit_lbl = heading(self.t("corpus_unit"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        unit_lbl.move_to(np.array([corpus_card.get_x(), counter_anchor[1] - 0.62, 0.0]))

        words_lbl = mono(self.t("corpus_words"), font_size=16, color=THEME.muted_fg)
        words_lbl.next_to(unit_lbl, DOWN, buff=0.14)

        c_div2 = Line(
            corpus_card.get_left() + RIGHT * 0.36,
            corpus_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        c_div2.set_y(words_lbl.get_bottom()[1] - 0.28)
        c_div2.set_x(corpus_card.get_x())

        human_lbl = heading(self.t("corpus_human"), font_size=20, color=THEME.chart_3, weight="SEMIBOLD")
        human_lbl.move_to(np.array([corpus_card.get_x(), c_div2.get_y() - 0.38, 0.0]))
        human_note = body(self.t("corpus_note"), font_size=15, color=THEME.muted_fg)
        human_note.next_to(human_lbl, DOWN, buff=0.08)

        # Central intake hub + smooth CubicBezier streams from sources to corpus
        hub_pt = np.array([corpus_card.get_left()[0], -0.02, 0.0])
        hub_ring = Circle(
            radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=2.4,
            fill_color=THEME.primary,
            fill_opacity=0.22,
        ).move_to(hub_pt)
        hub_dot = Dot(hub_pt, radius=0.075, color=THEME.primary)

        streams = VGroup()
        stream_glows = VGroup()
        for scard, col in zip(source_cards, source_colors):
            p0 = scard[0].get_right() + RIGHT * 0.04
            p3 = hub_pt + LEFT * 0.14
            dx = p3[0] - p0[0]
            p1 = p0 + np.array([dx * 0.52, 0.0, 0.0])
            p2 = p3 + np.array([-dx * 0.45, 0.0, 0.0])
            glow = CubicBezier(p0, p1, p2, p3, color=col, stroke_width=8.0, stroke_opacity=0.16)
            curve = CubicBezier(p0, p1, p2, p3, color=col, stroke_width=2.6, stroke_opacity=0.88)
            stream_glows.add(glow)
            streams.add(curve)

        with self.speak(self.t("vo1"), pad_after=0.3):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(*[FadeIn(sc, shift=RIGHT * 0.25) for sc in source_cards], lag_ratio=0.18),
                run_time=1.35,
            )
            self.play(
                FadeIn(corpus_card, c_title, c_sub, c_div1, counter_mob, unit_lbl, shift=LEFT * 0.2),
                FadeIn(hub_ring, hub_dot),
                run_time=1.1,
            )

        # Create glowing particle pulses that travel along the 4 bezier streams
        pulses_wave1 = VGroup()
        pulses_wave2 = VGroup()
        for curve, col in zip(streams, source_colors):
            for wave_grp in (pulses_wave1, pulses_wave2):
                p_glow = Circle(radius=0.14, fill_color=col, fill_opacity=0.32, stroke_width=0)
                p_core = Dot(radius=0.065, color=col)
                particle = VGroup(p_glow, p_core).move_to(curve.get_start())
                wave_grp.add(particle)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                LaggedStart(*[Create(g) for g in stream_glows], lag_ratio=0.1),
                LaggedStart(*[Create(s) for s in streams], lag_ratio=0.1),
                run_time=1.2,
            )
            self.play(
                token_tracker.animate.set_value(8.5),
                LaggedStart(
                    *[
                        MoveAlongPath(p, s, rate_func=linear)
                        for p, s in zip(pulses_wave1, streams)
                    ],
                    lag_ratio=0.12,
                ),
                run_time=1.7,
            )
            self.play(
                FadeOut(pulses_wave1, run_time=0.25),
                token_tracker.animate.set_value(15.0),
                LaggedStart(
                    *[
                        MoveAlongPath(p, s, rate_func=linear)
                        for p, s in zip(pulses_wave2, streams)
                    ],
                    lag_ratio=0.12,
                ),
                FadeIn(words_lbl, c_div2, shift=UP * 0.1),
                run_time=1.7,
            )
            self.play(
                FadeOut(pulses_wave2, run_time=0.25),
                FadeIn(human_lbl, human_note, shift=UP * 0.15),
                Indicate(hub_ring, color=THEME.primary, scale_factor=1.3),
                run_time=0.95,
            )

        # Freeze final static counter so always_redraw stops updating during FadeOut
        final_counter = mono("15.0", font_size=54, color=THEME.primary, weight="BOLD").move_to(counter_anchor)
        self.remove(counter_mob)
        self.add(final_counter)

        self._act1_objects = VGroup(
            source_cards,
            stream_glows,
            streams,
            hub_ring,
            hub_dot,
            corpus_card,
            c_title,
            c_sub,
            c_div1,
            final_counter,
            unit_lbl,
            words_lbl,
            c_div2,
            human_lbl,
            human_note,
        )

    # ------------------------------------------------------------------
    # ACT 2: Composition Bar Chart (Web Crawl vs. Curated Sources)
    # ------------------------------------------------------------------
    def _act2_composition_mix(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Left panel: Composition bar chart card
        chart_card = ui_card(width=7.45, height=4.95, corner_radius=0.24)
        chart_card.move_to(np.array([-2.22, -0.1, 0.0]))

        ch_title = heading(self.t("mix_title"), font_size=24, color=THEME.fg)
        ch_title.next_to(chart_card.get_top(), DOWN, buff=0.34).align_to(chart_card.get_left(), LEFT).shift(RIGHT * 0.4)
        ch_sub = body(self.t("mix_sub"), font_size=16, color=THEME.muted_fg)
        ch_sub.next_to(ch_title, DOWN, buff=0.08, aligned_edge=LEFT)

        ch_div = Line(
            chart_card.get_left() + RIGHT * 0.4,
            chart_card.get_right() + LEFT * 0.4,
            color=THEME.border,
            stroke_width=1.2,
        )
        ch_div.set_y(ch_sub.get_bottom()[1] - 0.22)
        ch_div.set_x(chart_card.get_x())

        bars_spec = [
            (self.t("bar_web"), 0.78, "78 %", THEME.chart_1),
            (self.t("bar_code"), 0.11, "11 %", THEME.chart_4),
            (self.t("bar_books"), 0.07, "7 %", THEME.chart_3),
            (self.t("bar_wiki"), 0.04, "4 %", THEME.chart_2),
        ]

        track_w = 5.65
        bar_h = 0.34
        bar_rows = VGroup()
        bar_fills = VGroup()
        bar_pcts = VGroup()

        start_y = ch_div.get_y() - 0.56
        row_step = 0.88
        left_x = chart_card.get_left()[0] + 0.4

        for idx, (lbl_str, ratio, pct_str, col) in enumerate(bars_spec):
            y_row = start_y - idx * row_step
            lbl = heading(lbl_str, font_size=19, color=THEME.fg, weight="SEMIBOLD")
            lbl.move_to(np.array([left_x + lbl.width / 2, y_row + 0.24, 0.0]))

            track = RoundedRectangle(
                width=track_w,
                height=bar_h,
                corner_radius=0.12,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            track.move_to(np.array([left_x + track_w / 2, y_row - 0.14, 0.0]))

            fill_w = max(0.32, track_w * ratio)
            fill = RoundedRectangle(
                width=fill_w,
                height=bar_h,
                corner_radius=0.12,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            )
            fill.align_to(track, LEFT).set_y(track.get_y())

            pct = mono(pct_str, font_size=19, color=col, weight="BOLD")
            pct.next_to(track, RIGHT, buff=0.22)

            bar_rows.add(VGroup(lbl, track))
            bar_fills.add(fill)
            bar_pcts.add(pct)

        # Right panel: Raw web jumble + deliberate weighting
        right_card = ui_card(width=4.35, height=4.95, corner_radius=0.24)
        right_card.move_to(np.array([3.92, -0.1, 0.0]))

        r_title = heading(self.t("snap_title"), font_size=21, color=THEME.fg)
        r_title.next_to(right_card.get_top(), DOWN, buff=0.34).align_to(right_card.get_left(), LEFT).shift(RIGHT * 0.34)
        r_sub = body(self.t("snap_sub"), font_size=15, color=THEME.muted_fg)
        r_sub.next_to(r_title, DOWN, buff=0.07, aligned_edge=LEFT)

        tag1 = word_pill(self.t("tag_howto"), accent=THEME.chart_2, font_size=16, pad_x=0.22, pad_y=0.11)
        tag2 = word_pill(self.t("tag_ads"), accent=THEME.chart_8, font_size=16, pad_x=0.22, pad_y=0.11)
        tag3 = word_pill(self.t("tag_paper"), accent=THEME.chart_1, font_size=16, pad_x=0.22, pad_y=0.11)
        tag4 = word_pill(self.t("tag_chat"), accent=THEME.chart_5, font_size=16, pad_x=0.22, pad_y=0.11)

        row_t1 = VGroup(tag1, tag2).arrange(RIGHT, buff=0.22)
        row_t2 = VGroup(tag3, tag4).arrange(RIGHT, buff=0.22)
        tags_grid = VGroup(row_t1, row_t2).arrange(DOWN, buff=0.2)
        tags_grid.next_to(r_sub, DOWN, buff=0.34)
        tags_grid.set_x(right_card.get_x())

        r_div = Line(
            right_card.get_left() + RIGHT * 0.34,
            right_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(tags_grid.get_bottom()[1] - 0.38)
        r_div.set_x(right_card.get_x())

        w_title = heading(self.t("weight_title"), font_size=20, color=THEME.primary, weight="SEMIBOLD")
        w_title.next_to(r_div, DOWN, buff=0.3).align_to(r_title, LEFT)

        def make_boost_row(label: str, mult: str, col: str) -> VGroup:
            dot = Dot(radius=0.07, color=col)
            txt = heading(label, font_size=18, color=THEME.fg, weight="MEDIUM")
            txt.next_to(dot, RIGHT, buff=0.14)
            badge = word_pill(f"↑ {mult}", accent=col, font_size=15, pad_x=0.18, pad_y=0.08, filled=False)
            badge.next_to(txt, RIGHT, buff=0.2)
            return VGroup(dot, txt, badge)

        b_books = make_boost_row(self.t("weight_books"), "2×", THEME.chart_3)
        b_code = make_boost_row(self.t("weight_code"), "3×", THEME.chart_4)
        boosts = VGroup(b_books, b_code).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        boosts.next_to(w_title, DOWN, buff=0.3).align_to(r_title, LEFT)
        for b_row in (b_books, b_code):
            b_row[2].align_to(right_card.get_right() + LEFT * 0.32, RIGHT)

        with self.speak(self.t("vo3"), pad_after=0.35):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.2),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(chart_card, ch_title, ch_sub, ch_div, shift=RIGHT * 0.2),
                FadeIn(bar_rows),
                run_time=0.95,
            )
            self.play(
                LaggedStart(
                    *[GrowFromEdge(f, LEFT) for f in bar_fills],
                    lag_ratio=0.22,
                ),
                LaggedStart(
                    *[FadeIn(p, shift=RIGHT * 0.12) for p in bar_pcts],
                    lag_ratio=0.22,
                ),
                run_time=1.8,
            )

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(
                FadeIn(right_card, r_title, r_sub, shift=LEFT * 0.2),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(tag1, scale=0.88),
                    FadeIn(tag2, scale=0.88),
                    FadeIn(tag3, scale=0.88),
                    FadeIn(tag4, scale=0.88),
                    lag_ratio=0.18,
                ),
                run_time=1.25,
            )
            self.wait(0.45)
            self.play(
                FadeIn(r_div, w_title, shift=UP * 0.12),
                run_time=0.65,
            )
            self.play(
                LaggedStart(
                    FadeIn(b_books, shift=UP * 0.15),
                    FadeIn(b_code, shift=UP * 0.15),
                    lag_ratio=0.28,
                ),
                run_time=1.05,
            )
            self.play(
                Indicate(bar_fills[1], color=THEME.chart_4, scale_factor=1.06),
                Indicate(bar_fills[2], color=THEME.chart_3, scale_factor=1.06),
                run_time=0.85,
            )

        self._act2_objects = VGroup(
            chart_card,
            ch_title,
            ch_sub,
            ch_div,
            bar_rows,
            bar_fills,
            bar_pcts,
            right_card,
            r_title,
            r_sub,
            tags_grid,
            r_div,
            w_title,
            boosts,
        )

    # ------------------------------------------------------------------
    # ACT 3: Animated Quality Filter Pipeline (Centerpiece / Poster Peak)
    # ------------------------------------------------------------------
    def _act3_quality_filter(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Left zone: Raw Web input card + mixed snippet stack
        raw_card = ui_card(width=3.25, height=4.75, corner_radius=0.22, stroke_color=THEME.chart_1, stroke_width=1.7)
        raw_card.move_to(np.array([-4.45, -0.08, 0.0]))

        raw_t = heading(self.t("raw_label"), font_size=21, color=THEME.fg)
        raw_t.next_to(raw_card.get_top(), DOWN, buff=0.28).align_to(raw_card.get_left(), LEFT).shift(RIGHT * 0.28)
        raw_p = mono(self.t("raw_pct"), font_size=18, color=THEME.chart_1, weight="BOLD")
        raw_p.next_to(raw_card.get_top(), DOWN, buff=0.31).align_to(raw_card.get_right(), RIGHT).shift(LEFT * 0.28)

        raw_div = Line(
            raw_card.get_left() + RIGHT * 0.28,
            raw_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.2,
        )
        raw_div.set_y(raw_t.get_bottom()[1] - 0.2)
        raw_div.set_x(raw_card.get_x())

        def make_chip(label: str, col: str, width: float = 2.65, score: str | None = None) -> VGroup:
            txt = body(label, font_size=15, color=THEME.fg, weight="MEDIUM")
            score_mob = mono(score, font_size=14, color=col, weight="BOLD") if score else None
            extra = (score_mob.width + 0.35) if score_mob else 0.0
            w = max(width, txt.width + 0.56 + extra)
            box = RoundedRectangle(
                width=w,
                height=0.46,
                corner_radius=0.12,
                fill_color=THEME.muted,
                fill_opacity=0.95,
                stroke_color=col,
                stroke_width=1.5,
            )
            dot = Dot(radius=0.055, color=col)
            dot.next_to(box.get_left(), RIGHT, buff=0.16)
            txt.next_to(dot, RIGHT, buff=0.12)
            if score_mob:
                score_mob.next_to(box.get_right(), LEFT, buff=0.16)
                return VGroup(box, dot, txt, score_mob)
            return VGroup(box, dot, txt)

        # 6 raw input snippets (interleaved good & bad)
        raw_specs = [
            (self.t("frag_bad1"), THEME.chart_8),
            (self.t("frag_good1"), THEME.chart_2),
            (self.t("frag_bad2"), THEME.chart_8),
            (self.t("frag_good2"), THEME.chart_2),
            (self.t("frag_bad3"), THEME.chart_8),
            (self.t("frag_good3"), THEME.chart_2),
        ]
        raw_chips = VGroup(*[make_chip(lbl, THEME.border, width=2.68) for lbl, _ in raw_specs])
        raw_chips.arrange(DOWN, buff=0.13)
        raw_chips.next_to(raw_div, DOWN, buff=0.26).set_x(raw_card.get_x())

        # Center: Glowing Sky Quality Filter Gate
        gate_x = -0.35
        gate_glow = RoundedRectangle(
            width=2.55,
            height=5.0,
            corner_radius=0.28,
            fill_color=THEME.primary,
            fill_opacity=0.07,
            stroke_color=THEME.primary,
            stroke_opacity=0.28,
            stroke_width=4.0,
        ).move_to(np.array([gate_x, -0.08, 0.0]))

        gate_card = ui_card(
            width=2.35,
            height=4.75,
            corner_radius=0.24,
            fill_color=THEME.card,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        ).move_to(np.array([gate_x, -0.08, 0.0]))

        g_title = heading(self.t("gate_title"), font_size=22, color=THEME.primary)
        g_title.next_to(gate_card.get_top(), DOWN, buff=0.3).set_x(gate_x)
        g_sub = mono(self.t("gate_sub"), font_size=15, color=THEME.muted_fg)
        g_sub.next_to(g_title, DOWN, buff=0.08).set_x(gate_x)

        g_div = Line(
            gate_card.get_left() + RIGHT * 0.26,
            gate_card.get_right() + LEFT * 0.26,
            color=THEME.primary,
            stroke_opacity=0.45,
            stroke_width=1.2,
        )
        g_div.set_y(g_sub.get_bottom()[1] - 0.2)
        g_div.set_x(gate_x)

        # 3 stage mini-pills inside the gate
        stages = VGroup()
        for st_key, col in [
            ("gate_s1", THEME.chart_8),
            ("gate_s2", THEME.chart_3),
            ("gate_s3", THEME.primary),
        ]:
            st_txt = body(self.t(st_key), font_size=15, color=THEME.fg, weight="MEDIUM")
            st_box = RoundedRectangle(
                width=1.92,
                height=0.48,
                corner_radius=0.12,
                fill_color=THEME.muted,
                fill_opacity=0.95,
                stroke_color=col,
                stroke_width=1.4,
            )
            st_txt.move_to(st_box.get_center())
            stages.add(VGroup(st_box, st_txt))
        stages.arrange(DOWN, buff=0.22)
        stages.next_to(g_div, DOWN, buff=0.28).set_x(gate_x)

        # Star rating threshold at bottom of gate (matching DataExplorer's 3/5 stars!)
        stars_row = VGroup(
            *[
                heading(
                    "★",
                    font_size=20,
                    color=THEME.primary if i < 3 else THEME.border,
                    weight="BOLD",
                )
                for i in range(5)
            ]
        ).arrange(RIGHT, buff=0.08)
        stars_row.next_to(stages, DOWN, buff=0.38).set_x(gate_x)

        g_rule = mono(self.t("gate_rule"), font_size=16, color=THEME.primary, weight="BOLD")
        g_rule.next_to(stars_row, DOWN, buff=0.14).set_x(gate_x)

        # Top-Right: Clean Emerald Output Card (6-10%)
        keep_card = ui_card(width=4.05, height=2.22, corner_radius=0.22, stroke_color=THEME.chart_2, stroke_width=2.0)
        keep_card.move_to(np.array([4.12, 1.19, 0.0]))

        k_title = heading(self.t("keep_title"), font_size=19, color=THEME.fg)
        k_title.next_to(keep_card.get_top(), DOWN, buff=0.22).align_to(keep_card.get_left(), LEFT).shift(RIGHT * 0.26)
        k_pct = mono(self.t("keep_pct"), font_size=18, color=THEME.chart_2, weight="BOLD")
        k_pct.next_to(keep_card.get_top(), DOWN, buff=0.23).align_to(keep_card.get_right(), RIGHT).shift(LEFT * 0.26)

        k_div = Line(
            keep_card.get_left() + RIGHT * 0.26,
            keep_card.get_right() + LEFT * 0.26,
            color=THEME.border,
            stroke_width=1.1,
        )
        k_div.set_y(k_title.get_bottom()[1] - 0.16)
        k_div.set_x(keep_card.get_x())

        keep_chips = VGroup(
            make_chip(self.t("frag_good1"), THEME.chart_2, width=3.52, score="4/5"),
            make_chip(self.t("frag_good2"), THEME.chart_2, width=3.52, score="4/5"),
            make_chip(self.t("frag_good3"), THEME.chart_2, width=3.52, score="5/5"),
        )
        keep_chips.arrange(DOWN, buff=0.1)
        keep_chips.scale(0.88).move_to(np.array([keep_card.get_x(), (k_div.get_y() + keep_card.get_bottom()[1]) / 2, 0.0]))

        # Bottom-Right: Discarded Red Card (>90%)
        drop_card = ui_card(width=4.05, height=2.22, corner_radius=0.22, stroke_color=THEME.chart_8, stroke_width=2.0)
        drop_card.move_to(np.array([4.12, -1.36, 0.0]))

        d_title = heading(self.t("drop_title"), font_size=19, color=THEME.fg)
        d_title.next_to(drop_card.get_top(), DOWN, buff=0.22).align_to(drop_card.get_left(), LEFT).shift(RIGHT * 0.26)
        d_pct = mono(self.t("drop_pct"), font_size=18, color=THEME.chart_8, weight="BOLD")
        d_pct.next_to(drop_card.get_top(), DOWN, buff=0.23).align_to(drop_card.get_right(), RIGHT).shift(LEFT * 0.26)

        d_div = Line(
            drop_card.get_left() + RIGHT * 0.26,
            drop_card.get_right() + LEFT * 0.26,
            color=THEME.border,
            stroke_width=1.1,
        )
        d_div.set_y(d_title.get_bottom()[1] - 0.16)
        d_div.set_x(drop_card.get_x())

        drop_chips = VGroup(
            make_chip(self.t("frag_bad1"), THEME.chart_8, width=3.52, score="0/5"),
            make_chip(self.t("frag_bad2"), THEME.chart_8, width=3.52, score="1/5"),
            make_chip(self.t("frag_bad3"), THEME.chart_8, width=3.52, score="0/5"),
        )
        drop_chips.arrange(DOWN, buff=0.1)
        drop_chips.scale(0.88).move_to(np.array([drop_card.get_x(), (d_div.get_y() + drop_card.get_bottom()[1]) / 2, 0.0]))
        drop_chips.set_opacity(0.78)

        # Flow paths connecting Raw -> Gate -> Keep (emerald) & Drop (red)
        in_arrow = Arrow(
            raw_card.get_right() + RIGHT * 0.06,
            gate_card.get_left() + LEFT * 0.06,
            buff=0.04,
            color=THEME.chart_1,
            stroke_width=3.6,
            tip_length=0.2,
        )

        # Curved green path from gate top-right to keep_card left
        p_g_start = np.array([gate_card.get_right()[0] + 0.05, 0.45, 0.0])
        p_g_end = np.array([keep_card.get_left()[0] - 0.2, 1.19, 0.0])
        dx_out = p_g_end[0] - p_g_start[0]
        keep_path = CubicBezier(
            p_g_start,
            p_g_start + np.array([dx_out * 0.55, 0.0, 0.0]),
            p_g_end + np.array([-dx_out * 0.45, 0.0, 0.0]),
            p_g_end,
            color=THEME.chart_2,
            stroke_width=3.4,
        )
        keep_tip = Arrow(
            p_g_end + LEFT * 0.02,
            np.array([keep_card.get_left()[0] - 0.03, 1.19, 0.0]),
            buff=0,
            color=THEME.chart_2,
            stroke_width=3.4,
            tip_length=0.19,
        )

        # Curved red reject chute from gate bottom-right to drop_card left
        p_r_start = np.array([gate_card.get_right()[0] + 0.05, -0.52, 0.0])
        p_r_end = np.array([drop_card.get_left()[0] - 0.2, -1.36, 0.0])
        drop_path = CubicBezier(
            p_r_start,
            p_r_start + np.array([dx_out * 0.55, 0.0, 0.0]),
            p_r_end + np.array([-dx_out * 0.45, 0.0, 0.0]),
            p_r_end,
            color=THEME.chart_8,
            stroke_width=4.2,
        )
        drop_tip = Arrow(
            p_r_end + LEFT * 0.02,
            np.array([drop_card.get_left()[0] - 0.03, -1.36, 0.0]),
            buff=0,
            color=THEME.chart_8,
            stroke_width=4.2,
            tip_length=0.2,
        )

        # Animated particles along the discard chute & clean path
        red_dots = VGroup(*[Dot(radius=0.075, color=THEME.chart_8).move_to(p_r_start) for _ in range(5)])
        green_dots = VGroup(*[Dot(radius=0.075, color=THEME.chart_2).move_to(p_g_start) for _ in range(3)])

        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.18),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(raw_card, raw_t, raw_p, raw_div, shift=RIGHT * 0.2),
                LaggedStart(*[FadeIn(c, shift=RIGHT * 0.12) for c in raw_chips], lag_ratio=0.08),
                run_time=1.15,
            )
            self.play(
                GrowArrow(in_arrow),
                FadeIn(gate_glow, gate_card, g_title, g_sub, g_div, stages, scale=0.95),
                run_time=1.0,
            )
            # Color-code raw chips (red for spam/dups, emerald for clean signal) and peel off >90% red!
            self.play(
                *[
                    chip[0].animate.set_stroke(col, width=1.8)
                    for chip, (_, col) in zip(raw_chips, raw_specs)
                ],
                *[
                    chip[1].animate.set_color(col)
                    for chip, (_, col) in zip(raw_chips, raw_specs)
                ],
                Create(drop_path),
                FadeIn(drop_tip, drop_card, d_title, d_pct, d_div),
                run_time=1.0,
            )
            self.play(
                LaggedStart(
                    *[MoveAlongPath(dot, drop_path, rate_func=linear) for dot in red_dots],
                    lag_ratio=0.16,
                ),
                LaggedStart(*[FadeIn(dc, shift=DOWN * 0.15) for dc in drop_chips], lag_ratio=0.2),
                run_time=1.45,
            )
            self.play(FadeOut(red_dots), run_time=0.25)

        with self.speak(self.t("vo6"), pad_after=0.5):
            self.play(
                FadeIn(stars_row, g_rule, shift=UP * 0.15),
                Indicate(stages[2], color=THEME.primary, scale_factor=1.08),
                run_time=1.0,
            )
            self.play(
                Create(keep_path),
                FadeIn(keep_tip, keep_card, k_title, k_pct, k_div),
                run_time=0.9,
            )
            self.play(
                LaggedStart(
                    *[MoveAlongPath(dot, keep_path, rate_func=linear) for dot in green_dots],
                    lag_ratio=0.22,
                ),
                LaggedStart(*[FadeIn(kc, shift=RIGHT * 0.15) for kc in keep_chips], lag_ratio=0.22),
                run_time=1.45,
            )
            self.play(
                FadeOut(green_dots),
                Indicate(k_pct, color=THEME.chart_2, scale_factor=1.16),
                Indicate(d_pct, color=THEME.chart_8, scale_factor=1.12),
                run_time=0.95,
            )

        self._act3_objects = VGroup(
            raw_card,
            raw_t,
            raw_p,
            raw_div,
            raw_chips,
            in_arrow,
            gate_glow,
            gate_card,
            g_title,
            g_sub,
            g_div,
            stages,
            stars_row,
            g_rule,
            keep_path,
            keep_tip,
            keep_card,
            k_title,
            k_pct,
            k_div,
            keep_chips,
            drop_path,
            drop_tip,
            drop_card,
            d_title,
            d_pct,
            d_div,
            drop_chips,
        )

    # ------------------------------------------------------------------
    # ACT 4: Worldview & Knowledge Cutoff (Timeline hitting cutoff wall)
    # ------------------------------------------------------------------
    def _act4_knowledge_cutoff(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        tl_y = 0.25
        x_start = -5.65
        x_wall = 1.45
        x_end = 5.65

        # Shaded corpus zone left of cutoff
        known_zone = RoundedRectangle(
            width=x_wall - x_start,
            height=2.25,
            corner_radius=0.16,
            fill_color=THEME.primary,
            fill_opacity=0.08,
            stroke_color=THEME.primary,
            stroke_opacity=0.25,
            stroke_width=1.2,
        )
        known_zone.move_to(np.array([(x_start + x_wall) / 2, tl_y + 0.3, 0.0]))

        # Unknown zone right of cutoff
        unknown_zone = RoundedRectangle(
            width=x_end - x_wall - 0.18,
            height=2.25,
            corner_radius=0.16,
            fill_color=THEME.muted,
            fill_opacity=0.35,
            stroke_color=THEME.border,
            stroke_opacity=0.55,
            stroke_width=1.2,
        )
        unknown_zone.move_to(np.array([(x_wall + 0.18 + x_end) / 2, tl_y + 0.3, 0.0]))

        known_lbl = heading(self.t("tl_known"), font_size=20, color=THEME.primary, weight="SEMIBOLD")
        known_lbl.next_to(known_zone.get_top(), DOWN, buff=0.22).align_to(known_zone.get_left(), LEFT).shift(RIGHT * 0.28)

        unknown_lbl = heading(self.t("tl_unknown"), font_size=19, color=THEME.muted_fg, weight="SEMIBOLD")
        unknown_lbl.next_to(unknown_zone.get_top(), DOWN, buff=0.22).set_x(unknown_zone.get_x())

        # Timeline base axis (solid up to wall, dashed after wall)
        known_line = Line(
            np.array([x_start + 0.15, tl_y, 0.0]),
            np.array([x_wall - 0.08, tl_y, 0.0]),
            color=THEME.primary,
            stroke_width=4.0,
        )
        unknown_line = DashedLine(
            np.array([x_wall + 0.14, tl_y, 0.0]),
            np.array([x_end - 0.15, tl_y, 0.0]),
            color=THEME.muted_fg,
            stroke_width=2.6,
            dash_length=0.16,
        )

        # Year markers along timeline
        years_spec = [
            (-5.0, "2010", THEME.chart_1),
            (-3.2, "2016", THEME.chart_2),
            (-1.4, "2020", THEME.chart_4),
            (0.45, "2024", THEME.primary),
        ]
        year_nodes = VGroup()
        for x_yr, yr_str, col in years_spec:
            d = Dot(np.array([x_yr, tl_y, 0.0]), radius=0.095, color=col)
            ring = Circle(radius=0.17, stroke_color=col, stroke_width=1.6, stroke_opacity=0.55).move_to(d)
            yr_lbl = mono(yr_str, font_size=16, color=THEME.muted_fg).next_to(ring, DOWN, buff=0.16)
            year_nodes.add(VGroup(ring, d, yr_lbl))

        today_dot = Dot(np.array([x_end - 0.45, tl_y, 0.0]), radius=0.085, color=THEME.chart_8)
        today_lbl = body(self.t("tl_today"), font_size=16, color=THEME.chart_8, weight="MEDIUM").next_to(today_dot, DOWN, buff=0.2)
        today_grp = VGroup(today_dot, today_lbl)

        # Crisp Cutoff Wall
        wall_glow = RoundedRectangle(
            width=0.22,
            height=3.1,
            corner_radius=0.08,
            fill_color=THEME.chart_8,
            fill_opacity=0.2,
            stroke_width=0,
        ).move_to(np.array([x_wall, tl_y + 0.22, 0.0]))
        wall_line = Line(
            np.array([x_wall, tl_y - 1.32, 0.0]),
            np.array([x_wall, tl_y + 1.75, 0.0]),
            color=THEME.chart_8,
            stroke_width=4.6,
        )
        cutoff_pill = word_pill(self.t("tl_cutoff"), accent=THEME.chart_8, font_size=18, pad_x=0.24, pad_y=0.11, filled=True)
        cutoff_pill.next_to(wall_line.get_top(), UP, buff=0.16)
        cutoff_wall = VGroup(wall_glow, wall_line, cutoff_pill)

        # Animated timeline arrow traveling right until it hits the wall
        travel_arrow = Arrow(
            np.array([x_start + 0.15, tl_y, 0.0]),
            np.array([x_wall - 0.12, tl_y, 0.0]),
            buff=0,
            color=THEME.primary,
            stroke_width=4.8,
            tip_length=0.24,
        )

        # Query pill + clean circular '?' badge sitting on the dashed timeline
        query_pill = word_pill(self.t("tl_query"), accent=THEME.chart_8, font_size=16, pad_x=0.22, pad_y=0.1)
        query_pill.move_to(np.array([unknown_zone.get_x(), tl_y + 0.62, 0.0]))
        q_bg = Circle(
            radius=0.25,
            fill_color=THEME.card,
            fill_opacity=1.0,
            stroke_color=THEME.chart_8,
            stroke_width=2.0,
        ).move_to(np.array([unknown_zone.get_x() - 0.45, tl_y, 0.0]))
        q_txt = heading("?", font_size=24, color=THEME.chart_8, weight="BOLD").move_to(q_bg.get_center())
        q_mark = VGroup(q_bg, q_txt)

        # Bottom two takeaway cards (guaranteed symmetric & zero overlap)
        def takeaway_card(title_str: str, desc_str: str, col: str) -> VGroup:
            t_mob = heading(title_str, font_size=20, color=THEME.fg, weight="SEMIBOLD")
            d_mob = body(desc_str, font_size=15, color=THEME.muted_fg, line_spacing=1.18)
            txt_grp = VGroup(t_mob, d_mob).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            card = ui_card(width=5.55, height=1.38, corner_radius=0.18, stroke_color=THEME.border)
            bar = RoundedRectangle(
                width=0.08,
                height=0.86,
                corner_radius=0.04,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(card.get_left(), RIGHT, buff=0.26)
            txt_grp.next_to(bar, RIGHT, buff=0.24)
            return VGroup(card, bar, txt_grp)

        take1 = takeaway_card(self.t("take1_t"), self.t("take1_d"), THEME.chart_8)
        take2 = takeaway_card(self.t("take2_t"), self.t("take2_d"), THEME.chart_4)
        VGroup(take1, take2).arrange(RIGHT, buff=0.4).move_to(np.array([0.0, -2.28, 0.0]))

        with self.speak(self.t("vo7"), pad_after=0.35):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(known_zone, known_lbl, unknown_zone, unknown_lbl),
                Create(unknown_line),
                FadeIn(today_grp),
                run_time=0.9,
            )
            self.play(
                FadeIn(cutoff_wall, shift=DOWN * 0.25),
                run_time=0.8,
            )
            self.play(
                GrowArrow(travel_arrow),
                LaggedStart(*[FadeIn(yn, scale=0.85) for yn in year_nodes], lag_ratio=0.18),
                run_time=1.6,
            )
            self.play(
                Indicate(wall_line, color=THEME.chart_8, scale_factor=1.05),
                FadeIn(query_pill, q_mark, shift=UP * 0.15),
                run_time=0.95,
            )

        with self.speak(self.t("vo8"), pad_after=0.45):
            self.play(FadeIn(take1, shift=UP * 0.2), run_time=0.85)
            self.wait(0.55)
            self.play(FadeIn(take2, shift=UP * 0.2), run_time=0.85)
            self.play(
                Indicate(take2[1], color=THEME.chart_4, scale_factor=1.12),
                run_time=0.8,
            )

        self._act4_objects = VGroup(
            known_zone,
            known_lbl,
            unknown_zone,
            unknown_lbl,
            unknown_line,
            travel_arrow,
            year_nodes,
            today_grp,
            cutoff_wall,
            query_pill,
            q_mark,
            take1,
            take2,
        )

    # ------------------------------------------------------------------
    # ACT 5: Data Shapes Capability & Limits + CTA to DataExplorer above
    # ------------------------------------------------------------------
    def _act5_capability_and_outro(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Left Card: Data Levers (3 animated sliders)
        lev_card = ui_card(width=5.35, height=4.15, corner_radius=0.22)
        lev_card.move_to(np.array([-3.25, 0.22, 0.0]))

        l_title = heading(self.t("lev_title"), font_size=23, color=THEME.fg)
        l_title.next_to(lev_card.get_top(), DOWN, buff=0.3).align_to(lev_card.get_left(), LEFT).shift(RIGHT * 0.36)
        l_sub = body(self.t("lev_sub"), font_size=16, color=THEME.muted_fg)
        l_sub.next_to(l_title, DOWN, buff=0.07, aligned_edge=LEFT)
        l_div = Line(
            lev_card.get_left() + RIGHT * 0.36,
            lev_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_sub.get_bottom()[1] - 0.2)
        l_div.set_x(lev_card.get_x())

        lev_specs = [
            (self.t("lev1"), THEME.chart_4, 0.30, 0.84),
            (self.t("lev2"), THEME.chart_3, 0.35, 0.80),
            (self.t("lev3"), THEME.chart_2, 0.28, 0.88),
        ]
        slider_w = 4.55
        lev_left_x = lev_card.get_left()[0] + 0.38
        lev_start_y = l_div.get_y() - 0.52
        lev_step = 0.92

        lev_static = VGroup()
        lev_fills_init: list[RoundedRectangle] = []
        lev_fills_final: list[RoundedRectangle] = []
        lev_knobs: list[VGroup] = []
        lev_targets_x: list[float] = []

        for idx, (lbl_str, col, r_init, r_final) in enumerate(lev_specs):
            y_r = lev_start_y - idx * lev_step
            lbl = heading(lbl_str, font_size=18, color=THEME.fg, weight="MEDIUM")
            lbl.move_to(np.array([lev_left_x + lbl.width / 2, y_r + 0.24, 0.0]))

            track = RoundedRectangle(
                width=slider_w,
                height=0.14,
                corner_radius=0.07,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            ).move_to(np.array([lev_left_x + slider_w / 2, y_r - 0.14, 0.0]))

            fill_init = RoundedRectangle(
                width=slider_w * r_init,
                height=0.14,
                corner_radius=0.07,
                fill_color=col,
                fill_opacity=0.85,
                stroke_width=0,
            ).align_to(track, LEFT).set_y(track.get_y())

            fill_final = RoundedRectangle(
                width=slider_w * r_final,
                height=0.14,
                corner_radius=0.07,
                fill_color=col,
                fill_opacity=0.95,
                stroke_width=0,
            ).align_to(track, LEFT).set_y(track.get_y())

            x_init = lev_left_x + slider_w * r_init
            x_final = lev_left_x + slider_w * r_final
            knob_ring = Circle(
                radius=0.17,
                fill_color=THEME.card,
                fill_opacity=1.0,
                stroke_color=col,
                stroke_width=3.2,
            )
            knob_dot = Dot(radius=0.065, color=col)
            knob = VGroup(knob_ring, knob_dot).move_to(np.array([x_init, track.get_y(), 0.0]))

            lev_static.add(lbl, track)
            lev_fills_init.append(fill_init)
            lev_fills_final.append(fill_final)
            lev_knobs.append(knob)
            lev_targets_x.append(x_final)

        # Center transfer arrow
        mid_arrow = Arrow(
            lev_card.get_right() + RIGHT * 0.12,
            np.array([0.58 - 0.12, 0.22, 0.0]),
            buff=0.04,
            color=THEME.primary,
            stroke_width=4.0,
            tip_length=0.22,
        )

        # Right Card: Model Capabilities (3 animated growth bars)
        cap_card = ui_card(width=5.35, height=4.15, corner_radius=0.22, stroke_color=THEME.primary, stroke_width=1.7)
        cap_card.move_to(np.array([3.25, 0.22, 0.0]))

        cap_title = heading(self.t("cap_title"), font_size=23, color=THEME.fg)
        cap_title.next_to(cap_card.get_top(), DOWN, buff=0.3).align_to(cap_card.get_left(), LEFT).shift(RIGHT * 0.36)
        cap_sub = body(self.t("cap_sub"), font_size=16, color=THEME.muted_fg)
        cap_sub.next_to(cap_title, DOWN, buff=0.07, aligned_edge=LEFT)
        cap_div = Line(
            cap_card.get_left() + RIGHT * 0.36,
            cap_card.get_right() + LEFT * 0.36,
            color=THEME.border,
            stroke_width=1.2,
        )
        cap_div.set_y(cap_sub.get_bottom()[1] - 0.2)
        cap_div.set_x(cap_card.get_x())

        cap_specs = [
            (self.t("cap1"), THEME.chart_4, 0.36, 0.88),
            (self.t("cap2"), THEME.chart_3, 0.40, 0.84),
            (self.t("cap3"), THEME.chart_2, 0.32, 0.90),
        ]
        cap_left_x = cap_card.get_left()[0] + 0.38
        cap_bar_w = 4.55

        cap_static = VGroup()
        cap_bars_init: list[RoundedRectangle] = []
        cap_bars_final: list[RoundedRectangle] = []

        for idx, (lbl_str, col, r_init, r_final) in enumerate(cap_specs):
            y_r = lev_start_y - idx * lev_step
            lbl = heading(lbl_str, font_size=18, color=THEME.fg, weight="MEDIUM")
            lbl.move_to(np.array([cap_left_x + lbl.width / 2, y_r + 0.24, 0.0]))

            track = RoundedRectangle(
                width=cap_bar_w,
                height=0.26,
                corner_radius=0.11,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            ).move_to(np.array([cap_left_x + cap_bar_w / 2, y_r - 0.14, 0.0]))

            b_init = RoundedRectangle(
                width=cap_bar_w * r_init,
                height=0.26,
                corner_radius=0.11,
                fill_color=col,
                fill_opacity=0.88,
                stroke_width=0,
            ).align_to(track, LEFT).set_y(track.get_y())

            b_final = RoundedRectangle(
                width=cap_bar_w * r_final,
                height=0.26,
                corner_radius=0.11,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).align_to(track, LEFT).set_y(track.get_y())

            cap_static.add(lbl, track)
            cap_bars_init.append(b_init)
            cap_bars_final.append(b_final)

        # Bottom summary strip
        note_txt = body(self.t("lever_note"), font_size=20, color=THEME.fg, weight="MEDIUM")
        note_box = ui_card(
            width=max(9.2, note_txt.width + 0.95),
            height=0.82,
            corner_radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=1.6,
        )
        note_box.move_to(np.array([0.0, -2.52, 0.0]))
        note_txt.move_to(note_box.get_center())
        note_strip = VGroup(note_box, note_txt)

        act5_main = VGroup(
            lev_card,
            l_title,
            l_sub,
            l_div,
            lev_static,
            *lev_fills_init,
            *lev_knobs,
            mid_arrow,
            cap_card,
            cap_title,
            cap_sub,
            cap_div,
            cap_static,
            *cap_bars_init,
            note_strip,
        )

        with self.speak(self.t("vo9"), pad_after=0.45):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(lev_card, l_title, l_sub, l_div, lev_static, *lev_fills_init, *lev_knobs, shift=RIGHT * 0.18),
                FadeIn(cap_card, cap_title, cap_sub, cap_div, cap_static, *cap_bars_init, shift=LEFT * 0.18),
                GrowArrow(mid_arrow),
                run_time=1.05,
            )
            # Slide levers right & watch model capability bars grow simultaneously!
            self.play(
                LaggedStart(
                    *[
                        Transform(lf_i, lf_f)
                        for lf_i, lf_f in zip(lev_fills_init, lev_fills_final)
                    ],
                    lag_ratio=0.22,
                ),
                LaggedStart(
                    *[
                        knob.animate.set_x(tx)
                        for knob, tx in zip(lev_knobs, lev_targets_x)
                    ],
                    lag_ratio=0.22,
                ),
                LaggedStart(
                    *[
                        Transform(b_i, b_f)
                        for b_i, b_f in zip(cap_bars_init, cap_bars_final)
                    ],
                    lag_ratio=0.22,
                ),
                run_time=1.85,
                rate_func=smooth,
            )
            self.play(FadeIn(note_strip, shift=UP * 0.18), run_time=0.8)

        # CTA banner connecting directly to DataExplorer above on behind-ai.ch/data
        cta_title = heading(self.t("cta_title"), font_size=27, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.15)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.15),
            height=1.42,
            corner_radius=0.22,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.8) as vo:
            self.play(
                FadeOut(act5_main, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )
            self.wait(max(0.4, vo.remaining - 0.2))

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
