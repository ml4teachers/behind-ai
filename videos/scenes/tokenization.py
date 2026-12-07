"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/tokenization.

Matches the exact visual design system, pacing, and studio polish of
`videos/scenes/embeddings.py`:
- Clean `COPY = {"de": {...}, "en": {...}}` dictionary driving all labels & voiceover.
- Swiss Standard German (no `ß`) and idiomatic English narration.
- Authentic GPT tokenizer splits & real token IDs matching the live lab on
  behind-ai.ch/tokenization.
"""

from __future__ import annotations

import os
from pathlib import Path

from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    ArcBetweenPoints,
    Arrow,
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
    ReplacementTransform,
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

SCENE_CLASS = "TokenizationExplainer"
POSTER_AT = {"de": 74.0, "en": 67.5}

# Exact GPT tokenizer splits matching behind-ai.ch/tokenization (gpt-tokenizer)
ACT1_TOKENS: dict[str, list[tuple[str, str]]] = {
    "de": [
        ("KI", "82071"),
        ("·ler", "76120"),
        ("nt", "406"),
        ("·aus", "9608"),
        ("·Text", "2991"),
        (".", "13"),
    ],
    "en": [
        ("AI", "15836"),
        ("·learns", "47310"),
        ("·from", "505"),
        ("·text", "1495"),
        (".", "13"),
    ],
}

# Authentic step-by-step binary BPE merges ending in exact GPT tokens & IDs
BPE_DATA: dict[str, dict] = {
    "de": {
        "word": "Sprachmodell",
        "step0": list("Sprachmodell"),  # 12 chars
        "step1": ["S", "pr", "a", "ch", "m", "o", "d", "e", "ll"],  # 9
        "step1_merged": {1, 3, 8},
        "step1_rules": ["p + r → pr", "c + h → ch", "l + l → ll"],
        "step2": ["Spr", "a", "ch", "mo", "d", "ell"],  # 6
        "step2_merged": {0, 3, 5},
        "step2_rules": ["S + pr → Spr", "m + o → mo", "e + ll → ell"],
        "step3": ["Spr", "ach", "mod", "ell"],  # 4 final GPT tokens
        "step3_merged": {1, 2},
        "step3_rules": ["a + ch → ach", "mo + d → mod"],
        "ids": ["#64505", "#613", "#2658", "#616"],
    },
    "en": {
        "word": "unbelievable",
        "step0": list("unbelievable"),  # 12 chars
        "step1": ["un", "be", "l", "ie", "va", "b", "le"],  # 7
        "step1_merged": {0, 1, 3, 4, 6},
        "step1_rules": ["u + n → un", "b + e → be", "i + e → ie", "v + a → va", "l + e → le"],
        "step2": ["un", "be", "lie", "va", "ble"],  # 5
        "step2_merged": {2, 4},
        "step2_rules": ["l + ie → lie", "b + le → ble"],
        "step3": ["un", "belie", "vable"],  # 3 final GPT tokens
        "step3_merged": {1, 2},
        "step3_rules": ["be + lie → belie", "va + ble → vable"],
        "ids": ["#359", "#32898", "#24694"],
    },
}

LANG_TAX_TOKENS = {
    "en": ["How", "·does", "·artificial", "·intelligence", "·work", "?"],  # 6 tokens
    "de": ["Wie", "·funktion", "iert", "·k", "ünst", "liche", "·Int", "ell", "igen", "z", "?"],  # 11 tokens
}

STRAWBERRY_TOKENS = [
    ("Str", "#2645"),
    ("aw", "#675"),
    ("berry", "#15717"),
]

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Daten",
        "title": "Tokenisierung",
        "subtitle": "Wie KI-Modelle Text in Zahlenbausteine zerlegen",
        # Act 1
        "ch1": "01  ·  Vom Satz zu Zahlen",
        "act1_input_lbl": "Eingabetext",
        "act1_sentence": "KI lernt aus Text.",
        "act1_tokens_lbl": "Tokens",
        "act1_ids_lbl": "Token-IDs",
        "act1_space_note": "«·» = Leerzeichen gehört oft zum nächsten Token",
        "vo1": (
            "Bevor ein Sprachmodell auch nur ein Wort versteht, passiert ein entscheidender erster Schritt: "
            "Der Text wird in kleine Bausteine zerschnitten – sogenannte Tokens."
        ),
        "vo2": (
            "Computer können keine Buchstaben lesen, sondern nur mit Zahlen rechnen. "
            "Darum bekommt jedes Token eine eindeutige Nummer aus dem Wörterbuch des Modells – seine Token-ID."
        ),
        # Act 2
        "ch2": "02  ·  Buchstaben, Wörter oder Teile?",
        "act2_word": "Programmieren",
        "ext1_title": "Einzelne Zeichen",
        "ext1_stat": "13 Tokens",
        "ext1_vocab_lbl": "Wörterbuch",
        "ext1_vocab_val": "winzig (~100)",
        "ext1_seq_lbl": "Textlänge",
        "ext1_seq_val": "extrem lang!",
        "ext2_title": "Ganze Wörter",
        "ext2_variants": "Programmiert · Programmierer · <UNK>",
        "ext2_vocab_lbl": "Wörterbuch",
        "ext2_vocab_val": "500'000+ (riesig!)",
        "ext2_seq_lbl": "Unbekanntes",
        "ext2_seq_val": "scheitert oft!",
        "bpe_title": "Goldene Mitte: Wortteile (BPE)",
        "bpe_badge": "3 Tokens  ·  ~100k Vokabular  ·  kein <UNK>",
        "bpe_part1": "Program",
        "bpe_part2": "m",
        "bpe_part3": "ieren",
        "vo3": (
            "Aber wo genau schneidet man? Zerlegt man jeden einzelnen Buchstaben, werden Texte viel zu lang. "
            "Speichert man jedes ganze Wort, explodiert das Wörterbuch – und neue Wörter bleiben unbekannt."
        ),
        "vo4": (
            "Die Lösung liegt dazwischen: Wortteile mit Byte Pair Encoding, kurz BPE. "
            "Häufige Bausteine bleiben ganz, längere Wörter wie Programmieren werden geschickt aufgeteilt."
        ),
        # Act 3
        "ch3": "03  ·  Wie BPE Bausteine lernt",
        "bpe_stage_0": "Start: 12 einzelne Zeichen",
        "bpe_stage_1": "Runde 1: Häufige Paare verschmelzen",
        "bpe_stage_2": "Runde 2: Nächste Paare kombinieren",
        "bpe_stage_3": "Ergebnis: 4 Tokens → Token-IDs",
        "bpe_log_title": "BPE-Regeln (häufigste Paare)",
        "bpe_count_tpl": "{n} Bausteine",
        "bpe_final_count": "4 Tokens",
        "bpe_out_lbl": "Eingabe fürs Modell:",
        "bpe_out_vec": "[ 64505,  613,  2658,  616 ]",
        "vo5": (
            "Schauen wir BPE beim Arbeiten zu – am Wort Sprachmodell. "
            "Zu Beginn besteht es einfach aus zwölf einzelnen Buchstaben."
        ),
        "vo6": (
            "In jeder Runde sucht der Algorithmus die häufigsten Nachbarpaare im Trainingsmaterial "
            "und verschmilzt sie zu einem neuen Baustein: c und h werden ch, l und l werden ll – "
            "und in der nächsten Runde entstehen grössere Stücke."
        ),
        "vo7": (
            "Nach wenigen Schritten bleiben genau vier vertraute Tokens übrig: "
            "Spr, ach, mod und ell – und jedes erhält direkt seine Zahl aus dem Vokabular."
        ),
        # Act 4
        "ch4": "04  ·  Zwei Überraschungen",
        "tax_title": "Die Sprachen-Steuer",
        "tax_en_lbl": "Englisch",
        "tax_de_lbl": "Deutsch",
        "tax_en_cnt": "6 Tokens",
        "tax_de_cnt": "11 Tokens",
        "tax_ratio": "≈ 1.8× mehr Tokens auf Deutsch",
        "tax_note": "Mehr Tokens = langsamer & teurer",
        "quirk_title": "Das «Strawberry»-Rätsel",
        "quirk_q": "Wie viele «r» stecken in Strawberry?",
        "quirk_human": "Mensch sieht Buchstaben → 3 × r",
        "quirk_llm": "Modell sieht nur 3 Zahlen:",
        "quirk_blind": "Keine einzelnen Buchstaben sichtbar!",
        "vo8": (
            "Diese Technik hat zwei spannende Folgen. Erstens: Weil viele Modelle vor allem auf Englisch trainiert wurden, "
            "braucht derselbe Satz auf Deutsch fast doppelt so viele Tokens – das kostet Rechenzeit und Geld."
        ),
        "vo9": (
            "Zweitens: Warum verzählen sich Sprachmodelle bei «Wie viele r hat Strawberry»? "
            "Weil das Modell gar keine Buchstaben sieht, sondern nur drei fertige Token-Nummern."
        ),
        # Act 5
        "ch5": "05  ·  Bereit für das Modell",
        "pipe_1": "Text",
        "pipe_2": "Tokens",
        "pipe_3": "Token-IDs",
        "pipe_4": "Embeddings",
        "pipe_next": "Nächste Station →",
        "cta_title": "Probier den Live-Tokenizer oben selbst aus",
        "cta_sub": "Tipp eigene Sätze, zusammengesetzte Wörter oder «Strawberry» ein.",
        "vo10": (
            "Erst diese Zahlen wandern weiter in den nächsten Schritt – zu den Embeddings, "
            "die ihnen Bedeutung geben."
        ),
        "vo11": (
            "Probier den echten Tokenizer oben gleich selbst aus: "
            "Tipp einen eigenen Satz ein, teste lange Wörter oder «Strawberry» – und schau zu, wo geschnitten wird."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Data",
        "title": "Tokenization",
        "subtitle": "How AI models slice text into numbered pieces",
        # Act 1
        "ch1": "01  ·  From Text to Numbers",
        "act1_input_lbl": "Input text",
        "act1_sentence": "AI learns from text.",
        "act1_tokens_lbl": "Tokens",
        "act1_ids_lbl": "Token IDs",
        "act1_space_note": "“·” = spaces often attach to the next token",
        "vo1": (
            "Before a language model understands a single word, one crucial step happens first: "
            "it slices your text into small building blocks called tokens."
        ),
        "vo2": (
            "Computers can't read letters — they only calculate with numbers. "
            "So every token gets a unique number from the model's vocabulary: its token ID."
        ),
        # Act 2
        "ch2": "02  ·  Characters, Words, or Subwords?",
        "act2_word": "understandable",
        "ext1_title": "Single Characters",
        "ext1_stat": "14 tokens",
        "ext1_vocab_lbl": "Vocabulary",
        "ext1_vocab_val": "tiny (~100)",
        "ext1_seq_lbl": "Sequence",
        "ext1_seq_val": "way too long!",
        "ext2_title": "Whole Words",
        "ext2_variants": "understand · understood · <UNK>",
        "ext2_vocab_lbl": "Vocabulary",
        "ext2_vocab_val": "500,000+ (huge!)",
        "ext2_seq_lbl": "New words",
        "ext2_seq_val": "fails often!",
        "bpe_title": "Sweet Spot: Subwords (BPE)",
        "bpe_badge": "3 tokens  ·  ~100k vocab  ·  zero <UNK>",
        "bpe_part1": "under",
        "bpe_part2": "stand",
        "bpe_part3": "able",
        "vo3": (
            "But where should you cut? Split into single letters, and every sentence becomes far too long. "
            "Store every whole word, and the dictionary explodes — while rare words stay unknown."
        ),
        "vo4": (
            "The sweet spot lies in between: subwords learned with Byte Pair Encoding, or BPE. "
            "Common chunks stay whole, while longer words split cleanly into reusable pieces."
        ),
        # Act 3
        "ch3": "03  ·  How BPE Builds Tokens",
        "bpe_stage_0": "Start: 12 single characters",
        "bpe_stage_1": "Pass 1: Merge frequent pairs",
        "bpe_stage_2": "Pass 2: Combine larger chunks",
        "bpe_stage_3": "Result: 3 tokens → Token IDs",
        "bpe_log_title": "BPE Merge Rules (most frequent pairs)",
        "bpe_count_tpl": "{n} pieces",
        "bpe_final_count": "3 tokens",
        "bpe_out_lbl": "Input to the model:",
        "bpe_out_vec": "[ 359,  32898,  24694 ]",
        "vo5": (
            "Let's watch BPE in action on the word unbelievable. "
            "At the start, it's simply twelve individual characters."
        ),
        "vo6": (
            "In each pass, the algorithm finds the most frequent neighboring pairs across its training data "
            "and merges them into a single piece — step by step, small pairs grow into familiar word parts."
        ),
        "vo7": (
            "After just a few merges, three clean tokens remain: "
            "un, belie, and vable — each mapped straight to its vocabulary ID."
        ),
        # Act 4
        "ch4": "04  ·  Two Surprising Quirks",
        "tax_title": "The Language Tax",
        "tax_en_lbl": "English",
        "tax_de_lbl": "German",
        "tax_en_cnt": "6 tokens",
        "tax_de_cnt": "11 tokens",
        "tax_ratio": "≈ 1.8× more tokens in German",
        "tax_note": "More tokens = slower & pricier",
        "quirk_title": "The “Strawberry” Quirk",
        "quirk_q": "How many ‘r’s are in Strawberry?",
        "quirk_human": "Humans see letters → 3 × r",
        "quirk_llm": "Model only sees 3 numbers:",
        "quirk_blind": "Individual letters are hidden!",
        "vo8": (
            "This design leads to two surprising quirks. First, because most training data is English, "
            "the exact same sentence in German takes nearly twice as many tokens — costing more time and compute."
        ),
        "vo9": (
            "Second, why do language models stumble when counting the r's in strawberry? "
            "Because the model never sees individual letters — only three opaque token IDs."
        ),
        # Act 5
        "ch5": "05  ·  Ready for the Model",
        "pipe_1": "Text",
        "pipe_2": "Tokens",
        "pipe_3": "Token IDs",
        "pipe_4": "Embeddings",
        "pipe_next": "Next station →",
        "cta_title": "Try the live tokenizer right above",
        "cta_sub": "Type your own sentences, compound words, or “Strawberry”.",
        "vo10": (
            "Once text becomes token IDs, those numbers flow into the next stage — embeddings, "
            "where numbers start carrying meaning."
        ),
        "vo11": (
            "Try the real tokenizer right above: "
            "type your own sentence, test long compound words or strawberry, and see exactly where it cuts."
        ),
    },
}


def make_token_chip(
    text: str,
    accent: str,
    font_size: float = 24,
    pad_x: float = 0.24,
    pad_y: float = 0.16,
    height: float | None = None,
    min_width: float = 0.48,
    filled_tint: float = 0.16,
) -> VGroup:
    """Color-coded mono token pill matching behind-ai's interactive tokenizer."""
    txt = mono(text, font_size=font_size, color=THEME.fg, weight="SEMIBOLD")
    w = max(min_width, txt.width + 2 * pad_x)
    h = height if height is not None else (txt.height + 2 * pad_y)
    box = RoundedRectangle(
        width=w,
        height=h,
        corner_radius=0.14,
        fill_color=accent,
        fill_opacity=filled_tint,
        stroke_color=accent,
        stroke_width=2.0,
    )
    txt.move_to(box.get_center())
    box.set_z_index(0)
    txt.set_z_index(2)
    return VGroup(box, txt)


