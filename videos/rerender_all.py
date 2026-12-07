#!/usr/bin/env python3
"""Batch re-render all behind-ai explainer videos in parallel + verify audio smoothness.

Examples:
    cd videos && uv run python rerender_all.py --workers 4
    cd videos && uv run python rerender_all.py --lang de --workers 4
    cd videos && uv run python rerender_all.py --skip embeddings:de
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT_DIR = Path(__file__).resolve().parent
SCENES_DIR = ROOT_DIR / "scenes"
CACHE_DIR = ROOT_DIR / ".cache" / "tts"


PRIORITY_SLUGS = [
    "finetuning", "rlhf", "rlvr",
    "next-token", "attention", "chain-of-thought", "hallucinations", "rag", "agents", "privacy",
    "perceptron", "mlp", "gradient-descent", "backpropagation", "diffusion",
    "data", "tokenization", "embeddings", "bias", "multimodal", "training",
]


def list_slugs() -> list[str]:
    found = {p.stem for p in SCENES_DIR.glob("*.py") if not p.name.startswith("_")}
    ordered = [s for s in PRIORITY_SLUGS if s in found]
    ordered += sorted(found - set(ordered))
    return ordered


def render_job(slug: str, lang: str, quality: str, keep_poster: bool) -> tuple[str, str, bool, str]:
    t0 = time.time()
    cmd = [
        sys.executable,
        str(ROOT_DIR / "render.py"),
        slug,
        "--lang",
        lang,
        "--quality",
        quality,
    ]
    if keep_poster:
        cmd.append("--keep-poster")
    res = subprocess.run(
        cmd,
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
    )
    dt = time.time() - t0
    if res.returncode == 0:
        return slug, lang, True, f"ok ({dt:.0f}s)"
    tail = (res.stderr or res.stdout)[-300:].replace("\n", " ")
    return slug, lang, False, f"FAILED ({dt:.0f}s): {tail}"


def audit_recent_wavs(since_ts: float) -> tuple[int, int, int]:
    wavs = [w for w in CACHE_DIR.glob("*.wav") if w.stat().st_mtime >= since_ts]
    sharp_s = sharp_e = 0
    for w in wavs:
        with wave.open(str(w), "rb") as wf:
            sr = wf.getframerate()
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
        if np.sqrt(np.mean(x[: int(0.05 * sr)] ** 2)) > 0.003:
            sharp_s += 1
        if np.sqrt(np.mean(x[-int(0.14 * sr) :] ** 2)) > 0.003:
            sharp_e += 1
    return len(wavs), sharp_s, sharp_e


def main() -> None:
    parser = argparse.ArgumentParser(description="Parallel batch re-render for all behind-ai videos.")
    parser.add_argument("--quality", "-q", choices=["low", "medium", "high"], default="high")
    parser.add_argument("--lang", choices=["de", "en", "all"], default="all")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--skip", nargs="*", default=[], help="Pairs like embeddings:de to skip")
    parser.add_argument("--keep-poster", action="store_true", help="Keep existing poster PNGs untouched")
    args = parser.parse_args()

    skip_set = set(args.skip)
    langs = ["de", "en"] if args.lang == "all" else [args.lang]
    # Run all DE first (in watching order), then all EN
    jobs = [
        (slug, lang)
        for lang in langs
        for slug in list_slugs()
        if f"{slug}:{lang}" not in skip_set
    ]

    t_start = time.time()
    print(f"Starting {len(jobs)} renders ({args.quality}) with {args.workers} parallel workers...\n", flush=True)

    failures: list[tuple[str, str, str]] = []
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(render_job, s, l, args.quality, args.keep_poster): (s, l) for s, l in jobs}
        for fut in as_completed(futs):
            slug, lang, ok, msg = fut.result()
            done += 1
            icon = "✓" if ok else "✗"
            print(f"[{done:2d}/{len(jobs)}] {icon} {slug:18s} [{lang}]  {msg}", flush=True)
            if not ok:
                failures.append((slug, lang, msg))

    subprocess.run([sys.executable, str(ROOT_DIR / "build_manifest.py")], cwd=str(ROOT_DIR), check=True)
    n_wavs, sharp_s, sharp_e = audit_recent_wavs(t_start)
    total_min = (time.time() - t_start) / 60.0

    print(f"\nFinished in {total_min:.1f} min | Failures: {len(failures)}")
    print(f"Audio smoothness audit ({n_wavs} new v4 WAVs): sharp_start={sharp_s}/{n_wavs}, sharp_end={sharp_e}/{n_wavs}")
    if failures:
        for s, l, m in failures:
            print(f"  FAIL {s} [{l}]: {m}")
        sys.exit(1)


if __name__ == "__main__":
    main()
