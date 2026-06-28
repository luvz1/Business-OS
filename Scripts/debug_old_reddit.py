"""Debug old Reddit submit page."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state="Businesses/Digital-Products-Business/sessions/reddit_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()

        await page.goto("https://old.reddit.com/r/Anxiety/submit", timeout=60000, wait_until="networkidle")
        await asyncio.sleep(5)
        print(f"URL: {page.url}")

        # Check page content length
        body = await page.text_content("body") or ""
        print(f"Body length: {len(body)} chars")
        print(f"First 1000 chars: {body[:1000]}")

        # Find all form elements
        elements = await page.evaluate("""
            () => {
                const els = document.querySelectorAll('input, textarea, select, button, form');
                return Array.from(els).map((el, i) => {
                    return {
                        tag: el.tagName,
                        type: el.type || '',
                        name: el.name || '',
                        id: el.id || '',
                        placeholder: (el.placeholder || '').substring(0, 50),
                        visible: el.offsetWidth > 0 && el.offsetHeight > 0,
                        value: (el.value || '').substring(0, 30)
                    };
                });
            }
        """)
        print("\n=== Form Elements ===")
        for i, el in enumerate(elements):
            print(f"[{i}] {el}")

        await page.screenshot(path="old_reddit.png")
        print("\nScreenshot saved to old_reddit.png")
        await browser.close()

asyncio.run(main())
