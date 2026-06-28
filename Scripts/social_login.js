// Use playwright bundled with @playwright/mcp
const { chromium } = require('C:\\Users\\tnduk\\AppData\\Roaming\\npm\\node_modules\\@playwright\\mcp\\node_modules\\playwright');
const fs = require('fs');
const path = require('path');

// Load credentials from .env
function loadEnv() {
  const envPath = path.resolve(__dirname, '..', '.env');
  const content = fs.readFileSync(envPath, 'utf-8');
  const env = {};
  for (const line of content.split('\n')) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eq = trimmed.indexOf('=');
    if (eq === -1) continue;
    env[trimmed.slice(0, eq).trim()] = trimmed.slice(eq + 1).trim().replace(/^["']|["']$/g, '');
  }
  return env;
}

async function sleep(ms) {
  return new Promise(r => setTimeout(r, ms));
}

async function main() {
  console.log('Connecting to permanent Chrome on port 9222...');
  const browser = await chromium.connectOverCDP('http://localhost:9222');
  const context = browser.contexts()[0];
  const env = loadEnv();

  console.log('Connected. Logging in...\n');

  // ===================================================================
  // 1. REDDIT — uses Shadow DOM web components, use old.reddit.com or evaluate
  // ===================================================================
  try {
    console.log('--- Reddit ---');
    let page = context.pages().find(p => p.url().includes('reddit.com'));
    if (!page) page = await context.newPage();

    const redditUsername = env.REDDIT_USERNAME || 'blueprintcalmmind';
    const redditPassword = env.REDDIT_PASSWORD;

    // Try old.reddit.com first (no shadow DOM, works with regular Playwright)
    await page.goto('https://old.reddit.com/login', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await sleep(3000);

    const usernameInput = await page.$('input[name="user"], input#user_login, input[name="username"]');
    if (usernameInput) {
      await usernameInput.fill(redditUsername);
      console.log('  Filled username');
    } else {
      console.log('  Trying shadow DOM approach on new Reddit...');
      // Fallback: use evaluate to traverse shadow DOM on the new Reddit
      await page.goto('https://www.reddit.com/login/', { waitUntil: 'domcontentloaded', timeout: 30000 });
      await sleep(3000);

      const shadowFilled = await page.evaluate(({ uname, pwd }) => {
        // Walk the entire DOM tree looking into shadow roots
        function findAndFillInputs(root, usernameVal, passwordVal) {
          // Try to find username input
          function traverse(node, depth = 0) {
            if (depth > 30) return false;
            let found = false;

            // Check shadow root
            if (node.shadowRoot) {
              const sr = node.shadowRoot;
              const inputs = sr.querySelectorAll('input');
              let uFound = false, pFound = false;
              for (const inp of inputs) {
                const autocomplete = inp.getAttribute('autocomplete') || '';
                const name = inp.getAttribute('name') || '';
                const type = inp.getAttribute('type') || '';
                const placeholder = (inp.getAttribute('placeholder') || '').toLowerCase();

                if (!uFound && (autocomplete === 'username' || name.includes('username') || placeholder.includes('username'))) {
                  const nativeInput = inp.querySelector('input') || inp;
                  const nativeSetter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
                  if (nativeSetter && nativeSetter.set) {
                    nativeSetter.set.call(inp, usernameVal);
                    inp.dispatchEvent(new Event('input', { bubbles: true }));
                    inp.dispatchEvent(new Event('change', { bubbles: true }));
                  } else {
                    inp.value = usernameVal;
                  }
                  uFound = true; found = true;
                }
                if (!pFound && (autocomplete === 'current-password' || name.includes('password') || placeholder.includes('password') || type === 'password')) {
                  const nativeSetter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
                  if (nativeSetter && nativeSetter.set) {
                    nativeSetter.set.call(inp, passwordVal);
                    inp.dispatchEvent(new Event('input', { bubbles: true }));
                    inp.dispatchEvent(new Event('change', { bubbles: true }));
                  } else {
                    inp.value = passwordVal;
                  }
                  pFound = true; found = true;
                }
              }
              // Continue traversing children of shadow root
              for (const child of sr.querySelectorAll('*')) {
                if (traverse(child, depth + 1)) found = true;
              }
            }
            // Continue traversing light DOM children
            if (node.children) {
              for (const child of node.children) {
                if (traverse(child, depth + 1)) found = true;
              }
            }
            return found;
          }
          return traverse(root);
        }
        return findAndFillInputs(document.body, uname, pwd);
      }, { uname: redditUsername, pwd: redditPassword });

      if (shadowFilled) {
        console.log('  Filled credentials via shadow DOM');
        // Try clicking the login button
        const loginBtn = await page.$('button:has-text("Log In"), button[type="submit"]');
        if (loginBtn) {
          await loginBtn.click();
          console.log('  Clicked Log In button');
        }
      } else {
        console.log('  Could not find login fields via shadow DOM');
      }
    }

    if (usernameInput) {
      const passwordInput = await page.$('input[name="passwd"], input#passwd_login, input[type="password"]');
      if (passwordInput) {
        await passwordInput.fill(redditPassword);
        console.log('  Filled password');
      }
      const loginBtn = await page.$('button[type="submit"], input[type="submit"]');
      if (loginBtn) {
        await loginBtn.click();
        console.log('  Clicked login button');
        await sleep(3000);
      }
    }

    console.log('  Done (may need CAPTCHA resolution)\n');
  } catch (e) {
    console.log(`  Reddit Error: ${e.message}\n`);
  }

  // ===================================================================
  // 2. BLUESKY — use main page, then click "Sign in"
  // ===================================================================
  try {
    console.log('--- Bluesky ---');
    let page = context.pages().find(p => p.url().includes('bsky.app'));
    if (!page) page = await context.newPage();

    const blueskyHandle = env.BLUESKY_HANDLE || 'calmmindz.bsky.social';
    const blueskyPassword = env.BLUESKY_PASSWORD;

    await page.goto('https://bsky.app/', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await sleep(5000);

    // Look for and click "Sign in" button
    const signInBtn = await page.$('a[href="/login"], button:has-text("Sign in"), div[role="button"]:has-text("Sign in")');
    if (signInBtn) {
      await signInBtn.click();
      console.log('  Clicked Sign in');
      await sleep(4000);
    } else {
      // Try finding by text content
      const found = await page.evaluate(() => {
        const all = document.querySelectorAll('a, button, div[role="button"]');
        for (const el of all) {
          if (el.textContent?.trim() === 'Sign in') {
            el.click();
            return true;
          }
        }
        return false;
      });
      if (found) console.log('  Clicked Sign in (via text search)');
      else console.log('  Could not find Sign in button');
      await sleep(4000);
    }

    const handleInput = await page.$('input[name="identifier"], input[autocomplete="username"]');
    if (handleInput) {
      await handleInput.fill(blueskyHandle);
      console.log('  Filled handle');
    }

    const pwdInput = await page.$('input[autocomplete="current-password"], input[type="password"], input[name="password"]');
    if (pwdInput) {
      await pwdInput.fill(blueskyPassword);
      console.log('  Filled password');
    }

    const submitBtn = await page.$('button[type="submit"]');
    if (submitBtn) {
      await submitBtn.click();
      console.log('  Clicked sign in');
      await sleep(3000);
    }

    console.log('  Done\n');
  } catch (e) {
    console.log(`  Bluesky Error: ${e.message}\n`);
  }

  // ===================================================================
  // 3. QUORA
  // ===================================================================
  try {
    console.log('--- Quora ---');
    let page = context.pages().find(p => p.url().includes('quora.com'));
    if (!page) page = await context.newPage();
    await page.goto('https://www.quora.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await sleep(4000);

    const quoraEmail = env.QUORA_EMAIL || 'calmmind540@gmail.com';
    const quoraPassword = env.QUORA_PASSWORD;

    const emailInput = await page.$('input[name="email"], input[type="email"], input[autocomplete="email"]');
    if (emailInput) {
      await emailInput.fill(quoraEmail);
      console.log('  Filled email');
    } else {
      console.log('  Could not find email input');
    }

    const passInput = await page.$('input[name="password"], input[type="password"]');
    if (passInput) {
      await passInput.fill(quoraPassword);
      console.log('  Filled password');
    }

    const qBtn = await page.$('button[type="submit"], input[type="submit"], button:has-text("Log"), button:has-text("Sign"), button:has-text("Continue")');
    if (qBtn) {
      await qBtn.click();
      console.log('  Clicked login');
      await sleep(3000);
    }

    // Check if we got redirected (success) or stayed (need CAPTCHA)
    await sleep(2000);
    const currentUrl = page.url();
    if (currentUrl.includes('quora.com') && !currentUrl.includes('login')) {
      console.log('  Login appears successful - redirected to feed');
    } else {
      console.log('  May need CAPTCHA resolution');
    }

    console.log('  Done\n');
  } catch (e) {
    console.log(`  Quora Error: ${e.message}\n`);
  }

  // ===================================================================
  // 4. MEDIUM
  // ===================================================================
  try {
    console.log('--- Medium ---');
    let page = context.pages().find(p => p.url().includes('medium.com'));
    if (!page) page = await context.newPage();

    const mediumEmail = env.MEDIUM_EMAIL || 'calmmind540@gmail.com';
    const mediumPassword = env.MEDIUM_PASSWORD;

    if (!mediumPassword) {
      console.log('  SKIPPED: MEDIUM_PASSWORD is empty. Need password from user.\n');
    } else {
      await page.goto('https://medium.com/m/signin', { waitUntil: 'domcontentloaded', timeout: 30000 });
      await sleep(3000);

      // Try clicking email sign-in option
      const emailOption = await page.$('button:has-text("Email"), a:has-text("Email"), div:has-text("email")');
      if (emailOption) {
        await emailOption.click();
        console.log('  Clicked email option');
        await sleep(2000);
      }

      const emailInput = await page.$('input[type="email"], input[name="email"]');
      if (emailInput) {
        await emailInput.fill(mediumEmail);
        console.log('  Filled email');
      }

      const passInput = await page.$('input[type="password"], input[name="password"]');
      if (passInput) {
        await passInput.fill(mediumPassword);
        console.log('  Filled password');
      }

      const mBtn = await page.$('button[type="submit"], button:has-text("Sign"), button:has-text("Continue")');
      if (mBtn) {
        await mBtn.click();
        console.log('  Clicked sign in');
        await sleep(3000);
      }

      console.log('  Done\n');
    }
  } catch (e) {
    console.log(`  Medium Error: ${e.message}\n`);
  }

  console.log('=== Login attempts complete ===');

  // Print current URLs of relevant tabs
  console.log('\nCurrent relevant tab URLs:');
  for (const p of context.pages()) {
    const url = p.url();
    if (url.includes('reddit') || url.includes('bsky') || url.includes('quora') || url.includes('medium')) {
      console.log(`  ${url.substring(0, 120)}`);
    }
  }

  // Don't close the browser - it's permanent!
  // browser.close();
}

main().catch(console.error);
