#!/usr/bin/env python3
"""Scrape Gumroad search results for competitor analysis."""
import urllib.request
import re
import json
import time

BASE_URL = "https://gumroad.com"
SEARCHES = [
    "anxiety+workbook",
    "overthinking",
    "mental+health",
    "cbt+workbook",
    "calm+mind"
]

for query in SEARCHES:
    url = f"{BASE_URL}/search?q={query}"
    print(f"\n\n=== SEARCH: {query} ===")
    try:
        req = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
            }
        )
        resp = urllib.request.urlopen(req, timeout=15)
        html = resp.read().decode('utf-8')
        print(f"Page size: {len(html)} bytes")

        # Try to find product data structures
        # Look for product links with prices
        product_blocks = re.findall(
            r'<a[^>]*href="(/l/[^"]+)"[^>]*class="[^"]*product-card[^"]*"[^>]*>.*?</a>',
            html, re.DOTALL
        )
        print(f"Product card links: {len(product_blocks)}")

        # Extract titles and prices from the page
        titles = re.findall(r'<h2[^>]*class="[^"]*product-card__title[^"]*"[^>]*>([^<]+)</h2>', html)
        print(f"Titles: {titles}")

        # Alternative: find any heading that might be a product title
        alt_titles = re.findall(r'class="[^"]*product-card__title[^"]*"[^>]*>\s*([^<]+?)\s*<', html)
        print(f"Alt titles: {alt_titles}")

        # Look for price patterns near product cards
        prices = re.findall(r'\$\s*(\d+\.?\d*)\s*', html)
        print(f"Prices found: {prices[:15]}")

        # Search for JSON data
        for pattern in [
            r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>',
            r'window\.__INITIAL_STATE__\s*=\s*({.*?});',
            r'window\.__PRELOADED_STATE__\s*=\s*({.*?});'
        ]:
            match = re.search(pattern, html, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
                print(f"Found JSON data ({pattern[:30]}...)")
                # Try to extract products
                try:
                    print(json.dumps(data, indent=2)[:1500])
                except:
                    print(f"JSON structure keys: {list(data.keys())[:10]}")
                break

        # Look for product rating/sales data
        sales = re.findall(r'(\d[\d,]*)\s*(?:sale|rating|review)', html, re.IGNORECASE)
        print(f"Sales/reviews: {sales[:10]}")

        # Look for product URLs
        product_urls = re.findall(r'href="(/l/[^"]+)"', html)
        print(f"Product URLs: {product_urls[:15]}")

    except Exception as e:
        print(f"Error: {e}")

    time.sleep(1)
