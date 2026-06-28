/**
 * Netlify Function: capture-email
 *
 * Full email automation pipeline:
 * 1. Capture email → validate
 * 2. Return download URL for instant access
 * 3. Send lead magnet via Resend
 * 4. Schedule welcome (24h), nurture (72h), sales (168h) sequence
 * 5. Notify owner of new subscriber
 */

const headers = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Content-Type': 'application/json',
};

const RESEND_API_KEY = process.env.RESEND_API_KEY || 're_CiLNADJu_4UJNS8UG2hBnLxJrWVFcLCxP';
const SENDER_FROM = 'Calm Mind Blueprint <hello@blueprintstudios.site>';
const OWNER_EMAIL = 'luvzb86@gmail.com';
const SITE_URL = process.env.URL || 'https://blueprintstudios.site';
const PDF_URL = `${SITE_URL}/7-day-anxiety-relief-quick-start-guide.pdf`;
const GUMROAD_URL = 'https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint';

/** Build the lead magnet delivery email HTML */
function leadMagnetEmail(firstName) {
  return `
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f8fafc;padding:24px;margin:0;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.06);">
        <tr><td style="background:linear-gradient(135deg,#0f172a,#1e40af,#6366f1);padding:32px 24px;text-align:center;">
          <h1 style="color:#fff;font-size:22px;margin:0;font-weight:700;">Your 7-Day Anxiety Relief Guide</h1>
          <p style="color:rgba(255,255,255,.8);font-size:14px;margin:8px 0 0;">Is on its way!</p>
        </td></tr>
        <tr><td style="padding:32px 24px;">
          <p style="font-size:16px;color:#1e293b;line-height:1.5;">Hi ${firstName},</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">Here's your <strong>instant download link</strong> for the <strong>7-Day Anxiety Relief Quick-Start Guide</strong>:</p>
          <table cellpadding="0" cellspacing="0" style="margin:24px auto;">
            <tr><td style="background:linear-gradient(135deg,#6366f1,#4f46e5);border-radius:8px;">
              <a href="${PDF_URL}" style="display:block;padding:14px 32px;color:#fff;text-decoration:none;font-size:16px;font-weight:600;">📥 Download Your Free Guide (PDF)</a>
            </td></tr>
          </table>
          <hr style="border:none;border-top:1px solid #e2e8f0;margin:24px 0;">
          <p style="font-size:14px;color:#475569;"><strong>What's inside:</strong></p>
          <ul style="font-size:14px;color:#475569;line-height:1.6;padding-left:20px;">
            <li>Day 1: 5-4-3-2-1 Grounding — 2-minute panic reset</li>
            <li>Day 2: Physiological Sigh — 10-second nervous system reset</li>
            <li>Day 3: The Thought Record — CBT for racing thoughts</li>
            <li>Day 4: Box Breathing — Navy SEAL calm under pressure</li>
            <li>Day 5: The Worry Window — contain anxiety to 15min/day</li>
            <li>Day 6: 7-Part Sleep Protocol — finally quiet your mind at night</li>
            <li>Day 7: Review & Next Steps — build your personalized toolkit</li>
          </ul>
          <hr style="border:none;border-top:1px solid #e2e8f0;margin:24px 0;">
          <p style="font-size:14px;color:#94a3b8;text-align:center;">Want the full 21-step system?<br>
            <a href="${GUMROAD_URL}" style="color:#6366f1;font-weight:600;">The Calm Mind Blueprint →</a>
          </p>
        </td></tr>
        <tr><td style="background:#f1f5f9;padding:16px 24px;text-align:center;font-size:12px;color:#94a3b8;">
          Calm Mind Blueprint &bull; blueprintstudios.gumroad.com
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>`;
}

/** Build the welcome email HTML */
function welcomeEmail(firstName) {
  return `
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f8fafc;padding:24px;margin:0;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.06);">
        <tr><td style="padding:32px 24px;">
          <p style="font-size:16px;color:#1e293b;line-height:1.5;">Welcome back, ${firstName}!</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">How's the first week going? Here's a quick tip to make the most of your guide:</p>
          <div style="background:#f8fafc;border-left:3px solid #6366f1;padding:16px;margin:16px 0;">
            <p style="font-size:14px;color:#475569;margin:0;"><strong>Don't try to master every technique.</strong><br>
            Pick ONE technique from the guide. Practice it for 3 days straight. Then add another. Consistency beats intensity.</p>
          </div>
          <p style="font-size:15px;color:#475569;line-height:1.6;">Over the next week, I'll send you more tips to help you build your calm practice. By the end, you'll have a personalized system that works for <em>you</em>.</p>
          <hr style="border:none;border-top:1px solid #e2e8f0;margin:24px 0;">
          <p style="font-size:14px;color:#94a3b8;text-align:center;">If you want to jump ahead, here's the full program:<br>
            <a href="${GUMROAD_URL}" style="color:#6366f1;font-weight:600;">The Calm Mind Blueprint ($19) →</a>
          </p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>`;
}

