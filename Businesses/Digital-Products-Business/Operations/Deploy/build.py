#!/usr/bin/env python3
"""
Landing Page Build Script — Blueprint Studios
Assembles component HTML fragments + CSS modules into deployable index.html.

Usage:
    python build.py              # Build index.html
    python build.py --serve      # Build + preview on localhost
"""

import os
import sys
import glob
import json
import shutil
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BUSINESS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(ROOT)))
# Resolve: Deploy -> Operations -> Digital-Products-Business (the business root)
DPB_DIR = os.path.dirname(os.path.dirname(ROOT))
ASSETS_DIR = os.path.join(DPB_DIR, "Products", "Assets")
COMPONENTS_DIR = os.path.join(ROOT, "components")
SECTIONS_DIR = os.path.join(ROOT, "sections")
TEMPLATES_DIR = os.path.join(ROOT, "templates")
OUTPUT = os.path.join(ROOT, "index.html")
IMAGES_DIR = os.path.join(ROOT, "images")

# ── Component order (controls section sequence on the page) ──
COMPONENT_ORDER = [
    "hero-section.html",
    "trust-strip.html",
    "pain-points.html",
    "testimonials.html",
    "social-proof.html",
    "case-studies.html",
    "endorsements.html",
    "credibility.html",
    "what-inside.html",
    "preview.html",
    "guarantee.html",
    "email-capture.html",
    "cta-section.html",
    "footer.html",
    "cookie-banner.html",
]

# ── CSS module order ──
CSS_ORDER = [
    "_variables.css",
    "_section.css",
    "_animations.css",
    "_responsive.css",
]


def read_file(path):
    """Read a file and return its contents, or empty string if missing."""
    if not os.path.exists(path):
        print(f"  ⚠ Missing: {path}")
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def build_css():
    """Concatenate CSS modules into a single block."""
    parts = []
    for name in CSS_ORDER:
        path = os.path.join(SECTIONS_DIR, name)
        content = read_file(path)
        if content:
            parts.append(content)
    return "\n".join(parts)


def build_body():
    """Concatenate component HTML fragments in order."""
    parts = []
    for name in COMPONENT_ORDER:
        path = os.path.join(COMPONENTS_DIR, name)
        content = read_file(path)
        if content:
            parts.append(content.strip())
    return "\n\n".join(parts)


def get_shell():
    """Return the page shell (head, scripts, wrapper)."""
    return r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Calm Mind Blueprint — Reclaim Your Peace</title>
<meta name="description" content="21 proven steps to overcome chronic anxiety, silence overthinking, and reclaim your peace. Evidence-based CBT, ACT, and nervous system regulation tools.">
<meta name="keywords" content="anxiety relief,nervous system regulation,calm mind,CBT,ACT,panic attacks,stress reduction">
<link rel="canonical" href="https://blueprintstudios.site/">

<!-- Social Meta -->
<meta property="og:title" content="The Calm Mind Blueprint — Reclaim Your Peace">
<meta property="og:description" content="21 proven steps to overcome chronic anxiety, silence overthinking, and reclaim your peace. Evidence-based CBT, ACT, and nervous system regulation tools.">
<meta property="og:image" content="https://blueprintstudios.site/og-image.png">
<meta property="og:url" content="https://blueprintstudios.site/">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="The Calm Mind Blueprint — Reclaim Your Peace">
<meta name="twitter:description" content="21 proven steps to overcome chronic anxiety, silence overthinking, and reclaim your peace.">
<meta name="twitter:image" content="https://blueprintstudios.site/og-image.png">

<!-- Favicon -->
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="apple-touch-icon" href="favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap" rel="stylesheet">
<script>window.ANALYTICS={gaId:null,fbPixelId:null,tiktokPixelId:null};function initAnalytics(){if(ANALYTICS.gaId){var s=document.createElement('script');s.async=!0;s.src='https://www.googletagmanager.com/gtag/js?id='+ANALYTICS.gaId;document.head.appendChild(s);window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',ANALYTICS.gaId)}if(ANALYTICS.fbPixelId){!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init',ANALYTICS.fbPixelId);fbq('track','PageView')}}</script>
<style>
/* =============================================================
   Calm Mind Blueprint Landing Page — Blueprint Studios
   Built: BUILD_DATE
   Brand Identity v1.0: Calm Teal · Deep Charcoal · Warm Amber
   ============================================================= */

CSS_CONTENT
</style>
</head>
<body>

BODY_CONTENT

