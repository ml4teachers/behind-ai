"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/privacy.

5-act explainer matching the behind-ai design system and the interactive
MessageCheck lab above the video:
- Act 1: Title + Cloud vs. Local data flow (where does your text travel?)
- Act 2: Swiss school OSKIN 3-zone traffic light (Green / Yellow / Red)
- Act 3: Four animated Anonymization Shields transforming a real student note
- Act 4: The Combination Trap (3 harmless clues converging like spotlights)
- Act 5: Golden Rule + CTA to the interactive Privacy Check above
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
    Circle,
    Create,
    DashedLine,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    Indicate,
    LaggedStart,
    Line,
    Polygon,
    ReplacementTransform,
    RoundedRectangle,
    Transform,
    VGroup,
    VMobject,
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

SCENE_CLASS = "PrivacyExplainer"
POSTER_AT = {"de": 89.0, "en": 89.5}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "Datenschutz & KI",
        "subtitle": "Wohin wandert dein Text – und wie schützt du ihn?",
        # Act 1
        "ch1": "01  ·  Wohin geht dein Text?",
        "cloud_tag": "CLOUD-KI",
        "local_tag": "LOKALE KI",
        "your_device": "Dein Gerät",
        "internet": "Internet",
        "cloud_server": "Cloud-Anbieter",
        "cloud_note": "Fremde Server · ggf. Training",
        "packet_prompt": "Eingabe",
        "packet_copy": "Kopie beim Anbieter",
        "local_model": "Lokales Modell",
        "local_boundary": "Alles bleibt auf deinem Gerät",
        "local_status": "Privat & offline",
        "local_limit": "Aber Hardware begrenzt",
        "vo1": (
            "Wenn du bei einer KI auf Senden klickst, verlässt dein Text meistens dein Gerät. "
            "In der Cloud reist er übers Internet auf fremde Server – oft ins Ausland, "
            "bei Gratis-Diensten teils sogar ins Training."
        ),
        "vo2": (
            "Nur wenn ein Modell lokal auf deinem Gerät läuft, bleibt alles bei dir. "
            "Bei starken Cloud-Modellen zählt deshalb genau, was du hineinschreibst."
        ),
        # Act 2
        "ch2": "02  ·  Die 3-Zonen-Ampel",
        "z_red_badge": "ROT  ·  Schützenswert",
        "z_red_desc": "Namen, Noten, Gesundheit, Förderbedarf",
        "z_red_pill": "Nie in offene Cloud!",
        "z_yel_badge": "GELB  ·  Schulkontext",
        "z_yel_desc": "Unterricht & Lernstand – zuerst anonymisieren",
        "z_yel_pill": "Erst entschärfen",
        "z_grn_badge": "GRÜN  ·  Allgemein",
        "z_grn_desc": "Fachwissen & Aufgaben ohne Personenbezug",
        "z_grn_pill": "Sicher nutzbar",
        "vo3": (
            "Im Schulkontext hilft eine einfache Ampel mit drei Zonen. "
            "Grün sind allgemeine Inhalte ohne Personenbezug – etwa eine Aufgabe zum "
            "Wasserkreislauf. Die darfst du bedenkenlos nutzen."
        ),
        "vo4": (
            "Gelb ist Schulkontext, den du zuerst anonymisieren musst. "
            "Und Rot sind Namen, Noten, Gesundheit oder Förderbedarf – sie gehören niemals "
            "in eine offene Cloud-KI."
        ),
        # Act 3
        "ch3": "03  ·  Vier Schutzschilde",
        "note_label_orig": "ORIGINAL-NOTIZ",
        "note_label_safe": "ANONYMISIERT  ·  BEREIT",
        "note_pre1": "Förderplan für",
        "note_tok1_raw": "Lena Müller",
        "note_tok1_safe": "Kind A",
        "note_pre2": "aus der",
        "note_tok2_raw": "Klasse 3b",
        "note_tok2_safe": "Mittelstufe",
        "note_pre3": "wegen",
        "note_tok3_raw": "Note 2.5 & ADHS",
        "note_tok3_safe": "Konzentrationshilfe",
        "note_tok4_raw": "Echter Fall",
        "note_tok4_safe": "Übungsbeispiel",
        "s1_title": "1 · Ersetzen",
        "s1_from": "Lena Müller",
        "s1_to": "Kind A",
        "s2_title": "2 · Generalisieren",
        "s2_from": "Klasse 3b",
        "s2_to": "Mittelstufe",
        "s3_title": "3 · Abstrahieren",
        "s3_from": "Note 2.5 & ADHS",
        "s3_to": "Konzentrationshilfe",
        "s4_title": "4 · Fiktionalisieren",
        "s4_from": "Echter Fall",
        "s4_to": "Übungsbeispiel",
        "vo5": (
            "Wie entschärfst du eine echte Notiz? Mit vier Schutzschilden. "
            "Erstens, Ersetzen: Aus Lena Müller wird Kind A. "
            "Zweitens, Generalisieren: Statt Klasse 3b schreibst du Mittelstufe."
        ),
        "vo6": (
            "Drittens, Abstrahieren: Statt Diagnose und Note nennst du das Lernziel. "
            "Viertens, Fiktionalisieren: Du nutzt ein erfundenes Übungsbeispiel. "
            "Die Hilfe bleibt stark, aber niemand ist erkennbar."
        ),
        # Act 4
        "ch4": "04  ·  Die Kombinationsfalle",
        "clues_head": "OHNE NAMEN – ABER:",
        "clue1": "Kleines Dorf",
        "clue2": "Klasse 5b",
        "clue3": "Spielt Oboe",
        "pop_title": "Mögliche Personen",
        "pop_all": "500 Kinder",
        "pop_c1": "42 Kinder",
        "pop_c2": "6 Kinder",
        "pop_c3": "1 Kind!",
        "target_badge": "Eindeutig identifiziert!",
        "vo7": (
            "Doch Vorsicht vor der Kombinationsfalle: Selbst ohne Namen können harmlose "
            "Details eine Person eindeutig verraten. Ein kleines Dorf engt die Auswahl "
            "bereits stark ein."
        ),
        "vo8": (
            "Kommen dann noch Klasse 5b und das Hobby Oboe dazu, laufen alle Hinweise wie "
            "Scheinwerfer auf genau ein Kind zusammen. Kombiniert sind diese Daten wieder "
            "personenbezogen."
        ),
        # Act 5
        "ch5": "05  ·  Die goldene Regel",
        "rule_kicker": "GOLDENE REGEL",
        "rule_quote_1": "Die sichersten Daten sind jene,",
        "rule_quote_2": "die du gar nie eingibst.",
        "chk1": "Keine echten Namen",
        "chk2": "Keine Merkmals-Kombi",
        "chk3": "Nur die Aufgabe teilen",
        "cta_title": "Probier den Nachrichten-Check oben direkt aus",
        "cta_sub": "Tippe eine Nachricht ein und sieh sofort, was darin schützenswert ist.",
        "vo9": (
            "Die goldene Regel ist einfach: Die sichersten Daten sind jene, "
            "die du gar nie eingibst. Oft reicht die reine Aufgabe – ganz ohne Namen "
            "oder verräterische Details."
        ),
        "vo10": (
            "Probier es oben im Nachrichten-Check direkt aus: Tippe eine eigene "
            "Nachricht ein und sieh sofort, was darin steckt."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "Privacy & AI",
        "subtitle": "Where does your text go – and how do you protect it?",
        # Act 1
        "ch1": "01  ·  Where Does Your Text Go?",
        "cloud_tag": "CLOUD AI",
        "local_tag": "LOCAL AI",
        "your_device": "Your Device",
        "internet": "Internet",
        "cloud_server": "Cloud Provider",
        "cloud_note": "Remote servers · possible training",
        "packet_prompt": "Prompt",
        "packet_copy": "Copy at provider",
        "local_model": "Local Model",
        "local_boundary": "Everything stays on your device",
        "local_status": "Private & offline",
        "local_limit": "Limited by hardware",
        "vo1": (
            "When you hit Send on an AI chat, your text usually leaves your device. "
            "With cloud services, it travels across the internet to remote servers — "
            "often abroad, and on free plans sometimes even into model training."
        ),
        "vo2": (
            "Only when a model runs locally on your own device does your input stay "
            "completely with you. For powerful cloud models, what you type in truly matters."
        ),
        # Act 2
        "ch2": "02  ·  The 3-Zone Traffic Light",
        "z_red_badge": "RED  ·  Sensitive",
        "z_red_desc": "Names, grades, health, support needs",
        "z_red_pill": "Never in public cloud!",
        "z_yel_badge": "YELLOW  ·  School Context",
        "z_yel_desc": "Classroom notes & progress – anonymize first",
        "z_yel_pill": "Anonymize first",
        "z_grn_badge": "GREEN  ·  General",
        "z_grn_desc": "General knowledge & tasks with no personal link",
        "z_grn_pill": "Safe to use",
        "vo3": (
            "In schools, a simple three-zone traffic light helps you decide. "
            "Green covers general topics with no personal link — like explaining "
            "the water cycle. You can use those freely."
        ),
        "vo4": (
            "Yellow is everyday school context that you must anonymize first. "
            "And red covers names, grades, health, or support needs — those never "
            "belong in a public cloud AI."
        ),
        # Act 3
        "ch3": "03  ·  Four Anonymization Shields",
        "note_label_orig": "ORIGINAL NOTE",
        "note_label_safe": "ANONYMIZED  ·  SAFE",
        "note_pre1": "Support plan for",
        "note_tok1_raw": "Lena Miller",
        "note_tok1_safe": "Student A",
        "note_pre2": "in",
        "note_tok2_raw": "class 3B",
        "note_tok2_safe": "primary level",
        "note_pre3": "for",
        "note_tok3_raw": "grade C & ADHD",
        "note_tok3_safe": "focus support",
        "note_tok4_raw": "Real case",
        "note_tok4_safe": "Sample scenario",
        "s1_title": "1 · Replace",
        "s1_from": "Lena Miller",
        "s1_to": "Student A",
        "s2_title": "2 · Generalize",
        "s2_from": "class 3B",
        "s2_to": "primary level",
        "s3_title": "3 · Abstract",
        "s3_from": "grade C & ADHD",
        "s3_to": "focus support",
        "s4_title": "4 · Fictionalize",
        "s4_from": "Real case",
        "s4_to": "Sample scenario",
        "vo5": (
            "How do you make a real note safe? With four simple shields. "
            "First, replace: Lena Miller becomes Student A. "
            "Second, generalize: instead of class 3B, just write primary level."
        ),
        "vo6": (
            "Third, abstract: replace exact grades or diagnoses with the learning goal. "
            "And fourth, fictionalize: work with an invented sample scenario. "
            "The AI stays just as helpful, while nobody can be identified."
        ),
        # Act 4
        "ch4": "04  ·  The Combination Trap",
        "clues_head": "NO NAME – YET:",
        "clue1": "Small village",
        "clue2": "Class 5B",
        "clue3": "Plays oboe",
        "pop_title": "Possible Matches",
        "pop_all": "500 students",
        "pop_c1": "42 students",
        "pop_c2": "6 students",
        "pop_c3": "1 student!",
        "target_badge": "Uniquely identified!",
        "vo7": (
            "Watch out for the combination trap: even without a name, harmless details "
            "can pinpoint a single person. A small village already narrows the crowd."
        ),
        "vo8": (
            "Add class 5B and playing the oboe, and the clues converge like spotlights "
            "onto one exact student. Combined, those details become personal data again."
        ),
        # Act 5
        "ch5": "05  ·  The Golden Rule",
        "rule_kicker": "GOLDEN RULE",
        "rule_quote_1": "The safest data is the data",
        "rule_quote_2": "you never enter.",
        "chk1": "No real names",
        "chk2": "No unique combos",
        "chk3": "Share just the task",
        "cta_title": "Try the Privacy Check right above",
        "cta_sub": "Type any message and see right away which parts are sensitive.",
        "vo9": (
            "The golden rule for everyday use is simple: the safest data is the data "
            "you never enter. Most of the time, the task alone is plenty — no real names "
            "or telling details needed."
        ),
        "vo10": (
            "Try it yourself in the Privacy Check right above: type a message of your own "
            "and see what's hidden inside."
        ),
    },
}


