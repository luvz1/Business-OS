"""
Kling Account Rotator — Automated multi-account generation engine.

Parses kling_accounts.json, logs into Kling AI via Playwright,
runs video/image tasks with credit monitoring, and rotates accounts
when balances run low. Downloads all finished media to a local folder.

Usage:
    python Scripts/rotate_kling.py
"""

import sys
import json
import time
import re
import logging
import argparse
from pathlib import Path

# ── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("kling")

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parents[1]
ACCOUNTS_FILE = BASE_DIR / "kling_accounts.json"
DOWNLOADS_DIR = BASE_DIR / "Businesses" / "Digital-Products-Business" / "Marketing" / "Production" / "output"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)


# ══════════════════════════════════════════════════════════════════════════
#  CONFIGURATION  (tune selectors to match the live Kling AI DOM)
# ══════════════════════════════════════════════════════════════════════════
#
# If the site's CSS selectors differ, inspect the element in your browser
# devtools and update the value below.

CONFIG = {
    # ── Site URLs (global site) ──────────────────────────────────────────────
    "base_url":       "https://kling.ai",
    "login_url":      "https://kling.ai/app/video/new",    # login is a modal overlay
    "create_video_url": "https://kling.ai/app/video/new",
    "create_image_url": "https://kling.ai/app/image/new",

    # ── Login trigger (modal-based, not a separate page) ────────────────────
    # Kling's current UI has "Experience Now" on the homepage
    # which opens the login modal. The internal pages may not show
    # a sign-in button at all.
    "sign_in_trigger":      ".try-now-btn",
    "sign_in_trigger_text": "Experience Now",
    "continue_with_email":  "text=Continue with email",
    "email_input":          "input.kling-input__inner[type='email']",
    "password_input":       "input.kling-input__inner[type='password']",
    "login_btn":            "button.login-btn.critical:not([disabled])",

    # ── Credit display ──────────────────────────────────────────────────────
    # After login, credits appear in the top bar (replace "Sign In").
    # Common pattern: a number inside a credit/points indicator.
    "credit_selector": "div.point-box span.value, .point-box .value",

    # ── Prompt input (Tiptap contenteditable) ───────────────────────────────
    "prompt_editor": ".tiptap.ProseMirror",

    # ── Settings panel (click the gear to open popover) ────────────────────
    "settings_gear":    ".setting-select.border-gradient-hover",

    # Resolution / mode tabs inside the popover:
    #   .option-tab-item.model_mode active  [default: 720p]
    #   options: "720p", "1080p", "4K"
    "mode_res_tab":     ".option-tab-item.model_mode",

    # Duration slider inside .duration-slider-row → .el-slider
    "duration_slider":  ".duration-slider-row .el-slider",

    # Aspect-ratio tabs: .option-tab-item.aspect_ratio
    #   text options: "16:9", "1:1", "9:16"
    "aspect_ratio_tab": ".option-tab-item.aspect_ratio",

    # ── Generate button ────────────────────────────────────────────────────
    "generate_btn":     "button.generic-button.critical",

    # ── Model / version selector ───────────────────────────────────────────
    "model_selector":   ".ai-web-select-model-version",

    # ── Generation state indicators (post-submit) ──────────────────────────
    # The page shows a progress/result area after clicking Generate.
    "result_video":     "[class*='result'] video",
    "download_btn":     "a:has-text('Download'), button:has-text('Download')",
    "completed_badge":  "[class*='completed'], [class*='success']",

    # ── Tab navigation (top nav bar) ───────────────────────────────────────
    "tab_video_gen":    "text=Video Generation",
    "tab_image_gen":    "text=Image Generation",
}


# ── Helpers ────────────────────────────────────────────────────────────────


def load_accounts() -> list[dict]:
    """Load account list from the JSON ledger."""
    if not ACCOUNTS_FILE.exists():
        log.error("Accounts file not found at %s", ACCOUNTS_FILE)
        sys.exit(1)
    with open(ACCOUNTS_FILE) as f:
        accounts = json.load(f)
    if not isinstance(accounts, list) or len(accounts) == 0:
        log.error("Accounts file must be a non-empty JSON list.")
        sys.exit(1)
    log.info("Loaded %d account(s) from %s", len(accounts), ACCOUNTS_FILE)
    return accounts


