const { chromium } = require('C:\\Users\\tnduk\\AppData\\Roaming\\npm\\node_modules\\@playwright\\mcp\\node_modules\\playwright');

(async () => {
  const browser = await chromium.connectOverCDP('http://localhost:9222');
  const ctx = browser.contexts()[0];

  for (const page of ctx.pages()) {
    const url = page.url();

    // Reddit inspection
    if (url.includes('reddit.com/login')) {
      await page.bringToFront();
      const info = await page.evaluate(() => {
        const inputs = document.querySelectorAll('input, [role="textbox"], [contenteditable="true"]');
        return {
          url: location.href,
          inputs: Array.from(inputs).map(el => ({
            tag: el.tagName,
            type: el.getAttribute('type'),
            name: el.getAttribute('name'),
            id: el.id,
            placeholder: el.getAttribute('placeholder'),
            autocomplete: el.getAttribute('autocomplete'),
            className: el.className?.substring(0, 60),
            rect: `${el.getBoundingClientRect().width}x${el.getBoundingClientRect().height}`,
            visible: el.offsetParent !== null
          })),
          buttons: Array.from(document.querySelectorAll('button')).slice(0, 8).map(b => ({
            text: b.textContent?.replace(/\s+/g, ' ').trim().substring(0, 40),
            type: b.getAttribute('type'),
            className: b.className?.substring(0, 60)
          })),
          htmlSnippet: document.body.innerHTML.substring(0, 3000)
        };
      });
      console.log('=== REDDIT ===');
      console.log(JSON.stringify(info, null, 2));
    }

    // Bluesky inspection
    if (url.includes('bsky.app')) {
      await page.bringToFront();
      const info = await page.evaluate(() => ({
        url: location.href,
        buttons: Array.from(document.querySelectorAll('button')).slice(0, 10).map(b => ({
          text: b.textContent?.replace(/\s+/g, ' ').trim().substring(0, 50),
          className: b.className?.substring(0, 60),
          onclick: b.getAttribute('onclick')?.substring(0, 60)
        })),
        inputs: Array.from(document.querySelectorAll('input')).slice(0, 10).map(i => ({
          name: i.name,
          type: i.type,
          placeholder: i.placeholder,
          id: i.id,
          className: i.className?.substring(0, 60)
        })),
        hasForm: !!document.querySelector('form'),
        formHTML: document.querySelector('form')?.innerHTML?.substring(0, 1500)
      }));
      console.log('=== BLUESKY ===');
      console.log(JSON.stringify(info, null, 2));
    }

    // Quora - check if logged in
    if (url.includes('quora.com') && !url.includes('quora.com/')) {
      await page.bringToFront();
      const info = await page.evaluate(() => ({
        url: location.href,
        title: document.title,
        hasLoginForm: !!document.querySelector('input[type="email"]'),
        bodyText: document.body.innerText?.substring(0, 500)
      }));
      console.log('=== QUORA ===');
      console.log(JSON.stringify(info, null, 2));
    }
  }

  await new Promise(r => setTimeout(r, 1000));
  console.log('\n=== Done inspecting ===');
})();
