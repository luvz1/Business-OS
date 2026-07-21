#!/bin/bash
cd "$(dirname "$0")"
set -e

echo "=== Git Add (CL files only) ==="
git add .github/workflows/continuous-learning.yml Agents/Continuous-Learning-Agent/ Businesses/Digital-Products-Business/Continuous-Learning/

echo ""
echo "=== Git Status ==="
git status --short

echo ""
echo "=== Git Commit ==="
git commit -m "Complete CL Level 3 upgrades — structured logging, error aggregation, markdown reports, file watcher, improvement feedback loop

- Add structured logging with RotatingFileHandler replacing all print()
- Add error aggregation store with source breakdown (500-entry cap)
- Add JSON-to-Markdown report converter with emoji status icons
- Add real-time file watcher (--watch flag, polling, 30s interval)
- Add improvement feedback loop scanning department inboxes
- Wire feedback into meta-learning (adoption rates, error trends)
- Wire watcher events into measurement and meta-learning
- Update certification report to 88/95 (93%) — Level 2+ approaching Level 3
- Seed .gitkeep files for 8 new subdirectories

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"

echo ""
echo "=== Git Push ==="
git push origin feature/phase-1-5-cleanup

echo ""
echo "=== DONE ==="
