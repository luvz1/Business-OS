"""Post to Bluesky - value post about anxiety techniques."""
import asyncio
from playwright.async_api import async_playwright

POST_TEXT = """Simple technique I use when my anxiety starts spiraling at 3AM:

The 5-4-3-2-1 Grounding:

5 things I can SEE
4 things I can TOUCH nearby
3 things I can HEAR right now
2 things I can SMELL in the room
1 thing I can TASTE

Forces your brain out of rumination and back into your senses.

Takes 60 seconds. Works every time.

What's your go-to grounding technique?"""

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state="Businesses/Digital-Products-Business/sessions/bluesky_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()

        # Go to Bluesky
        await page.goto("https://bsky.app/", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)
        print(f"BLUESKY: Loaded - {page.url[:80]}")

        # Check if logged in
        body_text = await page.text_content("body") or ""
        if "sign in" in body_text[:1500].lower() and "password" in body_text[:1500].lower():
            print("BLUESKY: Session may be expired")
        else:
            print("BLUESKY: Session appears valid")

        await page.screenshot(path="Businesses/Digital-Products-Business/bluesky_home.png")

        # Look for the compose/post box
        try:
            # Try various selectors for the Bluesky compose area
            compose_selectors = [
                'div[role="textbox"]',
                'textarea',
                'div[contenteditable="true"]',
                '[data-testid="composer"]',
                'div[class*="composer"]',
                'div[class*="post"] div[contenteditable]',
                'div[aria-label*="post" i]',
                'div[aria-label*="write" i]'
            ]

            composer = None
            for sel in compose_selectors:
                composer = await page.query_selector(sel)
                if composer:
                    visible = await composer.is_visible()
                    print(f"BLUESKY: '{sel}' found, visible={visible}")
                    if visible:
                        break
                    else:
                        composer = None

            if composer:
                await composer.click()
                await asyncio.sleep(1)

                # Try JavaScript-based text insertion
                inserted = await page.evaluate("""
                    (text) => {
                        // Find the actual contenteditable or text input inside the composer
                        const composer = document.querySelector('div[aria-label*="post" i]');
                        if (!composer) return "No composer found by aria-label";

                        // Try contenteditable inside
                        const editable = composer.querySelector('[contenteditable="true"]');
                        if (editable) {
                            editable.focus();
                            editable.innerText = text;
                            editable.dispatchEvent(new Event('input', { bubbles: true }));
                            editable.dispatchEvent(new Event('change', { bubbles: true }));
                            return "Set via inner contenteditable";
                        }

                        // Try data-textarea or text-input
                        const textInput = composer.querySelector('div[data-textinput]');
                        if (textInput) {
                            textInput.focus();
                            textInput.innerText = text;
                            textInput.dispatchEvent(new Event('input', { bubbles: true }));
                            return "Set via data-textinput";
                        }

                        // Try deeper
                        const all = composer.querySelectorAll('*');
                        for (const el of all) {
                            if (el.getAttribute('contenteditable') === 'true') {
                                el.focus();
                                el.innerText = text;
                                el.dispatchEvent(new Event('input', { bubbles: true }));
                                return "Set via inner contenteditable (deeper search)";
                            }
                            if (el.getAttribute('role') === 'textbox') {
                                el.focus();
                                el.innerText = text;
                                el.dispatchEvent(new Event('input', { bubbles: true }));
                                return "Set via role=textbox";
                            }
                        }
                        return "No editable element found inside composer";
                    }
                """, POST_TEXT)
                print(f"BLUESKY: {inserted}")
                await asyncio.sleep(2)
                await page.screenshot(path="Businesses/Digital-Products-Business/bluesky_filled.png")

                # Find and click post/submit button
                post_btns = await page.query_selector_all('button:has-text("Post"), button:has-text("Publish"), button:has-text("Send")')
                clicked = False
                for btn in post_btns:
                    if await btn.is_visible():
                        await btn.click()
                        clicked = True
                        print("BLUESKY: Post button clicked")
                        await asyncio.sleep(5)
                        break

                if not clicked:
                    # Try any visible primary/submit button
                    buttons = await page.query_selector_all('button')
                    for btn in buttons:
                        text = await btn.text_content() or ""
                        if await btn.is_visible() and any(w in text.lower() for w in ['post', 'publish', 'send', 'share']):
                            await btn.click()
                            clicked = True
                            print(f"BLUESKY: Clicked button '{text[:20]}'")
                            await asyncio.sleep(5)
                            break

                await page.screenshot(path="Businesses/Digital-Products-Business/bluesky_posted.png")

                if not clicked:
                    # Try keyboard shortcut: Ctrl+Enter
                    await page.keyboard.press("Control+Enter")
                    await asyncio.sleep(3)
                    print("BLUESKY: Tried Ctrl+Enter")
                    await page.screenshot(path="Businesses/Digital-Products-Business/bluesky_shortcut.png")

            else:
                print("BLUESKY: No composer found")
                # Save page source
                html = await page.content()
                with open("bluesky_debug.html", "w", encoding="utf-8") as f:
                    f.write(html[:10000])

        except Exception as e:
            print(f"BLUESKY: Error - {e}")
            await page.screenshot(path="Businesses/Digital-Products-Business/bluesky_error.png")

        await browser.close()

asyncio.run(main())