# ---------------------------------------------------------------------------
# Reusable crisp vector icons (pure Manim geometry, zero raster/emoji)
# ---------------------------------------------------------------------------


def make_laptop_icon(scale: float = 1.0, accent: str = THEME.primary) -> VGroup:
    screen = RoundedRectangle(
        width=0.92,
        height=0.58,
        corner_radius=0.06,
        fill_color=THEME.bg,
        fill_opacity=1.0,
        stroke_color=accent,
        stroke_width=2.0,
    )
    line1 = Line(LEFT * 0.28, RIGHT * 0.22, color=accent, stroke_width=2.0).move_to(
        screen.get_center() + UP * 0.1
    )
    line2 = Line(LEFT * 0.28, RIGHT * 0.08, color=THEME.muted_fg, stroke_width=1.8).move_to(
        screen.get_center() + DOWN * 0.06
    )
    base = RoundedRectangle(
        width=1.18,
        height=0.11,
        corner_radius=0.04,
        fill_color=accent,
        fill_opacity=0.85,
        stroke_width=0,
    ).next_to(screen, DOWN, buff=0.04)
    return VGroup(screen, line1, line2, base).scale(scale)


def make_server_icon(scale: float = 1.0, accent: str = THEME.chart_8) -> VGroup:
    blades = VGroup()
    for i in range(3):
        blade = RoundedRectangle(
            width=0.96,
            height=0.22,
            corner_radius=0.04,
            fill_color=THEME.bg,
            fill_opacity=1.0,
            stroke_color=accent,
            stroke_width=1.8,
        )
        led = Dot(radius=0.032, color=accent).move_to(blade.get_left() + RIGHT * 0.15)
        bar = Line(
            blade.get_left() + RIGHT * 0.30,
            blade.get_right() + LEFT * 0.14,
            color=THEME.muted_fg,
            stroke_width=1.6,
        )
        blades.add(VGroup(blade, led, bar))
    blades.arrange(DOWN, buff=0.07)
    return blades.scale(scale)


