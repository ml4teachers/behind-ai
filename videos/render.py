#!/usr/bin/env python3
"""Render & publish behind-ai.ch explainer videos from Manim to `public/videos/`.

Auto-discovers any scene in `videos/scenes/<slug>.py` so parallel workers never
need to edit a shared registry. Isolates Manim `--media_dir` per `<slug>_<lang>`
for 100% concurrency safety, mixes 48kHz audio sample-accurately in float32
(bypassing Manim's buggy 11kHz `add_sound()`), and verifies Cue 1 audio presence
in the published MP4 automatically.

Examples:
    uv run python render.py embeddings --lang de --quality low --no-publish
    uv run python render.py embeddings --lang all --quality high
    uv run python render.py --list
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT_DIR = Path(__file__).resolve().parent
REPO_ROOT = ROOT_DIR.parent
SCENES_DIR = ROOT_DIR / "scenes"
PUBLIC_VIDEOS_DIR = REPO_ROOT / "public" / "videos"

QUALITY_FLAGS = {
    "low": ("-ql", "480p15"),
    "medium": ("-qm", "720p30"),
    "high": ("-qh", "1080p60"),
}


def discover_scene_meta(scene_path: Path) -> tuple[str, float | dict[str, float] | None]:
    """Parse scene file AST to find BehindAIScene subclass and optional POSTER_AT."""
    tree = ast.parse(scene_path.read_text(encoding="utf-8"), filename=str(scene_path))
    scene_class: str | None = None
    poster_at: float | dict[str, float] | None = None

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "SCENE_CLASS":
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        scene_class = node.value.value
                elif isinstance(target, ast.Name) and target.id == "POSTER_AT":
                    try:
                        poster_at = ast.literal_eval(node.value)
                    except Exception:
                        pass
        elif isinstance(node, ast.ClassDef) and scene_class is None:
            for base in node.bases:
                base_name = base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
                if base_name in ("BehindAIScene", "Scene"):
                    scene_class = node.name
                    break

    if scene_class is None:
        raise ValueError(f"Could not find BehindAIScene subclass in {scene_path}")
    return scene_class, poster_at


def list_slugs() -> list[str]:
    return sorted(
        p.stem for p in SCENES_DIR.glob("*.py") if not p.name.startswith("_")
    )


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def fmt_mmss(seconds: float) -> str:
    total = int(round(seconds))
    mins, secs = divmod(total, 60)
    return f"{mins}:{secs:02d}"


def run_cmd(cmd: list[str], env: dict[str, str] | None = None) -> None:
    print("→", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=str(ROOT_DIR), env=env, check=True)


def build_master_wav(audio_manifest_path: Path, video_dur: float, out_wav: Path) -> float:
    """Sample-accurately mix all 48kHz voiceover cues into a single master WAV.

    Returns the expected start timestamp (seconds) of Cue 1 for verification.
    """
    data = json.loads(audio_manifest_path.read_text(encoding="utf-8"))
    cues = data.get("cues", [])
    if not cues:
        raise RuntimeError(f"No audio cues recorded in {audio_manifest_path}")

    sr = 48000
    max_end = max(
        video_dur,
        max(float(c["start"]) + float(c["duration"]) for c in cues) + 0.1,
    )
    buf = np.zeros(int(np.ceil(max_end * sr)), dtype=np.float32)

    for cue in cues:
        wav_path = Path(str(cue["wav"]))
        start_idx = int(round(float(cue["start"]) * sr))
        gain_db = float(cue.get("gain_db", 0.0))
        gain_lin = 10.0 ** (gain_db / 20.0)

        with wave.open(str(wav_path), "rb") as wf:
            if wf.getframerate() != sr or wf.getnchannels() != 1 or wf.getsampwidth() != 2:
                raise RuntimeError(
                    f"Unexpected WAV format in {wav_path}: "
                    f"{wf.getframerate()}Hz ch={wf.getnchannels()} sw={wf.getsampwidth()}"
                )
            samples = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").astype(np.float32) / 32768.0

        if gain_db != 0.0:
            samples *= gain_lin

        end_idx = start_idx + len(samples)
        if end_idx > len(buf):
            buf = np.pad(buf, (0, end_idx - len(buf)))
        buf[start_idx:end_idx] += samples

    # Prevent clipping with safe headroom
    peak = float(np.max(np.abs(buf)))
    if peak > 0.98:
        buf *= 0.98 / peak

    pcm16 = np.clip(np.round(buf * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())

    return float(cues[0]["start"])


def verify_audio_onset(mp4_path: Path, expected_first_sec: float) -> float:
    """Verify the published MP4 actually starts audible narration near Cue 1's timestamp."""
    out = subprocess.check_output(
        [
            "ffmpeg",
            "-i",
            str(mp4_path),
            "-af",
            "silencedetect=n=-40dB:d=0.3",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.STDOUT,
        text=True,
    )
    first_end: float | None = None
    for line in out.splitlines():
        if "silence_end:" in line:
            first_end = float(line.split("silence_end:")[1].split("|")[0].strip())
            break
    if first_end is None:
        raise RuntimeError(f"Audio verification failed: no audible speech detected in {mp4_path}")
    if abs(first_end - expected_first_sec) > 1.2:
        raise RuntimeError(
            f"Audio sync check failed for {mp4_path}: first audio at {first_end:.2f}s, "
            f"expected near {expected_first_sec:.2f}s!"
        )
    return first_end


def update_meta_json(slug: str, lang: str, duration_sec: float) -> None:
    meta_path = SCENES_DIR / f"{slug}.meta.json"
    data: dict = {"slug": slug, "durations": {}, "seconds": {}}
    if meta_path.exists():
        try:
            data = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    data.setdefault("slug", slug)
    data.setdefault("durations", {})[lang] = fmt_mmss(duration_sec)
    data.setdefault("seconds", {})[lang] = round(duration_sec, 2)
    tmp_path = meta_path.with_suffix(f".{os.getpid()}.tmp")
    tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, meta_path)


