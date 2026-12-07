"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/diffusion.

Follows the behind-ai explainer architecture:
- Clean `COPY = {"de": {...}, "en": {...}}` dictionary driving all labels & voiceover.
- Exact behind-ai design system (Inter, JetBrains Mono, Sky accent, chart-1..8).
- Synchronized Gemini TTS narration + automatic WebVTT subtitles.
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
    ArcBetweenPoints,
    Arrow,
    Circle,
    Create,
    CurvedArrow,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    Indicate,
    LaggedStart,
    Line,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Square,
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

SCENE_CLASS = "DiffusionExplainer"
POSTER_AT = {"de": 85.5, "en": 90.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  ML-Grundlagen",
        "title": "Diffusion",
        "subtitle": "Wie aus reinem Rauschen ein klares Bild entsteht",
        "ch1": "01  ·  Aus Zufall wird Bild",
        "lbl_noise_pure": "Reines Rauschen",
        "lbl_crisp_img": "Klares Bild",
        "lbl_how": "Wie geht das?",
        "lbl_trick": "Der Trick: erst zerstören, dann den Weg umkehren",
        "vo1": (
            "Wie erschafft eine KI wie Stable Diffusion oder Midjourney ein gestochen scharfes Bild "
            "aus reinem Zufallsrauschen? Sie malt nicht Strich für Strich – "
            "sie schält das Bild aus dem Chaos heraus."
        ),
        "vo2": (
            "Um das zu lernen, dreht Diffusion ein verblüffend einfaches Rezept um: "
            "erst ein Bild Schritt für Schritt zerstören – und genau diesen Prozess rückwärts lernen."
        ),
        "ch2": "02  ·  Vorwärts: Struktur zerstören",
        "fwd_title": "Vorwärts-Prozess",
        "fwd_sub": "Schrittweise Gauss-Rauschen +ε",
        "lbl_signal": "Bildstruktur",
        "lbl_noise_amt": "Gauss-Rauschen  ε",
        "fwd_note": "Für jedes t ist das zugefügte\nRauschen exakt bekannt.",
        "vo3": (
            "Vorwärts ist ganz leicht: Wir nehmen ein klares Bild bei t gleich null "
            "und kippen Schritt für Schritt etwas Gauss-Rauschen dazu – "
            "bis bei t gleich tausend nur noch reiner Zufall übrig ist."
        ),
        "vo4": (
            "Das Geniale daran: Weil wir das Rauschen selbst zugefügt haben, "
            "kennen wir für jeden Zwischenschritt exakt die richtige Lösung. "
            "Das liefert Millionen fertige Trainingsbeispiele."
        ),
        "ch3": "03  ·  Das Netz lernt Rauschen",
        "tr_noisy": "Verrauschtes Bild",
        "tr_net": "Denoiser-Netz",
        "tr_net_sub": "U-Net / Transformer",
        "tr_pred": "Vorhergesagtes Rauschen ε",
        "tr_target": "Lernziel: echtes ε treffen",
        "eq_noisy": "Verrauscht",
        "eq_eps": "Rauschen ε",
        "eq_clear": "Klareres Bild",
        "vo5": (
            "Das neuronale Netz muss also kein ganzes Bild aus dem Nichts erfinden. "
            "Es bekommt ein verrauschtes Bild und das Rausch-Level t "
            "und sagt nur voraus: Welches Rauschen steckt hier drin?"
        ),
        "vo6": (
            "Zieht man dieses vorhergesagte Rauschen vom Bild ab, "
            "kommt das Original ein Stück klarer zum Vorschein. "
            "Im Training vergleicht das Netz seine Schätzung immer wieder mit dem echten Rauschen."
        ),
        "ch4": "04  ·  Rückwärts: Erschaffen",
        "prompt_prefix": "Prompt",
        "prompt_text": "«Sonnenaufgang über Bergsee»",
        "st1_lbl": "Reines Rauschen",
        "st2_lbl": "Grobe Formen",
        "st3_lbl": "Farben & Aufbau",
        "st4_lbl": "Scharfe Details",
        "mantra": "Rauschen vorhersagen  →  abziehen  →  wiederholen",
        "vo7": (
            "Jetzt drehen wir die Richtung um: Zum Generieren starten wir bei völlig neuem, "
            "reinem Zufallsrauschen. Ein Textprompt lenkt dabei jeden einzelnen Schritt "
            "in die gewünschte Richtung."
        ),
        "vo8": (
            "Schritt für Schritt zieht das Modell Rauschen ab: "
            "Zuerst tauchen grobe Umrisse auf, dann finden Farben und Aufbau zusammen, "
            "und am Ende schärfen sich feine Details – direkt aus dem Nichts."
        ),
        "ch5": "05  ·  Schritt für Schritt statt alles auf einmal",
        "cmp_left_t": "Alles in einem Schritt",
        "cmp_left_tag": "1 Sprung",
        "cmp_left_v": "Mittelt Möglichkeiten → unscharf",
        "cmp_right_t": "Iterative Diffusion",
        "cmp_right_tag": "30–50 Schritte",
        "cmp_right_v": "Erst grobe Form, dann feine Details",
        "temp_strip": "Temperatur:  tief = nah an der Form   ·   hoch = mehr Vielfalt",
        "vo9": (
            "Warum so viele kleine Schritte statt ein grosser Sprung? "
            "In einem Schritt mittelt das Netz über alle Möglichkeiten und wird unscharf. "
            "Viele kleine Korrekturen lassen zuerst die Form entstehen und danach präzise Details – "
            "wobei die Temperatur die Streuung regelt."
        ),
        "cta_title": "Probier es oben im 2D-Labor direkt selbst aus",
        "cta_sub": "Verrausche eine Form, trainiere das Mini-Netz und lass Neues aus Zufall wachsen.",
        "vo10": (
            "Echte Bildmodelle machen genau das mit Millionen Pixeln – "
            "und im Labor direkt oben siehst du dasselbe Prinzip live in 2D: "
            "verrauschen, trainieren und eine neue Form aus Zufall wachsen lassen."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  ML Basics",
        "title": "Diffusion",
        "subtitle": "How pure random noise becomes a crisp image",
        "ch1": "01  ·  From Static to Image",
        "lbl_noise_pure": "Pure Random Noise",
        "lbl_crisp_img": "Crisp Image",
        "lbl_how": "How?",
        "lbl_trick": "The trick: destroy structure first, then reverse the path",
        "vo1": (
            "How does an AI like Stable Diffusion or Midjourney create a crisp picture "
            "out of pure random static? It doesn't paint stroke by stroke — "
            "it carves the image straight out of chaos."
        ),
        "vo2": (
            "To learn how, diffusion flips a surprisingly simple recipe on its head: "
            "first destroy a picture step by step, then teach a network to run that path in reverse."
        ),
        "ch2": "02  ·  Forward: Destroying Structure",
        "fwd_title": "Forward Process",
        "fwd_sub": "Add Gaussian noise +ε step by step",
        "lbl_signal": "Image structure",
        "lbl_noise_amt": "Gaussian noise  ε",
        "fwd_note": "At every step t, the exact\nadded noise is known.",
        "vo3": (
            "Going forward is easy: take a clear image at t equals zero "
            "and stir in a little Gaussian noise step by step — "
            "until at t equals one thousand only pure random static remains."
        ),
        "vo4": (
            "Here is the clever part: because we added the noise ourselves, "
            "we know the exact answer for every intermediate step. "
            "That turns destruction into millions of free training examples."
        ),
        "ch3": "03  ·  Training the Denoiser",
        "tr_noisy": "Noisy Frame",
        "tr_net": "Denoiser Network",
        "tr_net_sub": "U-Net / Transformer",
        "tr_pred": "Predicted Noise ε",
        "tr_target": "Goal: match true noise ε",
        "eq_noisy": "Noisy Frame",
        "eq_eps": "Noise ε",
        "eq_clear": "Clearer Frame",
        "vo5": (
            "So the neural network never has to paint a scene from scratch. "
            "Given a noisy frame and the noise level t, "
            "its only job is to predict which noise is hiding inside."
        ),
        "vo6": (
            "Subtract that predicted noise from the frame, "
            "and a clearer picture steps forward. "
            "During training, the network checks its guess against the real noise until it gets sharp."
        ),
        "ch4": "04  ·  Reverse: Creation",
        "prompt_prefix": "Prompt",
        "prompt_text": "\"Sunrise over an alpine lake\"",
        "st1_lbl": "Pure Noise",
        "st2_lbl": "Rough Shapes",
        "st3_lbl": "Colors & Layout",
        "st4_lbl": "Crisp Details",
        "mantra": "Predict noise  →  subtract  →  repeat",
        "vo7": (
            "Now we flip the arrow: to generate, we start from brand-new random noise. "
            "A text prompt steers every single denoising step "
            "toward the scene we asked for."
        ),
        "vo8": (
            "Step by step, the model predicts and subtracts noise: "
            "first rough silhouettes appear, then colors and layout settle in, "
            "and finally crisp details snap into focus — all out of nothing."
        ),
        "ch5": "05  ·  Step by Step Beats One-Shot",
        "cmp_left_t": "One-Shot Leap",
        "cmp_left_tag": "1 step",
        "cmp_left_v": "Averages all options → blurry",
        "cmp_right_t": "Iterative Diffusion",
        "cmp_right_tag": "30–50 steps",
        "cmp_right_v": "Coarse structure first, then fine detail",
        "temp_strip": "Temperature:  low = close to shape   ·   high = more variety",
        "vo9": (
            "Why take dozens of tiny steps instead of one big leap? "
            "A single jump averages all plausible outcomes together and blurs out. "
            "Small denoising steps lock in broad structure first and refine fine details — "
            "with temperature balancing sharpness and variety."
        ),
        "cta_title": "Try it yourself in the 2D lab above",
        "cta_sub": "Noise a shape, train the tiny network, and grow a fresh shape from randomness.",
        "vo10": (
            "Real image generators run this exact loop across millions of pixels — "
            "and in the lab right above you can watch it live in 2D: "
            "add noise, train the network, and grow a brand-new shape out of pure randomness."
        ),
    },
}


