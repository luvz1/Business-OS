// Install Claude extension via Chrome DevTools Protocol WebSocket
const http = require('http');

async function getTargets() {
  return new Promise((resolve, reject) => {
    http.get('http://localhost:9222/json', res => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(JSON.parse(data)));
    }).on('error', reject);
  });
}

async function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

async function connectCDP(wsUrl) {
  const ws = new WebSocket(wsUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
    ws.onmessage = null; // we'll collect responses manually
  });
  return ws;
}

function sendCommand(ws, id, method, params = {}) {
  ws.send(JSON.stringify({ id, method, params }));
}

function waitResponse(ws, id) {
  return new Promise((resolve) => {
    const handler = (msg) => {
      const data = JSON.parse(msg.data);
      if (data.id === id) {
        ws.removeEventListener('message', handler);
        resolve(data);
      }
    };
    ws.addEventListener('message', handler);
  });
}

async function main() {
  console.log('Connecting to Chrome CDP...');
  const targets = await getTargets();

  // Find Claude tab
  let target = targets.find(t =>
    t.url && (t.url.includes('chromewebstore') && t.title === 'Claude - Chrome Web Store')
  );
  if (!target) target = targets.find(t => t.url && t.url.includes('fcoeoab'));
  if (!target) target = targets.find(t => t.title && t.title.includes('Claude'));

  if (!target) {
    console.log('Claude tab not found. Opening it...');
    // Open via HTTP endpoint
    http.get('http://localhost:9222/json/new?https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn', res => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        const t = JSON.parse(data);
        console.log('New tab opened:', t.title || t.url);
      });
    });
    await sleep(5000);
    const refreshed = await getTargets();
    target = refreshed.find(t => t.url && t.url.includes('fcoeoab'));
    if (!target) target = refreshed.find(t => t.title && t.title.includes('Claude'));
  }

  if (!target) {
    console.log('Could not find Claude tab. Current tabs:');
    const tabs = await getTargets();
    tabs.forEach(t => console.log(`  [${t.id?.substring(0, 8)}] ${t.title || '(no title)'}`));
    return;
  }

  console.log(`Found tab: ${target.title}`);
  console.log(`WS: ${target.webSocketDebuggerUrl?.substring(0, 80)}...`);

  const ws = await connectCDP(target.webSocketDebuggerUrl);
  console.log('Connected to page CDP');

  // Enable necessary domains
  sendCommand(ws, 1, 'Page.enable');
  await waitResponse(ws, 1);
  sendCommand(ws, 2, 'Runtime.enable');
  await waitResponse(ws, 2);
  sendCommand(ws, 3, 'DOM.enable');
  await waitResponse(ws, 3);

  await sleep(1000);

  // Check what's on the page
  sendCommand(ws, 4, 'Runtime.evaluate', {
    expression: `JSON.stringify({
      buttons: Array.from(document.querySelectorAll('button')).slice(0,15).map(b => ({
        text: b.textContent.trim().substring(0, 60),
        visible: b.offsetParent !== null,
        rect: b.getBoundingClientRect().width + 'x' + b.getBoundingClientRect().height
      })),
      title: document.title,
      url: location.href.substring(0, 120)
    })`,
    returnByValue: true
  });
  const pageInfo = await waitResponse(ws, 4);
  try {
    const info = JSON.parse(pageInfo.result.value);
    console.log('\n=== Page Info ===');
    console.log('Title:', info.title);
    console.log('URL:', info.url);
    console.log('\nButtons found:');
    info.buttons.forEach((b, i) => {
      if (b.text) console.log(`  [${i}] "${b.text}" (visible: ${b.visible}, ${b.rect})`);
    });

    // Look for "Add to Chrome" button by various selectors
    const addBtnRegex = /add\s*(to\s*)?chrome/i;
    const addBtn = info.buttons.findIndex(b => addBtnRegex.test(b.text));

    if (addBtn >= 0) {
      console.log(`\nFound "Add to Chrome" button at index ${addBtn}`);

      // Click it via JavaScript
      sendCommand(ws, 5, 'Runtime.evaluate', {
        expression: `
          (() => {
            const buttons = document.querySelectorAll('button');
            for (const b of buttons) {
              if (/${addBtnRegex.source}/.test(b.textContent.trim())) {
                b.click();
                return 'Clicked: ' + b.textContent.trim();
              }
            }
            return 'Button not found for click';
          })()
        `,
        returnByValue: true
      });
      const clickResult = await waitResponse(ws, 5);
      console.log('Click result:', clickResult.result?.value);

      await sleep(3000);

      // Check for the extension permission dialog
      sendCommand(ws, 6, 'Runtime.evaluate', {
        expression: `JSON.stringify({
          buttons: Array.from(document.querySelectorAll('button')).slice(0,10).map(b => ({
            text: b.textContent.trim().substring(0, 60),
            visible: b.offsetParent !== null
          })),
          dialogs: document.querySelectorAll('[role="dialog"], dialog, cros-dialog').length,
          bodyHTML: document.body.innerHTML.substring(0, 500)
        })`,
        returnByValue: true
      });
      const dialogInfo = await waitResponse(ws, 6);
      try {
        const di = JSON.parse(dialogInfo.result.value);
        console.log('\n=== Dialog State ===');
        console.log('Dialogs found:', di.dialogs);
        console.log('Buttons:', di.buttons.map(b => b.text).filter(Boolean));

        // Try "Add extension" button
        const addExtRegex = /add\s*extension/i;
        const addExtBtn = di.buttons.findIndex(b => addExtRegex.test(b.text));
        if (addExtBtn >= 0) {
          sendCommand(ws, 7, 'Runtime.evaluate', {
            expression: `
              (() => {
                const buttons = document.querySelectorAll('button');
                for (const b of buttons) {
                  if (/${addExtRegex.source}/.test(b.textContent.trim())) {
                    b.click();
                    return 'Clicked: ' + b.textContent.trim();
                  }
                }
                return 'Button not found';
              })()
            `,
            returnByValue: true
          });
          const addResult = await waitResponse(ws, 7);
          console.log('Add extension result:', addResult.result?.value);
          console.log('\n✅ Claude extension should now be installed!');
        } else {
          console.log('\nNo "Add extension" dialog found.');
          console.log('The extension might already be installed, or the dialog hasn\'t appeared yet.');
          console.log('Dialog HTML:', di.bodyHTML.substring(0, 300));
        }
      } catch (e) {
        console.log('Dialog parse error:', e.message);
        console.log('Raw:', dialogInfo.result?.value?.substring(0, 200));
      }
    } else {
      // Check if it says "Remove" instead of "Add" (already installed)
      const removeBtn = info.buttons.find(b => /remove/i.test(b.text));
      if (removeBtn) {
        console.log('\n✅ Claude extension is ALREADY installed (Remove button found)!');
      } else {
        console.log('\nCould not find "Add to Chrome" button. Page buttons:');
        info.buttons.forEach(b => { if (b.text) console.log(`  "${b.text}"`); });
      }
    }
  } catch (e) {
    console.log('Parse error:', e.message);
    console.log('Raw result:', JSON.stringify(pageInfo).substring(0, 500));
  }

  ws.close();
  console.log('\nDone.');
}

main().catch(e => console.error('Error:', e.message));
