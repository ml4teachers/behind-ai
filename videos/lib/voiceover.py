"""Synchronized Gemini TTS voiceover + automatic WebVTT & 48kHz audio manifest for Manim.

Uses Google's newest `gemini-3.8-flash-tts` via Vertex AI (with automatic
fallback chain) and the existing behind-ai GCP service account credentials
(`GOOGLE_APPLICATION_CREDENTIALS` from `.env.local` or `gcp-service-account.json`
in the repo root).

Architecture note:
We intentionally bypass Manim's built-in `self.add_sound()` (which uses pydub's
11kHz `AudioSegment.silent()` and can drop Cue 1 when partial-movie caching is
active). Instead, `BehindAIScene` records exact `(start_time, wav_path)` entries
into `<slug>.<lang>.audio.json`, and `render.py` mixes them sample-accurately in
48 kHz float32 directly into the final MP4 with verified sync.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import socket
import subprocess
import time
import wave
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import requests
import urllib3.util.connection as urllib3_cn
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from manim import Scene

from .theme import ROOT_DIR, THEME, brand_watermark, register_behind_ai_fonts

# Force IPv4 so macOS dual-stack environments don't hit IPv6 ConnectionRefused
urllib3_cn.allowed_gai_family = lambda: socket.AF_INET

REPO_ROOT = ROOT_DIR.parent
CACHE_DIR = ROOT_DIR / ".cache" / "tts"

# Load behind-ai's .env.local so GOOGLE_APPLICATION_CREDENTIALS works out of the box
load_dotenv(REPO_ROOT / ".env.local")

# Candidate chain (newest & highest quality first; mirrors src/lib/vertex-models.ts pattern)
TTS_MODEL_CANDIDATES: list[tuple[str, str]] = [
    ("global", os.environ.get("BEHIND_AI_TTS_MODEL", "gemini-3.8-flash-tts")),
    ("global", "gemini-3.1-flash-tts-preview"),
    ("global", "gemini-2.5-pro-tts"),
    ("europe-west1", "gemini-2.5-pro-tts"),
]

# Prebuilt Gemini TTS voice: Charon = warm, calm, clear science-explainer voice.
DEFAULT_VOICE = os.environ.get("BEHIND_AI_VOICE", "Charon")

LANG_TO_TTS_CODE: dict[str, str] = {
    "de": "de-DE",
    "en": "en-US",
}

# Phonetic overrides applied ONLY to the German TTS input string so English AI
# acronyms sound natural in German narration while WebVTT subtitles keep clean spelling.
DE_PRONUNCIATION_MAP: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bRAG\b"), "Räg"),
    (re.compile(r"\bRLHF\b"), "Ar-El-Eitsch-Ef"),
    (re.compile(r"\bRLVR\b"), "Ar-El-Wi-Ar"),
    (re.compile(r"\bBPE\b"), "Bi-Pi-Ih"),
    (re.compile(r"\bMLP\b"), "Em-El-Pi"),
]

_CACHED_CREDS: service_account.Credentials | None = None
_CACHED_PROJECT_ID: str | None = None
_HTTP_SESSION = requests.Session()


def get_active_lang() -> str:
    raw = os.environ.get("BEHIND_AI_LANG", "de").strip().lower()
    return "en" if raw.startswith("en") else "de"


def _apply_pronunciation(text: str, language_code: str) -> str:
    if not language_code.lower().startswith("de"):
        return text
    spoken = text
    for pattern, replacement in DE_PRONUNCIATION_MAP:
        spoken = pattern.sub(replacement, spoken)
    return spoken


def _resolve_gcp_auth() -> tuple[str, str]:
    """Return (project_id, bearer_token) from behind-ai GCP service account."""
    global _CACHED_CREDS, _CACHED_PROJECT_ID

    if _CACHED_CREDS is None or _CACHED_PROJECT_ID is None:
        cred_env = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
        candidates = []
        if cred_env:
            p = Path(cred_env)
            candidates.append(p if p.is_absolute() else (REPO_ROOT / p))
        candidates.append(REPO_ROOT / "gcp-service-account.json")

        sa_path = next((p.resolve() for p in candidates if p.exists()), None)
        if sa_path is None:
            raise RuntimeError(
                "GCP Service Account nicht gefunden. Setze GOOGLE_APPLICATION_CREDENTIALS "
                "in .env.local oder lege gcp-service-account.json im Projekt-Root ab."
            )

        info = json.loads(sa_path.read_text(encoding="utf-8"))
        _CACHED_PROJECT_ID = os.environ.get("GCP_PROJECT_ID") or info["project_id"]
        _CACHED_CREDS = service_account.Credentials.from_service_account_file(
            str(sa_path),
            scopes=["https://www.googleapis.com/auth/cloud-platform"],
        )

    if not _CACHED_CREDS.valid:
        _CACHED_CREDS.refresh(Request())

    assert _CACHED_PROJECT_ID is not None and _CACHED_CREDS.token is not None
    return _CACHED_PROJECT_ID, _CACHED_CREDS.token


def _probe_duration(audio_path: Path) -> float:
    """Return exact audio duration in seconds via ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        text=True,
    ).strip()
    return float(out)


