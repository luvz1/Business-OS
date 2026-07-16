# Automation Setup — Audit Report

> **Purpose:** Automation infrastructure assessment and setup guide for the Product Factory
> **Owner:** Product Factory Department
> **Audit Date:** 2026-07-12

---

## Current Automation State

### What Exists

| Automation | Location | Type | Status |
|------------|----------|------|--------|
| Content-Factory Pipeline | pipeline.py | Manual execution | 🟢 Run manually |
| Products/Factory Pipeline | product_factory.py | Manual execution | 🟢 Run manually |
| automation-content-publisher.py | Operations/Scripts/ | Hardcoded (5 topics) | 🟡 Limited |
| Dispatch Engine | Decision-Executive/dispatches/ | File-based | 🟢 Manual |
| Learning Loop | learning_loop.py | Manual execution | 🟢 No scheduling |

### What's Missing

| Automation | Need | Priority |
|------------|------|----------|
| Scheduled pipeline execution | Daily content production | 🔴 HIGH |
| Learning loop auto-trigger | Post-pipeline analytics | 🟡 MEDIUM |
| Automation publisher LLM integration | Dynamic content generation | 🟡 MEDIUM |
| Product content generation | 26 missing product files | 🟢 LOW |
| Scheduled product dispatch | Regular product releases | 🟢 LOW |

---

## Recommended Automation Architecture

### Tier 1: Windows Scheduled Tasks (Immediate)

```powershell
# Daily Content Production (6:00 AM)
schtasks /create /tn "Content-Factory-Daily" /tr "python pipeline.py" /sc daily /st 06:00

# Learning Loop Analysis (7:00 AM — after pipeline)
schtasks /create /tn "Learning-Loop" /tr "python learning_loop.py" /sc daily /st 07:00

# Weekly Product Dispatch (Monday 8:00 AM)
schtasks /create /tn "Product-Dispatch" /tr "python product_factory.py" /sc weekly /d MON /st 08:00
```

### Tier 2: GitHub Actions (Medium-term)

```yaml
# .github/workflows/content-pipeline.yml
name: Daily Content Pipeline
on:
  schedule:
    - cron: '0 6 * * *'  # 6:00 AM UTC
  workflow_dispatch:       # Manual trigger

jobs:
  pipeline:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Content Pipeline
        run: python pipeline.py
```

### Tier 3: Event-Driven (Long-term)

```
Research Brief Created → Content Pipeline Triggered → 
Post-Pipeline Hook → Learning Loop → 
Analytics Update → Dashboard Refresh
```

---

## automation-content-publisher.py Upgrade

### Current State
- **File:** Operations/Scripts/automation-content-publisher.py
- **Topics:** 5 hardcoded topics
- **No LLM generation** — topics are static strings
- **Frequency:** Presumably daily

### Required Upgrade

| Feature | Current | Target |
|---------|---------|--------|
| Topics | 5 hardcoded | Dynamic from research pipeline |
| Content generation | None | LLM via creative/provider.py |
| Scheduling | None | Configurable cron/schedule |
| Platform selection | None | Configurable per topic |
| Quality gate | None | Integrate with quality_gate.py |

### Implementation Outline

```python
# Upgraded automation-content-publisher.py
from creative.provider import LLMProvider
from Content_Factory.research_integration import get_daily_brief

def generate_content():
    brief = get_daily_brief()  # From research pipeline
    provider = LLMProvider()
    topics = brief.get_topics(count=10)  # Dynamic from research
    for topic in topics:
        script = provider.generate_script(topic)
        score = quality_gate.score(script)
        if score >= 8.0:
            publish(script)
```

---

## Learning Loop Auto-Trigger

### Current Gap
Learning loop runs manually — no automation exists to trigger it after pipeline completion.

### Solution: Post-Pipeline Hook

```python
# In pipeline.py — after Step 15
def run_cleanup():
    # Existing cleanup code...
    
    # New: Trigger learning loop
    if config.ENABLE_AUTO_LEARNING:
        import subprocess
        subprocess.Popen(["python", "learning_loop.py"])
```

---

## Dispatch Automation

### Current State
Dispatch files are written to `dispatches/latest-dispatch.json` manually. No automated dispatch scheduling.

### Solution: Auto-Dispatch After Pipeline

The decision-executive already reads dispatch files. The gap is that nothing writes them automatically after product generation. Connect the product_factory.py output directly to the dispatch format.

---

## Setup Priority Matrix

| Automation | Effort | Impact | Priority | Timeline |
|------------|--------|--------|----------|----------|
| Daily pipeline schedule | Low | High | P0 | Immediate |
| Learning loop auto-trigger | Low | Medium | P1 | This week |
| Auto-publisher LLM upgrade | Medium | High | P1 | This week |
| Product dispatch automation | Low | Medium | P2 | Next week |
| Product content generation | High | Medium | P3 | Next sprint |

---

## Windows Task Scheduler Setup Commands

```powershell
# 1. Content Pipeline — Daily at 6:00 AM
schtasks /create /tn "Business-OS\Content-Pipeline" `
  /tr "C:\Users\tnduk\AppData\Local\Programs\Python\Python311\python.exe C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business\Production\Content-Factory\pipeline.py" `
  /sc daily /st 06:00 /f

# 2. Learning Loop — Daily at 7:00 AM (runs after pipeline)
schtasks /create /tn "Business-OS\Learning-Loop" `
  /tr "C:\Users\tnduk\AppData\Local\Programs\Python\Python311\python.exe C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business\Production\Content-Factory\learning_loop.py" `
  /sc daily /st 07:00 /f

# 3. Product Factory — Weekly Monday 8:00 AM
schtasks /create /tn "Business-OS\Product-Factory" `
  /tr "C:\Users\tnduk\AppData\Local\Programs\Python\Python311\python.exe C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business\Products\Factory\product_factory.py" `
  /sc weekly /d MON /st 08:00 /f
```
