"""Check if Reddit post went through and try alternative submit methods."""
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

        # Check if our post exists on r/Anxiety/new
        await page.goto("https://www.reddit.com/r/Anxiety/new/", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)

        # Look for our post title
        body = await page.text_content("body") or ""
        if "STOP Technique" in body:
            print("REDDIT: Post found on r/Anxiety/new!")
        else:
            print("REDDIT: Post not visible on r/Anxiety/new")

        await page.screenshot(path="Businesses/Digital-Products-Business/reddit_new_page.png")

        # Also check user profile for posts
        await page.goto("https://www.reddit.com/user/thecalmmindz/submitted/", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)
        body = await page.text_content("body") or ""
        if "STOP Technique" in body:
            print("REDDIT: Post found on user profile!")
        else:
            print("REDDIT: Post not found on user profile")

        await page.screenshot(path="Businesses/Digital-Products-Business/reddit_profile.png")

        # Check the submit page with response
        await page.goto("https://www.reddit.com/r/Anxiety/submit/?type=TEXT", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)

        # Fill form and submit capturing network response
        await page.evaluate("""
            (title_text) => {
                const titleEl = document.querySelector('faceplate-textarea-input[name="title"]');
                if (titleEl) {
                    titleEl.value = title_text;
                    titleEl.dispatchEvent(new Event('input', { bubbles: true }));
                    titleEl.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
        """, "STOP Technique test post (ignore)")

        await page.evaluate("""
            (body_text) => {
                const textboxes = document.querySelectorAll('div[role="textbox"]');
                for (const tb of textboxes) {
                    if (tb.offsetWidth > 0 && tb.offsetHeight > 0) {
                        tb.focus();
                        tb.innerText = body_text;
                        tb.dispatchEvent(new Event('input', { bubbles: true }));
                    }
                }
            }
        """, "Testing if posting works")

        await asyncio.sleep(2)

        # Let's try to find the right submit button by looking at what's visible
        debug_btns = await page.evaluate("""
            () => {
                const buttons = document.querySelectorAll('button');
                return Array.from(buttons).map((b, i) => ({
                    idx: i,
                    text: (b.textContent || '').trim().substring(0, 40),
                    type: b.type,
                    visible: b.offsetWidth > 0 && b.offsetHeight > 0,
                    rect: b.offsetWidth + 'x' + b.offsetHeight,
                    parent: (b.parentElement?.className || '').substring(0, 40)
                }));
            }
        """)

        print("\n=== All Buttons ===")
        for btn in debug_btns:
            print(f"  [{btn['idx']}] visible={btn['visible']} text='{btn['text']}' type={btn['type']} size={btn['rect']}")

        await browser.close()

asyncio.run(main())
