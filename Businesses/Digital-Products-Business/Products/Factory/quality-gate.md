# Product Quality Gate

> **Purpose:** Quality assurance checklist for all product releases.
> **Owner:** Product Agent

---

## Pre-Publishing Checklist

Every product MUST pass ALL checks before publishing:

### Content Quality
- [ ] No spelling or grammar errors
- [ ] Brand voice matches guidelines (voice.md check)
- [ ] All claims are evidence-based or marked as opinion
- [ ] No medical claims (this is educational, not clinical)
- [ ] Clear disclaimer present

### Visual Quality
- [ ] Colors match brand palette (within 2% hex tolerance)
- [ ] Typography uses approved fonts (Playfair Display / Inter)
- [ ] Logo present and correctly placed
- [ ] Cover meets marketplace aspect ratio
- [ ] No pixelation or low-resolution images

### Technical Quality
- [ ] File format is correct (PDF, Canva template link, etc.)
- [ ] File size is reasonable (PDF < 10MB)
- [ ] All internal links work
- [ ] All external links open correctly
- [ ] Test download works end-to-end

### Marketplace Quality
- [ ] Product title is SEO-optimized
- [ ] Description is conversion-optimized
- [ ] Tags are relevant and complete
- [ ] Price is set correctly
- [ ] Preview images are compelling
- [ ] UTM parameters set for tracking

---

## Gate Result

| Result | Meaning | Action |
|--------|---------|--------|
| ✅ PASS | All checks passed | Proceed to publishing |
| ⚠️ MINOR | 1-2 non-critical issues | Fix then proceed |
| 🔴 FAIL | 3+ issues or any critical issue | Block publishing, return to production |

## Post-Publishing Validation (24h later)

- [ ] Product page loads correctly
- [ ] Payment flow works (test with $1 purchase)
- [ ] Download delivers correct file
- [ ] Analytics tracking fires on purchase page
- [ ] Email notification sent to customer works
