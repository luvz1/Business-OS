"""
Test Kie.ai avatar generation with a reference image.

Generates a simple reference image and tries the Kie API with it.
"""

import base64
import json
import os
import sys
from pathlib import Path

# Load dotenv from DPB .env
from dotenv import load_dotenv
_dpb_env = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_dpb_env, override=True)


def main():
    api_key = os.environ.get("KIE_API_KEY")
    base_url = os.environ.get("KIE_BASE_URL", "https://api.kie.ai")
    img_path = Path(__file__).resolve().parent.parent / "Production" / "kie_reference_avatar.png"

    if not api_key:
        print("KIE_API_KEY not set - skipping test")
        return

    if not img_path.exists():
        print(f"Reference image not found: {img_path}")
        return

    # Load image as base64
    with open(img_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("utf-8")

    data_uri = f"data:image/png;base64,{img_b64}"
    print(f"Reference image: {img_path}")
    print(f"Base64 size: {len(img_b64)} bytes")
    print(f"Data URI length: {len(data_uri)} chars")

    # Try Kie API
    url = f"{base_url}/api/v1/jobs/createTask"
    payload = {
        "model": "kling/ai-avatar-v1-pro",
        "input": {
            "prompt": "Professional presenter explaining breathing techniques for anxiety relief. "
                      "Calm, authoritative tone. Business casual attire.",
            "image_url": data_uri,
            "audio_url": "",
        },
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    print(f"\nSending to: {url}")
    print(f"Payload fields: model={payload['model']}, image_url length={len(payload['input']['image_url'])}")

    import requests

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        print(f"\nStatus: {resp.status_code}")

        if resp.status_code == 200:
            data = resp.json()
            code = data.get("code", 0)
            msg = data.get("msg", "")
            print(f"Response code: {code}")
            if msg:
                print(f"Message: {msg}")

            d = data.get("data", {})
            video_url = d.get("video_url", "")
            task_id = d.get("taskId", d.get("task_id", "N/A"))
            if video_url:
                print(f"\nSUCCESS! Video URL: {video_url}")
            elif task_id:
                print(f"\nTask created (async): {task_id}")
            else:
                print(f"\nUnexpected response: {json.dumps(data, indent=2)[:500]}")
        else:
            print(f"Error: {resp.text[:500]}")
    except Exception as e:
        print(f"Exception: {e}")

    # Also test credit balance
    print("\n--- Checking credit balance ---")
    try:
        resp = requests.get(
            f"{base_url}/api/v1/user/account",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30,
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"Account: {json.dumps(data, indent=2)[:300]}")
        else:
            print(f"Error: {resp.text[:200]}")
    except Exception as e:
        print(f"Exception: {e}")


if __name__ == "__main__":
    main()
