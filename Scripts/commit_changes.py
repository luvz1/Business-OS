"""Commit and push all staged changes."""
import subprocess, sys

os_dir = r"C:\Users\tnduk\Business-OS"

cmds = [
    ["git", "add", "-A"],
    ["git", "commit", "-m", "fix: Complete Product Factory & Playwright poster updates"],
    ["git", "push", "origin", "feature/phase-1-5-cleanup"],
]

for cmd in cmds:
    print(f"Running: {' '.join(cmd)}")
    r = subprocess.run(cmd, cwd=os_dir, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"FAILED (rc={r.returncode}):\n{r.stdout}\n{r.stderr}")
        sys.exit(r.returncode)
    print(r.stdout, end="")
