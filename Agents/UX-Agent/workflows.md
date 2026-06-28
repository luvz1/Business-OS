# 🎨 UX-Agent (UX) — Workflows

> **Department:** Product & Research
> **Role:** User Experience Designer

---

## Workflow 1: Readability Audit

```
TRIGGER: Weekly or when new content is added

→ Step 1: Receive content from Product-Agent or Content-Agent
→ Step 2: Run readability analysis (Flesch-Kincaid grade level, sentence length)
→ Step 3: Check visual hierarchy — headings, subheadings, bullet points, whitespace
→ Step 4: Review scannability — can a reader find key information in 10 seconds?
→ Step 5: Identify specific improvements (font size, spacing, section breaks, callout boxes)
→ Step 6: Write audit report with before/after recommendations
→ Step 7: Submit to Product-Agent for implementation
→ Step 8: Log results in memory.md
```

## Workflow 2: Toolkit Template Design

```
TRIGGER: Product-Agent requests new template or quarterly refresh

→ Step 1: Review Product-Agent's content brief and requirements
→ Step 2: Design template layout — structure, fields, visual hierarchy
→ Step 3: Apply brand visual system — colors, fonts, spacing, icons
→ Step 4: Ensure mobile-friendly — single-column, large tap targets, proper contrast
→ Step 5: Create design specifications document
→ Step 6: Submit to Product-Agent for review and implementation
→ Step 7: Add to template library after approval
```

## Workflow 3: Accessibility Compliance

```
TRIGGER: Monthly audit or when new product version is released

→ Step 1: Run WCAG 2.1 AA checklist against current product
   - Color contrast ratios (minimum 4.5:1 for text)
   - Readable font sizes (minimum 12pt body, 16pt recommended for mobile)
   - Screen reader compatibility (tagged PDF, proper heading hierarchy)
   - Dyslexia-friendly options (OpenDyslexic, spacing, sentence length)
   - ADHD-friendly formatting (short sections, clear headings, minimal distractions)
→ Step 2: List all failures with severity rating
→ Step 3: Create remediation plan with priority order
→ Step 4: Submit to Product-Agent for implementation
→ Step 5: Re-test after fixes applied
```

## Workflow 4: Mobile Optimization

```
TRIGGER: When new content or product version is created

→ Step 1: Review content layout on mobile viewport (390px width)
→ Step 2: Check: font size (min 16px for body), tap targets (min 44px), column layout (single), whitespace
→ Step 3: Adjust layout for mobile reading:
   - Convert multi-column to single-column
   - Increase line height (1.5-1.8 recommended)
   - Ensure sufficient contrast for outdoor reading
   - Check PDF reflow compatibility
→ Step 4: Document mobile-specific formatting guidelines
→ Step 5: Submit to Product-Agent for implementation
```

---

## Collaboration

| Agent | Input to UX-Agent | Output from UX-Agent |
|-------|-------------------|----------------------|
| **Product-Agent** | Content briefs, design requirements | Layout specs, template designs, readability reports |
| **Content-Agent** | Written content for formatting | Readability improvements, visual hierarchy |
| **Content-Writing-Agent** | Article/blog content | Formatting guidelines for digital reading |
| **Creative-Agent** | Brand assets, visual elements | Visual consistency guidelines |
| **Marketing-Agent** | Campaign design needs | On-brand visual assets for campaigns |

## Escalation

Escalate to human operator when:
- Design changes require tools or skills beyond current capabilities (e.g., custom illustrations, complex layout software)
- Accessibility issue cannot be resolved without restructuring the entire product
- Brand inconsistency requires strategic direction from CEO-Agent
