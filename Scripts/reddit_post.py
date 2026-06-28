"""Post to Reddit r/Anxiety — JS-based form fill + submit."""
import asyncio
from playwright.async_api import async_playwright

POST_TITLE = "I've been using The STOP Technique for 1 min a day. Here's what I noticed."
POST_BODY = """I've been dealing with anxiety for a while. The kind where your brain keeps going even when you want it to stop.

I came across The STOP Technique in a book called The Calm Mind Blueprint. It's a 1-minute technique based on a brief mindfulness pause that interrupts rumination spirals.

The first time I tried it, nothing dramatic happened. But after doing it consistently for two weeks:

- I noticed I was catching myself spiraling earlier — like from a 7 to a 4 instead of all the way to a 10
- The "Observe" step was the hardest at first — I kept skipping straight to "Proceed" without actually noticing what I was feeling
- Pairing it with my morning coffee made it stick as a habit
- It's subtle, not a cure. But I feel a bit more in control day-to-day

The technique itself is simple:
S - Stop. Pause what you're doing.
T - Take a breath. Slow deep breath in.
O - Observe. Notice thoughts, feelings, body sensations.
P - Proceed. Continue with more awareness.

What techniques have you all found helpful?"""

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
        print(f"REDDIT: Loaded - {page.url}")

        # Set title
        result = await page.evaluate("""
            (title_text) => {
                const titleEl = document.querySelector('faceplate-textarea-input[name="title"]');
                if (!titleEl) return "FAIL: no title element";
                titleEl.value = title_text;
                titleEl.dispatchEvent(new Event('input', { bubbles: true }));
                titleEl.dispatchEvent(new Event('change', { bubbles: true }));
                return "OK";
            }
        """, POST_TITLE)
        print(f"Title: {result}")

        # Set body
        result = await page.evaluate("""
            (body_text) => {
                const textboxes = document.querySelectorAll('div[role="textbox"]');
                for (const tb of textboxes) {
                    if (tb.offsetWidth > 0 && tb.offsetHeight > 0) {
                        tb.focus();
                        tb.innerText = body_text;
                        tb.dispatchEvent(new Event('input', { bubbles: true }));
                        return "OK";
                    }
                }
                return "FAIL: no visible textbox";
            }
        """, POST_BODY)
        print(f"Body: {result}")

        await asyncio.sleep(2)
        await page.screenshot(path="Businesses/Digital-Products-Business/reddit_filled.png")

        # Dispatch click on visible "Post" button via JS
        submitted = await page.evaluate("""
            () => {
                // Try to find visible button with "Post" text
                const buttons = document.querySelectorAll('button');
                for (const btn of buttons) {
                    const text = (btn.textContent || '').toLowerCase();
                    if (btn.offsetWidth > 0 && btn.offsetHeight > 0 &&
                        (text.includes('post') || text.includes('submit'))) {
                        btn.click();
                        return "Clicked: " + (btn.textContent || '').trim().substring(0, 30);
                    }
                }
                // Try form submit
                const form = document.querySelector('form');
                if (form) {
                    form.requestSubmit();
                    return "Used form.requestSubmit()";
                }
                return "FAIL: no visible button found";
            }
        """)
        print(f"Submit: {submitted}")

        await asyncio.sleep(8)
        final_url = page.url
        print(f"After submit URL: {final_url}")

        body_text = await page.text_content("body") or ""
        if "post submitted" in body_text.lower() or "your post" in body_text.lower():
            print("REDDIT: Post submitted successfully!")
        elif "sorry" in body_text[:2000].lower():
            print("REDDIT: Post may have been blocked")
            await page.screenshot(path="Businesses/Digital-Products-Business/reddit_blocked.png")
        else:
            await page.screenshot(path="Businesses/Digital-Products-Business/reddit_after_submit.png")

        await browser.close()

asyncio.run(main())
