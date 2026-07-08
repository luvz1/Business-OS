/**
 * track-event.js — Open/Click/Unsubscribe Tracking (Phase 7)
 *
 * Handles:
 *   OPEN TRACKING:    GET ?email=X&event=opened  → 1×1 transparent GIF + log
 *   CLICK TRACKING:   GET ?email=X&event=clicked&url=Y → redirect + log
 *   UNSUBSCRIBE:      GET ?email=X&event=unsubscribe → show confirmation + log
 *
 * All events are logged to Netlify Blob (store: 'events').
 * The Python worker syncs these events into local JSONL on its 15-min cycle.
 *
 * Endpoints:
 *   GET /.netlify/functions/track-event?email=user@example.com&event=opened
 *   GET /.netlify/functions/track-event?email=user@example.com&event=clicked&url=https://...
 *   GET /.netlify/functions/track-event?email=user@example.com&event=unsubscribe
 */

// ─────────────────────────────────────────
// CONFIG
// ─────────────────────────────────────────
const SITE_URL = process.env.SITE_URL || 'https://blueprintstudios.site';

// ─────────────────────────────────────────
// 1x1 TRANSPARENT GIF (base64)
// ─────────────────────────────────────────
const PIXEL_GIF_BASE64 = 'R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';
const PIXEL_GIF = Buffer.from(PIXEL_GIF_BASE64, 'base64');

// ─────────────────────────────────────────
// HELPERS
// ─────────────────────────────────────────

function respond(statusCode, headers, body) {
  return { statusCode, headers, body };
}

function htmlResponse(statusCode, html) {
  return {
    statusCode,
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Access-Control-Allow-Origin': '*',
    },
    body: html,
  };
}

function pixelResponse() {
  return {
    statusCode: 200,
    headers: {
      'Content-Type': 'image/gif',
      'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0',
      'Access-Control-Allow-Origin': '*',
    },
    body: PIXEL_GIF.toString('base64'),
    isBase64Encoded: true,
  };
}

function redirectResponse(url) {
  return {
    statusCode: 302,
    headers: {
      Location: url,
      'Access-Control-Allow-Origin': '*',
    },
  };
}

// ─────────────────────────────────────────
// STORE EVENT TO BLOB
// ─────────────────────────────────────────

async function storeEvent(eventData) {
  try {
    const { getStore } = require('@netlify/blobs');
    const store = getStore('events');
    const key = `${eventData.email}_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
    await store.setJSON(key, eventData);
    return true;
  } catch (err) {
    console.error('[EVENT BLOB] Write error:', err.message);
    return false;
  }
}

// ─────────────────────────────────────────
// UNSUBSCRIBE HANDLER
// ─────────────────────────────────────────

async function handleUnsubscribe(email) {
  const eventData = {
    email,
    event: 'unsubscribed',
    reason: 'manual',
    timestamp: new Date().toISOString(),
  };
  await storeEvent(eventData);

  // Also write to the subscribers store to mark as unsubscribed
  try {
    const { getStore } = require('@netlify/blobs');
    const store = getStore('leads');
    const existing = await store.get(email, { type: 'json' });
    if (existing) {
      existing.status = 'unsubscribed';
      await store.setJSON(email, existing);
    }
  } catch (err) {
    console.error('[UNSUB BLOB] Update error:', err.message);
  }

  console.log(`[UNSUBSCRIBE] ${email}`);

  const gumroadUrl = 'https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint';

  return htmlResponse(200, `<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unsubscribed — Calm Mind Blueprint</title>
<style>
  body { font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:#F7F5F0; display:flex; align-items:center; justify-content:center; min-height:100vh; margin:0; }
  .card { background:#fff; border-radius:12px; padding:40px; max-width:480px; text-align:center; box-shadow:0 2px 12px rgba(45,42,38,.08); }
  h1 { font-size:22px; color:#2D2A26; margin:0 0 8px; }
  p { font-size:15px; color:#4a4a4a; line-height:1.6; margin:8px 0; }
  .logo { margin-bottom:16px; }
  .logo-symbol { width:48px; height:48px; }
</style></head><body>
<div class="card">
  <h1>✅ You've been unsubscribed</h1>
  <p>You won't receive any more emails from Calm Mind Blueprint.</p>
  <p>If you changed your mind, you can always <a href="${gumroadUrl}" style="color:#4A9E8E;font-weight:600;">check out the full program</a>.</p>
</div>
</body></html>`);
}

// ─────────────────────────────────────────
// MAIN HANDLER
// ─────────────────────────────────────────

exports.handler = async function (event, context) {
  const params = event.queryStringParameters || {};
  const email = (params.email || '').trim().toLowerCase();
  const eventType = (params.event || '').trim().toLowerCase();
  const url = params.url || '';

  // Validate email
  if (!email) {
    return htmlResponse(400, '<h1>400 — Missing email parameter</h1>');
  }

  // Log to console for Netlify logs
  console.log(`[TRACK] event=${eventType} email=${email} url=${url ? url.slice(0, 100) : 'none'}`);

  // Store event to blob (async, non-blocking)
  const eventData = {
    email,
    event: eventType,
    url: url || undefined,
    ip: event.headers?.['x-forwarded-for'] || event.headers?.['client-ip'] || undefined,
    userAgent: event.headers?.['user-agent'] || undefined,
    referer: event.headers?.['referer'] || undefined,
    timestamp: new Date().toISOString(),
  };

  // Fire store but don't await it for pixel/redirect (fire-and-forget is fine for tracking)
  if (eventType !== 'unsubscribe') {
    storeEvent(eventData).catch(err => console.error('[EVENT] store error:', err.message));
  }

  // Route by event type
  switch (eventType) {
    case 'opened':
      // Return 1×1 transparent pixel
      return pixelResponse();

    case 'clicked':
      // Redirect to target URL (or Gumroad if none)
      return redirectResponse(url || 'https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint');

    case 'unsubscribe':
      // Show confirmation page (await the store)
      await storeEvent(eventData);
      return await handleUnsubscribe(email);

    default:
      return htmlResponse(400, `<h1>400 — Unknown event type: ${eventType}</h1>
<p>Valid events: opened, clicked, unsubscribe</p>`);
  }
};
