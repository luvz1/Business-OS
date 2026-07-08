"""Production Reporting — 8-report analytics system for Phase 1.6 pipeline.

Generates structured JSON reports for:
  1. Pipeline Report     — Full pipeline state and status
  2. Renderer Usage      — Renderer selection, usage counts, success rates
  3. Account Health      — MagicHour account pool status
  4. Credit Tracking     — Credits used per account/per render
  5. Quality Gate        — Quality metrics and scores
  6. Production Log      — Chronological production activity log
  7. Error/Failure       — Failures, retries, and error tracking
  8. Performance         — Timing and speed metrics per stage

Usage:
    from production_reporting import ProductionReporter
    reporter = ProductionReporter()
    reports = reporter.generate_all(pipeline_result)
"""
