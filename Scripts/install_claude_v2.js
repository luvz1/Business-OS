// Install Claude extension via Chrome DevTools Protocol
// Uses Node.js built-in WebSocket

const http = require('http');

function getJSON(url) {
  return new Promise((resolve, reject) => {
    http.get(url, res => {
      let d = '';
      res.on('data', c => d += c);
      res.on('end', () => resolve(JSON.parse(d)));
    }).on('error', reject);
  });
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

async function connectWS(wsUrl) {
  const ws = new WebSocket(wsUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
  });
  const pending = new Map();
  let msgId = 0;

  ws.onmessage = msg => {
    const data = JSON.parse(msg.data);
    if (data.id && pending.has(data.id)) {
      pending.get(data.id)(data);
      pending.delete(data.id);
    }
  };

  return {
    send(method, params = {}) {
      msgId++;
      const id = msgId;
      return new Promise(resolve => {
        pending.set(id, resolve);
        ws.send(JSON.stringify({ id, method, params }));
      });
    },
    close() { ws.close(); }
  };
}

async function main() {
  console.log('=== Claude Extension Installer ===\n');

  // First, create a new tab and navigate to the extension page
  const newTab = await getJSON('http://localhost:9222/json/new');
  console.log('New tab created:', newTab.id);
  await sleep(500);

  const cdp = await connectWS(newTab.webSocketDebuggerUrl);
  console.log('Connected to CDP\n');

  // Enable Page domain
  await cdp.send('Page.enable');
  console.log('Page domain enabled');

  // Navigate to Claude extension page
  console.log('\nNavigating to Claude extension page...');
  const navResult = await cdp.send('Page.navigate', {
    url: 'https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn'
  });
  console.log('Navigation:', navResult);

  // Wait for page to load
  await sleep(5000);

  // Enable Runtime and DOM
  await cdp.send('Runtime.enable');

  // Check page state
  let pageCheck = await cdp.send('Runtime.evaluate', {
    expression: `JSON.stringify({
      url: location.href.substring(0, 120),
      title: document.title,
      readyState: document.readyState
    })`,
    returnByValue: true
  });
  console.log('\nPage state:', pageCheck.result?.value);

  // Find "Add to Chrome" button
  let findBtn = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const allButtons = Array.from(document.querySelectorAll('button'));
      const info = allButtons.map(b => ({
        text: b.textContent.trim().substring(0, 80),
        visible: b.offsetParent !== null,
        classes: b.className.substring(0, 40)
      }));

      // Look for Add to Chrome
      const addBtn = allButtons.find(b =>
        /add/i.test(b.textContent) && /chrome/i.test(b.textContent)
      );

      return JSON.stringify({
        buttonCount: allButtons.length,
        buttons: info.filter(b => b.text),
        foundAddToChrome: addBtn ? addBtn.textContent.trim().substring(0, 60) : null
      });
    })()`,
    returnByValue: true
  });

  const btnInfo = JSON.parse(findBtn.result?.value || '{}');
  console.log('\nButtons found:', btnInfo.buttonCount);
  btnInfo.buttons?.forEach(b => console.log(`  "${b.text}"`));

  if (btnInfo.foundAddToChrome) {
    console.log(`\n✅ Found: "${btnInfo.foundAddToChrome}"`);
    console.log('Clicking...');

    await cdp.send('Runtime.evaluate', {
      expression: `(() => {
        const btn = Array.from(document.querySelectorAll('button'))
          .find(b => /add/i.test(b.textContent) && /chrome/i.test(b.textContent));
        if (btn) { btn.click(); return 'clicked'; }
        return 'not found';
      })()`,
      returnByValue: true
    });

    await sleep(3000);

    // Check for extension dialog
    let dialogCheck = await cdp.send('Runtime.evaluate', {
      expression: `JSON.stringify({
        hasDialog: !!document.querySelector('[role="dialog"], dialog'),
        buttons: Array.from(document.querySelectorAll('button')).slice(0,10)
          .filter(b => b.textContent.trim())
          .map(b => b.textContent.trim().substring(0, 60)),
        htmlSnippet: document.body.innerHTML.substring(0, 400)
      })`,
      returnByValue: true
    });

    const di = JSON.parse(dialogCheck.result?.value || '{}');
    console.log('\nDialog state - has dialog:', di.hasDialog);
    console.log('All buttons:', di.buttons);

    const addExt = di.buttons?.find(b => /add extension/i.test(b));
    if (addExt) {
      console.log(`\n✅ Found: "${addExt}"`);
      await cdp.send('Runtime.evaluate', {
        expression: `(() => {
          const btn = Array.from(document.querySelectorAll('button'))
            .find(b => /add extension/i.test(b.textContent));
          if (btn) { btn.click(); return 'clicked'; }
          return 'not found';
        })()`,
        returnByValue: true
      });
      await sleep(2000);
      console.log('\n🎉 Claude extension installed successfully!');
    } else {
      const removeBtn = di.buttons?.find(b => /remove/i.test(b));
      if (removeBtn) {
        console.log('\n✅ Claude extension is already installed! (Remove button present)');
      } else {
        console.log('\nNo "Add extension" dialog found. Check the browser window.');
        console.log('HTML:', di.htmlSnippet?.substring(0, 200));
      }
    }
  } else {
    // Check if it says "Remove" (already installed) or "Installed"
    const removeText = btnInfo.buttons?.find(b => /remove/i.test(b) || /installed/i.test(b));
    if (removeText) {
      console.log('\n✅ Claude extension is ALREADY installed!');
    } else {
      console.log('\n❌ Could not find Add to Chrome button');
    }
  }

  cdp.close();
  console.log('\nDone.');
}

main().catch(e => console.error('Error:', e.message));
