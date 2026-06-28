"""Debug Reddit submit page structure."""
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

        await page.goto("https://www.reddit.com/r/Anxiety/submit", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)

        # Dump all input/textarea elements with their attributes
        elements = await page.evaluate("""
            () => {
                const els = document.querySelectorAll('textarea, input, [contenteditable="true"], [role="textbox"]');
                return Array.from(els).map((el, i) => {
                    const rect = el.getBoundingClientRect();
                    return {
                        tag: el.tagName,
                        type: el.type || '',
                        placeholder: el.placeholder || '',
                        name: el.name || '',
                        id: el.id || '',
                        class: (el.className || '').substring(0, 80),
                        role: el.getAttribute('role') || '',
                        visible: rect.width > 0 && rect.height > 0,
                        rect: `${rect.width}x${rect.height}`
                    };
                });
            }
        """)

        print("=== Form Elements Found ===")
        for i, el in enumerate(elements):
            print(f"[{i}] {el}")

        # Try to find any form or post-related containers
        containers = await page.evaluate("""
            () => {
                const els = document.querySelectorAll('[class*="post"], [class*="submit"], [class*="create"], form');
                return Array.from(els).slice(0, 10).map((el, i) => {
                    return {
                        tag: el.tagName,
                        id: el.id || '',
                        class: (el.className || '').substring(0, 100)
                    };
                });
            }
        """)
        print("\n=== Containers ===")
        for i, el in enumerate(containers):
            print(f"[{i}] {el}")

        # Save full HTML for inspection
        html = await page.content()
        with open("reddit_page_debug.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("\nSaved full HTML to reddit_page_debug.html")
        print(f"HTML size: {len(html)} chars")

        await browser.close()

asyncio.run(main())
