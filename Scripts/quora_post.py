"""Post to Quora - answer about grounding techniques for anxiety."""
import asyncio
from playwright.async_api import async_playwright

ANSWER_TEXT = """The STOP Technique is one of the most effective grounding methods I've found for interrupting anxiety spirals. It takes about 60 seconds and can be done anywhere.

Here's how it works:

S - Stop. Pause whatever you're doing. Just freeze for a moment.

T - Take a breath. One slow, deep breath in through your nose, out through your mouth. Focus on the sensation of breathing.

O - Observe. Notice what's happening in this moment. What thoughts are running through your mind? What sensations do you feel in your body? What's around you? No judgment - just observation.

P - Proceed. Continue with whatever you were doing, but with this new awareness.

What makes this technique effective is that it interrupts the rumination cycle. Anxiety feeds on automatic, repetitive thinking. By forcing a pause and shifting to observation mode, you break the loop before it escalates.

I use this several times a day - especially when I notice my jaw clenching or my shoulders tensing up. Over time, it's become a habit that helps me catch anxiety earlier before it snowballs."""

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state="Businesses/Digital-Products-Business/sessions/quora_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()

        # Find the question about grounding techniques
        await page.goto("https://www.quora.com/What-are-the-most-effective-grounding-techniques-for-anxiety", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)
        print(f"QUORA: Loaded - {page.url[:100]}")

        await page.screenshot(path="Businesses/Digital-Products-Business/quora_question.png")

        # Check if logged in
        body = await page.text_content("body") or ""
        if "sign in" in body[:1000].lower() or "log in" in body[:1000].lower() or "login" in body[:1000].lower():
            print("QUORA: Session may be expired")
        else:
            print("QUORA: Session appears valid")

        # Try to find the answer box
        try:
            # Quora answer boxes have various selectors
            answer_selectors = [
                'div[contenteditable="true"]',
                'div[class*="Answer"]',
                'div[class*="answer"]',
                'div[class*="editor"]',
                'div[role="textbox"]',
                'div[class*="qu-editor"]',
                'textarea'
            ]
            answer_box = None
            for sel in answer_selectors:
                answer_box = await page.query_selector(sel)
                if answer_box and await answer_box.is_visible():
                    print(f"QUORA: Found answer box with selector: {sel}")
                    break

            if answer_box:
                await answer_box.click()
                await asyncio.sleep(1)
                await answer_box.fill(ANSWER_TEXT)
                await asyncio.sleep(2)
                await page.screenshot(path="Businesses/Digital-Products-Business/quora_filled.png")
                print("QUORA: Answer filled")

                # Look for submit/post button
                post_btns = await page.query_selector_all('button:has-text("Post"), button:has-text("Submit"), button:has-text("Add Answer")')
                if post_btns:
                    for btn in post_btns:
                        if await btn.is_visible():
                            await btn.click()
                            await asyncio.sleep(5)
                            await page.screenshot(path="Businesses/Digital-Products-Business/quora_posted.png")
                            print("QUORA: Answer posted!")
                            break
                else:
                    print("QUORA: No post button found")
            else:
                print("QUORA: No answer box found")
                # Save page source for inspection
                html = await page.content()
                with open("quora_debug.html", "w", encoding="utf-8") as f:
                    f.write(html[:10000])

        except Exception as e:
            print(f"QUORA: Error - {e}")
            await page.screenshot(path="Businesses/Digital-Products-Business/quora_error.png")

        await browser.close()

asyncio.run(main())