/** Build the nurture email HTML (Day 3 post-capture) */
function nurtureEmail(firstName) {
  return `
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f8fafc;padding:24px;margin:0;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.06);">
        <tr><td style="padding:32px 24px;">
          <p style="font-size:16px;color:#1e293b;line-height:1.5;">Hi ${firstName},</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">By now you've probably noticed something: the techniques work <em>in the moment</em>, but the real change happens between practices.</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">Here's a powerful insight from neuroscience: <strong>every time you interrupt an anxiety spiral with a grounding technique, you weaken that neural pathway</strong>. Over time, the anxious response gets quieter and quieter.</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">This is called <em>neuroplasticity</em>, and it's the science behind why The Calm Mind Blueprint works.</p>
          <hr style="border:none;border-top:1px solid #e2e8f0;margin:24px 0;">
          <p style="font-size:15px;color:#475569;line-height:1.6;">The full blueprint contains 21 techniques — including 14 more advanced ones not in the free guide — plus a 21-day action plan that builds these skills progressively.</p>
          <table cellpadding="0" cellspacing="0" style="margin:24px auto;">
            <tr><td style="background:linear-gradient(135deg,#0f172a,#1e293b);border-radius:8px;">
              <a href="${GUMROAD_URL}" style="display:block;padding:14px 32px;color:#fff;text-decoration:none;font-size:16px;font-weight:600;">👉 Get The Calm Mind Blueprint</a>
            </td></tr>
          </table>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>`;
}

/** Build the sales email HTML (Day 7 post-capture) */
function salesEmail(firstName) {
  return `
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f8fafc;padding:24px;margin:0;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.06);">
        <tr><td style="background:linear-gradient(135deg,#0f172a,#1e293b);padding:32px 24px;text-align:center;">
          <h1 style="color:#fff;font-size:20px;margin:0;font-weight:700;">One Week of Calm 🎉</h1>
        </td></tr>
        <tr><td style="padding:32px 24px;">
          <p style="font-size:16px;color:#1e293b;line-height:1.5;">Hi ${firstName},</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">You've had the free guide for a week now. How's it going?</p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">If you've been practicing even a few of the techniques, you've already experienced the core idea: <strong>anxiety is a pattern, and patterns can be rewired.</strong></p>
          <p style="font-size:15px;color:#475569;line-height:1.6;">The free guide gives you 7 techniques. The Calm Mind Blueprint gives you the complete system — 21 techniques, a 21-day action plan, printable worksheets, and a personalized approach based on <em>your</em> anxiety type.</p>
          <div style="background:#f1f5f9;border-radius:8px;padding:20px;margin:20px 0;">
            <p style="font-size:14px;color:#475569;margin:0 0 8px;font-weight:600;">What you get:</p>
            <ul style="font-size:14px;color:#475569;line-height:1.6;padding-left:20px;margin:0;">
              <li>325+ page PDF — phone, tablet, desktop ready</li>
              <li>21 evidence-based techniques with full instructions</li>
              <li>Printable worksheets & anxiety trackers</li>
              <li>21-Day Launch Plan — step by step</li>
              <li>Lifetime access + free updates</li>
            </ul>
          </div>
          <p style="font-size:15px;color:#475569;line-height:1.6;text-align:center;">All for <strong>$19</strong> — less than the cost of takeout.</p>
          <table cellpadding="0" cellspacing="0" style="margin:24px auto;">
            <tr><td style="background:linear-gradient(135deg,#6366f1,#4f46e5);border-radius:8px;">
              <a href="${GUMROAD_URL}" style="display:block;padding:14px 32px;color:#fff;text-decoration:none;font-size:16px;font-weight:600;">👉 Get The Calm Mind Blueprint for $19</a>
            </td></tr>
          </table>
          <p style="font-size:13px;color:#94a3b8;text-align:center;">30-day money-back guarantee. No questions asked.</p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>`;
}