def _audio_bytes_to_clean_wav(
    raw_bytes: bytes,
    out_wav: Path,
    mime_type: str = "",
    sample_rate: int = 24000,
) -> None:
    """Write Gemini TTS audio (WAV or raw 16-bit LE PCM) and normalize cleanly without clipping tails.

    Gemini 3.8 TTS naturally includes clean leading/trailing decay (~10ms lead,
    ~200-250ms trail). We avoid `silenceremove` so final consonants and room decay
    are never cut off, and instead apply smooth half-sine fades, a breath cushion,
    and -16 LUFS broadcast loudness normalization at 48 kHz.
    """
    pid = os.getpid()
    raw_wav = out_wav.with_name(f"{out_wav.stem}.{pid}.raw.wav")
    tmp_wav = out_wav.with_name(f"{out_wav.stem}.{pid}.norm.wav")

    try:
        if raw_bytes[:4] == b"RIFF" or "wav" in mime_type.lower():
            raw_wav.write_bytes(raw_bytes)
        else:
            with wave.open(str(raw_wav), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # signed 16-bit little-endian
                wf.setframerate(sample_rate)
                wf.writeframes(raw_bytes)

        raw_dur = _probe_duration(raw_wav)
        fade_out_dur = min(0.10, max(0.03, raw_dur * 0.05))
        fade_out_start = max(0.0, raw_dur - fade_out_dur)

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_wav),
                "-af",
                (
                    "afade=t=in:st=0:d=0.02:curve=hsin,"
                    f"afade=t=out:st={fade_out_start:.3f}:d={fade_out_dur:.3f}:curve=hsin,"
                    "adelay=60|60,"
                    "apad=pad_dur=0.14,"
                    "loudnorm=I=-16:TP=-1.5:LRA=9"
                ),
                "-ar",
                "48000",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(tmp_wav),
            ],
            check=True,
        )
        os.replace(tmp_wav, out_wav)
    finally:
        raw_wav.unlink(missing_ok=True)
        tmp_wav.unlink(missing_ok=True)


