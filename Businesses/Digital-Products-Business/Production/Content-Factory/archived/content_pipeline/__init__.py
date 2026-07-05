"""
Content Pipeline — 8-step automated content production pipeline.

Chains: Research → Research Brief → Content Agent → Writer Agent →
Platform-Specific Generation → Validation → Media Agent → Publisher

Each step produces validated output consumed by the next.

Architecture:
    research_brief_builder.py  (Steps 1-2)  → ResearchBrief
    content_agent.py           (Step 3)      → ContentBrief
    writer_agent.py            (Step 4-5)    → MasterContent dict
    validator.py               (Step 6)      → ValidationResult
    media_agent.py             (Step 7)      → MediaGenerationResult
    orchestrator.py            (All)         → PipelineContext
    schema.py                  (Data models)
"""

from __future__ import annotations
