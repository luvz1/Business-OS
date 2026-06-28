/**
 * capture-email.js — Lead Capture Function (Phase 7 — Decoupled Architecture)
 *
 * CAPTURE ONLY. No inline email sending.
 * Writes subscriber to Netlify Blob storage and returns immediately.
 * Email sending is handled offline by email_queue_worker.py
 * running every 15 minutes via Windows Task Scheduler.
 *
 * Endpoint: POST /.netlify/functions/capture-email
 * Body:     { email, firstName?, source? }
 * Returns:  { success, downloadUrl, gumroadUrl, message }
 *
 * ⚠ RESEND LIMITATION: All bulk email sending goes through the Python
 *   email_queue_worker.py local worker. This function does NOT send
 *   emails — it only stores the captured lead.
 *   See Scripts/email_queue_worker.py and Scripts/email_lib.py
 */

// ─────────────────────────────────────────
// CONFIG
// ─────────────────────────────────────────
const SITE_URL = process.env.SITE_URL || 'https://blueprintstudios.site';
const GUMROAD_URL = process.env.GUMROAD_URL || 'https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint';
const PDF_URL = `${SITE_URL}/7-day-anxiety-relief-quick-start-guide.pdf`;
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// ─────────────────────────────────────────
// HELPER: JSON Response
// ─────────────────────────────────────────

function respond(statusCode, body) {
  return {
    statusCode,
    headers: {
      'Content-Type': 'application/json',
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Headers': 'Content-Type',
    },
    body: JSON.stringify(body),
  };
}

// ─────────────────────────────────────────
// HELPER: Store to Netlify Blob
// ─────────────────────────────────────────

async function storeToBlob(email, data) {
  try {
    const { getStore } = require('@netlify/blobs');
    const store = getStore('leads');
    await store.setJSON(email, data);
    return true;
  } catch (err) {
    console.error('[BLOB] Write error:', err.message);
    return false;
  }
}

// ─────────────────────────────────────────
// MAIN HANDLER
// ─────────────────────────────────────────

exports.handler = async function (event, context) {
  // CORS preflight
  if (event.httpMethod === 'OPTIONS') {
    return respond(200, { ok: true });
  }

  if (event.httpMethod !== 'POST') {
    return respond(405, { error: 'Method not allowed. Use POST.' });
  }

  // Parse body
  let body;
  try {
    body = JSON.parse(event.body);
  } catch {
    return respond(400, { error: 'Invalid JSON body.' });
  }

  const email = (body.email || '').trim().toLowerCase();
  const firstName = (body.firstName || '').trim() || email.split('@')[0];
  const source = (body.source || 'landing-page').trim();

  // Validate
  if (!email) {
    return respond(400, { error: 'Email is required.' });
  }
  if (!EMAIL_REGEX.test(email)) {
    return respond(400, { error: 'Invalid email format.' });
  }

  // ─── CAPTURE ───
  const now = new Date().toISOString();
  const subscriber = {
    email,
    firstName,
    source,
    capturedAt: now,
    status: 'active',
    sequenceStarted: false,
  };

  // Store to Netlify Blob (non-blocking on failure — capture still succeeds)
  const blobOk = await storeToBlob(email, subscriber);
  console.log(`[CAPTURE] ${firstName} <${email}> from ${source} | blob=${blobOk}`);

  // ─── RETURN IMMEDIATELY ───
  // Everything after this is handled by the Python email queue worker.
  return respond(200, {
    success: true,
    message: 'Welcome! Your download link is below.',
    downloadUrl: PDF_URL,
    gumroadUrl: GUMROAD_URL,
  });
};
