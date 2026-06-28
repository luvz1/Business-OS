#!/usr/bin/env python3
"""Fetch Reddit threads about anxiety, overthinking, and self-help books."""
import urllib.request, json, time, sys

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

# Thread 1: Best anxiety workbook
print("="*70)
print("THREAD 1: r/Anxiety - what's the best anxiety workbook?")
print("="*70)
try:
    data = fetch_json("https://www.reddit.com/r/Anxiety/comments/1buic3g/whats_the_best_anxiety_workbook/.json?limit=50")
    post = data[0]['data']['children'][0]['data']
    selftext = post.get('selftext','')
    if selftext and len(selftext) > 20:
        print(f"\n[POST]: {selftext[:1000]}")
    print(f"\n--- COMMENTS ---")
    for c in data[1]['data']['children']:
        if c['kind'] == 't1':
            body = c['data'].get('body','')
            if body and len(body) > 30:
                print(f"\n>> {body[:800]}")
    time.sleep(2)
except Exception as e:
    print(f"ERROR: {e}")

# Thread 2: Anxiety & Phobia Workbook - did it help?
print("\n\n" + "="*70)
print("THREAD 2: r/Anxiety - Looking at the Anxiety and Phobia Workbook, did it help?")
print("="*70)
try:
    data = fetch_json("https://www.reddit.com/r/Anxiety/comments/294mzq/looking_at_the_anxiety_and_phobia_workbook_did_it/.json?limit=50")
    post = data[0]['data']['children'][0]['data']
    selftext = post.get('selftext','')
    if selftext and len(selftext) > 20:
        print(f"\n[POST]: {selftext[:1000]}")
    print(f"\n--- COMMENTS ---")
    for c in data[1]['data']['children']:
        if c['kind'] == 't1':
            body = c['data'].get('body','')
            if body and len(body) > 30:
                print(f"\n>> {body[:800]}")
    time.sleep(2)
except Exception as e:
    print(f"ERROR: {e}")

# Thread 3: Best books for overthinking
print("\n\n" + "="*70)
print("THREAD 3: r/selfimprovement - Best books for overthinking")
print("="*70)
try:
    data = fetch_json("https://www.reddit.com/r/selfimprovement/comments/cd5doq/best_books_for_overthinking/.json?limit=50")
    post = data[0]['data']['children'][0]['data']
    selftext = post.get('selftext','')
    if selftext and len(selftext) > 20:
        print(f"\n[POST]: {selftext[:1000]}")
    print(f"\n--- COMMENTS ---")
    for c in data[1]['data']['children']:
        if c['kind'] == 't1':
            body = c['data'].get('body','')
            if body and len(body) > 30:
                print(f"\n>> {body[:800]}")
    time.sleep(2)
except Exception as e:
    print(f"ERROR: {e}")

# Thread 4: Overthinking book recommendation
print("\n\n" + "="*70)
print("THREAD 4: r/suggestmeabook - Overthinking book recommendation")
print("="*70)
try:
    data = fetch_json("https://www.reddit.com/r/suggestmeabook/comments/bja8sh/i_have_the_tendency_to_overthink_everything_can/.json?limit=50")
    post = data[0]['data']['children'][0]['data']
    selftext = post.get('selftext','')
    if selftext and len(selftext) > 20:
        print(f"\n[POST]: {selftext[:1000]}")
    print(f"\n--- COMMENTS ---")
    for c in data[1]['data']['children']:
        if c['kind'] == 't1':
            body = c['data'].get('body','')
            if body and len(body) > 30:
                print(f"\n>> {body[:800]}")
    time.sleep(2)
except Exception as e:
    print(f"ERROR: {e}")

print("\n\nDONE - All threads fetched.") 2>&1
