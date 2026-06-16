#!/usr/bin/env python3
"""Fetch Reddit thread comments about anxiety workbooks."""
import urllib.request, json, sys, time

THREADS = [
    ("r/Anxiety", "whats_the_best_anxiety_workbook", "1buic3g"),
    ("r/Anxiety", "looking_at_the_anxiety_and_phobia_workbook_did_it", "294mzq"),
    ("r/Anxietyhelp", "a_family_member_had_gotten_me_this_cbt_workbook", "10dwekc"),
    ("r/selfimprovement", "best_books_for_overthinking", "cd5doq"),
    ("r/suggestmeabook", "i_have_the_tendency_to_overthink_everything_can", "bja8sh"),
]

for sub, title, thread_id in THREADS:
    url = f"https://www.reddit.com/{sub}/comments/{thread_id}/{title}/.json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "research-bot/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())
        comments = data[1]["data"]["children"]
        print(f"\n{'='*60}")
        print(f"THREAD: r/{sub} - {title}")
        print(f"URL: {url}")
        print(f"{'='*60}")
        for c in comments:
            if c["kind"] == "t1":
                body = c["data"].get("body","")
                if len(body) > 30:
                    print(f"\n---")
                    print(body[:600])
        time.sleep(2)
    except Exception as e:
        print(f"\nERROR for {sub}/{title}: {e}")