def make_chip_icon(scale: float = 1.0, accent: str = THEME.chart_2) -> VGroup:
    core = RoundedRectangle(
        width=0.66,
        height=0.66,
        corner_radius=0.1,
        fill_color=THEME.bg,
        fill_opacity=1.0,
        stroke_color=accent,
        stroke_width=2.0,
    )
    inner = RoundedRectangle(
        width=0.34,
        height=0.34,
        corner_radius=0.05,
        fill_color=accent,
        fill_opacity=0.22,
        stroke_color=accent,
        stroke_width=1.5,
    ).move_to(core.get_center())
    pins = VGroup()
    for offset in (-0.18, 0.0, 0.18):
        pins.add(
            Line(
                core.get_top() + RIGHT * offset,
                core.get_top() + RIGHT * offset + UP * 0.11,
                color=accent,
                stroke_width=1.8,
            ),
            Line(
                core.get_bottom() + RIGHT * offset,
                core.get_bottom() + RIGHT * offset + DOWN * 0.11,
                color=accent,
                stroke_width=1.8,
            ),
            Line(
                core.get_left() + UP * offset,
                core.get_left() + UP * offset + LEFT * 0.11,
                color=accent,
                stroke_width=1.8,
            ),
            Line(
                core.get_right() + UP * offset,
                core.get_right() + UP * offset + RIGHT * 0.11,
                color=accent,
                stroke_width=1.8,
            ),
        )
    return VGroup(pins, core, inner).scale(scale)


def make_shield_icon(
    scale: float = 1.0,
    color: str = THEME.primary,
    with_check: bool = False,
) -> VGroup:
    pts = [
        np.array([0.0, 0.42, 0.0]),
        np.array([0.34, 0.28, 0.0]),
        np.array([0.30, -0.10, 0.0]),
        np.array([0.0, -0.40, 0.0]),
        np.array([-0.30, -0.10, 0.0]),
        np.array([-0.34, 0.28, 0.0]),
    ]
    crest = Polygon(
        *pts,
        fill_color=color,
        fill_opacity=0.18,
        stroke_color=color,
        stroke_width=2.2,
    )
    grp = VGroup(crest)
    if with_check:
        chk = VMobject(color=color, stroke_width=2.6)
        chk.set_points_as_corners(
            [
                np.array([-0.14, -0.01, 0.0]),
                np.array([-0.03, -0.12, 0.0]),
                np.array([0.16, 0.12, 0.0]),
            ]
        )
        grp.add(chk)
    return grp.scale(scale)


def make_lock_icon(scale: float = 1.0, color: str = THEME.chart_2) -> VGroup:
    body_rect = RoundedRectangle(
        width=0.52,
        height=0.38,
        corner_radius=0.07,
        fill_color=color,
        fill_opacity=0.2,
        stroke_color=color,
        stroke_width=2.1,
    )
    shackle = Arc(
        radius=0.16,
        start_angle=0,
        angle=math.pi,
        color=color,
        stroke_width=2.2,
    ).next_to(body_rect, UP, buff=-0.02)
    keyhole = Dot(body_rect.get_center(), radius=0.045, color=color)
    return VGroup(shackle, body_rect, keyhole).scale(scale)


def make_inline_token(
    text: str,
    color: str,
    font_size: float = 20,
    pad_x: float = 0.14,
    pad_y: float = 0.07,
) -> VGroup:
    lbl = heading(text, font_size=font_size, color=color, weight="SEMIBOLD")
    box = RoundedRectangle(
        width=lbl.width + 2 * pad_x,
        height=lbl.height + 2 * pad_y,
        corner_radius=0.1,
        fill_color=color,
        fill_opacity=0.16,
        stroke_color=color,
        stroke_width=1.5,
    )
    lbl.move_to(box.get_center())
    return VGroup(box, lbl)


class PrivacyExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /privacy (~1:30–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_data_flow()
        self._act2_traffic_light_zones()
        self._act3_anonymization_shields()
        self._act4_combination_trap()
        self._act5_golden_rule_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Cloud vs. Local data travel
    # ------------------------------------------------------------------
    def _act1_title_and_data_flow(self) -> None:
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

        # --- TOP LANE: CLOUD AI (y = +1.12) ---
        y_cloud = 1.12
        cloud_lane = ui_card(width=12.1, height=2.22, corner_radius=0.22, stroke_color=THEME.border)
        cloud_lane.move_to(UP * y_cloud)
        cloud_tag = kicker(self.t("cloud_tag"), color=THEME.chart_8)
        cloud_tag.next_to(cloud_lane.get_top(), DOWN, buff=0.18).align_to(
            cloud_lane.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        y_cloud_mid = y_cloud - 0.22
        dev_box_c = ui_card(width=2.35, height=1.32, corner_radius=0.16, stroke_color=THEME.primary)
        dev_box_c.move_to(LEFT * 4.45 + UP * y_cloud_mid)
        lap_c = make_laptop_icon(scale=0.82, accent=THEME.primary).move_to(
            dev_box_c.get_center() + UP * 0.18
        )
        lap_c_lbl = body(self.t("your_device"), font_size=16, color=THEME.fg, weight="MEDIUM")
        lap_c_lbl.next_to(lap_c, DOWN, buff=0.12)
        dev_c_grp = VGroup(dev_box_c, lap_c, lap_c_lbl)

        # Internet node in center
        net_pos = LEFT * 0.65 + UP * y_cloud_mid
        net_ring_o = Circle(radius=0.38, stroke_color=THEME.muted_fg, stroke_width=1.4, fill_color=THEME.bg, fill_opacity=1.0).move_to(net_pos)
        net_ring_i = Circle(radius=0.20, stroke_color=THEME.chart_3, stroke_width=1.6).move_to(net_pos)
        net_dot = Dot(net_pos, radius=0.055, color=THEME.chart_3)
        net_lbl = body(self.t("internet"), font_size=15, color=THEME.muted_fg).next_to(
            net_ring_o, DOWN, buff=0.10
        )
        net_grp = VGroup(net_ring_o, net_ring_i, net_dot, net_lbl)

        # Remote Cloud Server box
        srv_box = ui_card(width=3.65, height=1.36, corner_radius=0.16, stroke_color=THEME.chart_8, stroke_width=1.8)
        srv_box.move_to(RIGHT * 3.85 + UP * y_cloud_mid)
        srv_icon = make_server_icon(scale=0.82, accent=THEME.chart_8).move_to(
            srv_box.get_left() + RIGHT * 0.72
        )
        srv_title = heading(self.t("cloud_server"), font_size=19, color=THEME.fg, weight="SEMIBOLD")
        srv_note = body(self.t("cloud_note"), font_size=14, color=THEME.chart_8, weight="MEDIUM")
        srv_txt = VGroup(srv_title, srv_note).arrange(DOWN, buff=0.09, aligned_edge=LEFT)
        srv_txt.next_to(srv_icon, RIGHT, buff=0.24)
        # Keep text nicely inside server box
        if srv_txt.get_right()[0] > srv_box.get_right()[0] - 0.16:
            srv_txt.scale_to_fit_width(srv_box.get_right()[0] - srv_icon.get_right()[0] - 0.40)
            srv_txt.next_to(srv_icon, RIGHT, buff=0.20)
        srv_grp = VGroup(srv_box, srv_icon, srv_txt)

        # Arrows across Cloud lane
        arr_c1 = DashedLine(
            dev_box_c.get_right() + RIGHT * 0.08,
            net_ring_o.get_left() + LEFT * 0.08,
            color=THEME.chart_3,
            stroke_width=2.2,
            dash_length=0.12,
        )
        arr_c2 = Arrow(
            net_ring_o.get_right() + RIGHT * 0.06,
            srv_box.get_left() + LEFT * 0.06,
            buff=0,
            color=THEME.chart_8,
            stroke_width=2.6,
            tip_length=0.18,
        )

        # Traveling data packet pill
        packet = word_pill(
            self.t("packet_prompt"),
            accent=THEME.chart_3,
            font_size=16,
            pad_x=0.18,
            pad_y=0.09,
            filled=True,
        )
        packet.move_to(dev_box_c.get_right() + UP * 0.36)

        # Place copy badge cleanly in top-right header strip of cloud_lane (aligned with CLOUD-KI)
        copy_badge = make_inline_token(
            self.t("packet_copy"),
            color=THEME.chart_8,
            font_size=14,
            pad_x=0.14,
            pad_y=0.05,
        )
        copy_badge.align_to(cloud_lane.get_right(), RIGHT).shift(LEFT * 0.34)
        copy_badge.set_y(cloud_tag.get_y())

        # --- BOTTOM LANE: LOCAL AI (y = -1.52) ---
        y_local = -1.52
        local_lane = ui_card(width=12.1, height=2.22, corner_radius=0.22, stroke_color=THEME.border)
        local_lane.move_to(UP * y_local)
        local_tag = kicker(self.t("local_tag"), color=THEME.chart_2)
        local_tag.next_to(local_lane.get_top(), DOWN, buff=0.18).align_to(
            local_lane.get_left(), LEFT
        ).shift(RIGHT * 0.32)

        # Dashed emerald boundary enclosing laptop + local model
        boundary_rect = RoundedRectangle(
            width=7.15,
            height=1.42,
            corner_radius=0.18,
            stroke_color=THEME.chart_2,
            stroke_width=2.0,
            fill_color=THEME.chart_2,
            fill_opacity=0.06,
        )
        boundary_rect.move_to(LEFT * 2.05 + UP * (y_local - 0.22))
        boundary_dashed = DashedVMobject(boundary_rect.copy().set_fill(opacity=0), num_dashes=42, dashed_ratio=0.6)
        boundary_fill = boundary_rect.copy().set_stroke(opacity=0)

        lap_l = make_laptop_icon(scale=0.78, accent=THEME.chart_2).move_to(
            LEFT * 4.60 + UP * (y_local - 0.10)
        )
        lap_l_lbl = body(self.t("your_device"), font_size=15, color=THEME.fg, weight="MEDIUM")
        lap_l_lbl.next_to(lap_l, DOWN, buff=0.10)

        chip_l = make_chip_icon(scale=0.80, accent=THEME.chart_2).move_to(
            RIGHT * 0.18 + UP * (y_local - 0.08)
        )
        chip_l_lbl = body(self.t("local_model"), font_size=15, color=THEME.chart_2, weight="SEMIBOLD")
        chip_l_lbl.next_to(chip_l, DOWN, buff=0.08)

        arr_local = Arrow(
            lap_l.get_right() + RIGHT * 0.28,
            chip_l.get_left() + LEFT * 0.28,
            buff=0,
            color=THEME.chart_2,
            stroke_width=2.8,
            tip_length=0.18,
        )
        local_pkt = word_pill(
            self.t("packet_prompt"),
            accent=THEME.chart_2,
            font_size=15,
            pad_x=0.16,
            pad_y=0.07,
            filled=True,
        ).move_to(arr_local.get_left() + RIGHT * 0.45 + UP * 0.34)

        boundary_lbl = body(
            self.t("local_boundary"), font_size=14, color=THEME.chart_2, weight="MEDIUM"
        )
        boundary_lbl.align_to(boundary_rect.get_right(), RIGHT)
        boundary_lbl.set_y(local_tag.get_y())

        # Right status card for Local AI
        loc_stat_box = ui_card(
            width=3.65,
            height=1.42,
            corner_radius=0.16,
            stroke_color=THEME.chart_2,
            stroke_width=1.8,
        )
        loc_stat_box.move_to(RIGHT * 3.85 + UP * (y_local - 0.22))
        lock_ic = make_lock_icon(scale=0.92, color=THEME.chart_2).move_to(
            loc_stat_box.get_left() + RIGHT * 0.62
        )
        loc_st_t = heading(self.t("local_status"), font_size=19, color=THEME.chart_2, weight="SEMIBOLD")
        loc_st_d = body(self.t("local_limit"), font_size=15, color=THEME.muted_fg)
        loc_st_txt = VGroup(loc_st_t, loc_st_d).arrange(DOWN, buff=0.09, aligned_edge=LEFT)
        loc_st_txt.next_to(lock_ic, RIGHT, buff=0.26)
        if loc_st_txt.get_right()[0] > loc_stat_box.get_right()[0] - 0.16:
            loc_st_txt.scale_to_fit_width(loc_stat_box.get_right()[0] - lock_ic.get_right()[0] - 0.42)
            loc_st_txt.next_to(lock_ic, RIGHT, buff=0.22)
        loc_stat_grp = VGroup(loc_stat_box, lock_ic, loc_st_txt)

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(cloud_lane, cloud_tag),
                FadeIn(dev_c_grp, shift=RIGHT * 0.2),
                FadeIn(net_grp, scale=0.85),
                FadeIn(srv_grp, shift=LEFT * 0.2),
                run_time=1.0,
            )
            self.play(Create(arr_c1), GrowArrow(arr_c2), run_time=0.8)
            self.play(FadeIn(packet, scale=0.85), run_time=0.45)
            self.play(
                packet.animate.move_to(net_pos + UP * 0.56),
                run_time=1.1,
                rate_func=smooth,
            )
            self.play(
                packet.animate.move_to(srv_box.get_left() + LEFT * 0.12 + UP * 0.36),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(
                FadeOut(packet, scale=0.6),
                FadeIn(copy_badge, shift=DOWN * 0.12),
                run_time=0.65,
            )
            self.play(Indicate(srv_box, color=THEME.chart_8, scale_factor=1.03), run_time=0.7)

        with self.speak(self.t("vo2"), pad_after=0.3):
            self.play(
                FadeIn(local_lane, local_tag),
                FadeIn(boundary_fill),
                Create(boundary_dashed),
                run_time=0.95,
            )
            self.play(
                FadeIn(lap_l, lap_l_lbl, shift=RIGHT * 0.15),
                FadeIn(chip_l, chip_l_lbl, shift=LEFT * 0.15),
                GrowArrow(arr_local),
                FadeIn(boundary_lbl),
                run_time=1.0,
            )
            self.play(FadeIn(local_pkt, scale=0.85), run_time=0.4)
            self.play(
                local_pkt.animate.move_to(arr_local.get_center() + UP * 0.34),
                run_time=0.95,
                rate_func=smooth,
            )
            self.play(FadeIn(loc_stat_grp, shift=LEFT * 0.2), run_time=0.75)

        self._act1_objects = VGroup(
            cloud_lane,
            cloud_tag,
            dev_c_grp,
            net_grp,
            srv_grp,
            arr_c1,
            arr_c2,
            copy_badge,
            local_lane,
            local_tag,
            boundary_fill,
            boundary_dashed,
            lap_l,
            lap_l_lbl,
            chip_l,
            chip_l_lbl,
            arr_local,
            local_pkt,
            boundary_lbl,
            loc_stat_grp,
        )

    # ------------------------------------------------------------------
    # ACT 2: Swiss school OSKIN 3-Zone Traffic Light
    # ------------------------------------------------------------------
    def _act2_traffic_light_zones(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Traffic light chassis on the left (x = -4.85)
        tl_x = -4.85
        tl_chassis = ui_card(
            width=1.68,
            height=5.05,
            corner_radius=0.42,
            fill_color=THEME.card,
            stroke_color=THEME.border,
            stroke_width=2.0,
        )
        tl_chassis.move_to(RIGHT * tl_x + DOWN * 0.08)

        y_red = 1.54
        y_yel = -0.08
        y_grn = -1.70

        def make_lamp(y_pos: float, col: str) -> VGroup:
            halo = Circle(
                radius=0.58,
                fill_color=col,
                fill_opacity=0.12,
                stroke_color=col,
                stroke_width=1.4,
                stroke_opacity=0.35,
            ).move_to(RIGHT * tl_x + UP * y_pos)
            bulb = Circle(
                radius=0.42,
                fill_color=col,
                fill_opacity=0.95,
                stroke_color=col,
                stroke_width=2.0,
            ).move_to(RIGHT * tl_x + UP * y_pos)
            return VGroup(halo, bulb)

        lamp_red = make_lamp(y_red, THEME.chart_8)
        lamp_yel = make_lamp(y_yel, THEME.chart_3)
        lamp_grn = make_lamp(y_grn, THEME.chart_2)

        # Dim state initially (lit up sequentially as spoken!)
        lamp_red.set_opacity(0.22)
        lamp_yel.set_opacity(0.22)
        lamp_grn.set_opacity(0.22)

        def make_zone_row(
            y_pos: float,
            badge_str: str,
            desc_str: str,
            pill_str: str,
            col: str,
        ) -> tuple[Line, VGroup]:
            card = ui_card(
                width=9.25,
                height=1.36,
                corner_radius=0.20,
                stroke_color=col,
                stroke_width=1.8,
            )
            card.move_to(RIGHT * 1.48 + UP * y_pos)

            stripe = RoundedRectangle(
                width=0.10,
                height=0.88,
                corner_radius=0.05,
                fill_color=col,
                fill_opacity=1.0,
                stroke_width=0,
            ).next_to(card.get_left(), RIGHT, buff=0.24)

            badge = heading(badge_str, font_size=20, color=col, weight="BOLD")
            desc = body(desc_str, font_size=18, color=THEME.fg)
            txt_grp = VGroup(badge, desc).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            txt_grp.next_to(stripe, RIGHT, buff=0.26)

            action_pill = word_pill(
                pill_str,
                accent=col,
                font_size=17,
                pad_x=0.22,
                pad_y=0.11,
                filled=False,
            )
            action_pill.next_to(card.get_right(), LEFT, buff=0.28)

            # Guarantee clean non-overlap between description and action pill
            max_txt_w = action_pill.get_left()[0] - stripe.get_right()[0] - 0.50
            if txt_grp.width > max_txt_w:
                txt_grp.scale_to_fit_width(max_txt_w)
                txt_grp.next_to(stripe, RIGHT, buff=0.26)

            conn = Line(
                RIGHT * (tl_x + 0.84) + UP * y_pos,
                card.get_left(),
                color=col,
                stroke_width=2.6,
            )
            return conn, VGroup(card, stripe, txt_grp, action_pill)

        conn_grn, row_grn = make_zone_row(
            y_grn,
            self.t("z_grn_badge"),
            self.t("z_grn_desc"),
            self.t("z_grn_pill"),
            THEME.chart_2,
        )
        conn_yel, row_yel = make_zone_row(
            y_yel,
            self.t("z_yel_badge"),
            self.t("z_yel_desc"),
            self.t("z_yel_pill"),
            THEME.chart_3,
        )
        conn_red, row_red = make_zone_row(
            y_red,
            self.t("z_red_badge"),
            self.t("z_red_desc"),
            self.t("z_red_pill"),
            THEME.chart_8,
        )

        with self.speak(self.t("vo3"), pad_after=0.35):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(tl_chassis, shift=RIGHT * 0.2),
                FadeIn(lamp_red, lamp_yel, lamp_grn),
                run_time=0.9,
            )
            self.wait(0.6)
            self.play(
                lamp_grn.animate.set_opacity(1.0),
                Create(conn_grn),
                FadeIn(row_grn, shift=LEFT * 0.22),
                run_time=1.1,
            )
            self.play(Indicate(lamp_grn[1], color=THEME.chart_2, scale_factor=1.14), run_time=0.7)

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(
                lamp_yel.animate.set_opacity(1.0),
                Create(conn_yel),
                FadeIn(row_yel, shift=LEFT * 0.22),
                run_time=1.05,
            )
            self.wait(1.1)
            self.play(
                lamp_red.animate.set_opacity(1.0),
                Create(conn_red),
                FadeIn(row_red, shift=LEFT * 0.22),
                run_time=1.05,
            )
            self.play(Indicate(lamp_red[1], color=THEME.chart_8, scale_factor=1.16), run_time=0.75)

        self._act2_objects = VGroup(
            tl_chassis,
            lamp_red,
            lamp_yel,
            lamp_grn,
            conn_grn,
            row_grn,
            conn_yel,
            row_yel,
            conn_red,
            row_red,
        )

    # ------------------------------------------------------------------
    # ACT 3: Four Animated Anonymization Shields
    # ------------------------------------------------------------------
    def _act3_anonymization_shields(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Top Live Note Card (y = +1.85)
        note_card = ui_card(
            width=12.0,
            height=1.78,
            corner_radius=0.22,
            stroke_color=THEME.chart_8,
            stroke_width=2.0,
        )
        note_card.move_to(UP * 1.82)

        note_lbl_orig = kicker(self.t("note_label_orig"), color=THEME.chart_8)
        note_lbl_orig.next_to(note_card.get_top(), DOWN, buff=0.18).align_to(
            note_card.get_left(), LEFT
        ).shift(RIGHT * 0.34)
        note_lbl_safe = kicker(self.t("note_label_safe"), color=THEME.chart_2)
        note_lbl_safe.move_to(note_lbl_orig.get_center(), aligned_edge=LEFT)
        note_lbl_safe.align_to(note_lbl_orig, LEFT)

        # Build the live sentence with 4 inline token pills (4th is a right-side context badge)
        pre1 = body(self.t("note_pre1"), font_size=20, color=THEME.fg)
        tok1_raw = make_inline_token(self.t("note_tok1_raw"), THEME.chart_8, font_size=19)
        pre2 = body(self.t("note_pre2"), font_size=20, color=THEME.fg)
        tok2_raw = make_inline_token(self.t("note_tok2_raw"), THEME.chart_3, font_size=19)
        pre3 = body(self.t("note_pre3"), font_size=20, color=THEME.fg)
        tok3_raw = make_inline_token(self.t("note_tok3_raw"), THEME.chart_8, font_size=19)
        tok4_raw = make_inline_token(self.t("note_tok4_raw"), THEME.chart_5, font_size=17)

        sentence_row = VGroup(pre1, tok1_raw, pre2, tok2_raw, pre3, tok3_raw).arrange(
            RIGHT, buff=0.14
        )
        sentence_row.move_to(note_card.get_center() + DOWN * 0.22)
        if sentence_row.width > 11.2:
            sentence_row.scale_to_fit_width(11.2)
            sentence_row.move_to(note_card.get_center() + DOWN * 0.22)

        # 4th badge top-right inside note card ("Echter Fall" -> "Übungsbeispiel")
        tok4_raw.next_to(note_card.get_top(), DOWN, buff=0.14).align_to(
            note_card.get_right(), RIGHT
        ).shift(LEFT * 0.30)

        # Build replacement safe tokens & compute a balanced final sentence layout
        tok1_safe = make_inline_token(self.t("note_tok1_safe"), THEME.chart_2, font_size=19)
        tok2_safe = make_inline_token(self.t("note_tok2_safe"), THEME.chart_2, font_size=19)
        tok3_safe = make_inline_token(self.t("note_tok3_safe"), THEME.chart_2, font_size=19)
        tok4_safe = make_inline_token(self.t("note_tok4_safe"), THEME.chart_2, font_size=17)

        # Compute evenly spaced target row for the anonymized sentence
        safe_layout = VGroup(
            pre1.copy(),
            tok1_safe.copy(),
            pre2.copy(),
            tok2_safe.copy(),
            pre3.copy(),
            tok3_safe.copy(),
        ).arrange(RIGHT, buff=0.18)
        safe_layout.move_to(note_card.get_center() + DOWN * 0.22)
        if safe_layout.width > 11.2:
            safe_layout.scale_to_fit_width(11.2)
            safe_layout.move_to(note_card.get_center() + DOWN * 0.22)

        # Initially place safe tokens at their raw centers for clean in-place swap;
        # after all 3 inline tokens transform, smoothly re-space into `safe_layout`!
        for raw_t, safe_t in (
            (tok1_raw, tok1_safe),
            (tok2_raw, tok2_safe),
            (tok3_raw, tok3_safe),
        ):
            if safe_t.width > raw_t.width + 0.10:
                safe_t.scale_to_fit_width(raw_t.width + 0.08)
            safe_t.move_to(raw_t.get_center())
        tok4_safe.move_to(tok4_raw.get_center()).align_to(tok4_raw, RIGHT)

        # 2x2 Grid of Anonymization Shield Cards below (y = -0.22 and -2.12)
        def make_shield_card(
            title_str: str,
            from_str: str,
            to_str: str,
            col: str,
        ) -> VGroup:
            card = ui_card(width=5.82, height=1.68, corner_radius=0.20, stroke_color=col, stroke_width=1.7)
            shield = make_shield_icon(scale=0.82, color=col, with_check=True)
            shield.move_to(card.get_left() + RIGHT * 0.62)

            ttl = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            ttl.next_to(card.get_top(), DOWN, buff=0.24).align_to(shield.get_right(), LEFT).shift(RIGHT * 0.28)

            div = Line(
                card.get_left() + RIGHT * 1.15,
                card.get_right() + LEFT * 0.28,
                color=THEME.border,
                stroke_width=1.0,
            )
            div.set_y(ttl.get_bottom()[1] - 0.14)
            div.set_x((card.get_left()[0] + 1.15 + card.get_right()[0] - 0.28) / 2)

            p_from = make_inline_token(from_str, THEME.muted_fg, font_size=16, pad_x=0.12, pad_y=0.06)
            arr = heading("→", font_size=20, color=col, weight="BOLD")
            p_to = make_inline_token(to_str, THEME.chart_2, font_size=16, pad_x=0.12, pad_y=0.06)
            flow = VGroup(p_from, arr, p_to).arrange(RIGHT, buff=0.16)
            flow.next_to(div, DOWN, buff=0.22).align_to(ttl, LEFT)

            max_flow_w = card.get_right()[0] - ttl.get_left()[0] - 0.28
            if flow.width > max_flow_w:
                flow.scale_to_fit_width(max_flow_w)
                flow.next_to(div, DOWN, buff=0.22).align_to(ttl, LEFT)

            return VGroup(card, shield, ttl, div, flow)

        sc1 = make_shield_card(self.t("s1_title"), self.t("s1_from"), self.t("s1_to"), THEME.chart_1)
        sc2 = make_shield_card(self.t("s2_title"), self.t("s2_from"), self.t("s2_to"), THEME.chart_6)
        sc3 = make_shield_card(self.t("s3_title"), self.t("s3_from"), self.t("s3_to"), THEME.chart_4)
        sc4 = make_shield_card(self.t("s4_title"), self.t("s4_from"), self.t("s4_to"), THEME.chart_2)

        row_top = VGroup(sc1, sc2).arrange(RIGHT, buff=0.36)
        row_bot = VGroup(sc3, sc4).arrange(RIGHT, buff=0.36)
        grid = VGroup(row_top, row_bot).arrange(DOWN, buff=0.30)
        grid.move_to(DOWN * 1.12)

        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(note_card, note_lbl_orig, sentence_row, tok4_raw, shift=DOWN * 0.15),
                run_time=0.95,
            )
            self.wait(0.85)
            # Shield 1: Replace
            self.play(FadeIn(sc1, shift=UP * 0.2), run_time=0.7)
            self.play(ReplacementTransform(tok1_raw, tok1_safe), run_time=0.75)
            self.wait(0.65)
            # Shield 2: Generalize
            self.play(FadeIn(sc2, shift=UP * 0.2), run_time=0.7)
            self.play(ReplacementTransform(tok2_raw, tok2_safe), run_time=0.75)

        with self.speak(self.t("vo6"), pad_after=0.35):
            # Shield 3: Abstract
            self.play(FadeIn(sc3, shift=UP * 0.2), run_time=0.65)
            self.play(ReplacementTransform(tok3_raw, tok3_safe), run_time=0.7)
            self.wait(0.75)
            # Shield 4: Fictionalize
            self.play(FadeIn(sc4, shift=UP * 0.2), run_time=0.65)
            self.play(ReplacementTransform(tok4_raw, tok4_safe), run_time=0.7)
            # Whole note card flips green & smoothly re-balances inline sentence spacing!
            self.play(
                note_card.animate.set_stroke(THEME.chart_2, width=2.2),
                ReplacementTransform(note_lbl_orig, note_lbl_safe),
                pre1.animate.move_to(safe_layout[0].get_center()),
                tok1_safe.animate.match_height(safe_layout[1]).move_to(safe_layout[1].get_center()),
                pre2.animate.move_to(safe_layout[2].get_center()),
                tok2_safe.animate.match_height(safe_layout[3]).move_to(safe_layout[3].get_center()),
                pre3.animate.move_to(safe_layout[4].get_center()),
                tok3_safe.animate.match_height(safe_layout[5]).move_to(safe_layout[5].get_center()),
                run_time=0.8,
            )

        self._act3_objects = VGroup(
            note_card,
            note_lbl_safe,
            pre1,
            tok1_safe,
            pre2,
            tok2_safe,
            pre3,
            tok3_safe,
            tok4_safe,
            sc1,
            sc2,
            sc3,
            sc4,
        )

    # ------------------------------------------------------------------
    # ACT 4: The Combination Trap (3 spotlight beams converging on 1 dot)
    # ------------------------------------------------------------------
    def _act4_combination_trap(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Left column: 3 clue cards (x = -4.25)
        clue_head = kicker(self.t("clues_head"), color=THEME.muted_fg)

        def make_clue_card(num: str, text: str, col: str) -> VGroup:
            card = ui_card(width=3.55, height=1.08, corner_radius=0.18, stroke_color=col, stroke_width=1.8)
            circ = Circle(
                radius=0.22,
                fill_color=col,
                fill_opacity=0.2,
                stroke_color=col,
                stroke_width=1.8,
            ).next_to(card.get_left(), RIGHT, buff=0.22)
            num_t = mono(num, font_size=17, color=col, weight="BOLD").move_to(circ.get_center())
            lbl = heading(text, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            lbl.next_to(circ, RIGHT, buff=0.22)
            return VGroup(card, circ, num_t, lbl)

        c1 = make_clue_card("1", self.t("clue1"), THEME.chart_1)
        c2 = make_clue_card("2", self.t("clue2"), THEME.chart_3)
        c3 = make_clue_card("3", self.t("clue3"), THEME.chart_5)
        clues = VGroup(c1, c2, c3).arrange(DOWN, buff=0.45)
        clues.move_to(LEFT * 4.25 + DOWN * 0.25)
        clue_head.next_to(clues, UP, buff=0.26).align_to(clues, LEFT)

        # Right stage: Population grid inside frame (x = +1.95)
        stage = ui_card(width=7.85, height=4.85, corner_radius=0.24, stroke_color=THEME.border)
        stage.move_to(RIGHT * 2.05 + DOWN * 0.12)

        pop_title = heading(self.t("pop_title"), font_size=20, color=THEME.muted_fg, weight="MEDIUM")
        pop_title.next_to(stage.get_top(), DOWN, buff=0.24).align_to(stage.get_left(), LEFT).shift(
            RIGHT * 0.36
        )

        # Dynamic match counter pill at top-right of stage
        cnt_all = word_pill(self.t("pop_all"), accent=THEME.muted_fg, font_size=17, pad_x=0.20, pad_y=0.09)
        cnt_c1 = word_pill(self.t("pop_c1"), accent=THEME.chart_1, font_size=17, pad_x=0.20, pad_y=0.09)
        cnt_c2 = word_pill(self.t("pop_c2"), accent=THEME.chart_3, font_size=17, pad_x=0.20, pad_y=0.09)
        cnt_c3 = word_pill(self.t("pop_c3"), accent=THEME.chart_8, font_size=18, pad_x=0.22, pad_y=0.09, filled=True)
        for badge in (cnt_all, cnt_c1, cnt_c2, cnt_c3):
            badge.next_to(stage.get_top(), DOWN, buff=0.18).align_to(stage.get_right(), RIGHT).shift(
                LEFT * 0.34
            )

        stage_div = Line(
            stage.get_left() + RIGHT * 0.34,
            stage.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.1,
        )
        stage_div.set_y(pop_title.get_bottom()[1] - 0.22)
        stage_div.set_x(stage.get_x())

        # 9 x 5 = 45 dots representing the regional student pool
        cols_n, rows_n = 9, 5
        dots: list[Dot] = []
        dot_coords: list[tuple[int, int]] = []
        grid_center = stage.get_center() + DOWN * 0.38
        dx, dy = 0.76, 0.66
        for r in range(rows_n):
            for col_i in range(cols_n):
                x = grid_center[0] + (col_i - (cols_n - 1) / 2) * dx
                y = grid_center[1] + ((rows_n - 1) / 2 - r) * dy
                d = Dot(np.array([x, y, 0.0]), radius=0.085, color=THEME.muted_fg)
                d.set_opacity(0.65)
                dots.append(d)
                dot_coords.append((col_i, r))
        dots_grp = VGroup(*dots)

        # Subset definitions (nested cleanly onto ONE target dot at (5, 2)!)
        target_rc = (5, 2)
        set_c1 = {
            (c, r)
            for c, r in dot_coords
            if 3 <= c <= 7 and 1 <= r <= 3
        }  # 15 dots (small village)
        set_c2 = {(4, 1), (5, 1), (5, 2), (6, 2), (5, 3)}  # 5 dots (class 5b)
        set_c3 = {target_rc}  # 1 unique dot (plays oboe!)

        target_idx = dot_coords.index(target_rc)
        target_pt = dots[target_idx].get_center()

        # Spotlight beam polygons radiating from each clue card right edge
        def make_beam(origin_pt: np.ndarray, p_top: np.ndarray, p_bot: np.ndarray, col: str) -> VGroup:
            cone = Polygon(
                origin_pt,
                p_top,
                p_bot,
                fill_color=col,
                fill_opacity=0.14,
                stroke_width=0,
            )
            edge1 = Line(origin_pt, p_top, color=col, stroke_width=1.4, stroke_opacity=0.55)
            edge2 = Line(origin_pt, p_bot, color=col, stroke_width=1.4, stroke_opacity=0.55)
            return VGroup(cone, edge1, edge2)

        # Compute bounding points for each beam on the grid
        c1_pts = [dots[i].get_center() for i, rc in enumerate(dot_coords) if rc in set_c1]
        c1_top = np.array([min(p[0] for p in c1_pts) - 0.15, max(p[1] for p in c1_pts) + 0.25, 0.0])
        c1_bot = np.array([min(p[0] for p in c1_pts) - 0.15, min(p[1] for p in c1_pts) - 0.25, 0.0])
        # Extend beam across the subset
        c1_far_top = np.array([max(p[0] for p in c1_pts) + 0.22, max(p[1] for p in c1_pts) + 0.22, 0.0])
        c1_far_bot = np.array([max(p[0] for p in c1_pts) + 0.22, min(p[1] for p in c1_pts) - 0.22, 0.0])
        beam1 = make_beam(c1.get_right(), c1_far_top, c1_far_bot, THEME.chart_1)

        c2_pts = [dots[i].get_center() for i, rc in enumerate(dot_coords) if rc in set_c2]
        c2_far_top = np.array([max(p[0] for p in c2_pts) + 0.18, max(p[1] for p in c2_pts) + 0.22, 0.0])
        c2_far_bot = np.array([max(p[0] for p in c2_pts) + 0.18, min(p[1] for p in c2_pts) - 0.22, 0.0])
        beam2 = make_beam(c2.get_right(), c2_far_top, c2_far_bot, THEME.chart_3)

        beam3 = make_beam(
            c3.get_right(),
            target_pt + UP * 0.26 + RIGHT * 0.12,
            target_pt + DOWN * 0.26 + RIGHT * 0.12,
            THEME.chart_5,
        )

        # Target lock reticle on the 1 identified person
        ret_outer = Circle(
            radius=0.34,
            stroke_color=THEME.chart_8,
            stroke_width=2.6,
            fill_color=THEME.chart_8,
            fill_opacity=0.18,
        ).move_to(target_pt)
        ret_inner = Circle(
            radius=0.17,
            stroke_color=THEME.chart_8,
            stroke_width=2.0,
        ).move_to(target_pt)
        ret_ticks = VGroup(
            Line(target_pt + UP * 0.26, target_pt + UP * 0.44, color=THEME.chart_8, stroke_width=2.2),
            Line(target_pt + DOWN * 0.26, target_pt + DOWN * 0.44, color=THEME.chart_8, stroke_width=2.2),
            Line(target_pt + LEFT * 0.26, target_pt + LEFT * 0.44, color=THEME.chart_8, stroke_width=2.2),
            Line(target_pt + RIGHT * 0.26, target_pt + RIGHT * 0.44, color=THEME.chart_8, stroke_width=2.2),
        )
        reticle = VGroup(ret_outer, ret_inner, ret_ticks).set_z_index(10)
        dots[target_idx].set_z_index(8)

        target_lbl = word_pill(
            self.t("target_badge"),
            accent=THEME.chart_8,
            font_size=17,
            pad_x=0.20,
            pad_y=0.09,
            filled=True,
        ).set_z_index(12)
        target_lbl.next_to(reticle, DOWN, buff=0.34)
        # Keep badge neatly inside the stage bounds
        if target_lbl.get_bottom()[1] < stage.get_bottom()[1] + 0.18:
            target_lbl.next_to(reticle, UP, buff=0.28)
        if target_lbl.get_right()[0] > stage.get_right()[0] - 0.18:
            target_lbl.shift(LEFT * (target_lbl.get_right()[0] - (stage.get_right()[0] - 0.18)))

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(stage, pop_title, stage_div, cnt_all, clue_head),
                LaggedStart(*[FadeIn(d, scale=0.7) for d in dots], lag_ratio=0.015),
                run_time=1.35,
            )
            self.wait(0.75)
            # Clue 1 beam activates
            dot_anims_1 = []
            for d, rc in zip(dots, dot_coords):
                if rc in set_c1:
                    dot_anims_1.append(d.animate.set_color(THEME.chart_1).set_opacity(1.0).scale(1.15))
                else:
                    dot_anims_1.append(d.animate.set_opacity(0.16))
            self.play(
                FadeIn(c1, shift=RIGHT * 0.2),
                FadeIn(beam1),
                ReplacementTransform(cnt_all, cnt_c1),
                *dot_anims_1,
                run_time=1.15,
            )

        with self.speak(self.t("vo8"), pad_after=0.5):
            # Clue 2 beam activates
            dot_anims_2 = []
            for d, rc in zip(dots, dot_coords):
                if rc in set_c2:
                    dot_anims_2.append(d.animate.set_color(THEME.chart_3).set_opacity(1.0).scale(1.12))
                elif rc in set_c1:
                    dot_anims_2.append(d.animate.set_opacity(0.24))
            self.play(
                FadeIn(c2, shift=RIGHT * 0.2),
                FadeIn(beam2),
                ReplacementTransform(cnt_c1, cnt_c2),
                *dot_anims_2,
                run_time=1.05,
            )
            self.wait(0.55)
            # Clue 3 beam converges onto the 1 unique dot!
            dot_anims_3 = []
            for d, rc in zip(dots, dot_coords):
                if rc in set_c3:
                    dot_anims_3.append(d.animate.set_color(THEME.chart_8).set_opacity(1.0).scale(1.25))
                elif rc in set_c2:
                    dot_anims_3.append(d.animate.set_opacity(0.22))
            self.play(
                FadeIn(c3, shift=RIGHT * 0.2),
                FadeIn(beam3),
                ReplacementTransform(cnt_c2, cnt_c3),
                *dot_anims_3,
                run_time=1.05,
            )
            self.play(GrowFromCenter(reticle), FadeIn(target_lbl, shift=UP * 0.14), run_time=0.75)
            self.play(Indicate(ret_outer, color=THEME.chart_8, scale_factor=1.22), run_time=0.7)

        self._act4_objects = VGroup(
            clue_head,
            c1,
            c2,
            c3,
            stage,
            pop_title,
            stage_div,
            cnt_c3,
            dots_grp,
            beam1,
            beam2,
            beam3,
            reticle,
            target_lbl,
        )

    # ------------------------------------------------------------------
    # ACT 5: Golden Rule + CTA to the interactive Privacy Check above
    # ------------------------------------------------------------------
    def _act5_golden_rule_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Golden rule hero card (explicitly centered two-line quote)
        shield_big = make_shield_icon(scale=1.35, color=THEME.primary, with_check=True)
        rule_k = kicker(self.t("rule_kicker"), color=THEME.primary)
        rule_q = VGroup(
            heading(self.t("rule_quote_1"), font_size=34, color=THEME.fg, weight="BOLD"),
            heading(self.t("rule_quote_2"), font_size=34, color=THEME.fg, weight="BOLD"),
        ).arrange(DOWN, buff=0.14)

        rule_inner = VGroup(shield_big, rule_k, rule_q).arrange(DOWN, buff=0.24)
        rule_card = ui_card(
            width=max(9.4, rule_inner.width + 1.5),
            height=rule_inner.height + 0.92,
            corner_radius=0.26,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        rule_card.move_to(UP * 0.62)
        rule_inner.move_to(rule_card.get_center())
        rule_group = VGroup(rule_card, rule_inner)

        # Three concise checkpoint pills underneath
        p1 = word_pill(self.t("chk1"), accent=THEME.chart_2, font_size=20, pad_x=0.26, pad_y=0.14)
        p2 = word_pill(self.t("chk2"), accent=THEME.chart_3, font_size=20, pad_x=0.26, pad_y=0.14)
        p3 = word_pill(self.t("chk3"), accent=THEME.primary, font_size=20, pad_x=0.26, pad_y=0.14)
        checks = VGroup(p1, p2, p3).arrange(RIGHT, buff=0.38)
        if checks.width > 11.8:
            checks.scale_to_fit_width(11.8)
        checks.move_to(DOWN * 1.98)

        with self.speak(self.t("vo9"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(rule_card, scale=0.96),
                GrowFromCenter(shield_big),
                FadeIn(rule_k, shift=DOWN * 0.1),
                FadeIn(rule_q, shift=UP * 0.15),
                run_time=1.05,
            )
            self.play(
                LaggedStart(
                    FadeIn(p1, shift=UP * 0.18),
                    FadeIn(p2, shift=UP * 0.18),
                    FadeIn(p3, shift=UP * 0.18),
                    lag_ratio=0.22,
                ),
                run_time=1.2,
            )

        # CTA banner pointing to the interactive Privacy Check directly above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=20, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=min(12.1, max(9.6, cta_txt.width + 1.2)),
            height=1.42,
            corner_radius=0.24,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        if cta_txt.width > cta_box.width - 0.8:
            cta_txt.scale_to_fit_width(cta_box.width - 0.8)
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.8):
            self.play(
                FadeOut(rule_group, checks, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )

        self.wait(0.6)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
