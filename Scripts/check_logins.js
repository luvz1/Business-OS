const { chromium } = require('C:\\Users\\tnduk\\AppData\\Roaming\\npm\\node_modules\\@playwright\\mcp\\node_modules\\playwright');

(async () => {
  const browser = await chromium.connectOverCDP('http://localhost:9222');
  const ctx = browser.contexts()[0];

  for (const page of ctx.pages()) {
    const url = page.url();
    if (url.includes('reddit.com') || url.includes('bsky.app') || url.includes('quora.com') || url.includes('medium.com')) {
      await page.bringToFront();
      const info = await page.evaluate(() => {
        return {
          title: document.title?.substring(0, 100),
          text: document.body.innerText?.substring(0, 300),
          hasLoginForm: !!document.querySelector('input[type="password"], input[name="password"]'),
          hasUserMenu: !!document.querySelector('[aria-label*="account" i], [aria-label*="profile" i], [data-testid*="user" i], [data-testid*="profile" i]')
        };
      });
      console.log(`=== ${url.substring(0, 80)} ===`);
      console.log(`  Title: ${info.title}`);
      console.log(`  Login form: ${info.hasLoginForm ? 'YES (not logged in)' : 'No (probably logged in)'}`);
      console.log(`  User menu: ${info.hasUserMenu ? 'YES (logged in)' : 'Not found'}`);
      console.log(`  Text preview: ${info.text.replace(/\n/g, ' ').substring(0, 200)}`);
      console.log('');
    }
  }
})();