def show_menu(choice: str = None) -> dict:
    """Print interactive menu and return the chosen mode config.
    If a choice is given, skip the prompt."""
    modes = {
        "1": {"duration_s": 15, "loops": 3, "total_credits": 90, "mode": "video"},
        "2": {"duration_s": 10, "loops": 2, "total_credits": 60, "mode": "video"},
        "3": {"duration_s": 10, "loops": 2, "total_credits": 60, "mode": "video"},
        "4": {"duration_s": None, "loops": 1, "total_credits": 1, "mode": "image"},
    }
    if choice and choice in modes:
        return modes[choice]

    print("\n" + "=" * 60)
    print("  KING ACCOUNT ROTATOR — SELECT MODE")
    print("=" * 60)
    print("  1. YouTube Short   (15s · 9:16 · 3 loops · 90 credits)")
    print("  2. Instagram Reel  (10s · 9:16 · 2 loops · 60 credits)")
    print("  3. TikTok Video    (10s · 9:16 · 2 loops · 60 credits)")
    print("  4. AI Image        (single · 1 credit)")
    print("=" * 60)

    while True:
        choice = input("  Enter choice [1-4]: ").strip()
        if choice in modes:
            return modes[choice]
        print("  Invalid choice. Please enter 1-4.")


def parse_credits(text: str) -> int:
    """Extract an integer credit/point value from arbitrary text."""
    numbers = re.findall(r"[\d,]+", text.replace(",", ""))
    return int(numbers[0]) if numbers else 0


# ══════════════════════════════════════════════════════════════════════════
#  BROWSER AUTOMATION
# ══════════════════════════════════════════════════════════════════════════


