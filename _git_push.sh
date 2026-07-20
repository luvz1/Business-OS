#!/bin/bash
cd "$(dirname "$0")"
set -e

echo "=== Git Status ==="
git status --short

echo ""
echo "=== Git Add ==="
# Add all new files and modifications
git add -A

echo ""
echo "=== Git Diff (summary) ==="
git diff --cached --stat

echo ""
echo "=== Git Commit ==="
git commit -m "fix: Complete Sales-Agent operational + email pipeline wiring

- Create Scripts/email_lib.py — shared LeadManager with JSONL/CSV storage
- Create Scripts/email_queue_worker.py — 15-min cron queue cycle
- Create Agents/Sales-Agent/agent.py — pipeline orchestrator CLI
- Rewrite Systems/Sales-System/ — 7 docs from aspirational to operational
- Rewrite Agents/Sales-Agent/ skills (5) + workflows (1) — real pipeline docs
- Update email_client.py with lead_nurture template
- Update email_sequences.py with NURTURE_DAY_CONTENT

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"

echo ""
echo "=== Git Push ==="
git push origin feature/phase-1-5-cleanup

echo ""
echo "=== DONE ==="