def render_one(
    slug: str,
    lang: str,
    quality: str,
    theme: str,
    voice: str,
    poster_override: float | None,
    no_publish: bool,
    keep_poster: bool = False,
) -> Path:
    scene_path = SCENES_DIR / f"{slug}.py"
    if not scene_path.exists():
        raise FileNotFoundError(f"Scene file not found: {scene_path}")

    scene_class, poster_spec = discover_scene_meta(scene_path)
    q_flag, q_folder = QUALITY_FLAGS[quality]

    # Isolated media dir per slug+lang so parallel renders never collide!
    media_dir = ROOT_DIR / "media" / f"{slug}_{lang}"
    vtt_staging = media_dir / f"{slug}.{lang}.vtt"
    audio_manifest = media_dir / f"{slug}.{lang}.audio.json"
    master_wav = media_dir / f"{slug}.{lang}.master.wav"

    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT_DIR)
    env["BEHIND_AI_THEME"] = theme
    env["BEHIND_AI_VOICE"] = voice
    env["BEHIND_AI_LANG"] = lang
    env["BEHIND_AI_VTT_OUT"] = str(vtt_staging)
    env["BEHIND_AI_AUDIO_MANIFEST"] = str(audio_manifest)

    manim_bin = str(Path(sys.executable).parent / "manim")
    run_cmd(
        [
            manim_bin,
            q_flag,
            "--media_dir",
            str(media_dir),
            str(scene_path),
            scene_class,
        ],
        env=env,
    )

    raw_mp4 = media_dir / "videos" / slug / q_folder / f"{scene_class}.mp4"
    if not raw_mp4.exists():
        raise FileNotFoundError(f"Expected rendered MP4 not found: {raw_mp4}")

    raw_dur = probe_duration(raw_mp4)
    expected_first_sec: float | None = None
    if audio_manifest.exists():
        expected_first_sec = build_master_wav(audio_manifest, raw_dur, master_wav)

    if no_publish:
        if master_wav.exists():
            preview_mp4 = media_dir / f"{slug}.{lang}.preview.mp4"
            run_cmd(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "warning",
                    "-i",
                    str(raw_mp4),
                    "-i",
                    str(master_wav),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "160k",
                    "-ac",
                    "2",
                    "-shortest",
                    str(preview_mp4),
                ]
            )
            dur = probe_duration(preview_mp4)
            print(f"✓ Preview ({lang}): {preview_mp4} ({fmt_mmss(dur)})")
            return preview_mp4
        print(f"✓ Preview ({lang}): {raw_mp4} ({fmt_mmss(raw_dur)})")
        return raw_mp4

    PUBLIC_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = PUBLIC_VIDEOS_DIR / f"{slug}.{lang}.mp4"
    tmp_mp4 = PUBLIC_VIDEOS_DIR / f".{slug}.{lang}.{os.getpid()}.tmp.mp4"
    out_vtt = PUBLIC_VIDEOS_DIR / f"{slug}.{lang}.vtt"
    out_poster = PUBLIC_VIDEOS_DIR / f"{slug}.{lang}.poster.png"

    # Web-optimize MP4: H.264 High, yuv420p (Safari/iOS compatible), faststart moov atom,
    # muxed directly with our sample-accurate 48kHz master WAV -> crisp 192k stereo AAC!
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "warning",
        "-i",
        str(raw_mp4),
    ]
    if master_wav.exists():
        ffmpeg_cmd += [
            "-i",
            str(master_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
        ]
    ffmpeg_cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-ac",
        "2",
        str(tmp_mp4),
    ]
    try:
        run_cmd(ffmpeg_cmd)
        if expected_first_sec is not None:
            onset = verify_audio_onset(tmp_mp4, expected_first_sec)
            print(f"✓ Audio sync verified [{lang}]: Cue 1 audible at {onset:.2f}s (expected ~{expected_first_sec:.2f}s)")
        os.replace(tmp_mp4, out_mp4)
    finally:
        tmp_mp4.unlink(missing_ok=True)

    dur = probe_duration(out_mp4)
    if keep_poster and out_poster.exists() and out_poster.stat().st_size > 1000:
        poster_sec = -1.0
    else:
        if poster_override is not None:
            poster_sec = poster_override
        elif isinstance(poster_spec, dict):
            poster_sec = float(poster_spec.get(lang, dur * 0.45))
        elif isinstance(poster_spec, (int, float)):
            poster_sec = float(poster_spec)
        else:
            poster_sec = dur * 0.45
        poster_sec = max(1.0, min(poster_sec, max(1.0, dur - 2.0)))

        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-v",
                "warning",
                "-ss",
                f"{poster_sec:.2f}",
                "-i",
                str(out_mp4),
                "-frames:v",
                "1",
                "-update",
                "1",
                str(out_poster),
            ]
        )

    if vtt_staging.exists():
        shutil.copy2(vtt_staging, out_vtt)

    update_meta_json(slug, lang, dur)

    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"\n✓ Published [{lang}]: {out_mp4} ({size_mb:.2f} MB, {fmt_mmss(dur)})")
    if poster_sec >= 0:
        print(f"✓ Poster    [{lang}]: {out_poster} (@ {poster_sec:.1f}s)")
    else:
        print(f"✓ Poster    [{lang}]: kept existing {out_poster}")
    if out_vtt.exists():
        print(f"✓ Subtitles [{lang}]: {out_vtt}")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render behind-ai explainer videos.")
    parser.add_argument("slug", nargs="?", help="Subpage slug matching videos/scenes/<slug>.py")
    parser.add_argument("--list", action="store_true", help="List available scene slugs")
    parser.add_argument(
        "--quality",
        "-q",
        choices=["low", "medium", "high"],
        default="high",
        help="Render quality (default: high = 1080p60)",
    )
    parser.add_argument(
        "--theme",
        choices=["dark", "light"],
        default="dark",
        help="behind-ai theme palette (default: dark)",
    )
    parser.add_argument(
        "--voice",
        default=os.environ.get("BEHIND_AI_VOICE", "Charon"),
        help="Gemini TTS voice name (default: Charon)",
    )
    parser.add_argument(
        "--lang",
        choices=["de", "en", "all"],
        default="de",
        help="Language to render: de, en, or all (default: de)",
    )
    parser.add_argument(
        "--poster-at",
        type=float,
        default=None,
        help="Override timestamp (seconds) for the poster thumbnail",
    )
    parser.add_argument(
        "--no-publish",
        action="store_true",
        help="Only render to videos/media/, do not copy to public/videos/",
    )
    parser.add_argument(
        "--keep-poster",
        action="store_true",
        help="Keep existing .poster.png untouched when re-rendering audio/timing",
    )
    args = parser.parse_args()

    if args.list:
        for s in list_slugs():
            print(s)
        return

    if not args.slug:
        parser.error("slug is required (or pass --list)")

    langs = ["de", "en"] if args.lang == "all" else [args.lang]
    for lang in langs:
        render_one(
            slug=args.slug,
            lang=lang,
            quality=args.quality,
            theme=args.theme,
            voice=args.voice,
            poster_override=args.poster_at,
            no_publish=args.no_publish,
            keep_poster=args.keep_poster,
        )


if __name__ == "__main__":
    main()
