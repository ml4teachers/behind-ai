#!/usr/bin/env python3
"""Upload rendered explainer videos (`public/videos/*`) to Cloudflare R2.

Supports fast parallel incremental uploads via S3 API (`boto3`, skips files
already present with identical size unless `--force`) or fallback via `wrangler`.

Required env vars for S3 API mode (can be placed in `.env.local`):
    R2_ACCOUNT_ID=e73167b3fad19f49fbc04f9b5a6fa02e
    R2_ACCESS_KEY_ID=...
    R2_SECRET_ACCESS_KEY=...
    R2_BUCKET=behind-ai-videos

Usage:
    cd videos && uv run python upload_r2.py --dry-run
    cd videos && uv run python upload_r2.py
    cd videos && uv run python upload_r2.py --only data --force
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
REPO_ROOT = ROOT_DIR.parent
PUBLIC_VIDEOS_DIR = REPO_ROOT / "public" / "videos"

load_dotenv(REPO_ROOT / ".env.local")

CONTENT_TYPES = {
    ".mp4": "video/mp4",
    ".png": "image/png",
    ".vtt": "text/vtt; charset=utf-8",
}


def collect_assets(only_slugs: list[str] | None = None) -> list[Path]:
    if not PUBLIC_VIDEOS_DIR.exists():
        return []
    files = sorted(
        p for p in PUBLIC_VIDEOS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in CONTENT_TYPES
    )
    if only_slugs:
        prefixes = tuple(f"{s}." for s in only_slugs)
        files = [p for p in files if p.name.startswith(prefixes)]
    return files


def upload_via_wrangler(bucket: str, files: list[Path], dry_run: bool, workers: int) -> None:
    wrangler = shutil.which("wrangler") or shutil.which("npx")
    if not wrangler:
        raise RuntimeError("wrangler not found on PATH.")
    prefix = ["wrangler"] if shutil.which("wrangler") else ["npx", "wrangler"]

    def _put(f: Path) -> str:
        ctype = CONTENT_TYPES[f.suffix.lower()]
        cmd = [
            *prefix,
            "r2",
            "object",
            "put",
            f"{bucket}/{f.name}",
            "--file",
            str(f),
            "--content-type",
            ctype,
            "--cache-control",
            "public, max-age=31536000, immutable",
            "--remote",
        ]
        if dry_run:
            return f"[dry-run] {f.name}"
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        return f"✓ {f.name}"

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_put, f) for f in files]
        for idx, fut in enumerate(as_completed(futures), start=1):
            print(f"[{idx:3d}/{len(files)}] {fut.result()}", flush=True)


def upload_via_boto3(
    bucket: str, files: list[Path], dry_run: bool, force: bool, workers: int
) -> None:
    import boto3  # type: ignore

    account_id = os.environ["R2_ACCOUNT_ID"]
    client = boto3.client(
        "s3",
        endpoint_url=f"https://{account_id}.r2.cloudflarestorage.com",
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
    )

    remote_sizes: dict[str, int] = {}
    if not force:
        paginator = client.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket):
            for obj in page.get("Contents", []):
                remote_sizes[obj["Key"]] = int(obj["Size"])

    to_upload = [
        f for f in files if force or remote_sizes.get(f.name) != f.stat().st_size
    ]
    skipped = len(files) - len(to_upload)
    if skipped:
        print(f"Skipping {skipped} unchanged file(s) already in R2 (use --force to overwrite).")
    if not to_upload:
        print("✓ Bucket is already up to date.")
        return

    def _put(f: Path) -> str:
        ctype = CONTENT_TYPES[f.suffix.lower()]
        size_mb = f.stat().st_size / (1024 * 1024)
        if dry_run:
            return f"[dry-run] {f.name} ({size_mb:.2f} MB)"
        client.upload_file(
            str(f),
            bucket,
            f.name,
            ExtraArgs={
                "ContentType": ctype,
                "CacheControl": "public, max-age=31536000, immutable",
            },
        )
        return f"✓ {f.name} ({size_mb:.2f} MB)"

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_put, f) for f in to_upload]
        for idx, fut in enumerate(as_completed(futures), start=1):
            print(f"[{idx:3d}/{len(to_upload)}] {fut.result()}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload rendered behind-ai videos to Cloudflare R2.")
    parser.add_argument("--bucket", default=os.environ.get("R2_BUCKET", "behind-ai-videos"))
    parser.add_argument("--method", choices=["auto", "boto3", "wrangler"], default="auto")
    parser.add_argument("--only", nargs="+", help="Upload only specific slugs (e.g. --only data bias)")
    parser.add_argument("--force", action="store_true", help="Overwrite files even if size matches")
    parser.add_argument("--workers", type=int, default=8, help="Parallel upload threads (default: 8)")
    parser.add_argument("--dry-run", action="store_true", help="Print planned uploads without sending")
    args = parser.parse_args()

    files = collect_assets(args.only)
    if not files:
        print(f"No matching video assets found in {PUBLIC_VIDEOS_DIR}", file=sys.stderr)
        sys.exit(1)

    total_mb = sum(f.stat().st_size for f in files) / (1024 * 1024)
    print(f"Found {len(files)} files ({total_mb:.1f} MB) for bucket `{args.bucket}`\n")

    if args.method == "boto3" or (
        args.method == "auto"
        and os.environ.get("R2_ACCOUNT_ID")
        and os.environ.get("R2_ACCESS_KEY_ID")
        and os.environ.get("R2_SECRET_ACCESS_KEY")
    ):
        upload_via_boto3(args.bucket, files, args.dry_run, args.force, args.workers)
        print("\n✓ Cloudflare R2 upload complete (S3 API).")
        return

    upload_via_wrangler(args.bucket, files, args.dry_run, min(args.workers, 4))
    print("\n✓ Cloudflare R2 upload complete (wrangler).")


if __name__ == "__main__":
    main()
