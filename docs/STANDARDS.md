# Business-OS Standards

> **Purpose:** Define naming conventions, documentation standards, code standards, and quality requirements.
> **Owner:** Repository Architecture

---

## 1. Naming Standards

### 1.1 Directory Naming

| Context | Convention | Example |
|---------|------------|---------|
| Top-level | Pascal-Case with hyphens | `Knowledge-Base` |
| Agent directories | Pascal-Case with hyphens | `Content-Agent` |
| System directories | Pascal-Case with hyphens | `Analytics-System` |
| Business directories | Pascal-Case with hyphens | `Affiliate-Business` |
| Queue directories | `day-NNN-YYYY-MM-DD` | `day-001-2026-06-12` |
| Framework subdirectories | Pascal-Case | `AutoGen`, `CrewAI` |
| Sub-content directories | kebab-case | `buyer-research` |

### 1.2 File Naming

| Type | Convention | Example |
|------|------------|---------|
| Markdown docs | kebab-case | `content-rules.md` |
| Python files | snake_case | `fetch_reddit_posts.py` |
| Data files | snake_case | `winning-hooks.json` |
| Config files | dot-prefixed | `.mcp.json`, `.env.example` |

### 1.3 Content Inside Files

- Markdown: ATX headers (`#`), not Setext
- Python: snake_case functions/variables, PascalCase classes
- JSON: camelCase keys (industry standard)

---

## 2. Documentation Standards

### 2.1 File Header

Every documentation file MUST start with:

```markdown
# Title

> **Purpose:** One sentence describing the file's purpose.
> **Owner:** [Domain]
```

### 2.2 Markdown Style

- Use ATX headers (`#`, `##`, `###`)
- Use `-` for unordered lists
- Use `1.` for ordered lists
- Use `|` for tables
- Use triple-backtick for code blocks with language annotation
- One blank line between sections
- Max 120 characters per line in prose

### 2.3 Required Documentation by Type

| Type | Required Files |
|------|---------------|
| Agent | role.md, goals.md, memory.md, tools.md, workflows.md |
| System | overview.md, metrics.md, workflows.md, automations.md, infrastructure.md, integrations.md |
| Business | overview.md, business-model.md, acquisition.md, monetization.md, content-engine.md, metrics.md, infrastructure.md, automations.md, workflows.md, scaling.md |

---

## 3. Code Standards

### 3.1 Python

- Python 3.11+ required
- Type hints for all function signatures
- Docstrings for all public functions
- Error handling (try/except) for all I/O and network operations
- Use `load_dotenv()` at entry point
- No hardcoded credentials
- Log operations with `print()` or standard logging

**Accepted Python style:**
```python
from typing import Optional
import os
from dotenv import load_dotenv

def fetch_data(url: str, timeout: Optional[int] = None) -> dict:
    """Fetch data from URL and return parsed JSON.
    
    Args:
        url: The URL to fetch
        timeout: Optional timeout in seconds
        
    Returns:
        Parsed JSON response as dict
        
    Raises:
        ConnectionError: If the request fails
    """
    ...
```

### 3.2 JSON

- camelCase keys
- UTF-8 encoding
- Trailing comma never allowed
- Pretty-print for human-edited files
- Minify for machine-generated files

### 3.3 Shell (Bash / PowerShell)

- Prefer Bash for POSIX-compatible operations
- Use PowerShell only for Windows-specific operations
- Always quote variables
- Handle errors with `set -e` (Bash) or `$ErrorActionPreference` (PowerShell)

---

## 4. Quality Standards

| Requirement | Minimum Bar |
|-------------|-------------|
| Documentation completeness | All required files present |
| Error handling | Network ops wrapped in try/except |
| Type hints | All public functions typed |
| File placement | Every file in correct directory |
| Naming compliance | Follows naming table exactly |
| MCP registration | All MCP servers in .mcp.json |

---

## 5. Review Standards

Before marking ANY work as complete:
- [ ] Files are in correct directories
- [ ] Naming follows conventions
- [ ] Documentation headers are present
- [ ] Cross-references are updated (registries, dashboards)
- [ ] No sensitive data committed
- [ ] Changes are consistent with existing patterns