# ---------------------------------------------------------------------------
# Visual primitives: Stylized Alpine Canvas + Noise Layer + U-Net Icon
# ---------------------------------------------------------------------------

def build_alpine_artwork(
    width: float,
    height: float,
    stage: str = "crisp",
) -> VGroup:
    """Crisp stylized vector landscape inside (width x height) using strictly THEME tokens.

    stage:
      - "none"  : empty (used for pure noise canvases)
      - "rough" : soft blurry silhouettes (sun haze, rough peaks, horizon tint)
      - "color" : clear shapes & colors, before snow caps & crisp reflections
      - "crisp" : full sharp alpine scene (sun + halo, layered peaks, snow caps, lake reflections)
    """
    art = VGroup()
    if stage == "none":
        return art

    iw = width - 0.16
    ih = height - 0.16
    left_x = -iw / 2
    right_x = iw / 2
    top_y = ih / 2
    bot_y = -ih / 2
    horizon_y = bot_y + ih * 0.34

    # Subtle sky tint
    sky_h = top_y - horizon_y
    sky_op = 0.08 if stage == "rough" else 0.14
    sky = Rectangle(
        width=iw,
        height=sky_h,
        fill_color=THEME.chart_1,
        fill_opacity=sky_op,
        stroke_width=0,
    ).move_to(np.array([0.0, horizon_y + sky_h / 2, 0.0]))
    art.add(sky)

    # Subtle coordinate grid inside canvas
    if stage in ("color", "crisp"):
        grid = VGroup()
        for frac in (-0.32, 0.0, 0.32):
            gx = frac * iw
            grid.add(
                Line(
                    np.array([gx, bot_y, 0.0]),
                    np.array([gx, top_y, 0.0]),
                    color=THEME.border,
                    stroke_width=0.7,
                    stroke_opacity=0.28,
                )
            )
        for frac in (-0.25, 0.1, 0.35):
            gy = frac * ih
            grid.add(
                Line(
                    np.array([left_x, gy, 0.0]),
                    np.array([right_x, gy, 0.0]),
                    color=THEME.border,
                    stroke_width=0.7,
                    stroke_opacity=0.28,
                )
            )
        art.add(grid)

    # Glowing Sun (upper right)
    sun_pos = np.array([iw * 0.24, horizon_y + sky_h * 0.54, 0.0])
    sun_r = min(iw, ih) * 0.125
    if stage == "rough":
        art.add(
            Circle(
                radius=sun_r * 2.1,
                fill_color=THEME.chart_3,
                fill_opacity=0.18,
                stroke_width=0,
            ).move_to(sun_pos),
            Circle(
                radius=sun_r * 1.1,
                fill_color=THEME.chart_3,
                fill_opacity=0.35,
                stroke_width=0,
            ).move_to(sun_pos),
        )
    else:
        art.add(
            Circle(
                radius=sun_r * 2.0,
                fill_color=THEME.chart_3,
                fill_opacity=0.13 if stage == "crisp" else 0.1,
                stroke_width=0,
            ).move_to(sun_pos),
            Circle(
                radius=sun_r * 1.38,
                fill_color=THEME.chart_3,
                fill_opacity=0.26 if stage == "crisp" else 0.2,
                stroke_width=0,
            ).move_to(sun_pos),
            Circle(
                radius=sun_r,
                fill_color=THEME.chart_3,
                fill_opacity=0.95 if stage == "crisp" else 0.72,
                stroke_width=0,
            ).move_to(sun_pos),
        )

    # Far mountain silhouette
    far_pts = [
        np.array([left_x, horizon_y, 0.0]),
        np.array([left_x + iw * 0.18, horizon_y + sky_h * 0.44, 0.0]),
        np.array([left_x + iw * 0.44, horizon_y + sky_h * 0.25, 0.0]),
        np.array([left_x + iw * 0.68, horizon_y + sky_h * 0.56, 0.0]),
        np.array([left_x + iw * 0.88, horizon_y + sky_h * 0.28, 0.0]),
        np.array([right_x, horizon_y + sky_h * 0.18, 0.0]),
        np.array([right_x, horizon_y, 0.0]),
    ]
    far_mtn = Polygon(
        *far_pts,
        fill_color=THEME.chart_4,
        fill_opacity=0.22 if stage == "rough" else (0.36 if stage == "color" else 0.44),
        stroke_color=THEME.chart_4,
        stroke_width=0.0 if stage == "rough" else 1.0,
        stroke_opacity=0.55,
    )
    art.add(far_mtn)

    # Main alpine peaks
    p1_x = left_x + iw * 0.30
    p1_y = horizon_y + sky_h * 0.78
    p2_x = left_x + iw * 0.60
    p2_y = horizon_y + sky_h * 0.54
    val_x = left_x + iw * 0.48
    val_y = horizon_y + sky_h * 0.28

    main_pts = [
        np.array([left_x, horizon_y, 0.0]),
        np.array([left_x + iw * 0.06, horizon_y + sky_h * 0.26, 0.0]),
        np.array([p1_x, p1_y, 0.0]),
        np.array([val_x, val_y, 0.0]),
        np.array([p2_x, p2_y, 0.0]),
        np.array([left_x + iw * 0.84, horizon_y + sky_h * 0.16, 0.0]),
        np.array([right_x, horizon_y, 0.0]),
    ]
    main_mtn = Polygon(
        *main_pts,
        fill_color=THEME.chart_1,
        fill_opacity=0.32 if stage == "rough" else (0.62 if stage == "color" else 0.76),
        stroke_color=THEME.primary,
        stroke_width=0.0 if stage == "rough" else (0.9 if stage == "color" else 1.4),
        stroke_opacity=0.85,
    )
    art.add(main_mtn)

    # Crisp snow caps on peaks (crisp stage only)
    if stage == "crisp":
        cap1 = Polygon(
            np.array([p1_x, p1_y, 0.0]),
            np.array([p1_x - iw * 0.075, p1_y - sky_h * 0.22, 0.0]),
            np.array([p1_x - iw * 0.015, p1_y - sky_h * 0.16, 0.0]),
            np.array([p1_x + iw * 0.065, p1_y - sky_h * 0.22, 0.0]),
            fill_color=THEME.fg,
            fill_opacity=0.9,
            stroke_width=0,
        )
        cap2 = Polygon(
            np.array([p2_x, p2_y, 0.0]),
            np.array([p2_x - iw * 0.055, p2_y - sky_h * 0.17, 0.0]),
            np.array([p2_x + iw * 0.005, p2_y - sky_h * 0.12, 0.0]),
            np.array([p2_x + iw * 0.055, p2_y - sky_h * 0.17, 0.0]),
            fill_color=THEME.fg,
            fill_opacity=0.85,
            stroke_width=0,
        )
        art.add(cap1, cap2)

    # Lake area
    lake_h = horizon_y - bot_y
    lake = Rectangle(
        width=iw,
        height=lake_h,
        fill_color=THEME.primary_deep,
        fill_opacity=0.22 if stage == "rough" else (0.36 if stage == "color" else 0.48),
        stroke_width=0,
    ).move_to(np.array([0.0, bot_y + lake_h / 2, 0.0]))
    art.add(lake)

    # Subtle inverted peak reflection in lake
    if stage in ("color", "crisp"):
        refl_pts = [
            np.array([left_x + iw * 0.08, horizon_y, 0.0]),
            np.array([p1_x, horizon_y - lake_h * 0.68, 0.0]),
            np.array([val_x, horizon_y - lake_h * 0.24, 0.0]),
            np.array([p2_x, horizon_y - lake_h * 0.48, 0.0]),
            np.array([left_x + iw * 0.80, horizon_y, 0.0]),
        ]
        art.add(
            Polygon(
                *refl_pts,
                fill_color=THEME.chart_1,
                fill_opacity=0.22 if stage == "crisp" else 0.15,
                stroke_width=0,
            )
        )

    # Horizon line
    if stage in ("color", "crisp"):
        art.add(
            Line(
                np.array([left_x, horizon_y, 0.0]),
                np.array([right_x, horizon_y, 0.0]),
                color=THEME.primary,
                stroke_width=1.4 if stage == "crisp" else 0.9,
                stroke_opacity=0.75 if stage == "crisp" else 0.45,
            )
        )

    # Sun shimmer bars on lake
    if stage in ("color", "crisp"):
        shimmer_specs = [
            (0.22, 0.20, 0.80),
            (0.42, 0.15, 0.65),
            (0.62, 0.10, 0.48),
            (0.80, 0.06, 0.34),
        ]
        for depth_f, w_f, op in shimmer_specs:
            bar = RoundedRectangle(
                width=iw * w_f,
                height=max(0.028, ih * 0.018),
                corner_radius=0.014,
                fill_color=THEME.chart_3,
                fill_opacity=op if stage == "crisp" else op * 0.55,
                stroke_width=0,
            ).move_to(np.array([sun_pos[0], horizon_y - lake_h * depth_f, 0.0]))
            art.add(bar)

    return art