class KlingRotator:
    """Manages Playwright sessions across Kling AI accounts."""

    def __init__(self, mode_cfg: dict, prompt_override: str = None, skip_login: bool = False):
        self.cfg = mode_cfg
        self.accounts = load_accounts()
        self.account_idx = 0
        self.loops_done = 0
        self.media_count = 0
        self.browser = None
        self.page = None
        self.download_dir = DOWNLOADS_DIR
        self._prompt_override = prompt_override
        self._skip_login = skip_login

    # ── Browser lifecycle ──────────────────────────────────────────────

    def _start_browser(self):
        """Launch a fresh Chromium browser context (incognito-like)."""
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )
        self.context = self.browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/148.0.0.0 Safari/537.36"
            ),
        )
        self.page = self.context.new_page()
        # Route downloads
        self.page.on("download", self._on_download)
        log.info("Browser launched (headless=False)")

    def _close_browser(self):
        """Tear down the browser session."""
        try:
            self.context.close()
            self.browser.close()
            self._pw.stop()
        except Exception:
            pass
        log.info("Browser session closed.")

    def _fresh_session(self):
        """Full teardown + restart for account rotation."""
        self._close_browser()
        self._start_browser()

    def _on_download(self, download):
        """Handle Playwright download events."""
        filename = download.suggested_filename or f"kling_media_{self.media_count:03d}.mp4"
        dest = self.download_dir / filename
        # Avoid overwriting
        if dest.exists():
            stem = dest.stem
            dest = dest.with_name(f"{stem}_{int(time.time())}{dest.suffix}")
        download.save_as(str(dest))
        self.media_count += 1
        log.info("Downloaded -> %s", dest)

    # ── Login ──────────────────────────────────────────────────────────

    def login(self, account: dict) -> bool:
        """Navigate to Kling AI and log in with the given account.
        Login starts from the homepage ("Experience Now" button) since
        internal pages may not show a sign-in button.
        Returns True on success, False otherwise.
        """
        email = account.get("email", "")
        password = account.get("password", "")
        log.info("Logging in as %s ...", email)

        try:
            # Step 0: Navigate to homepage where "Experience Now" is visible
            self.page.goto("https://kling.ai", wait_until="load", timeout=30000)
            time.sleep(2)

            # Quick check: if the credit display is visible, we're logged in
            try:
                cred_text = self.page.evaluate("""
                    () => document.querySelector('.point-box .value')?.textContent?.trim() || ''
                """)
                if cred_text and parse_credits(cred_text) > 0:
                    log.info("  Already logged in (credits: %s)", cred_text)
                    return True
            except Exception:
                pass

            # Step 1: Click "Experience Now" to open the login modal
            sign_in = self.page.locator(CONFIG["sign_in_trigger"]).first
            if not sign_in.is_visible(timeout=5000):
                # Fallback: try "Experience Now" by text
                sign_in = self.page.locator(f"button:has-text('{CONFIG['sign_in_trigger_text']}')").first
                if not sign_in.is_visible(timeout=3000):
                    # Last resort: try any button with experience-like text
                    sign_in = self.page.locator("button").filter(has_text="Experience").first
                    if not sign_in.is_visible(timeout=2000):
                        log.warning("  Could not find Experience Now / Sign In button")
                        return False
            sign_in.click()
            time.sleep(2)

            # Step 2: Click "Continue with email" to reveal email/password form
            continue_email = self.page.locator(CONFIG["continue_with_email"]).first
            continue_email.wait_for(timeout=10000)
            continue_email.click()
            time.sleep(1)

            # Step 3: Fill email
            email_input = self.page.locator(CONFIG["email_input"]).first
            email_input.wait_for(timeout=10000)
            email_input.fill(email)

            # Step 4: Fill password
            pw_input = self.page.locator(CONFIG["password_input"]).first
            pw_input.wait_for(timeout=5000)
            pw_input.fill(password)
            time.sleep(0.3)

            # Step 5: Click "Sign In" button inside the modal
            # Use force=True to bypass the modal content div intercepting pointer events
            login_btn = self.page.locator(CONFIG["login_btn"]).first
            login_btn.wait_for(timeout=5000)
            time.sleep(0.5)
            login_btn.click(force=True)

            # Step 6: Wait for the modal to close (success)
            time.sleep(3)
            # The SPA may keep polling; networkidle can time out — that's OK
            try:
                self.page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                log.debug("  networkidle timed out after login (common for SPAs) — continuing")

            # Verify login: the credit display is a definitive logged-in indicator
            time.sleep(1)
            for _ in range(8):  # wait up to 16s for credits to appear
                try:
                    text = self.page.evaluate("""
                        () => document.querySelector('.point-box .value')?.textContent?.trim() || ''
                    """)
                    if text and parse_credits(text) > 0:
                        log.info("  Login successful for %s (credits: %s)", email, text)
                        return True
                except Exception:
                    pass
                time.sleep(2)

            still_showing = self.page.locator(CONFIG["sign_in_trigger"]).first.is_visible(timeout=3000)
            if still_showing:
                log.warning("  Login may have failed for %s (editor not visible)", email)
            else:
                log.warning("  Login state unclear for %s (no editor, no sign-in)", email)
            return False

        except Exception as e:
            log.error("  Login exception for %s: %s", email, e)
            return False

    def logout(self):
        """Clear session state — close context to wipe cookies/storage."""
        log.info("Logging out current account ...")
        # Simply close and reopen the context — Playwright stores are isolated
        try:
            self.context.close()
            self.context = self.browser.new_context(
                viewport={"width": 1280, "height": 900},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/148.0.0.0 Safari/537.36"
                ),
            )
            self.page = self.context.new_page()
            self.page.on("download", self._on_download)
            log.info("  Context cleared (cookies/storage wiped)")
        except Exception as e:
            log.warning("  Could not clear context: %s", e)

    # ── Credit reading ─────────────────────────────────────────────────

    def get_credits(self) -> int:
        """Read the displayed credit balance from the page. Retries with delay
        since the credit element may not be immediately visible post-login."""
        # Retry up to 5 times with 2s gap (the credit element renders asynchronously)
        for attempt in range(1, 6):
            try:
                el = self.page.locator(".point-box .value").first
                text = el.text_content(timeout=2000)
                if text:
                    credits = parse_credits(text)
                    log.info("  Credits: %d (attempt %d)", credits, attempt)
                    return credits
            except Exception:
                pass

            # Fallback: JS evaluate (handles cross-frame / edge cases)
            try:
                text = self.page.evaluate("""
                    () => {
                        const el = document.querySelector('.point-box .value, div.point-box span.value');
                        if (el) return el.textContent.trim();
                        const all = document.querySelectorAll('[class*="point"], [class*="credit"], [class*="balance"]');
                        for (const e of all) {
                            const t = e.textContent.trim();
                            if (/^\\d+$/.test(t)) return t;
                        }
                        return '';
                    }
                """)
                if text:
                    credits = parse_credits(text)
                    log.info("  Credits (JS): %d (attempt %d)", credits, attempt)
                    return credits
            except Exception:
                pass

            time.sleep(2)

        log.warning("  Could not read credit balance after 5 attempts — returning 0")
        return 0

    # ── Pre-generation setup ───────────────────────────────────────────

    def set_aspect_ratio(self):
        """Select 9:16 vertical aspect ratio from the setting tabs."""
        log.info("  Setting aspect ratio to 9:16 ...")
        try:
            # Open the settings panel (gear icon) if needed
            try:
                gear = self.page.locator(CONFIG["settings_gear"]).first
                if gear.is_visible(timeout=2000):
                    gear.click()
                    time.sleep(0.5)
            except Exception:
                pass

            # Find the aspect-ratio tab with text "9:16"
            tabs = self.page.locator(CONFIG["aspect_ratio_tab"])
            count = tabs.count()
            for i in range(count):
                text = tabs.nth(i).text_content(timeout=2000) or ""
                if "9:16" in text.strip():
                    tabs.nth(i).click()
                    time.sleep(0.3)
                    log.info("  9:16 selected")
                    return
            log.warning("  9:16 tab not found among %d tabs", count)
        except Exception as e:
            log.warning("  Could not set aspect ratio: %s", e)

    def set_duration(self, seconds: int):
        """Set video duration using the element-ui slider (range 3-15s)."""
        log.info("  Setting duration to %ds ...", seconds)
        try:
            # Open settings panel (gear icon) if needed
            try:
                gear = self.page.locator(CONFIG["settings_gear"]).first
                if gear.is_visible(timeout=2000):
                    gear.click()
                    time.sleep(0.5)
            except Exception:
                pass

            # The slider is an Element UI custom slider
            slider = self.page.locator(CONFIG["duration_slider"]).first
            slider.wait_for(timeout=5000)

            # Range: 3-15 seconds. Click proportional position on the track.
            box = slider.bounding_box()
            if box:
                min_s, max_s = 3, 15
                clamped = max(min_s, min(max_s, seconds))
                fraction = (clamped - min_s) / (max_s - min_s)
                target_x = box["x"] + box["width"] * fraction
                target_y = box["y"] + box["height"] / 2
                self.page.mouse.click(target_x, target_y)
                time.sleep(0.5)
                log.info("  Duration %ds set via slider (pos %.0f%%)",
                         clamped, fraction * 100)
            else:
                log.warning("  Could not get slider bounding box")
        except Exception as e:
            log.warning("  Could not set duration: %s", e)

    def enter_prompt(self, prompt: str):
        """Type the prompt into the Tiptap contenteditable editor."""
        try:
            editor = self.page.locator(CONFIG["prompt_editor"]).first
            editor.wait_for(timeout=10000)
            editor.click()
            # Clear existing content
            editor.fill("")
            editor.type(prompt, delay=5)   # type() works better with Tiptap
            log.info("  Prompt entered (%d chars)", len(prompt))
        except Exception as e:
            log.warning("  Could not enter prompt: %s", e)

    def click_generate(self):
        """Click the generate / start button."""
        try:
            btn = self.page.locator(CONFIG["generate_btn"]).first
            btn.wait_for(timeout=10000)
            btn.click()
            log.info("  Generate button clicked")
        except Exception as e:
            log.warning("  Could not click generate: %s", e)

    # ── Wait for completion ────────────────────────────────────────────

    def wait_for_completion(self, mode: str, timeout_min: int = 10) -> bool:
        """Poll the page until the generation completes.
        Returns True if completed, False if timeout/error.
        """
        log.info("  Waiting for generation to finish (timeout=%d min) ...", timeout_min)
        deadline = time.time() + timeout_min * 60
        while time.time() < deadline:
            try:
                # Success indicators: a download link appears, or a
                # "Completed" / "Done" badge, or a result container
                success = self.page.locator(
                    "a:has-text('Download'), "
                    "button:has-text('Download'), "
                    "[class*='result'] video, "
                    "[class*='completed'], "
                    "[class*='success']"
                ).first
                if success.is_visible(timeout=1000):
                    log.info("  Generation completed!")
                    time.sleep(1)  # let final rendering settle
                    return True
            except Exception:
                pass

            # Check for error on page
            try:
                err = self.page.locator("[class*='error'], [role='alert']").first
                if err.is_visible(timeout=500):
                    txt = err.text_content(timeout=1000) or ""
                    if txt.strip():
                        log.warning("  Error on page: %s", txt.strip())
                        return False
            except Exception:
                pass

            time.sleep(3)

        log.warning("  Timed out waiting for generation.")
        return False

    def download_from_page(self):
        """Click any visible Download button or link to trigger Playwright download."""
        try:
            dl_btn = self.page.locator(
                "a:has-text('Download'), button:has-text('Download')"
            ).first
            if dl_btn.is_visible(timeout=3000):
                dl_btn.click()
                time.sleep(2)
                log.info("  Download triggered")
        except Exception as e:
            log.warning("  Could not auto-download: %s", e)

    # ── Account rotation ───────────────────────────────────────────────

    def rotate_account(self) -> bool:
        """Log out current, move to next account, log in.
        Returns True if a new account was successfully logged into.
        """
        if self.account_idx >= len(self.accounts) - 1:
            log.warning("  No more accounts to rotate to!")
            return False

        # Full browser restart wipes all session state
        self._fresh_session()

        self.account_idx += 1
        next_acct = self.accounts[self.account_idx]
        log.info("Rotating to account #%d: %s", self.account_idx + 1, next_acct["email"])

        if not self.login(next_acct):
            log.error("  Failed to log into account #%d", self.account_idx + 1)
            return False

        # Navigate to creation page
        self._navigate_to_create()
        return True

    def _navigate_to_create(self):
        """Go to the content creation page (video or image)."""
        try:
            url = CONFIG["create_video_url"]
            if self.cfg["mode"] == "image":
                url = CONFIG["create_image_url"]
            self.page.goto(url, wait_until="load", timeout=30000)
            time.sleep(2)
        except Exception as e:
            log.warning("  Could not navigate to creation page: %s", e)

    # ── Main generation loop ───────────────────────────────────────────

    def run(self):
        """Orchestrate the full multi-account generation workflow."""
        from playwright.sync_api import sync_playwright

        mode = self.cfg["mode"]
        loops_needed = self.cfg["loops"]
        duration = self.cfg["duration_s"]

        help_note = (
            "\n  [!] When prompted, paste or type your video/image prompt in the console.\n"
            "  The browser is open so you can SEE the Kling interface.\n"
            "  Some sites require manual interaction (CAPTCHA, 2FA) - handle those in the browser.\n"
        )

        # ── Boot ───────────────────────────────────────────────────────
        self._start_browser()

        if self._skip_login:
            log.info("--skip-login: opening creation page. Log in manually in the browser window.")
            self._navigate_to_create()
            print("\n  [!] Log in to Kling AI in the browser window.")
            print("     The script will wait up to 3 minutes for you to log in ...")
            # Poll for credit display to appear (definitive logged-in indicator)
            deadline = time.time() + 180
            logged_in = False
            while time.time() < deadline:
                try:
                    text = self.page.evaluate("""
                        () => document.querySelector('.point-box .value')?.textContent?.trim() || ''
                    """)
                    if text and parse_credits(text) > 0:
                        logged_in = True
                        break
                except Exception:
                    pass
                time.sleep(2)
            if not logged_in:
                log.error("Timed out waiting for manual login. Exiting.")
                self._close_browser()
                sys.exit(1)
            log.info("Manual login detected — proceeding.")
        else:
            acct = self.accounts[self.account_idx]
            if not self.login(acct):
                log.error("Initial login failed. Check credentials or handle CAPTCHA in browser.")
                log.info("Retrying once after 10s ...")
                time.sleep(10)
                if not self.login(acct):
                    log.error("Second attempt failed. Exiting.")
                    self._close_browser()
                    sys.exit(1)
            self._navigate_to_create()

        print(help_note)

        # ── Job loop ───────────────────────────────────────────────────
        while self.loops_done < loops_needed:
            print(f"\n{'-' * 50}")
            print(f"  LOOP {self.loops_done + 1} of {loops_needed}  |  Account #{self.account_idx + 1}")
            print(f"{'-' * 50}")

            # Check credits before generating (if we can read them)
            credits = self.get_credits()
            required = self.cfg["total_credits"] // loops_needed
            if credits > 0:
                log.info("  Current credits: %d  |  Required for this run: ~%d", credits, required)
                if credits < required:
                    log.warning("  Credits low (%d) — rotating account ...", credits)
                    if not self.rotate_account():
                        log.error("Cannot continue — no more accounts.")
                        break
                    # Re-check credits after rotation
                    credits = self.get_credits()
            else:
                log.info("  Credit check unavailable — proceeding (manual login assumed)")

            # Prompt input
            if self._prompt_override:
                prompt = self._prompt_override
                self._prompt_override = None  # use once only
                print(f"\n  Using prompt: {prompt[:80]}...")
            else:
                print("\n  Enter your prompt (or type 'q' to quit):")
                prompt = input("  > ").strip()
                if prompt.lower() in ("q", "quit", "exit"):
                    log.info("Quit requested by user.")
                    break

            # ── Set up generation ──────────────────────────────────────
            if mode == "video":
                self.set_aspect_ratio()
                if duration:
                    self.set_duration(duration)
            # Image mode just uses the image URL navigated to in _navigate_to_create

            self.enter_prompt(prompt)
            time.sleep(0.5)
            self.click_generate()

            # ── Wait + download ────────────────────────────────────────
            completed = self.wait_for_completion(mode)
            if completed:
                self.download_from_page()
                self.loops_done += 1
                log.info("  ✅ Loop %d/%d complete!", self.loops_done, loops_needed)
            else:
                log.warning("  Generation may have failed. Retrying on next loop.")
                # Check credits — may need rotation
                post_credits = self.get_credits()
                if post_credits < 5:
                    if not self.rotate_account():
                        break
                else:
                    # Stay on same page, try again
                    pass

        # ── Wrap up ────────────────────────────────────────────────────
        print(f"\n{'=' * 50}")
        print(f"  ALL DONE!  Media downloaded: {self.media_count} file(s)")
        print(f"  Download folder: {self.download_dir}")
        print(f"{'=' * 50}")

        self._close_browser()


