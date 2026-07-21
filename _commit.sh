#!/bin/bash
cd /c/Users/tnduk/Business-OS

git add .github/workflows/continuous-learning.yml
git add Agents/Continuous-Learning-Agent/
git add Businesses/Digital-Products-Business/Continuous-Learning/

git commit -F- <<'COMMIT_MSG'
Complete CL Level 3 upgrades — structured logging, error aggregation, markdown reports, file watcher, improvement feedback loop

- Add structured logging with RotatingFileHandler replacing all print()
- Add error aggregation store with source breakdown (500-entry cap)
- Add JSON-to-Markdown report converter with emoji status icons
- Add real-time file watcher (--watch flag, polling, 30s interval)
- Add improvement feedback loop scanning department inboxes
- Wire feedback into meta-learning (adoption rates, error trends)
- Wire watcher events into measurement and meta-learning
- Update certification report to 88/95 (93%) — Level 2+ approaching Level 3
- Seed .gitkeep files for 8 new subdirectories

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
COMMIT_MSG

git push origin feature/phase-1-5-cleanup

rm -f _commit.sh

echo "DONE - committed and pushed"