def build_noise_particles(
    width: float,
    height: float,
    count: int = 90,
    seed: int = 7,
    opacity_scale: float = 1.0,
    size_scale: float = 1.0,
) -> VGroup:
    """Deterministic colored Gaussian-like static particles clipped cleanly inside (width x height)."""
    rng = np.random.default_rng(seed)
    palette = [
        THEME.primary,
        THEME.chart_1,
        THEME.chart_2,
        THEME.chart_3,
        THEME.chart_4,
        THEME.chart_5,
        THEME.chart_6,
        THEME.chart_8,
        THEME.fg,
        THEME.muted_fg,
    ]
    iw = width - 0.30
    ih = height - 0.30
    particles = VGroup()
    base_sz = min(width, height) * 0.036 * size_scale
    for i in range(count):
        px = rng.uniform(-iw / 2, iw / 2)
        py = rng.uniform(-ih / 2, ih / 2)
        sz = base_sz * rng.uniform(0.65, 1.55)
        col = palette[int(rng.integers(0, len(palette)))]
        op = float(rng.uniform(0.45, 0.95)) * opacity_scale
        if i % 3 == 0:
            p = Dot(np.array([px, py, 0.0]), radius=sz * 0.55, color=col, fill_opacity=op)
        else:
            p = Square(
                side_length=sz,
                fill_color=col,
                fill_opacity=op,
                stroke_width=0,
            ).move_to(np.array([px, py, 0.0]))
        particles.add(p)
    return particles


def build_framed_canvas(
    width: float,
    height: float,
    stage: str = "crisp",
    noise_count: int = 0,
    noise_opacity: float = 0.0,
    noise_seed: int = 7,
    stroke_color: str | None = None,
    stroke_width: float = 1.8,
    art_opacity: float = 1.0,
    noise_size_scale: float = 1.0,
) -> tuple[VGroup, VGroup, VGroup]:
    """Return (full_group, artwork_group, noise_group) centered at ORIGIN."""
    frame = ui_card(
        width=width,
        height=height,
        corner_radius=0.18,
        fill_color=THEME.bg,
        stroke_color=stroke_color or THEME.border,
        stroke_width=stroke_width,
    )
    art = build_alpine_artwork(width, height, stage=stage)
    if art_opacity < 1.0:
        for mob in art.family_members_with_points():
            mob.set_fill(opacity=mob.fill_opacity * art_opacity)
            mob.set_stroke(opacity=mob.stroke_opacity * art_opacity)
    noise = (
        build_noise_particles(
            width,
            height,
            count=noise_count,
            seed=noise_seed,
            opacity_scale=noise_opacity,
            size_scale=noise_size_scale,
        )
        if noise_count > 0
        else VGroup()
    )
    full = VGroup(frame, art, noise)
    return full, art, noise


def build_unet_icon(scale: float = 1.0) -> VGroup:
    """Compact stylized U-Net bottleneck icon (5 vertical layer bars + skip arcs)."""
    heights = [0.76, 0.54, 0.34, 0.54, 0.76]
    colors = [THEME.chart_1, THEME.primary, THEME.chart_4, THEME.primary, THEME.chart_2]
    bars = VGroup()
    for h, col in zip(heights, colors):
        b = RoundedRectangle(
            width=0.17 * scale,
            height=h * scale,
            corner_radius=0.05 * scale,
            fill_color=col,
            fill_opacity=0.88,
            stroke_width=0,
        )
        bars.add(b)
    bars.arrange(RIGHT, buff=0.13 * scale)

    # Two sleek skip-connection arcs arching over the bottleneck
    arc_outer = ArcBetweenPoints(
        bars[0].get_top() + UP * 0.05 * scale,
        bars[4].get_top() + UP * 0.05 * scale,
        angle=-math.pi * 0.34,
        color=THEME.primary,
        stroke_width=1.6,
        stroke_opacity=0.75,
    )
    arc_inner = ArcBetweenPoints(
        bars[1].get_top() + UP * 0.04 * scale,
        bars[3].get_top() + UP * 0.04 * scale,
        angle=-math.pi * 0.38,
        color=THEME.chart_1,
        stroke_width=1.4,
        stroke_opacity=0.65,
    )
    return VGroup(bars, arc_outer, arc_inner)


# ---------------------------------------------------------------------------
# Main Scene
# ---------------------------------------------------------------------------

