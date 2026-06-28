const { chromium } = require('C:\\Users\\tnduk\\AppData\\Roaming\\npm\\node_modules\\@playwright\\mcp\\node_modules\\playwright');

async function sleep(ms) {
  return new Promise(r => setTimeout(r, ms));
}

async function main() {
  const browser = await chromium.connectOverCDP('http://localhost:9222');
  const context = browser.contexts()[0];

  // Find the Claude extension page
  let page = context.pages().find(p => p.url().includes('chromewebstore.google.com/detail/claude'));
  if (!page) {
    console.log('Claude page not found, creating new tab...');
    page = await context.newPage();
    await page.goto('https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn', { waitUntil: 'domcontentloaded', timeout: 30000 });
  }

  await page.bringToFront();
  await sleep(3000);

  // Take a screenshot to see what's visible
  await page.screenshot({ path: 'C:\\Users\\tnduk\\Business-OS\\Logs\\claude-extension.png' });
  console.log('Screenshot saved to Logs/claude-extension.png');

  // Try to find and click "Add to Chrome" button
  const addBtn = await page.$('button:has-text("Add to Chrome"), div[role="button"]:has-text("Add to Chrome"), button:has-text("Add"), .webstore-button--add-to-chrome');
  if (addBtn) {
    console.log('Found "Add to Chrome" button, clicking...');
    await addBtn.click();
    await sleep(3000);

    // Handle the extension permissions dialog
    const addExtBtn = await page.$('button:has-text("Add extension"), button:has-text("Add"), cros-dialog button[primary]');
    if (addExtBtn) {
      await addExtBtn.click();
      console.log('Clicked "Add extension" in dialog');
      await sleep(2000);
    }

    console.log('Claude extension installation initiated!');
  } else {
    // Check if already installed
    const removeBtn = await page.$('button:has-text("Remove from Chrome"), button:has-text("Remove")');
    if (removeBtn) {
      console.log('Claude extension is ALREADY installed!');
    } else {
      console.log('Could not find "Add to Chrome" button. The page may have a different layout.');

      // Get page content to diagnose
      const buttons = await page.evaluate(() => {
        return Array.from(document.querySelectorAll('button, div[role="button"], a')).slice(0, 20).map(el => ({
          tag: el.tagName,
          text: el.textContent?.trim().substring(0, 50),
          class: el.className?.substring(0, 60)
        }));
      });
      console.log('Page buttons:', JSON.stringify(buttons, null, 2));
    }
  }

  await sleep(2000);
  console.log('Done.');
}

main().catch(console.error);
