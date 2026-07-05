"""
Upload kie_reference_avatar.png to public hosting for Kie.ai testing.

Tries multiple free image hosting services until one works.
"""
import base64
import os
import sys
from pathlib import Path

import requests


def try_catbox(image_path: Path) -> str | None:
    """Upload to catbox.moe — free, no API key needed."""
    try:
        with open(image_path, "rb") as f:
            resp = requests.post(
                "https://catbox.moe/user/api.php",
                data={"reqtype": "fileupload"},
                files={"fileToUpload": ("kie_reference_avatar.png", f, "image/png")},
                timeout=60,
            )
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("https://"):
                print(f"  catbox.moe: {url}")
                return url
        print(f"  catbox.moe failed: {resp.status_code} {resp.text[:100]}")
    except Exception as e:
        print(f"  catbox.moe error: {e}")
    return None


def try_imgur(image_path: Path) -> str | None:
    """Upload to imgur anonymously via API."""
    try:
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        headers = {"Authorization": "Client-ID 477b1bf635b8e8c"}
        resp = requests.post(
            "https://api.imgur.com/3/image",
            headers=headers,
            data={"image": b64, "type": "base64"},
            timeout=60,
        )
        if resp.status_code == 200:
            data = resp.json()
            url = data.get("data", {}).get("link", "")
            if url:
                print(f"  imgur: {url}")
                return url
        print(f"  imgur failed: {resp.status_code} {resp.text[:100]}")
    except Exception as e:
        print(f"  imgur error: {e}")
    return None


def try_0x0(image_path: Path) -> str | None:
    """Upload to 0x0.st — ephemeral file hosting."""
    try:
        with open(image_path, "rb") as f:
            resp = requests.post(
                "https://0x0.st",
                files={"file": ("kie_reference_avatar.png", f, "image/png")},
                timeout=120,
            )
        if resp.status_code == 200:
            url = resp.text.strip()
            if url:
                print(f"  0x0.st: {url}")
                return url
        print(f"  0x0.st failed: {resp.status_code} {resp.text[:100]}")
    except Exception as e:
        print(f"  0x0.st error: {e}")
    return None


def main():
    # Find the reference image
    possible_paths = [
        Path("Businesses/Digital-Products-Business/Production/kie_reference_avatar.png"),
        Path(__file__).resolve().parent.parent / "Businesses" / "Digital-Products-Business" / "Production" / "kie_reference_avatar.png",
    ]
    img_path = None
    for p in possible_paths:
        if p.exists():
            img_path = p
            break

    if not img_path:
        print("ERROR: kie_reference_avatar.png not found")
        sys.exit(1)

    print(f"Reference image: {img_path} ({img_path.stat().st_size} bytes)")

    services = [("catbox.moe", try_catbox), ("imgur", try_imgur), ("0x0.st", try_0x0)]

    for name, fn in services:
        print(f"\nTrying {name}...")
        url = fn(img_path)
        if url:
            # Save to env-style file for other scripts to source
            out_path = img_path.with_suffix(".url.txt")
            with open(out_path, "w") as f:
                f.write(url.strip())
            print(f"\n✅ URL saved to {out_path}")
            print(f"   Public URL: {url}")
            return url

    print("\n❌ All hosting services failed.")
    print("   Manually upload the image and set IMAGE_PUBLIC_URL.")
    sys.exit(1)


if __name__ == "__main__":
    main()
