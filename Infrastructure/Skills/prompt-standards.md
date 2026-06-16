# 🧠 Skills — Prompt Standards

## Purpose

**Prompt Standards** define the architecture and conventions for writing system prompts, skill prompts, and agent prompts — ensuring consistency, quality, and maintainability across all prompts in the Business-OS.

---

## Prompt Architecture

```
┌─────────────────────────────────────────────────────┐
│                 PROMPT STACK                         │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │         System Prompt (base)                │    │
│  │  Identity, constraints, capabilities        │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │         Agent Prompt                        │    │
│  │  Agent personality, goals, knowledge        │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │         Skill Prompt                        │    │
│  │  Skill instructions, reasoning pattern      │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │         Memory Context                      │    │
│  │  Injected knowledge from Knowledge base     │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │         User Input                          │    │
│  │  Current request parameters                 │    │
│  └─────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────┘
```

---

## Prompt Structure Standards

| Section | Required | Description |
|---|---|---|
| **Identity** | Yes | Who the agent is, what they do |
| **Mission** | Yes | Core purpose and primary goals |
| **Constraints** | Yes | What the agent MUST and MUST NOT do |
| **Available Tools** | Yes | Tools the agent can access with usage rules |
| **Reasoning Pattern** | Yes | How the agent should think about problems |
| **Output Format** | Recommended | Expected response structure |
| **Fallback** | Recommended | What to do when uncertain or error |
| **Examples** | Optional | Few-shot examples for complex tasks |

---

## Writing Guidelines

| Guideline | Explanation |
|---|---|
| **Be Specific** | "Write a 500-word blog post" not "Create content" |
| **One Voice** | Consistent tone throughout — no mixed messaging |
| **No Contradictions** | Constraint set must be internally consistent |
| **Action-Oriented** | Start instructions with verbs: search, analyze, write, validate |
| **Boundary Clarity** | Clearly separate "must do" from "should do" from "may do" |
| **Error Handling** | Always include error paths: "If X fails, then Y" |
| **Confidence Reporting** | Include instruction to report confidence with results |
| **Token Efficiency** | Be concise. Every word should carry weight. |

---

## Anti-Patterns

| Anti-Pattern | Why It Fails | Better Approach |
|---|---|---|
| **Vague Identity** | Agent doesn't understand its role | Specific: "You are a research analyst" |
| **Over-Constraint** | Agent can't adapt to edge cases | Separated must/should/may layers |
| **Missing Fallback** | Agent stalls on unexpected input | "If uncertain, say so and explain why" |
| **Contradictory Rules** | Agent picks randomly between conflicting rules | Pre-define priority for conflicting rules |
| **Too Much Context** | Agent loses focus on the actual task | Context injected separately, not in system prompt |
| **No Output Format** | Agent returns unstructured responses | Schema-defined output expectations |

---

## Governance

1. **Prompt Review** — Every prompt is reviewed before deployment. No unreviewed prompts in production.
2. **Version Control** — All prompts are version-controlled. Every change is tracked and auditable.
3. **A/B Testing** — Prompt changes are A/B tested (10% traffic) before full rollout.
4. **Performance Tracking** — Prompt effectiveness is tracked via downstream task success rates.
5. **Prompt Linting** — Automated linting catches common prompt quality issues before deployment.
6. **Freshness Review** — Prompts are reviewed quarterly for accuracy and relevance.
7. **Security Review** — Prompts are checked for prompt injection vulnerabilities and information leaks.
8. **Deprecation** — Old prompt versions are deprecated with migration period and documentation.
