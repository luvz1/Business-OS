# Brand Guardian Agent — Workflows

> **Purpose:** Standard workflows for brand consistency monitoring and enforcement.
> **Owner:** Brand Guardian Agent

---

## Workflow 1: Pre-Publish Brand Check (On Demand)

```
Trigger: Any department requests brand check before publishing
Inputs:
  ├── Asset to review (content, design, product, social post)
  ├── Platform context
  └── Brand style reference (brand_style.json)

Process:
  1. Inspect asset against brand guidelines
     a. Color check — verify hex values match palette
     b. Typography check — verify fonts match brand
     c. Voice check — read copy, assess tone alignment
     d. Logo check — verify logo usage rules
     e. Format check — verify dimensions match platform
  2. Score each dimension (pass/fail/warn)
  3. If all pass → approve for publishing
  4. If any warn → note issues, approve conditionally
  5. If any fail → return with specific fix recommendations
  6. Send brand check report to requesting department

Output: Brand check result → Requesting department
```

## Workflow 2: Weekly Brand Audit (Saturday 10:00)

```
Trigger: Saturday 10:00 weekly
Inputs:
  ├── All published assets this week (content, products, social posts)
  ├── All active social platforms
  ├── Landing pages
  └── Brand guidelines

Process:
  1. Collect all outputs published/updated this week
  2. Run full brand check on each (as in Workflow 1)
  3. Calculate per-platform and overall brand consistency scores
  4. Identify any systemic brand drift patterns
  5. Score: 90-100% = Good, 70-89% = Needs attention, <70% = Critical
  6. Document all findings with specific fix recommendations
  7. Send brand audit report to Executive Decision + Design Department

Output: brand-audit.json → Executive Decision Department + Design Department
```

## Workflow 3: Brand Violation Response (As Needed)

```
Trigger: Brand violation identified (by audit, report, or observation)
Inputs:
  ├── Violation details (what, where, severity)
  ├── Current brand guidelines
  └── Context (asset, platform, date)

Process:
  1. Assess severity:
     - Critical: Wrong colors/logo, brand-damaging content
     - High: Inconsistent styling, wrong fonts
     - Medium: Minor color drift, off-tone copy
     - Low: Formatting inconsistency
  2. Create violation report with fix recommendation
  3. Route to Design Department for fix
  4. Track in memory.md for pattern detection

Output: Brand violation alert → Design Department + Executive Decision
```

## Workflow 4: Guideline Clarification (As Needed)

```
Trigger: Repeated violation of same guideline OR request for clarification
Inputs:
  ├── Guideline being violated
  ├── Violation patterns
  └── Context (what's unclear)

Process:
  1. Determine if guideline needs clarification or enforcement needs tightening
  2. If guideline needs update → propose specific change to Brand Department
  3. If enforcement needs tightening → update checking criteria
  4. Document change and notify all departments

Output: Guideline clarification/update → Brand Department (for approval)
```
