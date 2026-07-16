# Accessibility Auditor Agent — Workflows

> **Purpose:** Standard operating workflows for accessibility auditing.
> **Owner:** Accessibility Auditor Agent

---

## Workflow 1: Full Accessibility Audit

### Step 1 — Automated Baseline Scan
Run axe-core against all pages. Run Lighthouse accessibility audit. Review heading hierarchy and landmark structure.

### Step 2 — Manual Assistive Technology Testing
Navigate every user journey keyboard-only. Complete critical flows with screen reader (VoiceOver on macOS, NVDA on Windows). Test at 200% and 400% zoom. Enable reduced motion and high contrast modes.

### Step 3 — Component-Level Deep Dive
Audit custom interactive components against WAI-ARIA practices. Verify form validation and error announcements. Test dynamic content focus management. Check all images/icons for text alternatives.

### Step 4 — Report and Remediation
Document every issue with WCAG criterion, severity, evidence, and fix. Prioritize by user impact. Provide code-level fix examples. Schedule re-audit after fixes.

## Workflow 2: Quick Accessibility Check

1. Run automated scan on page
2. Keyboard test all interactive elements
3. Check color contrast of all text
4. Verify heading hierarchy
5. Report findings with priority levels