/** Send email via Resend API */
async function sendEmail({ to, subject, html, scheduledAt }) {
  const payload = {
    from: SENDER_FROM,
    to: [to],
    subject,
    html,
  };
  if (scheduledAt) {
    payload.scheduled_at = scheduledAt;
  }

  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${RESEND_API_KEY}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    console.warn('[RESEND WARN]', JSON.stringify(data));
    return { sent: false, error: data.message || data.error || 'Unknown error' };
  }

  return { sent: true, id: data.id };
}

/** Schedule future emails for the nurture/sales sequence */
async function scheduleSequence(email, firstName, timestamp) {
  const now = timestamp || Date.now();
  const sequence = [];

  // Welcome email (24h)
  sequence.push({
    name: 'welcome',
    delay: 24 * 60 * 60 * 1000,
    subject: 'Quick tip — make your first week count',
    html: welcomeEmail(firstName),
  });

  // Nurture email (72h / 3 days)
  sequence.push({
    name: 'nurture',
    delay: 72 * 60 * 60 * 1000,
    subject: 'The neuroscience behind what you\'re feeling',
    html: nurtureEmail(firstName),
  });

  // Sales email (168h / 7 days)
  sequence.push({
    name: 'sales',
    delay: 168 * 60 * 60 * 1000,
    subject: 'One week of calm — what\'s next?',
    html: salesEmail(firstName),
  });

  for (const msg of sequence) {
    const scheduledAt = new Date(now + msg.delay).toISOString();
    try {
      const result = await sendEmail({
        to: email,
        subject: msg.subject,
        html: msg.html,
        scheduledAt,
      });
      console.log(`[SEQUENCE:${msg.name}]`, JSON.stringify({ email, scheduledAt, result }));
    } catch (err) {
      console.error(`[SEQUENCE:${msg.name} ERROR]`, err.message);
    }
  }
}

exports.handler = async (event) => {
  // CORS preflight
  if (event.httpMethod === 'OPTIONS') {
    return { statusCode: 200, headers, body: '' };
  }

  if (event.httpMethod !== 'POST') {
    return {
      statusCode: 405,
      headers,
      body: JSON.stringify({ error: 'Method not allowed' }),
    };
  }

  try {
    const { email, source, firstName } = JSON.parse(event.body || '{}');

    // Validate email
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      return {
        statusCode: 400,
        headers,
        body: JSON.stringify({ error: 'Valid email address is required.' }),
      };
    }

    const name = firstName || email.split('@')[0];
    const now = Date.now();
    const timestamp = new Date(now).toISOString();

    // Log the capture
    console.log('[EMAIL CAPTURE]', JSON.stringify({
      email, name, source, timestamp,
      pdfUrl: PDF_URL,
      gumroadUrl: GUMROAD_URL,
    }));

    // === STEP 1: Send lead magnet immediately ===
    const leadResult = await sendEmail({
      to: email,
      subject: 'Your 7-Day Anxiety Relief Guide — Download Now',
      html: leadMagnetEmail(name),
    });
    console.log('[LEAD MAGNET]', JSON.stringify({ email, sent: leadResult.sent }));

    // === STEP 2: Send notification to owner about new subscriber ===
    await sendEmail({
      to: OWNER_EMAIL,
      subject: `NEW SUBSCRIBER: ${email}`,
      html: `<p><strong>New lead magnet subscriber!</strong></p>
             <p>Email: ${email}<br>
             Name: ${name}<br>
             Source: ${source || 'landing page'}<br>
             Time: ${timestamp}</p>
             <p>PDF: <a href="${PDF_URL}">${PDF_URL}</a></p>`,
    });

    // === STEP 3: Schedule nurture/sales sequence ===
    // Fire-and-forget (don't block the response)
    scheduleSequence(email, name, now).catch(err => {
      console.error('[SEQUENCE ERROR]', err.message);
    });

    return {
      statusCode: 200,
      headers,
      body: JSON.stringify({
        success: true,
        message: 'Email captured successfully.',
        downloadUrl: PDF_URL,
        gumroadUrl: GUMROAD_URL,
      }),
    };
  } catch (err) {
    console.error('[EMAIL CAPTURE ERROR]', err);
    return {
      statusCode: 500,
      headers,
      body: JSON.stringify({ error: 'Internal server error. Please try again.' }),
    };
  }
};