def make_id_chip(
    id_str: str,
    accent: str,
    font_size: float = 19,
    min_width: float = 0.85,
) -> VGroup:
    """Subtle mono Token-ID chip below a token pill."""
    txt = mono(id_str, font_size=font_size, color=accent, weight="SEMIBOLD")
    box = RoundedRectangle(
        width=max(min_width, txt.width + 0.38),
        height=0.48,
        corner_radius=0.11,
        fill_color=THEME.muted,
        fill_opacity=0.95,
        stroke_color=THEME.border,
        stroke_width=1.5,
    )
    txt.move_to(box.get_center())
    box.set_z_index(0)
    txt.set_z_index(2)
    return VGroup(box, txt)


def make_mini_bar(
    label: str,
    value_text: str,
    ratio: float,
    color: str,
    bar_width: float = 4.6,
) -> VGroup:
    """Horizontal metric gauge bar with label on left and value on right."""
    lbl = body(label, font_size=15, color=THEME.muted_fg, weight="MEDIUM")
    val = mono(value_text, font_size=14, color=color, weight="SEMIBOLD")
    track = RoundedRectangle(
        width=bar_width,
        height=0.16,
        corner_radius=0.08,
        fill_color=THEME.muted,
        fill_opacity=1.0,
        stroke_width=0,
    )
    fill = RoundedRectangle(
        width=max(0.2, bar_width * ratio),
        height=0.16,
        corner_radius=0.08,
        fill_color=color,
        fill_opacity=1.0,
        stroke_width=0,
    )
    fill.align_to(track, LEFT)
    lbl.next_to(track, UP, buff=0.1, aligned_edge=LEFT)
    val.next_to(track, UP, buff=0.1, aligned_edge=RIGHT)
    return VGroup(lbl, val, track, fill)


class TokenizationExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /tokenization (~1:35–1:50)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_slicing()
        self._act2_extremes_vs_bpe()
        self._act3_bpe_merges()
        self._act4_language_tax_and_quirk()
        self._act5_pipeline_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Slicing a sentence into Tokens & Token IDs
    # ------------------------------------------------------------------
    def _act1_title_and_slicing(self) -> None:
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

        # Top input bar mimicking behind-ai.ch/tokenization
        sent_txt = mono(self.t("act1_sentence"), font_size=30, color=THEME.fg, weight="MEDIUM")
        sent_card = ui_card(
            width=max(7.6, sent_txt.width + 1.4),
            height=1.05,
            corner_radius=0.2,
            stroke_color=THEME.border,
            stroke_width=1.8,
        )
        sent_card.move_to(UP * 1.72)
        sent_txt.move_to(sent_card.get_center())
        input_lbl = kicker(self.t("act1_input_lbl"), color=THEME.muted_fg).scale(0.8)
        input_lbl.next_to(sent_card, UP, buff=0.14, aligned_edge=LEFT)
        input_group = VGroup(input_lbl, sent_card, sent_txt)

        # Build color-coded token pills + arrows + ID pills
        palette = [THEME.chart_1, THEME.chart_2, THEME.chart_3, THEME.chart_4, THEME.chart_5, THEME.chart_6]
        token_specs = ACT1_TOKENS[self.lang]
        tok_chips = VGroup()
        for idx, (tok_str, _id_str) in enumerate(token_specs):
            col = palette[idx % len(palette)]
            chip = make_token_chip(tok_str, col, font_size=26, pad_x=0.28, height=0.78, min_width=0.68)
            tok_chips.add(chip)
        tok_chips.arrange(RIGHT, buff=0.22)
        tok_chips.move_to(UP * 0.05)

        # Vertical slice arrow from input card to tokens
        slice_arrow = Arrow(
            sent_card.get_bottom() + DOWN * 0.04,
            tok_chips.get_top() + UP * 0.06,
            buff=0.08,
            color=THEME.primary,
            stroke_width=2.8,
            tip_length=0.18,
        )
        tok_row_lbl = kicker(self.t("act1_tokens_lbl"), color=THEME.primary).scale(0.78)
        tok_row_lbl.next_to(tok_chips, UP, buff=0.16, aligned_edge=LEFT)

        id_chips = VGroup()
        id_arrows = VGroup()
        for idx, (_tok_str, id_str) in enumerate(token_specs):
            col = palette[idx % len(palette)]
            ic = make_id_chip(id_str, col, font_size=20, min_width=max(0.72, tok_chips[idx].width))
            ic.next_to(tok_chips[idx], DOWN, buff=0.72)
            arr = Arrow(
                tok_chips[idx].get_bottom(),
                ic.get_top(),
                buff=0.1,
                color=THEME.border,
                stroke_width=2.0,
                tip_length=0.14,
            )
            id_chips.add(ic)
            id_arrows.add(arr)

        id_row_lbl = kicker(self.t("act1_ids_lbl"), color=THEME.muted_fg).scale(0.78)
        id_row_lbl.next_to(id_chips, DOWN, buff=0.18, aligned_edge=LEFT)

        space_note_txt = body(self.t("act1_space_note"), font_size=17, color=THEME.muted_fg)
        space_note_box = ui_card(
            width=space_note_txt.width + 0.65,
            height=0.56,
            corner_radius=0.14,
            stroke_color=THEME.border,
            stroke_width=1.2,
        )
        space_note_box.move_to(DOWN * 2.55)
        space_note_txt.move_to(space_note_box.get_center())
        space_note = VGroup(space_note_box, space_note_txt)

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.25),
                FadeIn(self.chapter),
                run_time=0.7,
            )
            self.play(FadeIn(input_group, shift=UP * 0.2), run_time=0.75)
            self.wait(0.4)
            self.play(GrowArrow(slice_arrow), FadeIn(tok_row_lbl), run_time=0.55)
            self.play(
                LaggedStart(
                    *[FadeIn(c, shift=DOWN * 0.2) for c in tok_chips],
                    lag_ratio=0.14,
                ),
                run_time=1.35,
            )

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                LaggedStart(
                    *[FadeIn(id_arrows[i], id_chips[i], shift=DOWN * 0.15) for i in range(len(id_chips))],
                    lag_ratio=0.13,
                ),
                FadeIn(id_row_lbl),
                run_time=1.55,
            )
            self.wait(0.35)
            self.play(FadeIn(space_note, shift=UP * 0.15), run_time=0.65)
            self.play(
                LaggedStart(
                    *[Indicate(c, color=THEME.primary, scale_factor=1.06) for c in id_chips],
                    lag_ratio=0.08,
                ),
                run_time=1.0,
            )

        self._act1_objects = VGroup(
            input_group, slice_arrow, tok_row_lbl, tok_chips, id_arrows, id_chips, id_row_lbl, space_note
        )

    # ------------------------------------------------------------------
    # ACT 2: Two Bad Extremes (Characters vs Whole Words) -> Subword BPE
    # ------------------------------------------------------------------
    def _act2_extremes_vs_bpe(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        card_w = 5.65
        card_h = 3.05

        # ---- Left Card: Character-level (too many tiny fragments) ----
        left_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.chart_8, stroke_width=1.7)
        left_card.move_to(LEFT * 3.08 + UP * 1.15)

        l_dot = Dot(radius=0.07, color=THEME.chart_8)
        l_title = heading(self.t("ext1_title"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        l_title.next_to(l_dot, RIGHT, buff=0.12)
        l_hdr = VGroup(l_dot, l_title)
        l_hdr.next_to(left_card.get_top(), DOWN, buff=0.22).align_to(left_card.get_left(), LEFT).shift(RIGHT * 0.28)

        l_stat = mono(self.t("ext1_stat"), font_size=15, color=THEME.chart_8, weight="BOLD")
        l_stat.align_to(left_card.get_right(), RIGHT).shift(LEFT * 0.28).set_y(l_hdr.get_y())

        l_div = Line(
            left_card.get_left() + RIGHT * 0.28,
            left_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.1,
        )
        l_div.set_y(l_hdr.get_bottom()[1] - 0.16)
        l_div.set_x(left_card.get_x())

        # Character tiles
        chars_group = VGroup()
        for ch in self.t("act2_word"):
            ct = mono(ch, font_size=15, color=THEME.fg, weight="SEMIBOLD")
            cb = RoundedRectangle(
                width=0.31,
                height=0.40,
                corner_radius=0.07,
                fill_color=THEME.chart_8,
                fill_opacity=0.16,
                stroke_color=THEME.chart_8,
                stroke_width=1.3,
            )
            ct.move_to(cb.get_center())
            chars_group.add(VGroup(cb, ct))
        chars_group.arrange(RIGHT, buff=0.05)
        if chars_group.width > card_w - 0.52:
            chars_group.scale_to_fit_width(card_w - 0.52)
        chars_group.next_to(l_div, DOWN, buff=0.24).set_x(left_card.get_x())

        l_bar1 = make_mini_bar(self.t("ext1_vocab_lbl"), self.t("ext1_vocab_val"), 0.14, THEME.chart_2, bar_width=5.0)
        l_bar2 = make_mini_bar(self.t("ext1_seq_lbl"), self.t("ext1_seq_val"), 0.96, THEME.chart_8, bar_width=5.0)
        l_bars = VGroup(l_bar1, l_bar2).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        l_bars.next_to(chars_group, DOWN, buff=0.28).set_x(left_card.get_x())

        left_group = VGroup(left_card, l_hdr, l_stat, l_div, chars_group, l_bars)

        # ---- Right Card: Whole-word level (exploding dictionary) ----
        right_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.chart_3, stroke_width=1.7)
        right_card.move_to(RIGHT * 3.08 + UP * 1.15)

        r_dot = Dot(radius=0.07, color=THEME.chart_3)
        r_title = heading(self.t("ext2_title"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        r_title.next_to(r_dot, RIGHT, buff=0.12)
        r_hdr = VGroup(r_dot, r_title)
        r_hdr.next_to(right_card.get_top(), DOWN, buff=0.22).align_to(right_card.get_left(), LEFT).shift(RIGHT * 0.28)

        r_div = Line(
            right_card.get_left() + RIGHT * 0.28,
            right_card.get_right() + LEFT * 0.28,
            color=THEME.border,
            stroke_width=1.1,
        )
        r_div.set_y(r_hdr.get_bottom()[1] - 0.16)
        r_div.set_x(right_card.get_x())

        word_chip = make_token_chip(self.t("act2_word"), THEME.chart_3, font_size=17, pad_x=0.2, height=0.42)
        variants_txt = mono(self.t("ext2_variants"), font_size=13, color=THEME.muted_fg)
        word_row = VGroup(word_chip, variants_txt).arrange(RIGHT, buff=0.16)
        if word_row.width > card_w - 0.52:
            word_row.scale_to_fit_width(card_w - 0.52)
        word_row.next_to(r_div, DOWN, buff=0.22).set_x(right_card.get_x())

        r_bar1 = make_mini_bar(self.t("ext2_vocab_lbl"), self.t("ext2_vocab_val"), 0.98, THEME.chart_8, bar_width=5.0)
        r_bar2 = make_mini_bar(self.t("ext2_seq_lbl"), self.t("ext2_seq_val"), 0.85, THEME.chart_3, bar_width=5.0)
        r_bars = VGroup(r_bar1, r_bar2).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        r_bars.next_to(word_row, DOWN, buff=0.28).set_x(right_card.get_x())

        right_group = VGroup(right_card, r_hdr, r_div, word_row, r_bars)

        # ---- Bottom Center Card: Golden Middle (Subword BPE) ----
        bpe_card = ui_card(width=11.82, height=2.25, stroke_color=THEME.primary, stroke_width=2.2)
        bpe_card.move_to(DOWN * 1.88)

        b_dot = Dot(radius=0.08, color=THEME.primary)
        b_title = heading(self.t("bpe_title"), font_size=22, color=THEME.primary, weight="BOLD")
        b_title.next_to(b_dot, RIGHT, buff=0.12)
        b_hdr = VGroup(b_dot, b_title)
        b_hdr.next_to(bpe_card.get_top(), DOWN, buff=0.22).align_to(bpe_card.get_left(), LEFT).shift(RIGHT * 0.34)

        b_badge_txt = mono(self.t("bpe_badge"), font_size=15, color=THEME.chart_2, weight="SEMIBOLD")
        b_badge_box = RoundedRectangle(
            width=b_badge_txt.width + 0.42,
            height=0.40,
            corner_radius=0.12,
            fill_color=THEME.chart_2,
            fill_opacity=0.14,
            stroke_color=THEME.chart_2,
            stroke_width=1.4,
        )
        b_badge_txt.move_to(b_badge_box.get_center())
        b_badge = VGroup(b_badge_box, b_badge_txt)
        b_badge.align_to(bpe_card.get_right(), RIGHT).shift(LEFT * 0.34).set_y(b_hdr.get_y())

        b_div = Line(
            bpe_card.get_left() + RIGHT * 0.34,
            bpe_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.1,
        )
        b_div.set_y(b_hdr.get_bottom()[1] - 0.16)
        b_div.set_x(bpe_card.get_x())

        # Word -> 3 colorful BPE tokens
        src_word = word_pill(self.t("act2_word"), accent=THEME.muted_fg, font_size=22, pad_x=0.3, pad_y=0.15)
        bpe_arrow = Arrow(LEFT * 0.45, RIGHT * 0.45, color=THEME.primary, stroke_width=3.0, tip_length=0.18)
        p1 = make_token_chip(self.t("bpe_part1"), THEME.chart_1, font_size=24, pad_x=0.28, height=0.68)
        p2 = make_token_chip(self.t("bpe_part2"), THEME.chart_2, font_size=24, pad_x=0.26, height=0.68)
        p3 = make_token_chip(self.t("bpe_part3"), THEME.chart_4, font_size=24, pad_x=0.28, height=0.68)
        plus1 = heading("+", font_size=22, color=THEME.muted_fg)
        plus2 = heading("+", font_size=22, color=THEME.muted_fg)
        bpe_demo = VGroup(src_word, bpe_arrow, p1, plus1, p2, plus2, p3).arrange(RIGHT, buff=0.22)
        bpe_demo.next_to(b_div, DOWN, buff=0.32).set_x(bpe_card.get_x())

        bpe_group = VGroup(bpe_card, b_hdr, b_badge, b_div, bpe_demo)

        with self.speak(self.t("vo3"), pad_after=0.35):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(left_card, l_hdr, l_stat, l_div, shift=UP * 0.15), run_time=0.6)
            self.play(
                LaggedStart(*[FadeIn(c, scale=0.8) for c in chars_group], lag_ratio=0.04),
                FadeIn(l_bars),
                run_time=1.35,
            )
            self.wait(0.35)
            self.play(FadeIn(right_group, shift=LEFT * 0.2), run_time=1.0)

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(
                left_group.animate.set_opacity(0.45),
                right_group.animate.set_opacity(0.45),
                FadeIn(bpe_card, b_hdr, b_div, shift=UP * 0.2),
                run_time=0.8,
            )
            self.play(FadeIn(src_word, shift=RIGHT * 0.15), GrowArrow(bpe_arrow), run_time=0.7)
            self.play(
                LaggedStart(
                    FadeIn(p1, shift=UP * 0.15),
                    FadeIn(plus1),
                    FadeIn(p2, shift=UP * 0.15),
                    FadeIn(plus2),
                    FadeIn(p3, shift=UP * 0.15),
                    lag_ratio=0.14,
                ),
                run_time=1.25,
            )
            self.play(FadeIn(b_badge, shift=LEFT * 0.15), run_time=0.6)

        self._act2_objects = VGroup(left_group, right_group, bpe_group)

    # ------------------------------------------------------------------
    # ACT 3: Step-by-Step Animated BPE Merges -> Colored Pills + IDs
    #        (Visual Peak / Poster Frame!)
    # ------------------------------------------------------------------
    def _act3_bpe_merges(self) -> None:
        new_chapter = top_bar(self.t("ch3"))
        spec = BPE_DATA[self.lang]
        palette = [THEME.chart_1, THEME.chart_2, THEME.chart_3, THEME.chart_4, THEME.chart_5]

        # Top stage indicator + piece counter pill
        stage_lbl = heading(self.t("bpe_stage_0"), font_size=26, color=THEME.fg, weight="SEMIBOLD")
        stage_lbl.move_to(UP * 2.22 + LEFT * 1.15)

        def make_count_badge(text: str, col: str) -> VGroup:
            t = mono(text, font_size=18, color=col, weight="BOLD")
            b = RoundedRectangle(
                width=t.width + 0.48,
                height=0.52,
                corner_radius=0.15,
                fill_color=col,
                fill_opacity=0.16,
                stroke_color=col,
                stroke_width=1.8,
            )
            t.move_to(b.get_center())
            return VGroup(b, t)

        count_badge = make_count_badge(self.t("bpe_count_tpl").format(n=len(spec["step0"])), THEME.muted_fg)
        count_badge.move_to(UP * 2.22 + RIGHT * 4.2)

        def build_token_row(
            items: list[str],
            highlight_idx: set[int] | None = None,
            final_colors: bool = False,
            y_pos: float = 0.72,
        ) -> VGroup:
            row = VGroup()
            for i, tok in enumerate(items):
                if final_colors:
                    col = palette[i % len(palette)]
                    chip = make_token_chip(
                        tok, col, font_size=34, pad_x=0.42, height=0.98, min_width=1.15, filled_tint=0.22
                    )
                elif highlight_idx and i in highlight_idx:
                    chip = make_token_chip(
                        tok, THEME.primary, font_size=27, pad_x=0.24, height=0.84, min_width=0.68, filled_tint=0.20
                    )
                else:
                    chip = make_token_chip(
                        tok, THEME.border, font_size=26, pad_x=0.18, height=0.80, min_width=0.62, filled_tint=0.06
                    )
                row.add(chip)
            row.arrange(RIGHT, buff=0.34 if final_colors else 0.16)
            if row.width > 11.4:
                row.scale_to_fit_width(11.4)
            row.move_to(UP * y_pos)
            return row

        row0 = build_token_row(spec["step0"], y_pos=0.85)
        row1 = build_token_row(spec["step1"], highlight_idx=spec["step1_merged"], y_pos=0.85)
        row2 = build_token_row(spec["step2"], highlight_idx=spec["step2_merged"], y_pos=0.85)
        row3 = build_token_row(spec["step3"], final_colors=True, y_pos=0.72)

        # Merge rules log card at bottom
        log_card = ui_card(width=11.4, height=1.82, stroke_color=THEME.border, stroke_width=1.6)
        log_card.move_to(DOWN * 2.02)
        log_title = kicker(self.t("bpe_log_title"), color=THEME.primary).scale(0.85)
        log_title.next_to(log_card.get_top(), DOWN, buff=0.22).align_to(log_card.get_left(), LEFT).shift(RIGHT * 0.35)
        log_div = Line(
            log_card.get_left() + RIGHT * 0.35,
            log_card.get_right() + LEFT * 0.35,
            color=THEME.border,
            stroke_width=1.1,
        )
        log_div.set_y(log_title.get_bottom()[1] - 0.16)
        log_div.set_x(log_card.get_x())

        def make_rule_pills(rules: list[str], col: str) -> VGroup:
            grp = VGroup()
            for r in rules:
                rt = mono(r, font_size=18, color=col, weight="SEMIBOLD")
                rb = RoundedRectangle(
                    width=rt.width + 0.38,
                    height=0.52,
                    corner_radius=0.12,
                    fill_color=col,
                    fill_opacity=0.13,
                    stroke_color=col,
                    stroke_width=1.5,
                )
                rt.move_to(rb.get_center())
                grp.add(VGroup(rb, rt))
            grp.arrange(RIGHT, buff=0.22)
            if grp.width > 10.6:
                grp.scale_to_fit_width(10.6)
            grp.next_to(log_div, DOWN, buff=0.32).set_x(log_card.get_x())
            return grp

        rules1 = make_rule_pills(spec["step1_rules"], THEME.primary)
        rules2 = make_rule_pills(spec["step2_rules"], THEME.chart_2)
        rules3 = make_rule_pills(spec["step3_rules"], THEME.chart_3)

        # Curved merge brackets under pairs for Pass 1 (visual 3B1B flair!)
        def pair_arcs(row: VGroup, pair_starts: list[int], col: str) -> VGroup:
            arcs = VGroup()
            for idx in pair_starts:
                if idx + 1 < len(row):
                    p_left = row[idx].get_bottom() + DOWN * 0.08
                    p_right = row[idx + 1].get_bottom() + DOWN * 0.08
                    arc = ArcBetweenPoints(p_left, p_right, angle=0.85, color=col, stroke_width=2.6)
                    arcs.add(arc)
            return arcs

        pass1_starts = [1, 4, 10] if self.lang == "de" else [0, 2, 5, 7, 10]
        pass2_starts = [0, 4, 7] if self.lang == "de" else [2, 5]
        arcs1 = pair_arcs(row0, pass1_starts, THEME.primary)
        arcs2 = pair_arcs(row1, pass2_starts, THEME.chart_2)

        # Final Token IDs underneath row3 (for Peak visual!)
        final_id_chips = VGroup()
        final_arrows = VGroup()
        for i, id_str in enumerate(spec["ids"]):
            col = palette[i % len(palette)]
            ic = make_id_chip(id_str, col, font_size=23, min_width=max(1.3, row3[i].width))
            ic.next_to(row3[i], DOWN, buff=0.72)
            arr = Arrow(
                row3[i].get_bottom(),
                ic.get_top(),
                buff=0.1,
                color=col,
                stroke_width=2.6,
                tip_length=0.17,
            )
            final_id_chips.add(ic)
            final_arrows.add(arr)

        # Bottom summary strip for strong poster composition
        out_word = mono(f'"{spec["word"]}"', font_size=21, color=THEME.fg, weight="SEMIBOLD")
        out_arr = heading("→", font_size=22, color=THEME.primary)
        out_lbl = body(self.t("bpe_out_lbl"), font_size=18, color=THEME.muted_fg, weight="MEDIUM")
        out_vec = mono(self.t("bpe_out_vec"), font_size=21, color=THEME.primary, weight="BOLD")
        out_inner = VGroup(out_word, out_arr, out_lbl, out_vec).arrange(RIGHT, buff=0.24)
        out_box = ui_card(
            width=max(10.2, out_inner.width + 0.9),
            height=0.86,
            corner_radius=0.18,
            stroke_color=THEME.primary,
            stroke_width=1.7,
        )
        out_box.move_to(DOWN * 2.15)
        out_inner.move_to(out_box.get_center())
        out_strip = VGroup(out_box, out_inner)

        # ---- Cue vo5: Introduce word & 12 characters ----
        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(stage_lbl, shift=DOWN * 0.15),
                FadeIn(count_badge, shift=LEFT * 0.15),
                FadeIn(log_card, log_title, log_div, shift=UP * 0.15),
                run_time=0.75,
            )
            self.play(
                LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in row0], lag_ratio=0.05),
                run_time=1.35,
            )

        # ---- Cue vo6: Pass 1 & Pass 2 animated BPE merges ----
        stage1_lbl = heading(self.t("bpe_stage_1"), font_size=26, color=THEME.primary, weight="SEMIBOLD").move_to(
            stage_lbl.get_center()
        )
        count1 = make_count_badge(self.t("bpe_count_tpl").format(n=len(spec["step1"])), THEME.primary).move_to(
            count_badge.get_center()
        )
        stage2_lbl = heading(self.t("bpe_stage_2"), font_size=26, color=THEME.chart_2, weight="SEMIBOLD").move_to(
            stage_lbl.get_center()
        )
        count2 = make_count_badge(self.t("bpe_count_tpl").format(n=len(spec["step2"])), THEME.chart_2).move_to(
            count_badge.get_center()
        )

        with self.speak(self.t("vo6"), pad_after=0.35):
            self.play(
                Create(arcs1),
                FadeIn(rules1, shift=UP * 0.12),
                ReplacementTransform(stage_lbl, stage1_lbl),
                run_time=1.1,
            )
            self.wait(0.45)
            self.play(
                FadeOut(arcs1),
                ReplacementTransform(row0, row1),
                ReplacementTransform(count_badge, count1),
                run_time=1.15,
                rate_func=smooth,
            )
            self.wait(0.65)
            self.play(
                FadeOut(rules1, shift=UP * 0.1),
                Create(arcs2),
                FadeIn(rules2, shift=UP * 0.15),
                ReplacementTransform(stage1_lbl, stage2_lbl),
                run_time=0.95,
            )
            self.wait(0.45)
            self.play(
                FadeOut(arcs2),
                ReplacementTransform(row1, row2),
                ReplacementTransform(count1, count2),
                run_time=1.15,
                rate_func=smooth,
            )

        # ---- Cue vo7: Final BPE tokens + color coding + Token IDs ----
        stage3_lbl = heading(self.t("bpe_stage_3"), font_size=26, color=THEME.fg, weight="SEMIBOLD").move_to(
            stage2_lbl.get_center()
        )
        count3 = make_count_badge(self.t("bpe_final_count"), THEME.chart_2).move_to(count2.get_center())

        with self.speak(self.t("vo7"), pad_after=0.65):
            self.play(
                FadeOut(rules2, shift=UP * 0.1),
                FadeIn(rules3, shift=UP * 0.15),
                ReplacementTransform(stage2_lbl, stage3_lbl),
                run_time=0.75,
            )
            self.play(
                ReplacementTransform(row2, row3),
                ReplacementTransform(count2, count3),
                run_time=1.05,
                rate_func=smooth,
            )
            self.play(
                FadeOut(log_card, log_title, log_div, rules3, shift=DOWN * 0.2),
                run_time=0.55,
            )
            self.play(
                LaggedStart(
                    *[FadeIn(final_arrows[i], final_id_chips[i], shift=DOWN * 0.18) for i in range(len(final_id_chips))],
                    lag_ratio=0.16,
                ),
                run_time=1.25,
            )
            self.play(FadeIn(out_strip, shift=UP * 0.18), run_time=0.7)
            self.play(
                LaggedStart(
                    *[Indicate(c, color=THEME.primary, scale_factor=1.05) for c in row3],
                    lag_ratio=0.12,
                ),
                run_time=1.0,
            )

        self._act3_objects = VGroup(stage3_lbl, count3, row3, final_arrows, final_id_chips, out_strip)

    # ------------------------------------------------------------------
    # ACT 4: Language Tax (EN vs DE) & "Strawberry" Letter-Counting Quirk
    # ------------------------------------------------------------------
    def _act4_language_tax_and_quirk(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        card_w = 5.72
        card_h = 5.15

        # ---- Left Card: Language Tax ----
        tax_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.border, stroke_width=1.7)
        tax_card.move_to(LEFT * 3.06 + DOWN * 0.18)

        t_dot = Dot(radius=0.075, color=THEME.chart_3)
        t_title = heading(self.t("tax_title"), font_size=22, color=THEME.fg, weight="BOLD")
        t_title.next_to(t_dot, RIGHT, buff=0.12)
        t_hdr = VGroup(t_dot, t_title)
        t_hdr.next_to(tax_card.get_top(), DOWN, buff=0.28).align_to(tax_card.get_left(), LEFT).shift(RIGHT * 0.3)

        t_div = Line(
            tax_card.get_left() + RIGHT * 0.3,
            tax_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.1,
        )
        t_div.set_y(t_hdr.get_bottom()[1] - 0.18)
        t_div.set_x(tax_card.get_x())

        # EN section
        en_lbl = heading(self.t("tax_en_lbl"), font_size=18, color=THEME.chart_2, weight="SEMIBOLD")
        en_cnt = mono(self.t("tax_en_cnt"), font_size=17, color=THEME.chart_2, weight="BOLD")
        en_bar_track = RoundedRectangle(
            width=5.05, height=0.22, corner_radius=0.11, fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0
        )
        en_bar_fill = RoundedRectangle(
            width=5.05 * (6 / 11), height=0.22, corner_radius=0.11, fill_color=THEME.chart_2, fill_opacity=1.0, stroke_width=0
        )
        en_bar_fill.align_to(en_bar_track, LEFT)
        en_lbl.next_to(en_bar_track, UP, buff=0.1, aligned_edge=LEFT)
        en_cnt.next_to(en_bar_track, UP, buff=0.1, aligned_edge=RIGHT)

        en_chips = VGroup()
        for i, tok in enumerate(LANG_TAX_TOKENS["en"]):
            col = THEME.chart_2 if i % 2 == 0 else THEME.chart_6
            en_chips.add(make_token_chip(tok, col, font_size=13, pad_x=0.1, height=0.34, min_width=0.28))
        en_chips.arrange(RIGHT, buff=0.06)
        if en_chips.width > 5.05:
            en_chips.scale_to_fit_width(5.05)
        en_chips.next_to(en_bar_track, DOWN, buff=0.14, aligned_edge=LEFT)
        en_block = VGroup(en_lbl, en_cnt, en_bar_track, en_bar_fill, en_chips)
        en_block.next_to(t_div, DOWN, buff=0.28).set_x(tax_card.get_x())

        # DE section (11 tokens wrapped onto 2 clean rows!)
        de_lbl = heading(self.t("tax_de_lbl"), font_size=18, color=THEME.chart_3, weight="SEMIBOLD")
        de_cnt = mono(self.t("tax_de_cnt"), font_size=17, color=THEME.chart_3, weight="BOLD")
        de_bar_track = RoundedRectangle(
            width=5.05, height=0.22, corner_radius=0.11, fill_color=THEME.muted, fill_opacity=1.0, stroke_width=0
        )
        de_bar_fill = RoundedRectangle(
            width=5.05, height=0.22, corner_radius=0.11, fill_color=THEME.chart_3, fill_opacity=1.0, stroke_width=0
        )
        de_bar_fill.align_to(de_bar_track, LEFT)
        de_lbl.next_to(de_bar_track, UP, buff=0.1, aligned_edge=LEFT)
        de_cnt.next_to(de_bar_track, UP, buff=0.1, aligned_edge=RIGHT)

        de_row1 = VGroup()
        de_row2 = VGroup()
        for i, tok in enumerate(LANG_TAX_TOKENS["de"]):
            col = THEME.chart_3 if i % 2 == 0 else THEME.chart_8
            chip = make_token_chip(tok, col, font_size=13, pad_x=0.1, height=0.34, min_width=0.28)
            if i < 6:
                de_row1.add(chip)
            else:
                de_row2.add(chip)
        de_row1.arrange(RIGHT, buff=0.06)
        de_row2.arrange(RIGHT, buff=0.06)
        de_chips = VGroup(de_row1, de_row2).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        if de_chips.width > 5.05:
            de_chips.scale_to_fit_width(5.05)
        de_chips.next_to(de_bar_track, DOWN, buff=0.14, aligned_edge=LEFT)
        de_block = VGroup(de_lbl, de_cnt, de_bar_track, de_bar_fill, de_chips)
        de_block.next_to(en_block, DOWN, buff=0.34).align_to(en_block, LEFT)

        # Ratio callout badge at bottom of left card
        ratio_txt = heading(self.t("tax_ratio"), font_size=17, color=THEME.chart_3, weight="SEMIBOLD")
        note_txt = body(self.t("tax_note"), font_size=15, color=THEME.muted_fg)
        ratio_inner = VGroup(ratio_txt, note_txt).arrange(DOWN, buff=0.06)
        ratio_box = RoundedRectangle(
            width=5.05,
            height=0.82,
            corner_radius=0.14,
            fill_color=THEME.chart_3,
            fill_opacity=0.11,
            stroke_color=THEME.chart_3,
            stroke_width=1.4,
        )
        ratio_box.next_to(tax_card.get_bottom(), UP, buff=0.26).set_x(tax_card.get_x())
        ratio_inner.move_to(ratio_box.get_center())
        ratio_group = VGroup(ratio_box, ratio_inner)

        # ---- Right Card: "Strawberry" Quirk ----
        quirk_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.border, stroke_width=1.7)
        quirk_card.move_to(RIGHT * 3.06 + DOWN * 0.18)

        q_dot = Dot(radius=0.075, color=THEME.chart_5)
        q_title = heading(self.t("quirk_title"), font_size=22, color=THEME.fg, weight="BOLD")
        q_title.next_to(q_dot, RIGHT, buff=0.12)
        q_hdr = VGroup(q_dot, q_title)
        q_hdr.next_to(quirk_card.get_top(), DOWN, buff=0.28).align_to(quirk_card.get_left(), LEFT).shift(RIGHT * 0.3)

        q_div = Line(
            quirk_card.get_left() + RIGHT * 0.3,
            quirk_card.get_right() + LEFT * 0.3,
            color=THEME.border,
            stroke_width=1.1,
        )
        q_div.set_y(q_hdr.get_bottom()[1] - 0.18)
        q_div.set_x(quirk_card.get_x())

        q_prompt = body(self.t("quirk_q"), font_size=17, color=THEME.fg, weight="MEDIUM")
        q_prompt.next_to(q_div, DOWN, buff=0.26).set_x(quirk_card.get_x())

        # Human view: S t [r] a w b e [r] [r] y
        human_letters = VGroup()
        for ch in "Strawberry":
            is_r = ch.lower() == "r"
            col = THEME.chart_2 if is_r else THEME.border
            lt = mono(ch, font_size=20, color=THEME.chart_2 if is_r else THEME.fg, weight="BOLD" if is_r else "MEDIUM")
            lb = RoundedRectangle(
                width=0.40,
                height=0.48,
                corner_radius=0.08,
                fill_color=THEME.chart_2 if is_r else THEME.muted,
                fill_opacity=0.22 if is_r else 0.7,
                stroke_color=col,
                stroke_width=1.8 if is_r else 1.1,
            )
            lt.move_to(lb.get_center())
            human_letters.add(VGroup(lb, lt))
        human_letters.arrange(RIGHT, buff=0.07)
        human_letters.next_to(q_prompt, DOWN, buff=0.24).set_x(quirk_card.get_x())

        human_lbl = body(self.t("quirk_human"), font_size=15, color=THEME.chart_2, weight="MEDIUM")
        human_lbl.next_to(human_letters, DOWN, buff=0.14).set_x(quirk_card.get_x())

        mid_sep = DashedLine(
            quirk_card.get_left() + RIGHT * 0.45,
            quirk_card.get_right() + LEFT * 0.45,
            color=THEME.border,
            stroke_width=1.1,
            dash_length=0.1,
        )
        mid_sep.next_to(human_lbl, DOWN, buff=0.24).set_x(quirk_card.get_x())

        # Model view: 3 colored tokens -> opaque IDs
        llm_lbl = body(self.t("quirk_llm"), font_size=15, color=THEME.muted_fg, weight="MEDIUM")
        llm_lbl.next_to(mid_sep, DOWN, buff=0.22).set_x(quirk_card.get_x())

        sb_colors = [THEME.chart_1, THEME.chart_4, THEME.chart_5]
        sb_pills = VGroup()
        for i, (tok, _id_s) in enumerate(STRAWBERRY_TOKENS):
            sb_pills.add(make_token_chip(tok, sb_colors[i], font_size=21, pad_x=0.24, height=0.58))
        sb_pills.arrange(RIGHT, buff=0.2)
        sb_pills.next_to(llm_lbl, DOWN, buff=0.2).set_x(quirk_card.get_x())

        sb_ids = VGroup()
        for i, (_tok, id_s) in enumerate(STRAWBERRY_TOKENS):
            ic = make_id_chip(id_s, sb_colors[i], font_size=20, min_width=1.05)
            sb_ids.add(ic)
        sb_ids.arrange(RIGHT, buff=0.22)
        sb_ids.move_to(sb_pills.get_center())

        blind_txt = heading(self.t("quirk_blind"), font_size=16, color=THEME.chart_5, weight="SEMIBOLD")
        blind_box = RoundedRectangle(
            width=5.05,
            height=0.58,
            corner_radius=0.12,
            fill_color=THEME.chart_5,
            fill_opacity=0.13,
            stroke_color=THEME.chart_5,
            stroke_width=1.4,
        )
        blind_box.next_to(quirk_card.get_bottom(), UP, buff=0.26).set_x(quirk_card.get_x())
        blind_txt.move_to(blind_box.get_center())
        blind_group = VGroup(blind_box, blind_txt)

        # ---- Cue vo8: Language tax ----
        with self.speak(self.t("vo8"), pad_after=0.35):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(FadeIn(tax_card, t_hdr, t_div, shift=UP * 0.15), run_time=0.65)
            self.play(FadeIn(en_block, shift=RIGHT * 0.15), run_time=0.95)
            self.wait(0.35)
            self.play(FadeIn(de_block, shift=RIGHT * 0.15), run_time=1.05)
            self.play(FadeIn(ratio_group, shift=UP * 0.15), run_time=0.75)

        # ---- Cue vo9: Strawberry quirk ----
        with self.speak(self.t("vo9"), pad_after=0.5):
            self.play(FadeIn(quirk_card, q_hdr, q_div, q_prompt, shift=LEFT * 0.15), run_time=0.75)
            self.play(
                LaggedStart(*[FadeIn(c, scale=0.85) for c in human_letters], lag_ratio=0.04),
                FadeIn(human_lbl),
                run_time=1.1,
            )
            self.wait(0.35)
            self.play(Create(mid_sep), FadeIn(llm_lbl), run_time=0.55)
            self.play(
                LaggedStart(*[FadeIn(p, shift=UP * 0.12) for p in sb_pills], lag_ratio=0.14),
                run_time=0.9,
            )
            self.wait(0.45)
            # Transform token text into bare opaque numbers!
            self.play(
                ReplacementTransform(sb_pills, sb_ids),
                FadeIn(blind_group, shift=UP * 0.15),
                run_time=1.0,
            )

        self._act4_objects = VGroup(
            tax_card, t_hdr, t_div, en_block, de_block, ratio_group,
            quirk_card, q_hdr, q_div, q_prompt, human_letters, human_lbl,
            mid_sep, llm_lbl, sb_ids, blind_group,
        )

    # ------------------------------------------------------------------
    # ACT 5: Pipeline Bridge to Embeddings + CTA to Live Tokenizer Above
    # ------------------------------------------------------------------
    def _act5_pipeline_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        def pipe_node(label: str, sub: str, col: str, active: bool = False) -> VGroup:
            t = heading(label, font_size=22, color=THEME.fg if active else THEME.muted_fg, weight="BOLD" if active else "SEMIBOLD")
            s = mono(sub, font_size=15, color=col if active else THEME.muted_fg)
            inner = VGroup(t, s).arrange(DOWN, buff=0.1)
            box = ui_card(
                width=max(2.35, inner.width + 0.56),
                height=1.22,
                corner_radius=0.18,
                stroke_color=col if active else THEME.border,
                stroke_width=2.2 if active else 1.4,
            )
            inner.move_to(box.get_center())
            box.set_z_index(0)
            inner.set_z_index(2)
            return VGroup(box, inner)

        n1 = pipe_node(self.t("pipe_1"), '"Sprachmodell"' if self.lang == "de" else '"unbelievable"', THEME.muted_fg, active=True)
        n2 = pipe_node(self.t("pipe_2"), "Spr · ach · …" if self.lang == "de" else "un · belie · …", THEME.primary, active=True)
        n3 = pipe_node(self.t("pipe_3"), "64505, 613 …" if self.lang == "de" else "359, 32898 …", THEME.chart_2, active=True)
        n4 = pipe_node(self.t("pipe_4"), "[0.82, -0.31 …]", THEME.chart_4, active=False)

        nodes = VGroup(n1, n2, n3, n4).arrange(RIGHT, buff=0.55)
        if nodes.width > 12.0:
            nodes.scale_to_fit_width(12.0)
        nodes.move_to(UP * 1.15)

        pipe_arrows = VGroup()
        for i in range(3):
            arr = Arrow(
                nodes[i].get_right(),
                nodes[i + 1].get_left(),
                buff=0.08,
                color=THEME.primary if i < 2 else THEME.chart_4,
                stroke_width=2.8,
                tip_length=0.16,
            )
            pipe_arrows.add(arr)

        next_tag = kicker(self.t("pipe_next"), color=THEME.chart_4).scale(0.8)
        next_tag.next_to(n4, UP, buff=0.16)

        # CTA Banner connecting directly to the interactive tokenizer above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.14)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.2),
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.1,
        )
        cta_box.move_to(DOWN * 1.45)
        cta_txt.move_to(cta_box.get_center())
        cta_box.set_z_index(0)
        cta_txt.set_z_index(2)
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.35):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                LaggedStart(
                    FadeIn(n1, shift=UP * 0.18),
                    GrowArrow(pipe_arrows[0]),
                    FadeIn(n2, shift=UP * 0.18),
                    GrowArrow(pipe_arrows[1]),
                    FadeIn(n3, shift=UP * 0.18),
                    GrowArrow(pipe_arrows[2]),
                    FadeIn(n4, shift=UP * 0.18),
                    lag_ratio=0.18,
                ),
                run_time=2.1,
            )
            self.play(FadeIn(next_tag, shift=DOWN * 0.1), run_time=0.5)
            self.play(Indicate(n4, color=THEME.chart_4, scale_factor=1.04), run_time=0.8)

        with self.speak(self.t("vo11"), pad_after=0.7):
            self.play(FadeIn(cta_group, shift=UP * 0.25), run_time=0.85)
            self.wait(0.6)
            self.play(Indicate(cta_group, color=THEME.primary, scale_factor=1.02), run_time=0.9)

        self.wait(0.55)
        self.play(FadeOut(nodes, pipe_arrows, next_tag, cta_group, self.chapter), run_time=0.7)
