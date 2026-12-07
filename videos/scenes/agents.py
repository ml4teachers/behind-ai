"""Bilingual (DE + EN) 3Blue1Brown-style explainer video for behind-ai.ch/agents.

Explains how an AI agent works as the exact same language model placed inside a
4-stage loop with tools, traces a concrete 2-lap multi-step task with error
recovery, and illustrates why tool autonomy requires guardrails.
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
    Polygon,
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

SCENE_CLASS = "AgentsExplainer"
POSTER_AT = {"de": 37.2, "en": 38.0}

COPY: dict[str, dict[str, str]] = {
    "de": {
        "eyebrow": "Behind AI  ·  Inferenz",
        "title": "KI-Agenten",
        "subtitle": "Wie ein Sprachmodell durch eine Schleife Werkzeuge benutzt",
        # Act 1
        "ch1": "01  ·  Chat vs. Agent",
        "lane_chat": "Normaler Chat  ·  1 Durchlauf",
        "lane_agent": "KI-Agent  ·  Schleife mit Werkzeugen",
        "node_prompt": "Prompt",
        "node_model": "Sprachmodell",
        "node_answer": "Antwort",
        "node_tools": "Werkzeuge",
        "chat_note": "Kein Zugriff nach aussen – muss raten",
        "agent_note": "Dasselbe Modell – aber in einer Schleife",
        "vo1": (
            "Ein normaler Chat läuft in einem Durchlauf: Frage rein, Text raus – fertig. "
            "Ohne Zugang zur Aussenwelt muss das Modell vieles raten."
        ),
        "vo2": (
            "Ein KI-Agent ist kein neues Modell. Es ist dasselbe Sprachmodell – "
            "eingebettet in eine Schleife mit Werkzeugen. Erst diese Schleife ermöglicht Handeln."
        ),
        # Act 2
        "ch2": "02  ·  Die Agenten-Schleife",
        "s1_num": "1",
        "s1_title": "Planen & Denken",
        "s1_sub": "Nächsten Schritt wählen",
        "s2_num": "2",
        "s2_title": "Werkzeug nutzen",
        "t_search": "Suche",
        "t_calc": "Rechner",
        "t_code": "Code",
        "s3_num": "3",
        "s3_title": "Beobachten",
        "s3_sub": "Ergebnis in den Kontext",
        "s4_num": "4",
        "s4_title": "Bewerten",
        "s4_sub": "Fertig oder weiter?",
        "core_top": "Wachsender",
        "core_bot": "Kontext",
        "arc_continue": "Weiter",
        "arc_done": "Fertig",
        "exit_answer": "Antwort",
        "vo3": (
            "Die Schleife hat vier Schritte: Zuerst plant das Modell und ruft ein Werkzeug auf. "
            "Das Gerüst führt Suche, Rechner oder Code aus und schreibt das Ergebnis in den Kontext."
        ),
        "vo4": (
            "Dann bewertet das Modell die Beobachtung: Reicht es schon für eine Antwort – "
            "oder braucht es noch eine Runde? So läuft die Schleife bis ans Ziel."
        ),
        # Act 3
        "ch3": "03  ·  Zwei Runden im Ablauf",
        "task_prefix": "Aufgabe:",
        "task_text": "«Was kosten 24 Zugtickets nach Bern mit 20 % Rabatt?»",
        "ring_plan": "Planen",
        "ring_tool": "Werkzeug",
        "ring_obs": "Beobachten",
        "ring_eval": "Bewerten",
        "lap_1": "Runde 1",
        "lap_2": "Runde 2",
        "trace_title": "Kontext-Verlauf",
        "trace_sub": "Jede Beobachtung wächst im Kontext mit",
        "l1_plan_k": "Plan",
        "l1_plan_v": "Ticketpreis nachschlagen",
        "l1_tool_k": "Tool",
        "l1_tool_v": 'suche("Ticket Bern")',
        "l1_obs_k": "Beobachtung",
        "l1_obs_v": "Fehler: Abfahrtsort fehlt",
        "l1_eval_k": "Bewerten",
        "l1_eval_v": "Unvollständig → Plan anpassen",
        "l1_compact": "Runde 1: suche(\"Ticket Bern\") → Fehler: Abfahrtsort fehlt",
        "l2_plan_k": "Plan",
        "l2_plan_v": "Zürich–Bern suchen & exakt rechnen",
        "l2_tool_k": "Tools",
        "l2_tool_v": 'suche("Zürich–Bern") → 51 · rechner(24×51×0.8)',
        "l2_obs_k": "Beobachtung",
        "l2_obs_v": "Ergebnis: 979.20 CHF",
        "l2_eval_k": "Antwort",
        "l2_eval_v": "24 Tickets kosten 979.20 CHF.",
        "vo5": (
            "Ein Beispiel in zwei Runden: 24 Zugtickets nach Bern mit 20 Prozent Rabatt. "
            "In Runde eins sucht der Agent nach «Ticket Bern» – doch das Werkzeug meldet: Abfahrtsort fehlt."
        ),
        "vo6": (
            "Statt zu raten, liest das Modell den Fehler im Kontext und passt seinen Plan an. "
            "In Runde zwei sucht es nach Zürich–Bern, erhält 51 Franken und nutzt den Rechner."
        ),
        "vo7": (
            "Das exakte Ergebnis landet im Kontext: 979 Franken 20. "
            "Das Modell erkennt, dass das Ziel erreicht ist – und antwortet."
        ),
        # Act 4
        "ch4": "04  ·  Autonomie & Leitplanken",
        "agent_box": "KI-Agent",
        "agent_sub": "plant & ruft auf",
        "tool_web": "Websuche",
        "tool_web_tag": "lesen",
        "tool_calc": "Rechner",
        "tool_calc_tag": "rechnen",
        "tool_code": "Code ausführen",
        "tool_code_tag": "ausführen",
        "tool_mail": "E-Mail senden",
        "tool_mail_tag": "auslösen",
        "risk_low": "Wenig Risiko",
        "risk_high": "Hohe Wirkung & Risiko",
        "guard_header": "LEITPLANKEN",
        "sandbox_lbl": "Sandbox",
        "gate_lbl": "Freigabe?",
        "human_lbl": "Mensch prüft",
        "pill_sandbox": "Isolierte Sandbox",
        "pill_gate": "Freigabe-Tor",
        "pill_human": "Mensch in der Schleife",
        "vo8": (
            "Echte Agenten nutzen noch mächtigere Werkzeuge: Websuche, Code ausführen oder E-Mails senden. "
            "Je mehr ein Agent auslösen darf, desto grösser werden Nutzen – und Risiko."
        ),
        "vo9": (
            "Deshalb braucht Autonomie Leitplanken: eine isolierte Sandbox für Code, "
            "Freigabe-Tore vor heiklen Aktionen – und einen Menschen in der Schleife."
        ),
        # Act 5
        "ch5": "05  ·  Selbst ausprobieren",
        "eq_model": "Sprachmodell",
        "eq_loop": "Schleife",
        "eq_tools": "Werkzeuge",
        "eq_agent": "KI-Agent",
        "cta_title": "Steuere die Agenten-Schleife oben Schritt für Schritt",
        "cta_sub": "Schalte Werkzeuge an oder ab und beobachte den wachsenden Kontext.",
        "vo10": (
            "Die Idee bleibt klar: dasselbe Sprachmodell, eine Schleife und Werkzeuge. "
            "Probier die Agenten-Schleife oben selbst aus – schalte Werkzeuge ab und geh Schritt für Schritt durch."
        ),
    },
    "en": {
        "eyebrow": "Behind AI  ·  Inference",
        "title": "AI Agents",
        "subtitle": "How a language model uses tools inside a loop",
        # Act 1
        "ch1": "01  ·  Chat vs. Agent",
        "lane_chat": "Normal Chat  ·  1 pass",
        "lane_agent": "AI Agent  ·  Loop with tools",
        "node_prompt": "Prompt",
        "node_model": "Language Model",
        "node_answer": "Answer",
        "node_tools": "Tools",
        "chat_note": "No outside access — has to guess",
        "agent_note": "Same model — placed inside a loop",
        "vo1": (
            "A normal chat runs in one straight pass: prompt in, text out — done. "
            "With no access to the outside world, the model often has to guess."
        ),
        "vo2": (
            "An AI agent is not a new model. It is the exact same language model — "
            "placed inside a loop with tools. That loop turns prediction into action."
        ),
        # Act 2
        "ch2": "02  ·  The Agent Loop",
        "s1_num": "1",
        "s1_title": "Plan & Think",
        "s1_sub": "Choose the next step",
        "s2_num": "2",
        "s2_title": "Use Tool",
        "t_search": "Search",
        "t_calc": "Calculator",
        "t_code": "Code",
        "s3_num": "3",
        "s3_title": "Observe Result",
        "s3_sub": "Feed output into context",
        "s4_num": "4",
        "s4_title": "Evaluate",
        "s4_sub": "Done or continue?",
        "core_top": "Growing",
        "core_bot": "Context",
        "arc_continue": "Continue",
        "arc_done": "Done",
        "exit_answer": "Answer",
        "vo3": (
            "The loop has four stages: first, the model plans and calls a tool. "
            "The scaffold runs search, a calculator, or code, and writes the result into the context."
        ),
        "vo4": (
            "Then the model evaluates the observation: is it ready to answer, "
            "or does it need another lap? The loop keeps turning until the goal is met."
        ),
        # Act 3
        "ch3": "03  ·  Two Laps in Action",
        "task_prefix": "Task:",
        "task_text": "“What do 24 train tickets to Bern cost with 20% off?”",
        "ring_plan": "Plan",
        "ring_tool": "Tool",
        "ring_obs": "Observe",
        "ring_eval": "Evaluate",
        "lap_1": "Lap 1",
        "lap_2": "Lap 2",
        "trace_title": "Context Transcript",
        "trace_sub": "Every observation stays in the growing context",
        "l1_plan_k": "Plan",
        "l1_plan_v": "Look up ticket price",
        "l1_tool_k": "Tool",
        "l1_tool_v": 'search("Bern ticket")',
        "l1_obs_k": "Observe",
        "l1_obs_v": "Error: origin city missing",
        "l1_eval_k": "Evaluate",
        "l1_eval_v": "Incomplete → adjust plan",
        "l1_compact": 'Lap 1: search("Bern ticket") → Error: origin missing',
        "l2_plan_k": "Plan",
        "l2_plan_v": "Search Zurich–Bern & calculate",
        "l2_tool_k": "Tools",
        "l2_tool_v": 'search("Zurich–Bern") → 51 · calc(24×51×0.8)',
        "l2_obs_k": "Observe",
        "l2_obs_v": "Result: 979.20 CHF",
        "l2_eval_k": "Answer",
        "l2_eval_v": "24 tickets cost 979.20 CHF.",
        "vo5": (
            "Let's trace two laps: 24 train tickets to Bern with 20 percent off. "
            "On lap one, the agent searches 'Bern ticket' — and gets an error: origin city missing."
        ),
        "vo6": (
            "Instead of guessing, the model reads the error in its context and adjusts its plan. "
            "On lap two, it searches Zurich to Bern, gets 51 francs, and calls the calculator."
        ),
        "vo7": (
            "The exact result lands in the context: 979.20 francs. "
            "The model sees the goal is met — and returns the final answer."
        ),
        # Act 4
        "ch4": "04  ·  Autonomy & Guardrails",
        "agent_box": "AI Agent",
        "agent_sub": "plans & calls tools",
        "tool_web": "Web Search",
        "tool_web_tag": "read",
        "tool_calc": "Calculator",
        "tool_calc_tag": "compute",
        "tool_code": "Run Code",
        "tool_code_tag": "execute",
        "tool_mail": "Send Email",
        "tool_mail_tag": "trigger",
        "risk_low": "Lower Risk",
        "risk_high": "High Impact & Risk",
        "guard_header": "GUARDRAILS",
        "sandbox_lbl": "Sandbox",
        "gate_lbl": "Approve?",
        "human_lbl": "Human checks",
        "pill_sandbox": "Isolated Sandbox",
        "pill_gate": "Approval Gate",
        "pill_human": "Human in the Loop",
        "vo8": (
            "Real agents wield stronger tools: web search, running code, or sending emails. "
            "The more an agent can trigger, the bigger both its usefulness — and its risk."
        ),
        "vo9": (
            "That is why autonomy needs guardrails: an isolated sandbox for code, "
            "confirmation gates before sensitive actions — and a human in the loop."
        ),
        # Act 5
        "ch5": "05  ·  Try It Yourself",
        "eq_model": "Language Model",
        "eq_loop": "Loop",
        "eq_tools": "Tools",
        "eq_agent": "AI Agent",
        "cta_title": "Step through the live Agent Loop above",
        "cta_sub": "Toggle tools on or off and watch the context grow in real time.",
        "vo10": (
            "The idea stays clear: the same language model, a loop, and tools. "
            "Try the live agent loop above yourself — toggle tools off and step through it pass by pass."
        ),
    },
}


# ---------------------------------------------------------------------------
# Crisp vector icon helpers (no fragile emoji glyphs)
# ---------------------------------------------------------------------------

def _check_badge(color: str = THEME.chart_2, radius: float = 0.16) -> VGroup:
    bg = Circle(radius=radius, fill_color=color, fill_opacity=0.22, stroke_color=color, stroke_width=2.0)
    tick = VMobject(stroke_color=color, stroke_width=2.6)
    r = radius * 0.52
    tick.set_points_as_corners([
        np.array([-r, 0.0, 0.0]),
        np.array([-r * 0.2, -r * 0.72, 0.0]),
        np.array([r * 1.05, r * 0.72, 0.0]),
    ])
    return VGroup(bg, tick)


def _warn_badge(color: str = THEME.chart_8, radius: float = 0.16) -> VGroup:
    bg = Circle(radius=radius, fill_color=color, fill_opacity=0.22, stroke_color=color, stroke_width=2.0)
    mark = heading("!", font_size=max(14, int(radius * 125)), color=color, weight="BOLD")
    mark.move_to(bg.get_center())
    return VGroup(bg, mark)


def _shield_icon(color: str = THEME.primary, scale: float = 0.22) -> Polygon:
    pts = [
        np.array([0.0, 1.05, 0.0]),
        np.array([0.85, 0.65, 0.0]),
        np.array([0.75, -0.25, 0.0]),
        np.array([0.0, -1.05, 0.0]),
        np.array([-0.75, -0.25, 0.0]),
        np.array([-0.85, 0.65, 0.0]),
    ]
    poly = Polygon(
        *pts,
        fill_color=color,
        fill_opacity=0.2,
        stroke_color=color,
        stroke_width=2.2,
    )
    poly.scale(scale)
    return poly


def _mini_chip(label: str, accent: str, font_size: float = 15, pad_x: float = 0.16, pad_y: float = 0.08) -> VGroup:
    txt = mono(label, font_size=font_size, color=accent, weight="MEDIUM")
    box = RoundedRectangle(
        width=txt.width + 2 * pad_x,
        height=txt.height + 2 * pad_y,
        corner_radius=0.1,
        fill_color=THEME.bg,
        fill_opacity=0.95,
        stroke_color=accent,
        stroke_width=1.4,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


class AgentsExplainer(BehindAIScene):
    """5-act bilingual explainer video for behind-ai.ch/agents (~1:35–1:45)."""

    def t(self, key: str) -> str:
        return COPY[self.lang][key]

    def construct(self) -> None:
        vtt_env = os.environ.get("BEHIND_AI_VTT_OUT")
        if vtt_env:
            self.vtt_output_path = Path(vtt_env)

        self._act1_chat_vs_agent()
        self._act2_agent_loop()
        self._act3_two_lap_trace()
        self._act4_autonomy_and_guardrails()
        self._act5_summary_and_cta()

    # ------------------------------------------------------------------
    # ACT 1: Title + Single-Shot Chat vs. Multi-Step AI Agent
    # ------------------------------------------------------------------
    def _act1_chat_vs_agent(self) -> None:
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
            run_time=0.9,
            rate_func=smooth,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.wait(0.4)

        self.chapter = top_bar(self.t("ch1"))

        # --- Top lane: Normal Single-Shot Chat ---
        chat_card = ui_card(width=11.6, height=2.05, stroke_color=THEME.border)
        chat_card.move_to(UP * 1.48)
        chat_kicker = body(self.t("lane_chat"), font_size=17, color=THEME.muted_fg, weight="SEMIBOLD")
        chat_kicker.next_to(chat_card.get_top(), DOWN, buff=0.18).align_to(chat_card.get_left(), LEFT).shift(RIGHT * 0.35)

        c_prompt = word_pill(self.t("node_prompt"), accent=THEME.chart_1, font_size=22, pad_x=0.34, pad_y=0.15)
        c_model = word_pill(self.t("node_model"), accent=THEME.primary, font_size=22, pad_x=0.36, pad_y=0.15)
        c_answer = word_pill(self.t("node_answer"), accent=THEME.muted_fg, font_size=22, pad_x=0.34, pad_y=0.15)

        c_y = chat_card.get_center()[1] - 0.14
        c_prompt.move_to(np.array([-3.9, c_y, 0.0]))
        c_model.move_to(np.array([-0.1, c_y, 0.0]))
        c_answer.move_to(np.array([3.85, c_y, 0.0]))

        c_arr1 = Arrow(
            c_prompt.get_right(), c_model.get_left(),
            buff=0.16, color=THEME.border, stroke_width=3.0, tip_length=0.2,
        )
        c_arr2 = Arrow(
            c_model.get_right(), c_answer.get_left(),
            buff=0.16, color=THEME.border, stroke_width=3.0, tip_length=0.2,
        )

        chat_note = body(self.t("chat_note"), font_size=16, color=THEME.chart_8, weight="MEDIUM")
        chat_note.next_to(chat_card.get_top(), DOWN, buff=0.18).align_to(chat_card.get_right(), RIGHT).shift(LEFT * 0.35)

        chat_pulse = Dot(c_prompt.get_right() + RIGHT * 0.16, radius=0.095, color=THEME.primary)

        # --- Bottom lane: AI Agent (Loop + Tools) ---
        agent_card = ui_card(width=11.6, height=2.95, stroke_color=THEME.primary, stroke_width=1.8)
        agent_card.move_to(DOWN * 1.38)
        agent_kicker = body(self.t("lane_agent"), font_size=17, color=THEME.primary, weight="SEMIBOLD")
        agent_kicker.next_to(agent_card.get_top(), DOWN, buff=0.18).align_to(agent_card.get_left(), LEFT).shift(RIGHT * 0.35)
        agent_note = body(self.t("agent_note"), font_size=16, color=THEME.chart_2, weight="MEDIUM")
        agent_note.next_to(agent_card.get_top(), DOWN, buff=0.18).align_to(agent_card.get_right(), RIGHT).shift(LEFT * 0.35)

        a_y = agent_card.get_center()[1] + 0.32
        a_prompt = word_pill(self.t("node_prompt"), accent=THEME.chart_1, font_size=22, pad_x=0.34, pad_y=0.15)
        a_model = word_pill(self.t("node_model"), accent=THEME.primary, font_size=22, pad_x=0.36, pad_y=0.15)
        a_answer = word_pill(self.t("node_answer"), accent=THEME.chart_2, font_size=22, pad_x=0.34, pad_y=0.15)
        a_tools = word_pill(self.t("node_tools"), accent=THEME.chart_3, font_size=21, pad_x=0.36, pad_y=0.14)

        a_prompt.move_to(np.array([-3.9, a_y, 0.0]))
        a_model.move_to(np.array([-0.1, a_y, 0.0]))
        a_answer.move_to(np.array([3.85, a_y, 0.0]))
        a_tools.move_to(np.array([-0.1, agent_card.get_bottom()[1] + 0.56, 0.0]))

        a_check = _check_badge(THEME.chart_2, radius=0.16)
        a_check.next_to(a_answer, RIGHT, buff=0.14)

        a_arr1 = Arrow(
            a_prompt.get_right(), a_model.get_left(),
            buff=0.16, color=THEME.chart_1, stroke_width=3.0, tip_length=0.2,
        )
        a_arr2 = Arrow(
            a_model.get_right(), a_answer.get_left(),
            buff=0.16, color=THEME.chart_2, stroke_width=3.0, tip_length=0.2,
        )

        # Curved loop down to Tools and back up into Model
        loop_down = CurvedArrow(
            a_model.get_bottom() + RIGHT * 0.58 + DOWN * 0.06,
            a_tools.get_right() + RIGHT * 0.16,
            angle=-0.92,
            color=THEME.chart_3,
            stroke_width=3.0,
            tip_length=0.18,
        )
        loop_up = CurvedArrow(
            a_tools.get_left() + LEFT * 0.16,
            a_model.get_bottom() + LEFT * 0.58 + DOWN * 0.06,
            angle=-0.92,
            color=THEME.chart_2,
            stroke_width=3.0,
            tip_length=0.18,
        )

        with self.speak(self.t("vo1"), pad_after=0.35):
            self.play(
                FadeOut(hero, shift=UP * 0.25),
                FadeIn(self.chapter),
                run_time=0.75,
            )
            self.play(
                FadeIn(chat_card, chat_kicker),
                LaggedStart(
                    FadeIn(c_prompt, shift=RIGHT * 0.15),
                    GrowArrow(c_arr1),
                    FadeIn(c_model, shift=RIGHT * 0.15),
                    GrowArrow(c_arr2),
                    FadeIn(c_answer, shift=RIGHT * 0.15),
                    lag_ratio=0.18,
                ),
                run_time=1.8,
            )
            # Pulse travels straight across and stops
            self.play(FadeIn(chat_pulse, scale=0.6), run_time=0.2)
            self.play(MoveAlongPath(chat_pulse, Line(c_arr1.get_start(), c_arr1.get_end())), run_time=0.55)
            self.play(MoveAlongPath(chat_pulse, Line(c_arr2.get_start(), c_arr2.get_end())), run_time=0.55)
            self.play(FadeOut(chat_pulse), FadeIn(chat_note, shift=LEFT * 0.15), run_time=0.65)

        agent_pulse = Dot(a_arr1.get_start(), radius=0.095, color=THEME.primary)

        with self.speak(self.t("vo2"), pad_after=0.45):
            self.play(
                FadeIn(agent_card, agent_kicker, shift=UP * 0.18),
                FadeIn(a_prompt, a_model, a_answer),
                GrowArrow(a_arr1),
                run_time=1.1,
            )
            self.play(
                FadeIn(a_tools, shift=UP * 0.15),
                Create(loop_down),
                Create(loop_up),
                run_time=1.15,
            )
            # Animated pulse runs the loop: Prompt -> Model -> Tools -> Model -> Answer!
            self.play(FadeIn(agent_pulse, scale=0.6), run_time=0.18)
            self.play(MoveAlongPath(agent_pulse, Line(a_arr1.get_start(), a_arr1.get_end())), run_time=0.45)
            self.play(agent_pulse.animate.set_color(THEME.chart_3), run_time=0.1)
            self.play(MoveAlongPath(agent_pulse, loop_down), run_time=0.65, rate_func=smooth)
            self.play(agent_pulse.animate.set_color(THEME.chart_2), run_time=0.1)
            self.play(MoveAlongPath(agent_pulse, loop_up), run_time=0.65, rate_func=smooth)
            self.play(GrowArrow(a_arr2), run_time=0.45)
            self.play(MoveAlongPath(agent_pulse, Line(a_arr2.get_start(), a_arr2.get_end())), run_time=0.45)
            self.play(
                FadeOut(agent_pulse),
                FadeIn(a_check, scale=0.7),
                FadeIn(agent_note, shift=LEFT * 0.15),
                run_time=0.55,
            )

        self._act1_objects = VGroup(
            chat_card, chat_kicker, chat_note, c_prompt, c_model, c_answer, c_arr1, c_arr2,
            agent_card, agent_kicker, agent_note, a_prompt, a_model, a_answer, a_tools,
            a_arr1, a_arr2, loop_down, loop_up, a_check,
        )

    # ------------------------------------------------------------------
    # ACT 2: Iconic 4-Stage Circular Agent Loop
    # ------------------------------------------------------------------
    def _act2_agent_loop(self) -> None:
        new_chapter = top_bar(self.t("ch2"))

        cx, cy = 0.0, -0.08
        center = np.array([cx, cy, 0.0])

        # Subtle background orbit circle
        orbit = DashedVMobject(
            Circle(radius=2.18, stroke_color=THEME.border, stroke_width=1.3, stroke_opacity=0.45),
            num_dashes=48,
        ).move_to(center)

        # Central core: Growing Context
        core_outer = Circle(
            radius=0.92,
            fill_color=THEME.card,
            fill_opacity=0.98,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        ).move_to(center)
        core_halo = Circle(
            radius=1.08,
            stroke_color=THEME.primary,
            stroke_width=1.2,
            stroke_opacity=0.35,
        ).move_to(center)
        core_lbl = VGroup(
            heading(self.t("core_top"), font_size=17, color=THEME.primary, weight="SEMIBOLD"),
            heading(self.t("core_bot"), font_size=19, color=THEME.fg, weight="BOLD"),
        ).arrange(DOWN, buff=0.06).move_to(center)
        core = VGroup(core_halo, core_outer, core_lbl)

        def make_stage_card(
            num: str, title_str: str, sub_str: str | None, accent: str,
            min_w: float = 3.15, height: float = 1.12, extra_bottom: VGroup | None = None,
        ) -> VGroup:
            badge_bg = Circle(radius=0.19, fill_color=accent, fill_opacity=0.22, stroke_color=accent, stroke_width=1.8)
            badge_num = mono(num, font_size=16, color=accent, weight="BOLD").move_to(badge_bg.get_center())
            badge = VGroup(badge_bg, badge_num)

            t_txt = heading(title_str, font_size=21, color=THEME.fg, weight="SEMIBOLD")
            top_row = VGroup(badge, t_txt).arrange(RIGHT, buff=0.15)

            content_items = [top_row]
            if sub_str is not None:
                s_txt = body(sub_str, font_size=16, color=THEME.muted_fg)
                content_items.append(s_txt)
            if extra_bottom is not None:
                content_items.append(extra_bottom)

            inner = VGroup(*content_items).arrange(DOWN, buff=0.12)
            box_w = max(min_w, inner.width + 0.56)
            box_h = max(height, inner.height + 0.36)
            box = ui_card(width=box_w, height=box_h, stroke_color=accent, stroke_width=2.0, corner_radius=0.2)
            inner.move_to(box.get_center())
            return VGroup(box, inner)

        # Tool chips inside Stage 2 card
        tool_chips = VGroup(
            _mini_chip(self.t("t_search"), THEME.chart_3, font_size=14),
            _mini_chip(self.t("t_calc"), THEME.chart_3, font_size=14),
            _mini_chip(self.t("t_code"), THEME.chart_3, font_size=14),
        ).arrange(RIGHT, buff=0.12)

        n1 = make_stage_card(self.t("s1_num"), self.t("s1_title"), self.t("s1_sub"), THEME.chart_1)
        n2 = make_stage_card(
            self.t("s2_num"), self.t("s2_title"), None, THEME.chart_3,
            min_w=3.35, height=1.28, extra_bottom=tool_chips,
        )
        n3 = make_stage_card(self.t("s3_num"), self.t("s3_title"), self.t("s3_sub"), THEME.chart_2)
        n4 = make_stage_card(self.t("s4_num"), self.t("s4_title"), self.t("s4_sub"), THEME.primary)

        # Balanced diamond positions inside safe bounds x ∈ [-6.2, 6.2], y ∈ [-3.15, 2.95]
        n1.move_to(np.array([cx, 2.15, 0.0]))
        n2.move_to(np.array([4.15, cy, 0.0]))
        n3.move_to(np.array([cx, -2.32, 0.0]))
        n4.move_to(np.array([-4.15, cy, 0.0]))

        # Clockwise curved connectors
        arc12 = CurvedArrow(
            n1.get_right() + RIGHT * 0.08 + DOWN * 0.05,
            n2.get_top() + UP * 0.08 + LEFT * 0.1,
            angle=-0.55, color=THEME.chart_1, stroke_width=3.2, tip_length=0.2,
        )
        arc23 = CurvedArrow(
            n2.get_bottom() + DOWN * 0.08 + LEFT * 0.1,
            n3.get_right() + RIGHT * 0.08 + UP * 0.05,
            angle=-0.55, color=THEME.chart_3, stroke_width=3.2, tip_length=0.2,
        )
        arc34 = CurvedArrow(
            n3.get_left() + LEFT * 0.08 + UP * 0.05,
            n4.get_bottom() + DOWN * 0.08 + RIGHT * 0.35,
            angle=-0.55, color=THEME.chart_2, stroke_width=3.2, tip_length=0.2,
        )
        arc41 = CurvedArrow(
            n4.get_top() + UP * 0.08 + RIGHT * 0.1,
            n1.get_left() + LEFT * 0.08 + DOWN * 0.05,
            angle=-0.55, color=THEME.primary, stroke_width=3.2, tip_length=0.2,
        )

        lbl_continue = body(self.t("arc_continue"), font_size=16, color=THEME.primary, weight="SEMIBOLD")
        lbl_continue.move_to(arc41.point_from_proportion(0.46) + UL * 0.42)

        # Exit branch from Stage 4 downward to Final Answer pill
        exit_pill_core = word_pill(self.t("exit_answer"), accent=THEME.chart_2, font_size=20, pad_x=0.3, pad_y=0.14)
        exit_chk = _check_badge(THEME.chart_2, radius=0.15)
        exit_chk.next_to(exit_pill_core, RIGHT, buff=0.12)
        exit_grp = VGroup(exit_pill_core, exit_chk)
        exit_grp.move_to(np.array([-4.55, -2.42, 0.0]))

        exit_arr = Arrow(
            np.array([-4.55, n4.get_bottom()[1] - 0.04, 0.0]),
            np.array([-4.55, exit_grp.get_top()[1] + 0.06, 0.0]),
            buff=0.06,
            color=THEME.chart_2,
            stroke_width=3.0,
            tip_length=0.18,
        )
        lbl_done = body(self.t("arc_done"), font_size=16, color=THEME.chart_2, weight="SEMIBOLD")
        lbl_done.next_to(exit_arr, LEFT, buff=0.14)

        with self.speak(self.t("vo3"), pad_after=0.35):
            self.play(
                FadeOut(self._act1_objects, shift=DOWN * 0.18),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(Create(orbit), FadeIn(core, scale=0.88), run_time=0.95)
            self.play(FadeIn(n1, shift=DOWN * 0.18), run_time=0.75)
            self.play(Create(arc12), FadeIn(n2, shift=LEFT * 0.18), run_time=0.95)
            self.play(
                LaggedStart(*[Indicate(ch, color=THEME.chart_3, scale_factor=1.12) for ch in tool_chips], lag_ratio=0.22),
                run_time=1.05,
            )
            self.play(Create(arc23), FadeIn(n3, shift=UP * 0.18), run_time=0.95)

        orb = Dot(arc12.get_start(), radius=0.11, color=THEME.primary)

        with self.speak(self.t("vo4"), pad_after=0.55):
            self.play(Create(arc34), FadeIn(n4, shift=RIGHT * 0.18), run_time=0.9)
            self.play(Create(arc41), FadeIn(lbl_continue), run_time=0.85)
            self.play(GrowArrow(exit_arr), FadeIn(lbl_done, exit_grp, shift=UP * 0.12), run_time=0.85)
            # One smooth full lap pulse around the iconic loop
            self.play(FadeIn(orb, scale=0.5), run_time=0.18)
            self.play(orb.animate.set_color(THEME.chart_1), MoveAlongPath(orb, arc12), run_time=0.55, rate_func=smooth)
            self.play(orb.animate.set_color(THEME.chart_3), MoveAlongPath(orb, arc23), run_time=0.55, rate_func=smooth)
            self.play(orb.animate.set_color(THEME.chart_2), MoveAlongPath(orb, arc34), run_time=0.55, rate_func=smooth)
            self.play(orb.animate.set_color(THEME.primary), MoveAlongPath(orb, arc41), run_time=0.55, rate_func=smooth)
            self.play(FadeOut(orb), Indicate(core_halo, color=THEME.primary, scale_factor=1.12), run_time=0.65)

        self._act2_objects = VGroup(
            orbit, core, n1, n2, n3, n4,
            arc12, arc23, arc34, arc41, lbl_continue,
            exit_arr, lbl_done, exit_grp,
        )

    # ------------------------------------------------------------------
    # ACT 3: Concrete Multi-Step Task — TWO Full Laps with Error Recovery
    # ------------------------------------------------------------------
    def _act3_two_lap_trace(self) -> None:
        new_chapter = top_bar(self.t("ch3"))

        # Top task banner (wide, centered, dynamic width)
        task_pre = heading(self.t("task_prefix"), font_size=20, color=THEME.primary, weight="SEMIBOLD")
        task_q = body(self.t("task_text"), font_size=21, color=THEME.fg, weight="MEDIUM")
        task_inner = VGroup(task_pre, task_q).arrange(RIGHT, buff=0.18)
        task_box = ui_card(
            width=max(9.8, task_inner.width + 0.8),
            height=0.72,
            stroke_color=THEME.primary,
            stroke_width=1.6,
            corner_radius=0.16,
        )
        task_box.move_to(UP * 2.48)
        task_inner.move_to(task_box.get_center())
        task_banner = VGroup(task_box, task_inner)

        # --- Left side: Compact live Agent Loop Ring ---
        rc = np.array([-3.52, -0.58, 0.0])
        ring_r = 1.78

        ring_track = Circle(
            radius=ring_r, stroke_color=THEME.border, stroke_width=2.2, stroke_opacity=0.65
        ).move_to(rc)
        ring_track.set_z_index(1)

        def make_mini_node(label: str, accent: str, pos: np.ndarray) -> VGroup:
            txt = heading(label, font_size=17, color=THEME.fg, weight="SEMIBOLD")
            box = RoundedRectangle(
                width=max(1.72, txt.width + 0.4),
                height=0.58,
                corner_radius=0.14,
                fill_color=THEME.card,
                fill_opacity=1.0,
                stroke_color=accent,
                stroke_width=2.0,
            )
            txt.move_to(box.get_center())
            grp = VGroup(box, txt)
            grp.move_to(pos)
            grp.set_z_index(10)
            return grp

        mn_plan = make_mini_node(self.t("ring_plan"), THEME.chart_1, rc + UP * ring_r)
        mn_tool = make_mini_node(self.t("ring_tool"), THEME.chart_3, rc + RIGHT * ring_r)
        mn_obs = make_mini_node(self.t("ring_obs"), THEME.chart_2, rc + DOWN * ring_r)
        mn_eval = make_mini_node(self.t("ring_eval"), THEME.primary, rc + LEFT * ring_r)

        # Directional arc paths on the ring (sit cleanly behind node cards!)
        seg_pt = Arc(radius=ring_r, start_angle=math.pi / 2, angle=-math.pi / 2, color=THEME.chart_1, stroke_width=3.6).move_arc_center_to(rc).set_z_index(2)
        seg_to = Arc(radius=ring_r, start_angle=0, angle=-math.pi / 2, color=THEME.chart_3, stroke_width=3.6).move_arc_center_to(rc).set_z_index(2)
        seg_oe = Arc(radius=ring_r, start_angle=-math.pi / 2, angle=-math.pi / 2, color=THEME.chart_8, stroke_width=3.6).move_arc_center_to(rc).set_z_index(2)
        seg_ep = Arc(radius=ring_r, start_angle=-math.pi, angle=-math.pi / 2, color=THEME.primary, stroke_width=3.6).move_arc_center_to(rc).set_z_index(2)

        seg_oe_ok = Arc(radius=ring_r, start_angle=-math.pi / 2, angle=-math.pi / 2, color=THEME.chart_2, stroke_width=3.6).move_arc_center_to(rc).set_z_index(2)

        lap_badge_1 = word_pill(self.t("lap_1"), accent=THEME.chart_3, font_size=16, pad_x=0.22, pad_y=0.1)
        lap_badge_1.move_to(rc).set_z_index(10)
        lap_badge_2 = word_pill(self.t("lap_2"), accent=THEME.chart_2, font_size=16, pad_x=0.22, pad_y=0.1)
        lap_badge_2.move_to(rc).set_z_index(10)

        # --- Right side: Growing Context Transcript Card ---
        trace_card = ui_card(width=6.35, height=4.72, stroke_color=THEME.border)
        trace_card.move_to(np.array([2.85, -0.58, 0.0]))

        t_head = heading(self.t("trace_title"), font_size=22, color=THEME.fg, weight="SEMIBOLD")
        t_head.next_to(trace_card.get_top(), DOWN, buff=0.26).align_to(trace_card.get_left(), LEFT).shift(RIGHT * 0.32)
        t_sub = body(self.t("trace_sub"), font_size=15, color=THEME.muted_fg)
        t_sub.next_to(t_head, DOWN, buff=0.07, aligned_edge=LEFT)
        t_div = Line(
            trace_card.get_left() + RIGHT * 0.32,
            trace_card.get_right() + LEFT * 0.32,
            color=THEME.border,
            stroke_width=1.2,
        )
        t_div.set_y(t_sub.get_bottom()[1] - 0.18)
        t_div.set_x(trace_card.get_x())

        row_w = 5.72

        def make_trace_row(
            tag: str, val: str, accent: str, is_mono: bool = False,
            icon: VGroup | None = None, fill_tint: bool = False,
        ) -> VGroup:
            bg = RoundedRectangle(
                width=row_w,
                height=0.66,
                corner_radius=0.12,
                fill_color=accent if fill_tint else THEME.bg,
                fill_opacity=0.13 if fill_tint else 0.88,
                stroke_color=accent if fill_tint else THEME.border,
                stroke_width=1.5 if fill_tint else 1.1,
            )
            stripe = RoundedRectangle(
                width=0.07, height=0.44, corner_radius=0.035,
                fill_color=accent, fill_opacity=1.0, stroke_width=0,
            ).next_to(bg.get_left(), RIGHT, buff=0.12)

            k_txt = heading(tag, font_size=15, color=accent, weight="SEMIBOLD")
            v_txt = mono(val, font_size=14.5, color=THEME.fg) if is_mono else body(val, font_size=16, color=THEME.fg, weight="MEDIUM")

            # Auto-fit value text if very long so it never overflows the row
            max_v_w = row_w - 0.52 - (0.35 if icon else 0.0)
            if v_txt.width > max_v_w:
                v_txt.scale_to_fit_width(max_v_w)

            txt_stack = VGroup(k_txt, v_txt).arrange(DOWN, buff=0.04, aligned_edge=LEFT)
            txt_stack.next_to(stripe, RIGHT, buff=0.16)
            txt_stack.set_y(bg.get_y())

            grp = VGroup(bg, stripe, txt_stack)
            if icon is not None:
                icon.next_to(bg.get_right(), LEFT, buff=0.16)
                icon.set_y(bg.get_y())
                grp.add(icon)
            return grp

        # Lap 1 rows
        r1_plan = make_trace_row(self.t("l1_plan_k"), self.t("l1_plan_v"), THEME.chart_1)
        r1_tool = make_trace_row(self.t("l1_tool_k"), self.t("l1_tool_v"), THEME.chart_3, is_mono=True)
        r1_obs = make_trace_row(
            self.t("l1_obs_k"), self.t("l1_obs_v"), THEME.chart_8,
            icon=_warn_badge(THEME.chart_8, radius=0.15), fill_tint=True,
        )
        r1_eval = make_trace_row(self.t("l1_eval_k"), self.t("l1_eval_v"), THEME.primary)

        lap1_rows = VGroup(r1_plan, r1_tool, r1_obs, r1_eval).arrange(DOWN, buff=0.16)
        lap1_rows.next_to(t_div, DOWN, buff=0.22)
        lap1_rows.set_x(trace_card.get_x())

        # Compact Lap 1 memory strip (persists in context during Lap 2!)
        l1_mem_txt = mono(self.t("l1_compact"), font_size=13.5, color=THEME.chart_8)
        if l1_mem_txt.width > row_w - 0.42:
            l1_mem_txt.scale_to_fit_width(row_w - 0.42)
        l1_mem_bg = RoundedRectangle(
            width=row_w, height=0.42, corner_radius=0.1,
            fill_color=THEME.chart_8, fill_opacity=0.1,
            stroke_color=THEME.chart_8, stroke_opacity=0.55, stroke_width=1.1,
        )
        l1_mem_txt.move_to(l1_mem_bg.get_center())
        l1_compact = VGroup(l1_mem_bg, l1_mem_txt)
        l1_compact.next_to(t_div, DOWN, buff=0.18)
        l1_compact.set_x(trace_card.get_x())

        # Lap 2 rows (slightly tighter height 0.60 to fit effortlessly below l1_compact)
        def make_trace_row_compact(
            tag: str, val: str, accent: str, is_mono: bool = False,
            icon: VGroup | None = None, fill_tint: bool = False,
        ) -> VGroup:
            bg = RoundedRectangle(
                width=row_w,
                height=0.61,
                corner_radius=0.12,
                fill_color=accent if fill_tint else THEME.bg,
                fill_opacity=0.14 if fill_tint else 0.88,
                stroke_color=accent if fill_tint else THEME.border,
                stroke_width=1.6 if fill_tint else 1.1,
            )
            stripe = RoundedRectangle(
                width=0.07, height=0.40, corner_radius=0.035,
                fill_color=accent, fill_opacity=1.0, stroke_width=0,
            ).next_to(bg.get_left(), RIGHT, buff=0.12)

            k_txt = heading(tag, font_size=14.5, color=accent, weight="SEMIBOLD")
            v_txt = mono(val, font_size=13.5, color=THEME.fg) if is_mono else body(val, font_size=15.5, color=THEME.fg, weight="MEDIUM")
            max_v_w = row_w - 0.52 - (0.36 if icon else 0.0)
            if v_txt.width > max_v_w:
                v_txt.scale_to_fit_width(max_v_w)

            txt_stack = VGroup(k_txt, v_txt).arrange(DOWN, buff=0.03, aligned_edge=LEFT)
            txt_stack.next_to(stripe, RIGHT, buff=0.16)
            txt_stack.set_y(bg.get_y())

            grp = VGroup(bg, stripe, txt_stack)
            if icon is not None:
                icon.next_to(bg.get_right(), LEFT, buff=0.16)
                icon.set_y(bg.get_y())
                grp.add(icon)
            return grp

        r2_plan = make_trace_row_compact(self.t("l2_plan_k"), self.t("l2_plan_v"), THEME.chart_1)
        r2_tool = make_trace_row_compact(self.t("l2_tool_k"), self.t("l2_tool_v"), THEME.chart_3, is_mono=True)
        r2_obs = make_trace_row_compact(
            self.t("l2_obs_k"), self.t("l2_obs_v"), THEME.chart_2,
            icon=_check_badge(THEME.chart_2, radius=0.14), fill_tint=True,
        )
        r2_eval = make_trace_row_compact(
            self.t("l2_eval_k"), self.t("l2_eval_v"), THEME.chart_2,
            icon=_check_badge(THEME.chart_2, radius=0.14), fill_tint=True,
        )

        lap2_rows = VGroup(r2_plan, r2_tool, r2_obs, r2_eval).arrange(DOWN, buff=0.13)
        lap2_rows.next_to(l1_compact, DOWN, buff=0.15)
        lap2_rows.set_x(trace_card.get_x())

        tracer = Dot(mn_plan.get_center(), radius=0.11, color=THEME.chart_1).set_z_index(4)

        # --- VO 5: Setup + Lap 1 Plan -> Tool -> Error Observation ---
        with self.speak(self.t("vo5"), pad_after=0.35):
            self.play(
                FadeOut(self._act2_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.7,
            )
            self.play(
                FadeIn(task_banner, shift=DOWN * 0.15),
                Create(ring_track),
                FadeIn(mn_plan, mn_tool, mn_obs, mn_eval, lap_badge_1),
                FadeIn(trace_card, t_head, t_sub, t_div),
                run_time=1.1,
            )
            # Step 1: Plan
            self.play(
                Indicate(mn_plan[0], color=THEME.chart_1, scale_factor=1.08),
                FadeIn(r1_plan, shift=LEFT * 0.18),
                run_time=0.85,
            )
            # Step 2: Tool
            self.play(
                Create(seg_pt),
                MoveAlongPath(tracer, seg_pt),
                FadeIn(r1_tool, shift=LEFT * 0.18),
                run_time=1.0,
            )
            self.play(Indicate(mn_tool[0], color=THEME.chart_3, scale_factor=1.08), run_time=0.45)
            # Step 3: Error Observation!
            self.play(
                tracer.animate.set_color(THEME.chart_8),
                Create(seg_to),
                MoveAlongPath(tracer, seg_to),
                run_time=0.85,
            )
            self.play(
                mn_obs[0].animate.set_stroke(THEME.chart_8, width=2.6),
                FadeIn(r1_obs, shift=LEFT * 0.18),
                run_time=0.8,
            )

        # --- VO 6: Evaluate Error -> Loop back into Lap 2 -> Adjusted Plan + Tools ---
        with self.speak(self.t("vo6"), pad_after=0.35):
            # Step 4: Evaluate -> Continue!
            self.play(
                Create(seg_oe),
                MoveAlongPath(tracer, seg_oe),
                FadeIn(r1_eval, shift=LEFT * 0.18),
                run_time=0.9,
            )
            # Complete Lap 1 back to Plan & compress Lap 1 into context memory
            self.play(
                tracer.animate.set_color(THEME.primary),
                Create(seg_ep),
                MoveAlongPath(tracer, seg_ep),
                run_time=0.85,
            )
            self.play(
                Transform(lap_badge_1, lap_badge_2),
                FadeOut(seg_pt, seg_to, seg_oe, seg_ep),
                mn_obs[0].animate.set_stroke(THEME.chart_2, width=2.0),
                Transform(lap1_rows, l1_compact),
                run_time=0.95,
            )
            # Lap 2: Adjusted Plan
            seg_pt_2 = seg_pt.copy().set_z_index(2)
            seg_to_2 = seg_to.copy().set_z_index(2)
            self.play(
                Indicate(mn_plan[0], color=THEME.chart_1, scale_factor=1.08),
                FadeIn(r2_plan, shift=LEFT * 0.18),
                run_time=0.85,
            )
            # Lap 2: Tools (Search + Calculator)
            self.play(
                tracer.animate.set_color(THEME.chart_3),
                Create(seg_pt_2),
                MoveAlongPath(tracer, seg_pt_2),
                FadeIn(r2_tool, shift=LEFT * 0.18),
                run_time=1.0,
            )
            self.play(Indicate(mn_tool[0], color=THEME.chart_3, scale_factor=1.08), run_time=0.5)

        # --- VO 7: Lap 2 Observe Success -> Evaluate Done -> Final Answer ---
        with self.speak(self.t("vo7"), pad_after=0.5):
            self.play(
                tracer.animate.set_color(THEME.chart_2),
                Create(seg_to_2),
                MoveAlongPath(tracer, seg_to_2),
                FadeIn(r2_obs, shift=LEFT * 0.18),
                run_time=0.95,
            )
            self.play(
                Create(seg_oe_ok),
                MoveAlongPath(tracer, seg_oe_ok),
                run_time=0.85,
            )
            self.play(
                Indicate(mn_eval[0], color=THEME.chart_2, scale_factor=1.08),
                FadeIn(r2_eval, shift=LEFT * 0.18),
                FadeOut(tracer),
                run_time=0.85,
            )

        self._act3_objects = VGroup(
            task_banner, ring_track, mn_plan, mn_tool, mn_obs, mn_eval,
            lap_badge_1, seg_pt_2, seg_to_2, seg_oe_ok,
            trace_card, t_head, t_sub, t_div, lap1_rows, lap2_rows,
        )

    # ------------------------------------------------------------------
    # ACT 4: Autonomy & Guardrails (Sandbox, Approval Gate, Human-in-the-Loop)
    # ------------------------------------------------------------------
    def _act4_autonomy_and_guardrails(self) -> None:
        new_chapter = top_bar(self.t("ch4"))

        # Left: Agent hub
        agent_box = ui_card(width=2.55, height=1.55, stroke_color=THEME.primary, stroke_width=2.2)
        agent_box.move_to(np.array([-4.55, 0.25, 0.0]))
        ag_t = heading(self.t("agent_box"), font_size=23, color=THEME.fg, weight="BOLD")
        ag_s = body(self.t("agent_sub"), font_size=15, color=THEME.primary, weight="MEDIUM")
        ag_txt = VGroup(ag_t, ag_s).arrange(DOWN, buff=0.1).move_to(agent_box.get_center())
        agent_node = VGroup(agent_box, ag_txt)

        # Right: 4 escalating real-world tools (spacious gap above Code for Sandbox badge)
        tools_spec = [
            (self.t("tool_web"), self.t("tool_web_tag"), THEME.chart_1, 2.02),
            (self.t("tool_calc"), self.t("tool_calc_tag"), THEME.chart_2, 1.00),
            (self.t("tool_code"), self.t("tool_code_tag"), THEME.chart_3, -0.28),
            (self.t("tool_mail"), self.t("tool_mail_tag"), THEME.chart_8, -1.52),
        ]

        tool_nodes = VGroup()
        tool_arrows = VGroup()
        for name, tag, col, ty in tools_spec:
            t_lbl = heading(name, font_size=18.5, color=THEME.fg, weight="SEMIBOLD")
            t_tag = _mini_chip(tag, col, font_size=13, pad_x=0.12, pad_y=0.05)
            box = ui_card(width=4.12, height=0.74, stroke_color=col, stroke_width=1.8, corner_radius=0.16)
            box.move_to(np.array([3.85, ty, 0.0]))
            t_lbl.next_to(box.get_left(), RIGHT, buff=0.22)
            t_tag.next_to(box.get_right(), LEFT, buff=0.18)
            t_lbl.set_y(box.get_y())
            t_tag.set_y(box.get_y())
            node = VGroup(box, t_lbl, t_tag).set_z_index(3)
            tool_nodes.add(node)

            arr = Arrow(
                agent_box.get_right() + RIGHT * 0.04,
                box.get_left() + LEFT * 0.04,
                buff=0.08,
                color=col,
                stroke_width=2.6,
                tip_length=0.18,
            ).set_z_index(2)
            tool_arrows.add(arr)

        # Bottom spectrum: Risk & Impact bar
        spec_w = 9.2
        seg1 = RoundedRectangle(width=spec_w / 3, height=0.16, corner_radius=0.06, fill_color=THEME.chart_2, fill_opacity=0.85, stroke_width=0)
        seg2 = RoundedRectangle(width=spec_w / 3, height=0.16, corner_radius=0.06, fill_color=THEME.chart_3, fill_opacity=0.85, stroke_width=0)
        seg3 = RoundedRectangle(width=spec_w / 3, height=0.16, corner_radius=0.06, fill_color=THEME.chart_8, fill_opacity=0.85, stroke_width=0)
        risk_bar = VGroup(seg1, seg2, seg3).arrange(RIGHT, buff=0.08)
        risk_bar.move_to(DOWN * 2.55)

        rl_low = body(self.t("risk_low"), font_size=15, color=THEME.chart_2, weight="MEDIUM")
        rl_high = body(self.t("risk_high"), font_size=15, color=THEME.chart_8, weight="MEDIUM")
        rl_low.next_to(risk_bar, DOWN, buff=0.12).align_to(risk_bar, LEFT)
        rl_high.next_to(risk_bar, DOWN, buff=0.12).align_to(risk_bar, RIGHT)
        risk_meter = VGroup(risk_bar, rl_low, rl_high)

        # --- Guardrails overlay (Act 4, vo9) ---
        # 1. Vertical guardrail line at x = -0.55
        guard_x = -0.55
        guard_line = DashedVMobject(
            Line(np.array([guard_x, 2.32, 0.0]), np.array([guard_x, -1.98, 0.0]), color=THEME.primary, stroke_width=2.4),
            num_dashes=26,
        ).set_z_index(1)
        guard_hdr = kicker(self.t("guard_header"), color=THEME.primary)
        guard_hdr.next_to(guard_line, UP, buff=0.12)

        # 2. Sandbox dashed frame around Code tool (tool_nodes[2]) with fieldset legend badge
        code_box = tool_nodes[2][0]
        sandbox_frame = DashedVMobject(
            RoundedRectangle(
                width=code_box.width + 0.36,
                height=code_box.height + 0.30,
                corner_radius=0.22,
                stroke_color=THEME.chart_3,
                stroke_width=2.2,
            ).move_to(code_box.get_center()),
            num_dashes=36,
        ).set_z_index(4)
        sandbox_tag = _mini_chip(self.t("sandbox_lbl"), THEME.chart_3, font_size=13, pad_x=0.14, pad_y=0.05)
        sandbox_tag.move_to(np.array([sandbox_frame.get_right()[0] - 0.62, sandbox_frame.get_top()[1], 0.0]))
        sandbox_tag.set_z_index(6)

        # 3. Approval gate + Human check on Email arrow (tool_arrows[3])
        p_start = tool_arrows[3].get_start()
        p_end = tool_arrows[3].get_end()
        frac = (guard_x - p_start[0]) / (p_end[0] - p_start[0])
        gate_pt = p_start + frac * (p_end - p_start)

        shield = _shield_icon(THEME.chart_8, scale=0.24)
        gate_txt = heading(self.t("gate_lbl"), font_size=15, color=THEME.chart_8, weight="BOLD")
        gate_inner = VGroup(shield, gate_txt).arrange(RIGHT, buff=0.1)
        gate_bg = RoundedRectangle(
            width=gate_inner.width + 0.34,
            height=0.52,
            corner_radius=0.14,
            fill_color=THEME.card,
            fill_opacity=1.0,
            stroke_color=THEME.chart_8,
            stroke_width=2.0,
        ).move_to(gate_pt)
        gate_inner.move_to(gate_bg.get_center())
        gate_badge = VGroup(gate_bg, gate_inner).set_z_index(8)

        # Human-in-the-loop pill right below gate
        human_chk = _check_badge(THEME.primary, radius=0.13)
        human_txt = heading(self.t("human_lbl"), font_size=15, color=THEME.primary, weight="SEMIBOLD")
        human_inner = VGroup(human_chk, human_txt).arrange(RIGHT, buff=0.1)
        human_bg = RoundedRectangle(
            width=human_inner.width + 0.32,
            height=0.46,
            corner_radius=0.14,
            fill_color=THEME.card,
            fill_opacity=1.0,
            stroke_color=THEME.primary,
            stroke_width=1.8,
        )
        human_bg.next_to(gate_badge, DOWN, buff=0.14)
        human_inner.move_to(human_bg.get_center())
        human_badge = VGroup(human_bg, human_inner).set_z_index(8)

        # Bottom summary guardrail pills (replace risk meter cleanly)
        guard_pills = VGroup(
            word_pill(self.t("pill_sandbox"), accent=THEME.chart_3, font_size=17, pad_x=0.26, pad_y=0.11),
            word_pill(self.t("pill_gate"), accent=THEME.chart_8, font_size=17, pad_x=0.26, pad_y=0.11),
            word_pill(self.t("pill_human"), accent=THEME.primary, font_size=17, pad_x=0.26, pad_y=0.11),
        ).arrange(RIGHT, buff=0.38)
        guard_pills.move_to(DOWN * 2.68)

        risk_pulse = Dot(p_start, radius=0.095, color=THEME.chart_8)

        with self.speak(self.t("vo8"), pad_after=0.35):
            self.play(
                FadeOut(self._act3_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(FadeIn(agent_node, shift=RIGHT * 0.18), run_time=0.75)
            self.play(
                LaggedStart(
                    *[FadeIn(n, shift=LEFT * 0.18) for n in tool_nodes],
                    lag_ratio=0.18,
                ),
                LaggedStart(
                    *[GrowArrow(a) for a in tool_arrows],
                    lag_ratio=0.18,
                ),
                run_time=1.8,
            )
            self.play(FadeIn(risk_meter, shift=UP * 0.15), run_time=0.75)
            # Show unguarded red action shooting straight to Send Email
            self.play(FadeIn(risk_pulse, scale=0.6), run_time=0.18)
            self.play(MoveAlongPath(risk_pulse, Line(p_start, p_end)), run_time=0.75, rate_func=smooth)
            self.play(Indicate(tool_nodes[3][0], color=THEME.chart_8, scale_factor=1.06), FadeOut(risk_pulse), run_time=0.6)

        blocked_pulse = Dot(p_start, radius=0.095, color=THEME.chart_8)

        with self.speak(self.t("vo9"), pad_after=0.5):
            self.play(
                Create(guard_line),
                FadeIn(guard_hdr, shift=DOWN * 0.1),
                run_time=0.85,
            )
            # Sandbox locks around Run Code
            self.play(Create(sandbox_frame), FadeIn(sandbox_tag, shift=DOWN * 0.08), run_time=0.85)
            # Approval gate drops onto Send Email arrow and stops incoming action!
            self.play(FadeIn(gate_badge, scale=0.85), run_time=0.65)
            self.play(FadeIn(blocked_pulse, scale=0.6), run_time=0.15)
            self.play(MoveAlongPath(blocked_pulse, Line(p_start, gate_pt)), run_time=0.55, rate_func=smooth)
            self.play(
                Indicate(gate_badge, color=THEME.chart_8, scale_factor=1.08),
                FadeOut(blocked_pulse),
                run_time=0.5,
            )
            # Human-in-the-loop badge + bottom guardrail pills
            self.play(
                FadeIn(human_badge, shift=UP * 0.12),
                FadeOut(risk_meter, shift=DOWN * 0.12),
                FadeIn(guard_pills, shift=UP * 0.15),
                run_time=0.9,
            )

        self._act4_objects = VGroup(
            agent_node, tool_nodes, tool_arrows,
            guard_line, guard_hdr, sandbox_frame, sandbox_tag,
            gate_badge, human_badge, guard_pills,
        )

    # ------------------------------------------------------------------
    # ACT 5: Core Mechanism Equation + CTA to Interactive Agent Loop
    # ------------------------------------------------------------------
    def _act5_summary_and_cta(self) -> None:
        new_chapter = top_bar(self.t("ch5"))

        # Crisp formula: Language Model + Loop + Tools = AI Agent
        p_model = word_pill(self.t("eq_model"), accent=THEME.chart_1, font_size=24, pad_x=0.34, pad_y=0.16)
        plus1 = heading("+", font_size=30, color=THEME.muted_fg)
        p_loop = word_pill(self.t("eq_loop"), accent=THEME.primary, font_size=24, pad_x=0.34, pad_y=0.16)
        plus2 = heading("+", font_size=30, color=THEME.muted_fg)
        p_tools = word_pill(self.t("eq_tools"), accent=THEME.chart_3, font_size=24, pad_x=0.34, pad_y=0.16)
        eq_sign = heading("=", font_size=30, color=THEME.primary)
        p_agent = word_pill(self.t("eq_agent"), accent=THEME.chart_2, font_size=24, pad_x=0.36, pad_y=0.16, filled=True)

        formula = VGroup(p_model, plus1, p_loop, plus2, p_tools, eq_sign, p_agent).arrange(RIGHT, buff=0.22)
        if formula.width > 12.0:
            formula.scale_to_fit_width(12.0)
        formula.move_to(UP * 1.15)

        # CTA card connecting straight to the interactive lab above
        cta_title = heading(self.t("cta_title"), font_size=27, color=THEME.fg)
        cta_sub = body(self.t("cta_sub"), font_size=19, color=THEME.primary, weight="MEDIUM")
        cta_txt = VGroup(cta_title, cta_sub).arrange(DOWN, buff=0.15)
        cta_w = min(12.0, max(9.6, cta_txt.width + 1.1))
        if cta_txt.width > cta_w - 0.8:
            cta_txt.scale_to_fit_width(cta_w - 0.8)
        cta_box = ui_card(
            width=cta_w,
            height=1.42,
            stroke_color=THEME.primary,
            stroke_width=2.0,
        )
        cta_box.move_to(DOWN * 0.95)
        cta_txt.move_to(cta_box.get_center())
        cta_group = VGroup(cta_box, cta_txt)

        with self.speak(self.t("vo10"), pad_after=0.75):
            self.play(
                FadeOut(self._act4_objects, shift=DOWN * 0.15),
                Transform(self.chapter, new_chapter),
                run_time=0.75,
            )
            self.play(
                LaggedStart(
                    FadeIn(p_model, shift=UP * 0.15),
                    FadeIn(plus1),
                    FadeIn(p_loop, shift=UP * 0.15),
                    FadeIn(plus2),
                    FadeIn(p_tools, shift=UP * 0.15),
                    FadeIn(eq_sign),
                    FadeIn(p_agent, scale=0.88),
                    lag_ratio=0.16,
                ),
                run_time=2.0,
            )
            self.wait(0.6)
            self.play(FadeIn(cta_group, shift=UP * 0.2), run_time=0.95)

        self.wait(0.5)
        self.play(FadeOut(formula, cta_group, self.chapter), run_time=0.7)