class DiffusionExplainer(BehindAIScene):
    """Complete 5-act bilingual explainer video for /diffusion (~1:30–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_title_and_mystery()
        self._act2_forward_diffusion()
        self._act3_training_denoiser()
        self._act4_reverse_creation()
        self._act5_iterative_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Pure Random Static -> Crisp Image
    # ------------------------------------------------------------------
    def _act1_title_and_mystery(self) -> None:
        eyebrow = kicker(self.t("eyebrow"))
        title = heading(self.t("title"), font_size=64, color=THEME.fg)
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
        self.wait(0.45)

        self.chapter = top_bar(self.t("ch1"))

        # Left canvas: pure static noise (t = 1000)
        c_noise, _, _ = build_framed_canvas(
            width=4.05,
            height=2.95,
            stage="none",
            noise_count=105,
            noise_opacity=0.95,
            noise_seed=11,
            stroke_color=THEME.border,
            stroke_width=1.8,
        )
        c_noise.move_to(np.array([-3.35, 0.52, 0.0]))
        lbl_noise = heading(self.t("lbl_noise_pure"), font_size=21, color=THEME.fg, weight="SEMIBOLD")
        tag_t1000 = mono("t = 1000", font_size=17, color=THEME.chart_3)
        cap_noise = VGroup(lbl_noise, tag_t1000).arrange(DOWN, buff=0.08)
        cap_noise.next_to(c_noise, DOWN, buff=0.20)

        # Right canvas: crisp alpine scene (t = 0)
        c_crisp, _, _ = build_framed_canvas(
            width=4.05,
            height=2.95,
            stage="crisp",
            noise_count=0,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        c_crisp.move_to(np.array([3.35, 0.52, 0.0]))
        lbl_crisp = heading(self.t("lbl_crisp_img"), font_size=21, color=THEME.primary, weight="SEMIBOLD")
        tag_t0 = mono("t = 0", font_size=17, color=THEME.primary)
        cap_crisp = VGroup(lbl_crisp, tag_t0).arrange(DOWN, buff=0.08)
        cap_crisp.next_to(c_crisp, DOWN, buff=0.20)

        # Center arrow: Noise -> Crisp
        arr_gen = Arrow(
            c_noise.get_right() + RIGHT * 0.18,
            c_crisp.get_left() + LEFT * 0.18,
            buff=0.0,
            color=THEME.primary,
            stroke_width=4.0,
            tip_length=0.22,
        )
        how_pill = word_pill(self.t("lbl_how"), accent=THEME.primary, font_size=19)
        how_pill.next_to(arr_gen, UP, buff=0.22)

        with self.speak(self.t("vo1"), pad_after=0.35) as vo:
            self.play(
                FadeOut(hero, shift=UP * 0.3),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(c_noise, shift=RIGHT * 0.2),
                FadeIn(cap_noise, shift=UP * 0.12),
                run_time=1.0,
            )
            self.play(
                GrowArrow(arr_gen),
                FadeIn(how_pill, shift=DOWN * 0.12),
                run_time=0.85,
            )
            self.play(
                FadeIn(c_crisp, shift=LEFT * 0.2),
                FadeIn(cap_crisp, shift=UP * 0.12),
                run_time=1.05,
            )
            if vo.remaining > 0.6:
                self.wait(min(0.8, vo.remaining - 0.3))

        # Act 1 beat 2: Show the reverse trick!
        arr_destroy = CurvedArrow(
            np.array([2.25, -1.78, 0.0]),
            np.array([-2.25, -1.78, 0.0]),
            angle=-0.14,
            color=THEME.chart_3,
            stroke_width=3.2,
            tip_length=0.2,
        )
        trick_txt = body(self.t("lbl_trick"), font_size=20, color=THEME.fg, weight="MEDIUM")
        trick_box = ui_card(
            width=trick_txt.width + 0.85,
            height=0.74,
            stroke_color=THEME.chart_3,
            stroke_width=1.8,
        )
        trick_box.move_to(np.array([0.0, -2.62, 0.0]))
        trick_txt.move_to(trick_box.get_center())
        trick_card = VGroup(trick_box, trick_txt)

        with self.speak(self.t("vo2"), pad_after=0.4):
            self.play(
                FadeOut(how_pill),
                FadeIn(trick_card, shift=UP * 0.18),
                run_time=0.85,
            )
            self.play(Create(arr_destroy), run_time=1.0)
            self.play(Indicate(c_crisp[0], color=THEME.chart_3, scale_factor=1.03), run_time=0.75)

        self._act1_objects = VGroup(
            c_noise, cap_noise, c_crisp, cap_crisp, arr_gen, arr_destroy, trick_card
        )

    # ------------------------------------------------------------------
    # ACT 2: Forward Diffusion — Destroying Structure (t=0 -> 250 -> 500 -> 1000)
    # ------------------------------------------------------------------
    def _act2_forward_diffusion(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        # Main live framed canvas on the left
        cw, ch = 5.75, 3.8
        canvas_center = np.array([-2.85, 0.42, 0.0])
        frame = ui_card(
            width=cw,
            height=ch,
            corner_radius=0.2,
            fill_color=THEME.bg,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        ).move_to(canvas_center)

        art_crisp = build_alpine_artwork(cw, ch, stage="crisp").move_to(canvas_center)
        art_orig_ops = [
            (mob, float(mob.fill_opacity), float(mob.stroke_opacity))
            for mob in art_crisp.family_members_with_points()
        ]

        def fade_art_anims(factor: float) -> list:
            return [
                mob.animate.set_fill(opacity=fo * factor).set_stroke(opacity=so * factor)
                for mob, fo, so in art_orig_ops
            ]

        # 3 progressive noise waves (added cumulatively so animation is smooth & rich)
        noise_w1 = build_noise_particles(cw, ch, count=36, seed=21, opacity_scale=0.88).move_to(canvas_center)
        noise_w2 = build_noise_particles(cw, ch, count=48, seed=22, opacity_scale=0.92).move_to(canvas_center)
        noise_w3 = build_noise_particles(cw, ch, count=64, seed=23, opacity_scale=0.96).move_to(canvas_center)

        # Right telemetry panel
        panel = ui_card(width=4.75, height=3.8, stroke_color=THEME.border)
        panel.move_to(np.array([3.35, 0.42, 0.0]))

        p_title = heading(self.t("fwd_title"), font_size=22, color=THEME.fg)
        p_title.next_to(panel.get_top(), DOWN, buff=0.30).align_to(panel.get_left(), LEFT).shift(RIGHT * 0.34)
        p_sub = body(self.t("fwd_sub"), font_size=16, color=THEME.muted_fg)
        p_sub.next_to(p_title, DOWN, buff=0.08, aligned_edge=LEFT)

        p_div = Line(
            panel.get_left() + RIGHT * 0.34,
            panel.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        p_div.set_y(p_sub.get_bottom()[1] - 0.20)
        p_div.set_x(panel.get_x())

        # Signal & Noise live bars inside panel
        bar_w = 4.02

        def make_bar_row(label_str: str, pct_str: str, frac: float, col: str) -> tuple[VGroup, RoundedRectangle, RoundedRectangle, VGroup]:
            lbl = body(label_str, font_size=16, color=THEME.fg, weight="MEDIUM")
            pct = mono(pct_str, font_size=16, color=col, weight="BOLD")
            track = RoundedRectangle(
                width=bar_w,
                height=0.20,
                corner_radius=0.10,
                fill_color=THEME.muted,
                fill_opacity=1.0,
                stroke_width=0,
            )
            fill = RoundedRectangle(
                width=max(0.06, bar_w * frac),
                height=0.20,
                corner_radius=0.10,
                fill_color=col,
                fill_opacity=1.0 if frac > 0.02 else 0.0,
                stroke_width=0,
            )
            fill.align_to(track, LEFT)
            lbl.next_to(track, UP, buff=0.11, aligned_edge=LEFT)
            pct.next_to(track, UP, buff=0.11).align_to(track, RIGHT)
            return VGroup(lbl, pct, track, fill), track, fill, pct

        sig_row, sig_track, sig_fill, sig_pct = make_bar_row(self.t("lbl_signal"), "100%", 1.0, THEME.primary)
        noi_row, noi_track, noi_fill, noi_pct = make_bar_row(self.t("lbl_noise_amt"), "0%", 0.02, THEME.chart_3)

        sig_row.next_to(p_div, DOWN, buff=0.26).align_to(p_title, LEFT)
        noi_row.next_to(sig_row, DOWN, buff=0.30, aligned_edge=LEFT)

        fwd_lines = self.t("fwd_note").split("\n")
        fwd_note_txt = VGroup(
            *[body(ln, font_size=16, color=THEME.primary, weight="MEDIUM") for ln in fwd_lines]
        ).arrange(DOWN, buff=0.06)
        fwd_note_box = ui_card(
            width=4.06,
            height=0.86,
            corner_radius=0.14,
            fill_color=THEME.bg,
            stroke_color=THEME.primary,
            stroke_width=1.4,
        )
        fwd_note_box.next_to(panel.get_bottom(), UP, buff=0.24).set_x(panel.get_x())
        fwd_note_txt.move_to(fwd_note_box.get_center())
        fwd_note = VGroup(fwd_note_box, fwd_note_txt)

        # Bottom timeline bar: t=0 -> t=250 -> t=500 -> t=1000
        tl_y = -2.22
        node_xs = [-4.5, -1.5, 1.5, 4.5]
        step_labels = ["t = 0", "t = 250", "t = 500", "t = 1000"]

        tl_track = Line(
            np.array([node_xs[0], tl_y, 0.0]),
            np.array([node_xs[-1], tl_y, 0.0]),
            color=THEME.border,
            stroke_width=4.0,
        )
        tl_prog = Line(
            np.array([node_xs[0], tl_y, 0.0]),
            np.array([node_xs[0] + 0.02, tl_y, 0.0]),
            color=THEME.chart_3,
            stroke_width=4.5,
        )

        tl_dots = VGroup()
        tl_texts = VGroup()
        for idx, (nx, slbl) in enumerate(zip(node_xs, step_labels)):
            d = Dot(np.array([nx, tl_y, 0.0]), radius=0.11, color=THEME.primary if idx == 0 else THEME.border)
            tx = mono(slbl, font_size=18, color=THEME.fg if idx == 0 else THEME.muted_fg)
            tx.next_to(d, DOWN, buff=0.18)
            tl_dots.add(d)
            tl_texts.add(tx)

        cursor = Circle(
            radius=0.18,
            stroke_color=THEME.chart_3,
            stroke_width=2.8,
            fill_color=THEME.bg,
            fill_opacity=0.0,
        ).move_to(tl_dots[0].get_center())

        def bar_target(track: RoundedRectangle, frac: float, col: str) -> RoundedRectangle:
            r = RoundedRectangle(
                width=max(0.08, bar_w * frac),
                height=0.20,
                corner_radius=0.10,
                fill_color=col,
                fill_opacity=1.0 if frac > 0.02 else 0.0,
                stroke_width=0,
            )
            r.move_to(track.get_center())
            r.align_to(track, LEFT)
            return r

        def pct_target(old_pct: VGroup, text: str, col: str, track: RoundedRectangle) -> VGroup:
            m = mono(text, font_size=16, color=col, weight="BOLD")
            m.next_to(track, UP, buff=0.11).align_to(track, RIGHT)
            return m

        with self.speak(self.t("vo3"), pad_after=0.35):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(frame, art_crisp, panel, p_title, p_sub, p_div, sig_row, noi_row),
                FadeIn(tl_track, tl_prog, tl_dots, tl_texts, cursor),
                run_time=1.0,
            )

            # Step -> t = 250
            self.play(
                FadeIn(noise_w1, lag_ratio=0.01),
                *fade_art_anims(0.68),
                frame.animate.set_stroke(color=THEME.border),
                Transform(sig_fill, bar_target(sig_track, 0.65, THEME.primary)),
                Transform(sig_pct, pct_target(sig_pct, "65%", THEME.primary, sig_track)),
                Transform(noi_fill, bar_target(noi_track, 0.35, THEME.chart_3)),
                Transform(noi_pct, pct_target(noi_pct, "35%", THEME.chart_3, noi_track)),
                Transform(
                    tl_prog,
                    Line(np.array([node_xs[0], tl_y, 0.0]), np.array([node_xs[1], tl_y, 0.0]), color=THEME.chart_3, stroke_width=4.5),
                ),
                cursor.animate.move_to(tl_dots[1].get_center()),
                tl_dots[1].animate.set_color(THEME.chart_3),
                tl_texts[1].animate.set_color(THEME.fg),
                run_time=1.45,
            )

            # Step -> t = 500
            self.play(
                FadeIn(noise_w2, lag_ratio=0.01),
                *fade_art_anims(0.32),
                Transform(sig_fill, bar_target(sig_track, 0.30, THEME.primary)),
                Transform(sig_pct, pct_target(sig_pct, "30%", THEME.primary, sig_track)),
                Transform(noi_fill, bar_target(noi_track, 0.70, THEME.chart_3)),
                Transform(noi_pct, pct_target(noi_pct, "70%", THEME.chart_3, noi_track)),
                Transform(
                    tl_prog,
                    Line(np.array([node_xs[0], tl_y, 0.0]), np.array([node_xs[2], tl_y, 0.0]), color=THEME.chart_3, stroke_width=4.5),
                ),
                cursor.animate.move_to(tl_dots[2].get_center()),
                tl_dots[2].animate.set_color(THEME.chart_3),
                tl_texts[2].animate.set_color(THEME.fg),
                run_time=1.45,
            )

            # Step -> t = 1000 (pure noise!)
            self.play(
                FadeIn(noise_w3, lag_ratio=0.01),
                *fade_art_anims(0.0),
                frame.animate.set_stroke(color=THEME.chart_3),
                Transform(sig_fill, bar_target(sig_track, 0.02, THEME.primary)),
                Transform(sig_pct, pct_target(sig_pct, "0%", THEME.muted_fg, sig_track)),
                Transform(noi_fill, bar_target(noi_track, 1.0, THEME.chart_3)),
                Transform(noi_pct, pct_target(noi_pct, "100%", THEME.chart_3, noi_track)),
                Transform(
                    tl_prog,
                    Line(np.array([node_xs[0], tl_y, 0.0]), np.array([node_xs[3], tl_y, 0.0]), color=THEME.chart_3, stroke_width=4.5),
                ),
                cursor.animate.move_to(tl_dots[3].get_center()),
                tl_dots[3].animate.set_color(THEME.chart_3),
                tl_texts[3].animate.set_color(THEME.chart_3),
                run_time=1.55,
            )

        # Beat 2: Emphasize we know exact noise at every step t
        step_badges = VGroup()
        for nx in node_xs[1:]:
            b = mono("+ε", font_size=15, color=THEME.chart_3)
            b.move_to(np.array([nx - 1.5, tl_y + 0.30, 0.0]))
            step_badges.add(b)

        with self.speak(self.t("vo4"), pad_after=0.45):
            self.play(
                LaggedStart(*[FadeIn(b, shift=UP * 0.12) for b in step_badges], lag_ratio=0.2),
                run_time=1.0,
            )
            self.play(FadeIn(fwd_note, shift=UP * 0.15), run_time=0.85)
            self.wait(0.4)
            self.play(Indicate(fwd_note_box, color=THEME.primary, scale_factor=1.04), run_time=0.8)

        self._act2_objects = VGroup(
            frame, art_crisp, noise_w1, noise_w2, noise_w3,
            panel, p_title, p_sub, p_div, sig_row, noi_row, fwd_note,
            tl_track, tl_prog, tl_dots, tl_texts, cursor, step_badges,
        )

    # ------------------------------------------------------------------
    # ACT 3: Training the Denoiser — Predict ε, Subtract ε
    # ------------------------------------------------------------------
    def _act3_training_denoiser(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Top pipeline: Noisy Frame (x_t, t=500) -> [Denoiser Network] -> Predicted Noise ε
        top_y = 1.12

        # 1. Noisy input frame
        in_canvas, _, _ = build_framed_canvas(
            width=2.65,
            height=1.90,
            stage="color",
            noise_count=62,
            noise_opacity=0.88,
            noise_seed=31,
            art_opacity=0.55,
            stroke_color=THEME.border,
            stroke_width=1.8,
        )
        in_canvas.move_to(np.array([-4.25, top_y, 0.0]))
        in_lbl = heading(self.t("tr_noisy"), font_size=18, color=THEME.fg, weight="SEMIBOLD")
        in_lbl.next_to(in_canvas, UP, buff=0.16)
        t_pill = word_pill("t = 500", accent=THEME.chart_1, font_size=16, pad_x=0.22, pad_y=0.08)
        t_pill.next_to(in_canvas, DOWN, buff=0.14)

        # 2. Denoiser network card (U-Net icon)
        net_card = ui_card(width=3.25, height=1.90, stroke_color=THEME.primary, stroke_width=2.0)
        net_card.move_to(np.array([0.0, top_y, 0.0]))
        unet_icon = build_unet_icon(scale=0.92).move_to(net_card.get_center() + UP * 0.20)
        net_title = heading(self.t("tr_net"), font_size=19, color=THEME.primary, weight="BOLD")
        net_sub = mono(self.t("tr_net_sub"), font_size=14, color=THEME.muted_fg)
        net_txt = VGroup(net_title, net_sub).arrange(DOWN, buff=0.05)
        net_txt.next_to(net_card.get_bottom(), UP, buff=0.16)
        net_group = VGroup(net_card, unet_icon, net_txt)

        # 3. Predicted noise canvas
        out_canvas, _, _ = build_framed_canvas(
            width=2.65,
            height=1.90,
            stage="none",
            noise_count=76,
            noise_opacity=0.92,
            noise_seed=31,
            stroke_color=THEME.chart_3,
            stroke_width=2.0,
        )
        out_canvas.move_to(np.array([4.25, top_y, 0.0]))
        out_lbl = heading(self.t("tr_pred"), font_size=18, color=THEME.chart_3, weight="SEMIBOLD")
        out_lbl.next_to(out_canvas, UP, buff=0.16)
        target_pill = word_pill(self.t("tr_target"), accent=THEME.chart_2, font_size=15, pad_x=0.20, pad_y=0.08)
        target_pill.next_to(out_canvas, DOWN, buff=0.14)

        arr_in = Arrow(
            in_canvas.get_right() + RIGHT * 0.12,
            net_card.get_left() + LEFT * 0.12,
            buff=0.0,
            color=THEME.primary,
            stroke_width=3.2,
            tip_length=0.18,
        )
        arr_out = Arrow(
            net_card.get_right() + RIGHT * 0.12,
            out_canvas.get_left() + LEFT * 0.12,
            buff=0.0,
            color=THEME.chart_3,
            stroke_width=3.2,
            tip_length=0.18,
        )

        # Bottom visual equation strip: [Noisy Frame] − [Predicted Noise ε] = [Clearer Frame]
        eq_y = -1.78
        eq_card = ui_card(width=11.3, height=2.22, stroke_color=THEME.border, stroke_width=1.6)
        eq_card.move_to(np.array([0.0, eq_y, 0.0]))

        eq_w, eq_h = 2.25, 1.48
        eq_c1, _, _ = build_framed_canvas(
            eq_w, eq_h, stage="color", noise_count=56, noise_opacity=0.86,
            noise_seed=31, art_opacity=0.55, stroke_color=THEME.border, stroke_width=1.6,
        )
        eq_c2, _, _ = build_framed_canvas(
            eq_w, eq_h, stage="none", noise_count=64, noise_opacity=0.90,
            noise_seed=31, stroke_color=THEME.chart_3, stroke_width=1.8,
        )
        eq_c3, _, _ = build_framed_canvas(
            eq_w, eq_h, stage="crisp", noise_count=18, noise_opacity=0.42,
            noise_seed=31, art_opacity=0.92, stroke_color=THEME.primary, stroke_width=2.0,
        )

        eq_l1 = body(self.t("eq_noisy"), font_size=16, color=THEME.muted_fg, weight="MEDIUM")
        eq_l2 = body(self.t("eq_eps"), font_size=16, color=THEME.chart_3, weight="MEDIUM")
        eq_l3 = body(self.t("eq_clear"), font_size=16, color=THEME.primary, weight="SEMIBOLD")

        blk1 = VGroup(eq_c1, eq_l1).arrange(DOWN, buff=0.10)
        blk2 = VGroup(eq_c2, eq_l2).arrange(DOWN, buff=0.10)
        blk3 = VGroup(eq_c3, eq_l3).arrange(DOWN, buff=0.10)

        op_minus = heading("−", font_size=42, color=THEME.chart_3).shift(UP * 0.14)
        op_eq = heading("=", font_size=42, color=THEME.primary).shift(UP * 0.14)

        eq_row = VGroup(blk1, op_minus, blk2, op_eq, blk3).arrange(RIGHT, buff=0.52)
        eq_row.move_to(eq_card.get_center() + DOWN * 0.02)

        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(in_canvas, in_lbl, t_pill, shift=RIGHT * 0.18),
                run_time=0.85,
            )
            self.play(
                GrowArrow(arr_in),
                FadeIn(net_group, scale=0.95),
                run_time=0.95,
            )
            self.play(
                GrowArrow(arr_out),
                FadeIn(out_canvas, out_lbl, shift=LEFT * 0.18),
                run_time=0.95,
            )

        with self.speak(self.t("vo6"), pad_after=0.45):
            self.play(FadeIn(eq_card, blk1, shift=UP * 0.15), run_time=0.75)
            self.play(FadeIn(op_minus, blk2, shift=UP * 0.12), run_time=0.75)
            self.play(FadeIn(op_eq, blk3, shift=UP * 0.12), run_time=0.85)
            self.play(FadeIn(target_pill, shift=UP * 0.12), run_time=0.7)
            self.play(Indicate(eq_c3[0], color=THEME.primary, scale_factor=1.05), run_time=0.75)

        self._act3_objects = VGroup(
            in_canvas, in_lbl, t_pill, arr_in, net_group, arr_out,
            out_canvas, out_lbl, target_pill, eq_card, eq_row,
        )

    # ------------------------------------------------------------------
    # ACT 4: Reverse Diffusion — Creation from Pure Noise + Text Prompt
    # ------------------------------------------------------------------
    def _act4_reverse_creation(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Top prompt conditioning bar
        p_prefix = kicker(self.t("prompt_prefix"), color=THEME.muted_fg)
        p_pill = word_pill(self.t("prompt_text"), accent=THEME.primary, font_size=21, pad_x=0.34, pad_y=0.14)
        prompt_group = VGroup(p_prefix, p_pill).arrange(RIGHT, buff=0.22)
        prompt_group.move_to(np.array([0.0, 2.38, 0.0]))

        # 4 progressive reverse-diffusion canvases
        cw, ch = 2.42, 1.90
        row_y = -0.18
        xs = [-4.62, -1.54, 1.54, 4.62]

        specs = [
            ("t = 1000", self.t("st1_lbl"), "none", 74, 0.94, 41, 1.0, THEME.border, 1.8),
            ("t = 600", self.t("st2_lbl"), "rough", 52, 0.78, 42, 0.85, THEME.border, 1.8),
            ("t = 250", self.t("st3_lbl"), "color", 24, 0.48, 43, 0.92, THEME.chart_1, 1.9),
            ("t = 0", self.t("st4_lbl"), "crisp", 0, 0.0, 44, 1.0, THEME.primary, 2.4),
        ]

        cards = VGroup()
        step_tags = VGroup()
        captions = VGroup()

        for x, (t_str, cap_str, stg, n_cnt, n_op, seed, a_op, scol, sw) in zip(xs, specs):
            c, _, _ = build_framed_canvas(
                cw, ch, stage=stg, noise_count=n_cnt, noise_opacity=n_op,
                noise_seed=seed, art_opacity=a_op, stroke_color=scol, stroke_width=sw,
            )
            c.move_to(np.array([x, row_y, 0.0]))
            t_lbl = mono(t_str, font_size=17, color=THEME.primary if stg == "crisp" else THEME.muted_fg, weight="BOLD")
            t_lbl.next_to(c, UP, buff=0.16)
            cap = heading(
                cap_str,
                font_size=17,
                color=THEME.primary if stg == "crisp" else THEME.fg,
                weight="SEMIBOLD",
            )
            cap.next_to(c, DOWN, buff=0.18)
            cards.add(c)
            step_tags.add(t_lbl)
            captions.add(cap)

        # Arrows between the 4 canvases with "−ε" labels + clean orthogonal conditioning bus
        step_arrows = VGroup()
        eps_tags = VGroup()
        mid_xs = [(xs[i] + xs[i + 1]) / 2 for i in range(3)]
        for i in range(3):
            arr = Arrow(
                cards[i].get_right() + RIGHT * 0.08,
                cards[i + 1].get_left() + LEFT * 0.08,
                buff=0.0,
                color=THEME.primary,
                stroke_width=3.2,
                tip_length=0.17,
            )
            eps = mono("−ε", font_size=16, color=THEME.chart_3, weight="BOLD")
            eps.next_to(arr, UP, buff=0.10)
            step_arrows.add(arr)
            eps_tags.add(eps)

        # Clean orthogonal conditioning bus (never crosses any text or card border!)
        bus_y = 1.56
        bus_stem = DashedLine(
            np.array([p_pill.get_center()[0], p_pill.get_bottom()[1] - 0.06, 0.0]),
            np.array([p_pill.get_center()[0], bus_y, 0.0]),
            color=THEME.primary,
            stroke_width=1.6,
            stroke_opacity=0.6,
            dash_length=0.08,
        )
        bus_rail = DashedLine(
            np.array([mid_xs[0], bus_y, 0.0]),
            np.array([mid_xs[-1], bus_y, 0.0]),
            color=THEME.primary,
            stroke_width=1.6,
            stroke_opacity=0.6,
            dash_length=0.09,
        )
        cond_lines = VGroup(bus_stem, bus_rail)
        for i, mx in enumerate(mid_xs):
            drop = DashedLine(
                np.array([mx, bus_y, 0.0]),
                np.array([mx, eps_tags[i].get_top()[1] + 0.14, 0.0]),
                color=THEME.primary,
                stroke_width=1.6,
                stroke_opacity=0.55,
                dash_length=0.08,
            )
            cond_lines.add(drop)

        # Bottom mantra strip
        mantra_txt = heading(self.t("mantra"), font_size=20, color=THEME.fg, weight="SEMIBOLD")
        mantra_box = ui_card(
            width=mantra_txt.width + 0.95,
            height=0.72,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        mantra_box.move_to(np.array([0.0, -2.50, 0.0]))
        mantra_txt.move_to(mantra_box.get_center())
        mantra = VGroup(mantra_box, mantra_txt)

        with self.speak(self.t("vo7"), pad_after=0.3):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(cards[0], step_tags[0], captions[0], shift=RIGHT * 0.18),
                run_time=0.95,
            )
            self.play(FadeIn(prompt_group, shift=DOWN * 0.15), run_time=0.85)
            self.play(LaggedStart(*[Create(r) for r in cond_lines], lag_ratio=0.18), run_time=0.95)

        with self.speak(self.t("vo8"), pad_after=0.5):
            # Step 1 -> 2 (rough shapes)
            self.play(
                GrowArrow(step_arrows[0]),
                FadeIn(eps_tags[0], shift=DOWN * 0.08),
                FadeIn(cards[1], step_tags[1], captions[1], shift=RIGHT * 0.15),
                run_time=1.25,
            )
            # Step 2 -> 3 (colors & layout)
            self.play(
                GrowArrow(step_arrows[1]),
                FadeIn(eps_tags[1], shift=DOWN * 0.08),
                FadeIn(cards[2], step_tags[2], captions[2], shift=RIGHT * 0.15),
                run_time=1.25,
            )
            # Step 3 -> 4 (crisp details)
            self.play(
                GrowArrow(step_arrows[2]),
                FadeIn(eps_tags[2], shift=DOWN * 0.08),
                FadeIn(cards[3], step_tags[3], captions[3], shift=RIGHT * 0.15),
                run_time=1.3,
            )
            self.play(FadeIn(mantra, shift=UP * 0.15), run_time=0.75)
            self.play(Indicate(cards[3][0], color=THEME.primary, scale_factor=1.04), run_time=0.75)

        self._act4_objects = VGroup(
            prompt_group, cond_lines, cards, step_tags, captions,
            step_arrows, eps_tags, mantra,
        )

    # ------------------------------------------------------------------
    # ACT 5: Why Iterative Refinement Wins + 2D Lab Connection + CTA
    # ------------------------------------------------------------------
    def _act5_iterative_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Two side-by-side comparison cards
        card_w, card_h = 5.55, 4.35
        card_y = 0.25

        # --- LEFT CARD: One-Shot Leap (blurry average) ---
        l_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.chart_8, stroke_width=1.8)
        l_card.move_to(np.array([-3.0, card_y, 0.0]))

        l_title = heading(self.t("cmp_left_t"), font_size=21, color=THEME.fg, weight="BOLD")
        l_title.next_to(l_card.get_top(), DOWN, buff=0.28).align_to(l_card.get_left(), LEFT).shift(RIGHT * 0.34)
        l_tag = word_pill(self.t("cmp_left_tag"), accent=THEME.chart_8, font_size=14, pad_x=0.18, pad_y=0.06)
        l_tag.align_to(l_card.get_right() + LEFT * 0.34, RIGHT).set_y(l_title.get_y())

        l_div = Line(
            l_card.get_left() + RIGHT * 0.34,
            l_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        l_div.set_y(l_title.get_bottom()[1] - 0.22)
        l_div.set_x(l_card.get_x())

        # Visual inside left card: scattered 2D dots -> 1 big jump -> blurry messy blob in center
        l_vis_center = np.array([l_card.get_x(), card_y - 0.12, 0.0])
        l_target_ghost = Circle(
            radius=0.82,
            stroke_color=THEME.border,
            stroke_width=1.6,
            stroke_opacity=0.55,
            fill_opacity=0.0,
        ).move_to(l_vis_center + RIGHT * 1.24)

        rng = np.random.default_rng(55)
        l_start_dots = VGroup()
        for _ in range(18):
            ang = rng.uniform(0, 2 * math.pi)
            rad = rng.uniform(0.15, 0.78)
            d = Dot(
                l_vis_center + LEFT * 1.45 + np.array([rad * math.cos(ang), rad * math.sin(ang), 0.0]),
                radius=0.055,
                color=THEME.muted_fg,
                fill_opacity=0.75,
            )
            l_start_dots.add(d)

        l_jump = Arrow(
            l_vis_center + LEFT * 0.46,
            l_vis_center + RIGHT * 0.22,
            buff=0.0,
            color=THEME.chart_8,
            stroke_width=3.6,
            tip_length=0.20,
        )

        # Blurry averaged blob (doesn't land cleanly on ring!)
        l_blur = VGroup(
            Circle(radius=0.68, fill_color=THEME.chart_8, fill_opacity=0.14, stroke_width=0).move_to(l_target_ghost.get_center()),
            Circle(radius=0.44, fill_color=THEME.chart_8, fill_opacity=0.22, stroke_width=0).move_to(l_target_ghost.get_center()),
            Circle(radius=0.22, fill_color=THEME.chart_8, fill_opacity=0.35, stroke_width=0).move_to(l_target_ghost.get_center()),
        )
        l_end_dots = VGroup()
        for _ in range(18):
            ang = rng.uniform(0, 2 * math.pi)
            rad = rng.uniform(0.05, 0.55)
            d = Dot(
                l_target_ghost.get_center() + np.array([rad * math.cos(ang), rad * math.sin(ang), 0.0]),
                radius=0.055,
                color=THEME.chart_8,
                fill_opacity=0.65,
            )
            l_end_dots.add(d)

        l_verdict = body(self.t("cmp_left_v"), font_size=17, color=THEME.chart_8, weight="MEDIUM")
        l_verdict.next_to(l_card.get_bottom(), UP, buff=0.28).set_x(l_card.get_x())

        # --- RIGHT CARD: Iterative Diffusion (2D dots snapping onto crisp circle, like DiffusionLab!) ---
        r_card = ui_card(width=card_w, height=card_h, stroke_color=THEME.primary, stroke_width=2.0)
        r_card.move_to(np.array([3.0, card_y, 0.0]))

        r_title = heading(self.t("cmp_right_t"), font_size=21, color=THEME.primary, weight="BOLD")
        r_title.next_to(r_card.get_top(), DOWN, buff=0.28).align_to(r_card.get_left(), LEFT).shift(RIGHT * 0.34)
        r_tag = word_pill(self.t("cmp_right_tag"), accent=THEME.primary, font_size=14, pad_x=0.18, pad_y=0.06, filled=True)
        r_tag.align_to(r_card.get_right() + LEFT * 0.34, RIGHT).set_y(r_title.get_y())

        r_div = Line(
            r_card.get_left() + RIGHT * 0.34,
            r_card.get_right() + LEFT * 0.34,
            color=THEME.border,
            stroke_width=1.2,
        )
        r_div.set_y(r_title.get_bottom()[1] - 0.22)
        r_div.set_x(r_card.get_x())

        # Visual inside right card: 2D cloud taking smooth steps onto a crisp glowing circle (matching DiffusionLab!)
        r_vis_center = np.array([r_card.get_x(), card_y - 0.12, 0.0])
        r_ring_center = r_vis_center + RIGHT * 1.24
        r_ring_rad = 0.82

        r_ring_glow = Circle(
            radius=r_ring_rad,
            stroke_color=THEME.primary,
            stroke_width=2.2,
            stroke_opacity=0.45,
            fill_opacity=0.0,
        ).move_to(r_ring_center)

        # Mini stepping chevrons cleanly inside gap between scattered cloud and ring
        r_steps = VGroup()
        for k in range(3):
            sx = r_vis_center[0] - 0.50 + k * 0.24
            r_steps.add(
                Arrow(
                    np.array([sx, r_vis_center[1], 0.0]),
                    np.array([sx + 0.21, r_vis_center[1], 0.0]),
                    buff=0.0,
                    color=THEME.primary,
                    stroke_width=3.0,
                    tip_length=0.14,
                )
            )

        # Animated dots: start scattered on the left, then glide smoothly onto the exact circle!
        n_pts = 24
        angles = np.linspace(0, 2 * math.pi, n_pts, endpoint=False)
        r_start_dots = VGroup()
        r_live_dots = VGroup()
        r_target_positions = []
        for idx, ang in enumerate(angles):
            sr = rng.uniform(0.15, 0.78)
            sa = rng.uniform(0, 2 * math.pi)
            p_start = r_vis_center + LEFT * 1.45 + np.array([sr * math.cos(sa), sr * math.sin(sa), 0.0])
            r_start_dots.add(Dot(p_start, radius=0.055, color=THEME.muted_fg, fill_opacity=0.72))

            # Live dots start scattered around the right target region and snap cleanly to the circle
            p_noisy = r_ring_center + np.array([
                (r_ring_rad + rng.uniform(-0.48, 0.48)) * math.cos(ang + rng.uniform(-0.35, 0.35)),
                (r_ring_rad + rng.uniform(-0.48, 0.48)) * math.sin(ang + rng.uniform(-0.35, 0.35)),
                0.0,
            ])
            p_clean = r_ring_center + np.array([
                r_ring_rad * math.cos(ang),
                r_ring_rad * math.sin(ang),
                0.0,
            ])
            r_live_dots.add(Dot(p_noisy, radius=0.06, color=THEME.chart_2 if idx % 3 == 0 else THEME.primary))
            r_target_positions.append(p_clean)

        r_verdict = body(self.t("cmp_right_v"), font_size=17, color=THEME.primary, weight="SEMIBOLD")
        r_verdict.next_to(r_card.get_bottom(), UP, buff=0.28).set_x(r_card.get_x())

        # Bottom temperature strip
        temp_txt = body(self.t("temp_strip"), font_size=17, color=THEME.fg, weight="MEDIUM")
        temp_box = ui_card(
            width=temp_txt.width + 0.85,
            height=0.66,
            stroke_color=THEME.border,
            stroke_width=1.5,
        )
        temp_box.move_to(np.array([0.0, -2.58, 0.0]))
        temp_txt.move_to(temp_box.get_center())
        temp_strip = VGroup(temp_box, temp_txt)

        left_group = VGroup(l_card, l_title, l_tag, l_div, l_target_ghost, l_start_dots, l_jump, l_blur, l_end_dots, l_verdict)
        right_group = VGroup(r_card, r_title, r_tag, r_div, r_ring_glow, r_start_dots, r_steps, r_live_dots, r_verdict)

        with self.speak(self.t("vo9"), pad_after=0.4):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(l_card, l_title, l_tag, l_div, l_target_ghost, l_start_dots, shift=RIGHT * 0.15),
                FadeIn(r_card, r_title, r_tag, r_div, r_start_dots, r_live_dots, shift=LEFT * 0.15),
                run_time=0.95,
            )
            # Show one-shot failure on left
            self.play(
                GrowArrow(l_jump),
                FadeIn(l_blur, l_end_dots, l_verdict),
                run_time=1.0,
            )
            # Show multi-step denoising snapping cleanly onto the circle on right!
            mid_positions = [
                (d.get_center() * 0.45 + tgt * 0.55)
                for d, tgt in zip(r_live_dots, r_target_positions)
            ]
            self.play(
                LaggedStart(*[GrowArrow(a) for a in r_steps], lag_ratio=0.22),
                *[d.animate.move_to(mp) for d, mp in zip(r_live_dots, mid_positions)],
                run_time=1.1,
                rate_func=smooth,
            )
            self.play(
                *[d.animate.move_to(tp) for d, tp in zip(r_live_dots, r_target_positions)],
                Create(r_ring_glow),
                FadeIn(r_verdict, shift=UP * 0.1),
                run_time=1.15,
                rate_func=smooth,
            )
            self.play(FadeIn(temp_strip, shift=UP * 0.14), run_time=0.75)

        # CTA Outro connecting straight to the interactive 2D Diffusion Lab above
        cta_title = heading(self.t("cta_title"), font_size=28, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.16)
        cta_box = ui_card(
            width=max(9.8, cta_txt.width + 1.15),
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.2,
        )
        cta_box.move_to(ORIGIN + DOWN * 0.05)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.75) as vo:
            self.wait(max(0.8, vo.remaining - 4.2))
            self.play(
                FadeOut(left_group, right_group, temp_strip, shift=UP * 0.2),
                FadeIn(cta_group, scale=0.95),
                run_time=0.95,
            )

        self.wait(0.55)
        self.play(FadeOut(cta_group, self.chapter), run_time=0.7)
