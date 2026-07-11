#!/usr/bin/env python3
"""Schedule 3 days of social media posts via WoopSocial API."""

import os
import json
import requests
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"))

WOOP_API_KEY = os.getenv("WOOP_API_KEY")
WOOP_BASE = "https://api.woopsocial.com/v1"
PROJECT_ID = "137078984872558592"
TIKTOK_ACCOUNT = "141093572425285632"
PINTEREST_ACCOUNT = "141088766566596608"
INSTAGRAM_ACCOUNT = "141831129308069888"

headers = {
    "Authorization": f"Bearer {WOOP_API_KEY}",
    "accept": "application/json",
    "content-type": "application/json",
}
now = datetime.now(timezone.utc)

posts_config = [
    {
        "image": os.path.expanduser("~/Business-OS/post-0.jpg"),
        "caption": (
            "The Vagus Nerve Reset\n\n"
            "Your vagus nerve is the master switch for your nervous system. "
            "When it is toned, you feel calm, connected, and safe. "
            "When it is not, you feel stuck in fight-or-flight.\n\n"
            "Try this 2-minute reset:\n"
            "- Gently massage behind your ears in circles for 30 seconds\n"
            "- Place one hand on your heart, one on your belly\n"
            "- Hum or chant \"mmmm\" for 30 seconds (this stimulates the vagus nerve via your vocal cords)\n"
            "- Take 3 deep sighs\n\n"
            "Do this morning and night for a week. Notice the difference."
        ),
        "title_pinterest": "2-Minute Vagus Nerve Reset for Nervous System Regulation",
        "schedule_offset": 0,
    },
    {
        "image": os.path.expanduser("~/Business-OS/post-1.jpg"),
        "caption": (
            "The 5-4-3-2-1 Grounding Technique\n\n"
            "When anxiety hits, your brain is stuck in the past (rumination) "
            "or the future (worry). Grounding brings you back to NOW.\n\n"
            "Find 5 things you can SEE\n"
            "Find 4 things you can TOUCH\n"
            "Find 3 things you can HEAR\n"
            "Find 2 things you can SMELL\n"
            "Find 1 thing you can TASTE\n\n"
            "That is it. 60 seconds. Works every time.\n\n"
            "Save this for your next anxious moment."
        ),
        "title_pinterest": "5-4-3-2-1 Grounding Technique - Anxiety Relief in 60 Seconds",
        "schedule_offset": 1,
    },
    {
        "image": os.path.expanduser("~/Business-OS/post-2.jpg"),
        "caption": (
            "Your ideal morning routine for a regulated nervous system:\n\n"
            "1. Wake up, stay off phone for first 30 minutes\n"
            "2. Drink warm lemon water\n"
            "3. 5 minutes of deep breathing (box breathing)\n"
            "4. 5 minutes of gentle stretching\n"
            "5. Cold rinse on your face and wrists for 30 seconds\n"
            "6. Write down 3 things you are grateful for\n"
            "7. Set one intention for the day\n\n"
            "This sequence signals safety to your nervous system "
            "before the world gets a chance to trigger it."
        ),
        "title_pinterest": "7-Step Morning Routine for a Regulated Nervous System",
        "schedule_offset": 2,
    },
]

