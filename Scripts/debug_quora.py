"""Debug Quora page structure."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state="Businesses/Digital-Products-Business/sessions/quora_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()

        await page.goto("https://www.quora.com/What-are-the-most-effective-grounding-techniques-for-anxiety", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(8)

        # Check all buttons/link text
        buttons = await page.evaluate("""
            () => {
                const btns = document.querySelectorAll('button, a, [role="button"]');
                return Array.from(btns).map((b, i) => ({
                    idx: i,
                    text: (b.textContent || '').trim().substring(0, 60),
                    tag: b.tagName,
                    visible: b.offsetWidth > 0 && b.offsetHeight > 0
                }));
            }
        """)
        print("=== Interactive Elements ===")
        for btn in buttons:
            if btn['visible']:
                print(f"  [{btn['idx']}] {btn['tag']} '{btn['text']}'")

        # Check for text areas
        textareas = await page.evaluate("""
            () => {
                const areas = document.querySelectorAll('div[contenteditable="true"], textarea, [role="textbox"]');
                return Array.from(areas).map(a => ({
                    tag: a.tagName,
                    role: a.getAttribute('role') || '',
                    contenteditable: a.getAttribute('contenteditable') || '',
                    visible: a.offsetWidth > 0 && a.offsetHeight > 0,
                    text: (a.textContent || '').substring(0, 40)
                }));
            }
        """)
        print("\n=== Text Areas ===")
        for a in textareas:
            print(f"  visible={a['visible']} tag={a['tag']} role={a['role']} text='{a['text']}'")

        # Look for any "Answer" or "Write" buttons
        answer_elements = await page.evaluate("""
            () => {
                const all = document.querySelectorAll('*');
                return Array.from(all)
                    .filter(el => {
                        const t = (el.textContent || '').toLowerCase().trim();
                        return (t.includes('answer') || t.includes('write')) && el.offsetWidth > 0 && el.offsetHeight > 0;
                    })
                    .slice(0, 20)
                    .map(el => ({
                        tag: el.tagName,
                        text: (el.textContent || '').trim().substring(0, 60),
                        class: (el.className || '').substring(0, 40)
                    }));
            }
        """)
        print("\n=== Answer-related Elements ===")
        for el in answer_elements:
            print(f"  {el['tag']} '{el['text']}' class={el['class']}")

        await page.screenshot(path="Businesses/Digital-Products-Business/quora_debug.png")
        await browser.close()

asyncio.run(main())
