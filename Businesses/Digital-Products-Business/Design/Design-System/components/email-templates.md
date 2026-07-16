# Email Templates

> **Purpose:** Transactional and marketing email foundation with consistent brand styling.
> **States:** N/A (static)

---

## Email Template

| Property | Value |
|----------|-------|
| Background | `#F7F5F0` (warm off-white, email-safe) |
| Container bg | `#FFFFFF` |
| Font | `Inter, Arial, sans-serif` |
| Brand color | `#4A9E8E` (calm teal) |
| Accent color | `#E8A87C` (amber) |
| Text color | `#2D2A26` (charcoal) |
| Max-width | `600px` |

Email-safe brand colors (reliable across clients):
- **Teal:** `#4A9E8E`
- **Amber:** `#E8A87C`
- **Charcoal:** `#2D2A26`
- **Off-white:** `#F7F5F0`

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Email from Blueprint Studios</title>
</head>
<body style="margin:0; padding:0; background:#F7F5F0; font-family:Inter, Arial, sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F7F5F0; padding:32px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px; width:100%; background:#FFFFFF; border-radius:12px; overflow:hidden;">
          <!-- Header -->
          <tr>
            <td style="background:#4A9E8E; padding:32px 40px; text-align:center;">
              <h1 style="margin:0; font-family:Georgia, 'Times New Roman', serif; font-size:24px; color:#FFFFFF; font-weight:700;">Blueprint Studios</h1>
            </td>
          </tr>
          <!-- Body -->
          <tr>
            <td style="padding:40px; color:#2D2A26;">
              <h2 style="margin:0 0 16px; font-family:Georgia, 'Times New Roman', serif; font-size:20px; color:#2D2A26;">Hi Sarah,</h2>
              <p style="margin:0 0 16px; font-size:16px; line-height:1.6; color:#2D2A26;">Welcome to Calm Mind! We're excited to have you on board.</p>
              <table role="presentation" cellpadding="0" cellspacing="0" style="margin:24px 0;">
                <tr>
                  <td style="background:#E8A87C; border-radius:50px; padding:12px 32px; text-align:center;">
                    <a href="#" style="color:#FFFFFF; text-decoration:none; font-size:16px; font-weight:600; display:inline-block;">Get Started</a>
                  </td>
                </tr>
              </table>
              <hr style="border:none; border-top:1px solid #E5E3DE; margin:32px 0;" />
              <p style="margin:0; font-size:14px; color:#8C8A86;">If you have any questions, reply to this email or visit our <a href="#" style="color:#4A9E8E; text-decoration:none;">Help Center</a>.</p>
            </td>
          </tr>
          <!-- Footer -->
          <tr>
            <td style="background:#2D2A26; padding:24px 40px; text-align:center;">
              <p style="margin:0; font-size:12px; color:rgba(255,255,255,0.6);">&copy; 2026 Blueprint Studios. All rights reserved.</p>
              <p style="margin:8px 0 0; font-size:12px;">
                <a href="#" style="color:rgba(255,255,255,0.6); text-decoration:underline; margin:0 8px;">Unsubscribe</a>
                <a href="#" style="color:rgba(255,255,255,0.6); text-decoration:underline; margin:0 8px;">Privacy Policy</a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
```

---

## Email Template Components

### Header
- Teal background (`#4A9E8E`) with white brand name (Georgia/Playfair font)
- Can include logo image instead of text
- Padding: `32px 40px`

### Body
- White background container
- Padding: `40px`
- Headings: Georgia/serif for brand consistency (email-safe alternative to Playfair)
- Body text: Inter/Arial/sans-serif, 16px, charcoal `#2D2A26`, 1.6 line-height
- Links: teal `#4A9E8E`

### Button
- Amber background (`#E8A87C`), white text
- Rounded (`50px` border-radius via padding)
- Padding: `12px 32px`

### Footer
- Charcoal background (`#2D2A26`)
- White text at 60% opacity
- Unsubscribe and privacy links
- Font size: `12px`

### Divider
- `1px solid #E5E3DE` (light warm gray — email-safe version of border-light)

---

## Usage Rules

- Use table-based layouts for email compatibility (not div/grid/flex)
- Always inline critical styles — don't rely on `<style>` blocks for layout (some clients strip them)
- Use email-safe hex colors — avoid CSS custom properties
- Fonts: Georgia/serif for headings (fallback for Playfair), Inter/Arial for body
- Max-width is 600px (standard email container)
- Always include alt text on images
- Buttons should use the "bulletproof button" pattern (table with background, not border-radius)
- Always include plain-text version of transactional emails
- Test in: Gmail, Outlook, Apple Mail, Yahoo
- Include unsubscribe link in all marketing emails (CAN-SPAM compliance)
