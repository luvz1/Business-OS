---
name: cost-aware-llm-pipeline
source: ecc
reference: Skills/ecc/cost-aware-llm-pipeline/
purpose: Optimize LLM token usage and cost across all agent operations.
---

# Cost-Aware LLM Pipeline

> **Purpose:** Monitor, analyze, and optimize LLM-related costs across the system.

## Workflow
1. Collect LLM usage data (tokens, calls per agent)
2. Categorize by agent, task type, and model
3. Calculate cost per agent and per task
4. Identify high-cost patterns and inefficiencies
5. Recommend optimization (model tier, prompt compression, batching)
6. Track cost reduction over time

## Dependencies
- Usage data from operations
- Analytics-Agent (data aggregation)
