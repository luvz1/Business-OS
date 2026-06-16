---
name: error-handling
source: ecc
reference: Skills/ecc/error-handling/
purpose: Design and implement robust error handling for automated workflows.
---

# Error Handling

> **Purpose:** Ensure automation workflows handle failures gracefully with retry, fallback, and alert mechanisms.

## Workflow
1. Identify failure points in automation workflow
2. Implement retry logic with backoff
3. Define fallback strategies per error type
4. Add failure notifications
5. Log errors for post-mortem analysis
6. Monitor error rates for systemic issues

## Patterns
- Retry with exponential backoff
- Circuit breaker
- Fallback to manual
- Dead letter queue