# ══════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════


def main():
    parser = argparse.ArgumentParser(description="Kling AI Account Rotator")
    parser.add_argument("--mode", "-m", choices=["1", "2", "3", "4"],
                        help="Skip menu: 1=YouTube Short, 2=Instagram Reel, 3=TikTok, 4=Image")
    parser.add_argument("--prompt", "-p", help="Prompt text (skips input prompt)")
    parser.add_argument("--skip-login", action="store_true",
                        help="Skip automated login; you log in manually in the browser")
    args = parser.parse_args()

    print("\n" + "#" * 60)
    print("  KLING ACCOUNT ROTATOR ENGINE")
    print("  Multi-account video/image generator with credit monitoring")
    print("#" * 60)

    mode_cfg = show_menu(choice=args.mode)
    log.info("Selected mode: %s (%d loops, ~%d credits)",
             mode_cfg["mode"], mode_cfg["loops"], mode_cfg["total_credits"])

    if not args.mode:
        print("\n  [!] The Playwright browser will open shortly.")
        print("     If Kling AI shows a CAPTCHA or 2FA, complete it manually.\n")
        input("  Press Enter to start ...")

    rotator = KlingRotator(mode_cfg, prompt_override=args.prompt, skip_login=args.skip_login)
    try:
        rotator.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Cleaning up ...")
        rotator._close_browser()
        sys.exit(0)
    except Exception as e:
        log.exception("Fatal error: %s", e)
        try:
            rotator._close_browser()
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
