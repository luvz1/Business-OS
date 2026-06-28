# Leads

Central lead database for Business-OS. Contains all captured email addresses
and lead profiles from every source.

## Sources

| Source | Description | Status |
|--------|-------------|--------|
| **Gumroad** | Post-purchase buyer emails via Gumroad API | ✅ Active |
| **Lead Magnet** | Email-for-download signups (7-Day Calm Mind Starter) | ✅ Active |
| **Manual** | Manual entry for affiliates, partners, etc. | ✅ Active |

## Database Files

- `leads.jsonl` — Structured lead records (JSONL format)
- `leads.csv` — CSV export for external tools
- `signup.html` — HTML signup page for lead magnet

## Integration

- Captured automatically by `Scripts/marketing/lead_capture.py`
- Gumroad imports via `--from-gumroad` flag
- Email automation via Resend (Welcome → Nurture → Sales sequence)

## Status

Active. Currently `0` leads — first import pending.