for p in posts_config:
    file_path = p["image"]
    if not os.path.isfile(file_path):
        print(f"SKIP: {file_path} not found")
        continue

    file_size = os.path.getsize(file_path)
    print(f"\n--- Post +{p['schedule_offset']}d ---")

    # Step 1: Create upload session
    r = requests.post(
        f"{WOOP_BASE}/media/upload-sessions",
        headers=headers,
        json={"fileSizeInBytes": file_size, "projectId": PROJECT_ID},
        timeout=30,
    )
    session = r.json()
    session_id = session.get("uploadSessionId", "")
    parts = session.get("parts", [])
    print(f"Upload session: {session_id} ({len(parts)} parts)")

    # Step 2: Upload chunks
    upload_ok = True
    with open(file_path, "rb") as f:
        for part in parts:
            pn = part.get("partNumber", 0)
            chunk = f.read(part.get("sizeInBytes", 4 * 1024 * 1024))
            resp = requests.put(part["uploadUrl"], data=chunk, timeout=120)
            if resp.status_code not in (200, 201):
                print(f"  Chunk {pn} failed: {resp.status_code}")
                upload_ok = False
                break

    if not upload_ok:
        print(f"  Upload failed for {file_path}, skipping")
        continue

    # Step 3: Complete session
    r = requests.post(
        f"{WOOP_BASE}/media/upload-sessions/{session_id}/complete",
        headers=headers,
        json={"uploadSessionId": session_id},
        timeout=30,
    )
    media_id = r.json().get("mediaId", "")
    print(f"Media uploaded: {media_id}")

    # Step 4: Schedule time
    days = p["schedule_offset"]
    schedule_time = (
        now + timedelta(days=days, hours=10)
    ).isoformat().replace("+00:00", "Z")
    text = p["caption"]

    # TikTok
    tik_payload = {
        "content": [{"text": text}],
        "schedule": {"type": "SCHEDULE_FOR_LATER", "scheduledFor": schedule_time},
        "socialAccounts": [
            {
                "platform": "TIKTOK",
                "socialAccountId": TIKTOK_ACCOUNT,
                "postType": "PHOTO",
                "privacyLevel": "PUBLIC_TO_EVERYONE",
                "allowComment": True,
                "allowDuet": True,
                "allowStitch": True,
                "isBrandedContent": False,
                "isYourBrand": True,
                "autoAddMusic": False,
                "contentOverride": [
                    {
                        "text": text,
                        "media": [
                            {"type": "MEDIA_LIBRARY", "mediaId": media_id}
                        ],
                    }
                ],
            }
        ],
    }
    r = requests.post(
        f"{WOOP_BASE}/posts", headers=headers, json=tik_payload, timeout=30
    )
    print(f"  TikTok:  {r.status_code} (scheduled +{days}d)")

    # Pinterest
    pin_payload = {
        "content": [{"text": text}],
        "schedule": {
            "type": "SCHEDULE_FOR_LATER",
            "scheduledFor": schedule_time,
        },
        "socialAccounts": [
            {
                "platform": "PINTEREST",
                "socialAccountId": PINTEREST_ACCOUNT,
                "pinterestBoardId": "thecalmmindz/nervous-system-regulation",
                "title": p["title_pinterest"],
                "contentOverride": [
                    {
                        "text": text,
                        "media": [
                            {"type": "MEDIA_LIBRARY", "mediaId": media_id}
                        ],
                    }
                ],
            }
        ],
    }
    r = requests.post(
        f"{WOOP_BASE}/posts", headers=headers, json=pin_payload, timeout=30
    )
    print(f"  Pinterest: {r.status_code}")

    # Instagram
    insta_payload = {
        "content": [{"text": text}],
        "schedule": {
            "type": "SCHEDULE_FOR_LATER",
            "scheduledFor": schedule_time,
        },
        "socialAccounts": [
            {
                "platform": "INSTAGRAM",
                "socialAccountId": INSTAGRAM_ACCOUNT,
                "postType": "POST",
                "contentOverride": [
                    {
                        "text": text,
                        "media": [
                            {"type": "MEDIA_LIBRARY", "mediaId": media_id}
                        ],
                    }
                ],
            }
        ],
    }
    r = requests.post(
        f"{WOOP_BASE}/posts", headers=headers, json=insta_payload, timeout=30
    )
    if r.status_code in (200, 201):
        print(f"  Instagram: {r.status_code} (scheduled +{days}d)")
    else:
        print(f"  Instagram: {r.status_code} - {r.text[:200]}")
        # Fallback: try REEL type (some Instagram accounts only support REEL)
        if r.status_code == 422:
            print(f"  Instagram retry as REEL...")
            insta_payload["socialAccounts"][0]["postType"] = "REEL"
            r2 = requests.post(
                f"{WOOP_BASE}/posts", headers=headers, json=insta_payload, timeout=30
            )
            print(f"  Instagram (REEL): {r2.status_code}")

print("\nDone! Posts scheduled across 3 days.")
