"""
Generate a cyberpunk video using the Fal.ai Wan-2.1 API.

> Purpose: Calls the fal-ai/wan-t2v model for text-to-video generation,
> monitors progress, downloads the final MP4, and saves it locally.
> Owner: Scripts
"""

import os
import sys
import time
from pathlib import Path

# ── Ensure FAL_KEY is loaded before importing fal_client ──────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional; rely on env var being set

FAL_KEY = os.environ.get("FAL_KEY")
if not FAL_KEY:
    print("ERROR: FAL_KEY environment variable is not set.")
    print("  Set it with:  export FAL_KEY='your-key-here'")
    print("  Or add FAL_KEY=your-key-here to your .env file.")
    sys.exit(1)

import fal_client

# ── Configuration ──────────────────────────────────────────────────────────

MODEL_ID = "fal-ai/wan-t2v"
PROMPT = "A dark, cinematic cyberpunk city street with heavy neon rain reflections"

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "Businesses" / "Digital-Products-Business" / "Marketing" / "Production" / "output"
OUTPUT_FILENAME = "cyberpunk_street.mp4"

# Generation parameters (Wan-2.1 T2V schema)
ARGUMENTS = {
    "prompt": PROMPT,
    "negative_prompt": "bright colors, overexposed, static, blurry, distorted, low quality",
    "num_frames": 81,
    "frames_per_second": 16,
    "resolution": "720p",
    "aspect_ratio": "16:9",
    "num_inference_steps": 30,
    "enable_prompt_expansion": True,
}

# ── Progress callback ──────────────────────────────────────────────────────


def on_progress(update):
    """Called by fal_client.subscribe() during generation."""
    if hasattr(update, "status") and update.status:
        status = update.status
        if status == "IN_PROGRESS":
            logs = getattr(update, "logs", None) or getattr(update, "data", None) or {}
            if isinstance(logs, dict):
                step = logs.get("step", "")
                total = logs.get("total_steps", "")
                if step:
                    print(f"  Progress: step {step}/{total}")
            else:
                print(f"  Status: IN_PROGRESS")
        elif status:
            print(f"  Status: {status}")

    # Also handle the simpler log callback format
    if callable(update):
        return

    if isinstance(update, str):
        print(f"  {update}")


# ── Script ─────────────────────────────────────────────────────────────────


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[1/3] Submitting to Fal.ai model: {MODEL_ID}")
    print(f"    Prompt: {PROMPT}")
    print(f"    Resolution: {ARGUMENTS['resolution']}, "
          f"Frames: {ARGUMENTS['num_frames']}, "
          f"FPS: {ARGUMENTS['frames_per_second']}")

    # subscribe() submits, queues, polls, and returns the result
    result = fal_client.subscribe(
        MODEL_ID,
        arguments=ARGUMENTS,
        # with_logs=True,      # uncomment if you want raw logs
        # on_progress=on_progress,  # progress callback
    )

    video_url = result.get("video", {}).get("url")
    if not video_url:
        print(f"ERROR: No video URL in response.")
        print(f"    Raw result keys: {list(result.keys())}")
        sys.exit(1)

    print(f"    Video URL: {video_url}")

    # ── Download ────────────────────────────────────────────────────────────
    output_path = OUTPUT_DIR / OUTPUT_FILENAME
    print(f"[2/3] Downloading video to {output_path} ...")

    import requests
    dl_resp = requests.get(video_url, stream=True, timeout=300)
    dl_resp.raise_for_status()

    file_size = int(dl_resp.headers.get("Content-Length", 0))
    downloaded = 0

    with open(output_path, "wb") as f:
        for chunk in dl_resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if file_size:
                    pct = downloaded / file_size * 100
                    print(f"\r    Downloading: {pct:.0f}% ({downloaded // 1024 // 1024} MB)", end="")

    print(f"\r    Downloaded: {downloaded / (1024 * 1024):.1f} MB")

    # ── Verify ──────────────────────────────────────────────────────────────
    if output_path.stat().st_size < 1024:
        print("ERROR: Downloaded file is suspiciously small. Check the video URL.")
        sys.exit(1)

    print(f"[3/3] Verification passed — file is valid.")
    print(f"    Done! Video saved: {output_path}")


if __name__ == "__main__":
    main()