<script>
// UTM capture
function getUTMParams() {
  const p = new URLSearchParams(window.location.search);
  return { utm_source: p.get('utm_source')||'', utm_medium: p.get('utm_medium')||'', utm_campaign: p.get('utm_campaign')||'', utm_content: p.get('utm_content')||'', ref: p.get('ref')||p.get('r')||'' };
}

// Email form
document.getElementById('email-form').addEventListener('submit', async function(e) {
  e.preventDefault();
  const email = document.getElementById('email-input').value;
  const btn = this.querySelector('button');
  const bt = btn.textContent;
  btn.textContent = 'Sending...'; btn.disabled = true;
  const utm = getUTMParams();
  document.getElementById('form-utm_source').value = utm.utm_source;
  document.getElementById('form-utm_medium').value = utm.utm_medium;
  document.getElementById('form-utm_campaign').value = utm.utm_campaign;
  document.getElementById('form-utm_content').value = utm.utm_content;
  document.getElementById('form-ref').value = utm.ref;
  try {
    const r = await fetch('/.netlify/functions/capture-email', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, source:'landing-page', product:'calm-mind-blueprint', ref: utm.ref||'free-chapter', utm_source: utm.utm_source, utm_medium: utm.utm_medium, utm_campaign: utm.utm_campaign, utm_content: utm.utm_content })
    });
    if (r.ok) { document.getElementById('email-form').style.display='none'; document.getElementById('email-success').style.display='block'; }
    else { btn.textContent=bt; btn.disabled=false; alert('Please try again.'); }
  } catch(e) { btn.textContent=bt; btn.disabled=false; alert('Connection error. Please try again.'); }
});

// Cookie consent
if(!localStorage.getItem('cookie_consent')){
  document.getElementById('cookie-banner').style.display='block';
} else if(localStorage.getItem('cookie_consent')==='accepted'){
  initAnalytics();
}
</script>

<script src="js/motion.js"></script>
</body>
</html>"""


def copy_cover_image():
    """Copy the latest product cover PNG from Products/Assets/ into deploy images/.

    The cover image is referenced by preview.html via <img src="images/...">.
    This function finds the most recent cover PNG for the primary product
    (The Calm Mind Blueprint) and copies it so the static site serves it.
    """
    os.makedirs(IMAGES_DIR, exist_ok=True)

    if not os.path.isdir(ASSETS_DIR):
        print(f"  ⚠ Assets dir not found: {ASSETS_DIR}")
        return None

    # Find cover PNG for The Calm Mind Blueprint — two possible naming patterns
    candidates = []
    for f in os.listdir(ASSETS_DIR):
        if f.lower().endswith(".png") and "calm-mind" in f.lower():
            candidates.append(os.path.join(ASSETS_DIR, f))

    if not candidates:
        # Fallback: just find any COVER png, prefer most recent
        for f in os.listdir(ASSETS_DIR):
            if "cover" in f.lower() and f.lower().endswith(".png"):
                candidates.append(os.path.join(ASSETS_DIR, f))

    if not candidates:
        print("  ⚠ No cover PNG found in Products/Assets/")
        return None

    # Pick the most recently modified
    latest = max(candidates, key=os.path.getmtime)
    dest = os.path.join(IMAGES_DIR, "the-calm-mind-blueprint-cover.png")

    shutil.copy2(latest, dest)
    size_kb = os.path.getsize(dest) / 1024
    print(f"  📦 Cover image: {os.path.basename(latest)} → images/ ({size_kb:.1f} KB)")
    return dest


def build():
    """Assemble the landing page from components and CSS modules."""
    print("[build] Building Blueprint Studios Landing Page...")
    print(f"  Components: {COMPONENTS_DIR}")
    print(f"  CSS Modules: {SECTIONS_DIR}")

    css = build_css()
    body = build_body()
    shell = get_shell()

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    html = shell.replace("CSS_CONTENT", css).replace("BODY_CONTENT", body).replace("BUILD_DATE", now)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html)

    size = os.path.getsize(OUTPUT)
    lines = html.count("\n")
    print(f"[done] Built: {OUTPUT}")
    print(f"  Size: {size / 1024:.1f} KB  |  Lines: {lines}")

    # H7: Consume design pipeline output — copy cover image into deploy
    copy_cover_image()

    return html


def serve():
    """Simple HTTP server for local preview."""
    import http.server
    import socketserver

    PORT = 8000
    os.chdir(ROOT)

    handler = http.server.SimpleHTTPRequestHandler
    handler.extensions_map.update({
        ".html": "text/html",
        ".css": "text/css",
    })

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"\n[preview] http://localhost:{PORT}")
        print("  Ctrl+C to stop\n")
        httpd.serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
