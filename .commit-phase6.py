"""Commit the Phase 6 analytics rebuild changes."""
import subprocess, sys, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

files = [
    "Scripts/analytics_pipeline.py",
    "Agents/Analytics-Agent/agent.py",
    "Businesses/Digital-Products-Business/Publishing/Analytics-Collector/analytics_collector.py",
    "Businesses/Digital-Products-Business/Master-Orchestrator/orchestrator.py",
    "Systems/Execution-Engine/monitor.py",
    "Systems/Analytics-System/overview.md",
    "Systems/Analytics-System/infrastructure.md",
    "Systems/Analytics-System/metrics.md",
    "Systems/Analytics-System/workflows.md",
    "Systems/Analytics-System/automations.md",
    "Systems/Analytics-System/integrations.md",
    "Systems/Analytics-System/operations.md",
]

# Stage files in batches to avoid command-line length issues
for f in files:
    r = subprocess.run(["git", "add", f], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"Failed to add {f}: {r.stderr}")
        sys.exit(1)
    print(f"Staged: {f}")

# Commit
r = subprocess.run(
    ["git", "commit", "-m", "fix: Complete Phase 6 -- rewrite all 7 Systems/Analytics-System docs to match real pipeline"],
    capture_output=True, text=True,
)
print(r.stdout)
if r.returncode != 0:
    print(f"Commit failed: {r.stderr}")
    sys.exit(1)

print("Commit successful!")