def synthesize_tts(
    text: str,
    voice: str = DEFAULT_VOICE,
    language_code: str = "de-DE",
) -> tuple[Path, float]:
    """Synthesize speech via Vertex AI Gemini TTS (cached locally) and return (wav_path, duration)."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    spoken_text = _apply_pronunciation(text, language_code)
    primary_model = TTS_MODEL_CANDIDATES[0][1]
    cache_key = hashlib.sha256(
        f"v4|{primary_model}|{voice}|{language_code}|{spoken_text}".encode("utf-8")
    ).hexdigest()[:18]
    wav_path = CACHE_DIR / f"{cache_key}.wav"

    if wav_path.exists() and wav_path.stat().st_size > 1000:
        return wav_path, _probe_duration(wav_path)

    project_id, token = _resolve_gcp_auth()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": spoken_text}],
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "languageCode": language_code,
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice},
                },
            },
        },
    }

    last_err: Exception | None = None
    for loc, model in TTS_MODEL_CANDIDATES:
        host = "aiplatform.googleapis.com" if loc == "global" else f"{loc}-aiplatform.googleapis.com"
        url = (
            f"https://{host}/v1/projects/{project_id}"
            f"/locations/{loc}/publishers/google/models/{model}:generateContent"
        )
        for attempt in range(4):
            try:
                resp = _HTTP_SESSION.post(url, headers=headers, json=payload, timeout=45)
                if resp.status_code == 404:
                    last_err = RuntimeError(f"404 on {loc}/{model}: {resp.text[:200]}")
                    break
                if resp.status_code in (429, 500, 502, 503, 504):
                    last_err = RuntimeError(f"{resp.status_code} on {loc}/{model}")
                    time.sleep(2.0 * (attempt + 1))
                    continue
                resp.raise_for_status()
                data = resp.json()
                parts = data["candidates"][0]["content"]["parts"]
                inline = next(p["inlineData"] for p in parts if "inlineData" in p)
                raw_bytes = base64.b64decode(inline["data"])
                sample_rate = 24000
                mime = inline.get("mimeType", "")
                if "rate=" in mime:
                    try:
                        sample_rate = int(mime.split("rate=")[1].split(";")[0])
                    except ValueError:
                        pass
                _audio_bytes_to_clean_wav(
                    raw_bytes, wav_path, mime_type=mime, sample_rate=sample_rate
                )
                return wav_path, _probe_duration(wav_path)
            except Exception as exc:
                last_err = exc
                time.sleep(1.5 * (attempt + 1))

    raise RuntimeError(f"Gemini TTS failed for text: {spoken_text!r}. Last error: {last_err}")


def _fmt_vtt_ts(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


@dataclass
class VoiceoverTracker:
    scene: Scene
    start_time: float
    duration: float

    @property
    def elapsed(self) -> float:
        return self.scene.renderer.time - self.start_time

    @property
    def remaining(self) -> float:
        return max(0.0, self.duration - self.elapsed)

    def wait_until_end(self, extra: float = 0.0) -> None:
        rem = self.remaining + extra
        if rem > 0.02:
            self.scene.wait(rem)


class BehindAIScene(Scene):
    """Base Manim Scene with behind-ai theme, watermark, bilingual Gemini TTS, and WebVTT export."""

    voice: str = DEFAULT_VOICE
    vtt_output_path: Path | None = None

    def setup(self) -> None:
        register_behind_ai_fonts()
        self.lang: str = get_active_lang()
        self.language_code: str = os.environ.get(
            "BEHIND_AI_TTS_LANG",
            LANG_TO_TTS_CODE.get(self.lang, "de-DE"),
        )
        self.camera.background_color = THEME.bg
        self._subtitles: list[tuple[float, float, str]] = []
        self._audio_cues: list[dict[str, object]] = []
        self._watermark = brand_watermark()
        self.add(self._watermark)

    @contextmanager
    def speak(
        self,
        text: str,
        *,
        subtitle: str | None = None,
        pad_after: float = 0.4,
        gain_db: float = 0.0,
    ) -> Iterator[VoiceoverTracker]:
        """Record synchronized Gemini TTS voiceover for sample-accurate 48kHz muxing in render.py."""
        wav_path, duration = synthesize_tts(
            text=text,
            voice=self.voice,
            language_code=self.language_code,
        )
        start_time = float(self.renderer.time)
        self._audio_cues.append(
            {
                "start": round(start_time, 4),
                "duration": round(duration, 4),
                "wav": str(wav_path.resolve()),
                "gain_db": float(gain_db),
            }
        )
        self._subtitles.append((start_time, start_time + duration, subtitle or text))

        tracker = VoiceoverTracker(scene=self, start_time=start_time, duration=duration)
        yield tracker

        # Ensure comfortable, unhurried breathing room between sentences (at least 0.55s)
        tracker.wait_until_end(extra=max(pad_after, 0.55))

    def write_subtitles(self, output_path: Path) -> None:
        """Write collected voiceover cues as a WebVTT (.vtt) file."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        lines = ["WEBVTT", ""]
        for idx, (start, end, text) in enumerate(self._subtitles, start=1):
            lines.append(str(idx))
            lines.append(f"{_fmt_vtt_ts(start)} --> {_fmt_vtt_ts(end)}")
            lines.append(text.strip())
            lines.append("")
        output_path.write_text("\n".join(lines), encoding="utf-8")

    def tear_down(self) -> None:
        if self.vtt_output_path is not None and self._subtitles:
            self.write_subtitles(self.vtt_output_path)
        audio_manifest_env = os.environ.get("BEHIND_AI_AUDIO_MANIFEST")
        if audio_manifest_env and self._audio_cues:
            p = Path(audio_manifest_env)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(
                json.dumps(
                    {
                        "total_duration": round(float(self.renderer.time), 4),
                        "cues": self._audio_cues,
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
        super().tear_down()
