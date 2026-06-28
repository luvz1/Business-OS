# Customer-Support-Agent — Memory Log

> **Purpose:** Append-only persistent context store for customer support operations.
> **Owner:** Operations

---

## Initial Context

### Business Context
- Digital-Products-Business sells templates, fonts, UI kits, software, courses, and newsletters
- Sales channels: Etsy (6.5% fee), Creative Market (30% fee), Gumroad (3.5% + $0.30), Own site (0% fee)
- Average order value: $15-50
- Customer segments: hobbyists (50%), professionals (30%), enterprise (20%)

### Common Issue Patterns

| Issue Type | Frequency | Typical Resolution |
|---|---|---|
| Download failure | 35% | Re-generate link + email delivery |
| Product compatibility question | 25% | Check specs + provide alternatives |
| Refund request | 15% | Process per refund policy |
| License question | 10% | Standard vs extended explanation |
| Lost access | 10% | Re-verify purchase + restore access |
| Other | 5% | Escalate to operations |

### Refund Policy
- Digital products: refund within 14 days if product is defective/not as described
- Courses: refund within 7 days if less than 25% completed
- No refunds for change of mind after download
- All refunds subject to 15% restocking fee for processed orders

---

## Log

| Date | Entry | Type |
|------|-------|------|
| 2026-06-17 | Agent created for Digital-Products-Business activation. Knowledge base initialized with common patterns from business overview and metrics files. | creation |
