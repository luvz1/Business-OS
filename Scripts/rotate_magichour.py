"""
rotate_magichour.py — Multi-account, multi-segment video pipeline

Sequential API token rotation with Magic Hour Video Extension for visual
continuity and local FFmpeg 720p upscale.

Usage:
    python Scripts/rotate_magichour.py

Menu:
    1. TikTok Video      (8s  — Account 1 base → Account 2 extend → stitch)
    2. Instagram Reel    (8s  — Account 3 base → Account 4 extend → stitch)
    3. YouTube Short     (12s — Account 5 base → Account 6 extend → Account 7 extend → stitch)
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

# ── paths ──────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
KEYS_FILE = BASE_DIR / "magichour_keys.json"
OUTPUT_DIR = (
    BASE_DIR
    / "Businesses"
    / "Digital-Products-Business"
    / "Marketing"
    / "Production"
    / "output"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── API config ─────────────────────────────────────────────────────────────
BASE_URL = "https://api.magichour.ai/v1"
TEXT_TO_VIDEO_URL = f"{BASE_URL}/text-to-video"
VIDEO_PROJECT_URL = f"{BASE_URL}/video-projects"
VIDEO_EXTENSION_URL = f"{BASE_URL}/video-extensions"

POLL_INTERVAL = 5     # seconds between status checks
POLL_TIMEOUT  = 600   # max seconds to wait per segment

SEGMENT_LABELS = ["Segment-1", "Segment-2", "Segment-3"]

# ── helpers ────────────────────────────────────────────────────────────────


def log(msg: str, *, level: str = "INFO") -> None:
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
    print(f"{ts} [{level}] {msg}")


def load_keys() -> list[dict]:
    """Return all API token entries from magichour_keys.json."""
    if not KEYS_FILE.exists():
        log(f"Keys file not found — create {KEYS_FILE}", level="ERROR")
        sys.exit(1)

    try:
        data = json.loads(KEYS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list) and len(data) > 0:
            return data
        log("Keys file must be a non-empty array of {account, api_token}", level="ERROR")
        sys.exit(1)
    except (json.JSONDecodeError, KeyError, IndexError) as e:
        log(f"Failed to load keys: {e}", level="ERROR")
        sys.exit(1)


def get_key(keys: list[dict], account: str) -> str:
    for entry in keys:
        if entry.get("account") == account:
            token = entry.get("api_token", "")
            if token:
                return token
    log(f"Account {account} not found or missing api_token", level="ERROR")
    sys.exit(1)


def _headers(api_token: str) -> dict:
    return {
        "Authorization": f"Bearer {api_token}",
        "accept": "application/json",
        "content-type": "application/json",
    }


def _make_name(label: str) -> str:
    return f"{label} - {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}"


# ── pipeline stages ────────────────────────────────────────────────────────


def create_base_video(api_token: str, prompt: str, label: str) -> str:
    """Submit a 4s text-to-video job.  Returns project id."""
    payload = {
        "name": _make_name(label),
        "end_seconds": 4,
        "style": {"prompt": prompt},
        "aspect_ratio": "9:16",
        "fps": 30,
        "resolution": "720p",
        "model": "default",
    }
    log(f"  🎬 {label}: submitting base text-to-video")
    log(f"     Prompt: {prompt[:70]}{'…' if len(prompt) > 70 else ''}")

    resp = requests.post(TEXT_TO_VIDEO_URL, headers=_headers(api_token), json=payload, timeout=30)
    if resp.status_code not in (200, 201):
        log(f"     API error {resp.status_code}: {resp.text[:250]}", level="ERROR")
        sys.exit(1)

    data = resp.json()
    pid = data.get("id")
    log(f"     ✅ submitted — id={pid}")
    return pid


def create_extension_video(api_token: str, prompt: str, seed_video_url: str, label: str) -> str:
    """Submit a video-extension job that visually continues from *seed_video_url*."""
    payload = {
        "name": _make_name(label),
        "end_seconds": 4,
        "style": {"prompt": prompt},
        "aspect_ratio": "9:16",
        "fps": 30,
        "resolution": "720p",
        "model": "default",
        "seed_video_url": seed_video_url,
    }
    log(f"  🎬 {label}: submitting video extension (continuing from previous)")

    resp = requests.post(VIDEO_EXTENSION_URL, headers=_headers(api_token), json=payload, timeout=30)
    if resp.status_code not in (200, 201):
        log(f"     API error {resp.status_code}: {resp.text[:250]}", level="ERROR")
        sys.exit(1)

    data = resp.json()
    pid = data.get("id")
    log(f"     ✅ extension submitted — id={pid}")
    return pid


def poll_until_complete(api_token: str, project_id: str, label: str) -> dict:
    """Poll GET /v1/video-projects/{id} until status == 'complete'."""
    url = f"{VIDEO_PROJECT_URL}/{project_id}"
    headers = _headers(api_token)
    deadline = time.monotonic() + POLL_TIMEOUT
    last_status = None

    while time.monotonic() < deadline:
        resp = requests.get(url, headers=headers, timeout=30)
        if resp.status_code != 200:
            log(f"     poll error {resp.status_code}: {resp.text[:120]}", level="WARNING")
            time.sleep(POLL_INTERVAL)
            continue

        data = resp.json()
        status = data.get("status", "unknown")

        if status != last_status:
            log(f"     {label}: {status}")
            last_status = status

        if status == "complete":
            return data

        if status in ("error", "canceled"):
            err = data.get("error") or {}
            log(f"     {label} {status}: {err.get('message', 'unknown')}", level="ERROR")
            sys.exit(1)

        time.sleep(POLL_INTERVAL)

    log(f"     {label}: timed out after {POLL_TIMEOUT}s", level="ERROR")
    sys.exit(1)


def download_clip(result: dict, project_id: str, label: str) -> Path:
    """Download the first available clip from a completed job."""
    downloads = result.get("downloads") or []
    if not downloads:
        log(f"     no download URLs in response for {label}", level="ERROR")
        sys.exit(1)

    url = downloads[0]["url"]
    out_path = OUTPUT_DIR / f"{label}_{project_id}.mp4"

    log(f"  ⬇️  {label}: downloading …")
    resp = requests.get(url, timeout=120, stream=True)
    if resp.status_code != 200:
        log(f"     download failed {resp.status_code}", level="ERROR")
        sys.exit(1)

    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    mb = out_path.stat().st_size / (1024 * 1024)
    log(f"     ✅ {label}: {out_path.name} ({mb:.1f} MB)")
    return out_path


def stitch_and_upscale(clip_paths: list[Path], output_name: str) -> Path:
    """Concatenate clips with FFmpeg concat demuxer and upscale to 720×1280."""
    final_path = OUTPUT_DIR / output_name

    # Write concat list
    list_path = OUTPUT_DIR / "_concat_list.txt"
    list_path.write_text("\n".join(f"file '{p.name}'" for p in clip_paths) + "\n")

    log(f"  🎞️  Stitching {len(clip_paths)} segment(s) + 720p upscale …")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(list_path),
        "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=black",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "128k",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        str(final_path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

    # Cleanup temp files
    list_path.unlink(missing_ok=True)
    for p in clip_paths:
        try:
            p.unlink(missing_ok=True)
        except OSError:
            pass

    if result.returncode != 0:
        log(f"     FFmpeg failed:\n{result.stderr[:600]}", level="ERROR")
        sys.exit(1)

    mb = final_path.stat().st_size / (1024 * 1024)
    log(f"     ✅ Final: {final_path.name} ({mb:.1f} MB)")
    return final_path


# ── pipeline orchestrator ──────────────────────────────────────────────────


def render(
    base_account: str,
    ext_accounts: list[str],
    prompt: str,
    output_name: str,
    segments: int,
    label: str,
) -> None:
    """Render N × 4 s segments, then stitch + upscale.

    1. *base_account* renders the first 4 s via text-to-video.
    2. Each *ext_accounts[i]* extends the previous segment by 4 s.
    3. FFmpeg concatenates and upscales to 720p.
    """
    keys = load_keys()
    clip_paths: list[Path] = []
    last_result = None

    # ── Step 1 — base segment ──────────────────────────────────────────
    log(f"═══ {label} — Segment 1/segments (base) ═══")
    token = get_key(keys, base_account)
    pid = create_base_video(token, prompt, SEGMENT_LABELS[0])
    last_result = poll_until_complete(token, pid, SEGMENT_LABELS[0])
    clip = download_clip(last_result, pid, SEGMENT_LABELS[0])
    clip_paths.append(clip)

    # ── Step 2…N — extension segments ──────────────────────────────────
    for i, acct in enumerate(ext_accounts, start=1):
        if i >= segments:
            break
        log(f"═══ {label} — Segment {i + 1}/{segments} (extension) ═══")

        # Get download URL from the *previous* segment's result
        prev_dl = (last_result.get("downloads") or [])
        seed_url = prev_dl[0]["url"] if prev_dl else ""

        token = get_key(keys, acct)
        pid = create_extension_video(token, prompt, seed_url, SEGMENT_LABELS[i])
        last_result = poll_until_complete(token, pid, SEGMENT_LABELS[i])
        clip = download_clip(last_result, pid, SEGMENT_LABELS[i])
        clip_paths.append(clip)

    # ── Final — stitch & upscale ───────────────────────────────────────
    log(f"═══ {label} — Compiling final video ═══")
    stitch_and_upscale(clip_paths, output_name)


# ── interactive menu ──────────────────────────────────────────────────────


def main() -> None:
    print("=" * 62)
    print("  MAGIC HOUR  —  Multi-Account Sequential Video Pipeline")
    print("  · API token rotation per segment")
    print("  · Video Extension (Visual Continuity)")
    print("  · Local FFmpeg 720p upscale")
    print("=" * 62)
    print()
    print("  Select output format:")
    print("  ─────────────────────")
    print("  1. TikTok Video      (8 s  — Acct 1 base  → Acct 2 extend)")
    print("  2. Instagram Reel    (8 s  — Acct 3 base  → Acct 4 extend)")
    print("  3. YouTube Short     (12 s — Acct 5 base  → Acct 6 → 7)")
    print()

    try:
        choice = input("  Choice (1-3): ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        log("Interrupted.")
        sys.exit(0)

    try:
        prompt_text = input("  Video prompt: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        log("Interrupted.")
        sys.exit(0)

    if not prompt_text:
        log("Prompt cannot be empty", level="ERROR")
        sys.exit(1)

    PIPELINES = {
        "1": {
            "label": "TikTok Video",
            "base": "1",
            "ext": ["2"],
            "output": "tiktok_video.mp4",
            "segments": 2,
        },
        "2": {
            "label": "Instagram Reel",
            "base": "3",
            "ext": ["4"],
            "output": "instagram_reel.mp4",
            "segments": 2,
        },
        "3": {
            "label": "YouTube Short",
            "base": "5",
            "ext": ["6", "7"],
            "output": "youtube_short.mp4",
            "segments": 3,
        },
    }

    if choice not in PIPELINES:
        log(f"Invalid choice: {choice}", level="ERROR")
        sys.exit(1)

    cfg = PIPELINES[choice]
    print()
    log(f"🚀 Starting {cfg['label']} pipeline  —  {cfg['segments']} × 4 s segments")
    render(cfg["base"], cfg["ext"], prompt_text, cfg["output"], cfg["segments"], cfg["label"])

    final = OUTPUT_DIR / cfg["output"]
    mb = final.stat().st_size / (1024 * 1024)
    print()
    log(f"🎉  {cfg['label']} complete:  {final}")
    log(f"    Size: {mb:.1f} MB  |  720p @ 30 fps")
    print("=" * 62)


if __name__ == "__main__":
    main()
